import { useState, useEffect, useCallback, useRef } from "react";
import { API_URL } from "@/config/apiUrl";
import { authFetch } from "@/services/authFetch";
import { getApiErrorMessage } from "@/services/getApiErrorMessage";
import { useAuth } from "@/contexts/AuthContext";
import { addFolderToTree } from "@/lib/addFolderToTree";
import { addNoteToFolderTree } from "@/lib/addNoteToFolderTree";
import { removeNoteFromFolderTree } from "@/lib/removeNoteFromFolderTree";

export function useFolders() {
  const { user, activeWorkspace } = useAuth();
  const workspaceId = activeWorkspace?.id;
  const [tree, setTree] = useState([]);
  const [loading, setLoading] = useState(false);
  const currentWorkspaceId = useRef(workspaceId);
  currentWorkspaceId.current = workspaceId;

  const fetchTree = useCallback(async () => {
    if (!user) return;
    const requestWorkspaceId = workspaceId;
    setLoading(true);
    try {
      const res = await authFetch(`${API_URL}/folders/tree`);
      if (!res.ok) throw new Error(await getApiErrorMessage(res, "Falha ao carregar pastas"));
      const data = await res.json();
      if (currentWorkspaceId.current === requestWorkspaceId) setTree(data);
    } finally {
      setLoading(false);
    }
  }, [user, workspaceId]);

  const createFolder = useCallback(async (name, parentId) => {
    const requestWorkspaceId = workspaceId;
    const res = await authFetch(`${API_URL}/folders`, {
      method: "POST",
      body: JSON.stringify({ name, parent_id: parentId || null }),
    });
    if (!res.ok) throw new Error(await getApiErrorMessage(res, "Falha ao criar pasta"));
    const folder = await res.json();
    if (currentWorkspaceId.current === requestWorkspaceId) {
      setTree((prev) => addFolderToTree(prev, parentId, folder));
    }
    return folder;
  }, [workspaceId]);

  const updateFolder = useCallback(async (id, updates) => {
    const res = await authFetch(`${API_URL}/folders/${id}`, {
      method: "PATCH",
      body: JSON.stringify(updates),
    });
    if (!res.ok) throw new Error(await getApiErrorMessage(res, "Falha ao mover pasta"));
    const folder = await res.json();
    await fetchTree();
    return folder;
  }, [fetchTree]);

  const deleteFolder = useCallback(async (id) => {
    const res = await authFetch(`${API_URL}/folders/${id}`, {
      method: "DELETE",
    });
    if (!res.ok) throw new Error(await getApiErrorMessage(res, "Falha ao excluir pasta"));
    await fetchTree();
  }, [fetchTree, workspaceId]);

  useEffect(() => {
    setTree([]);
    if (user) {
      fetchTree().catch((error) =>
        console.error("Failed to load folder tree", error)
      );
    }
  }, [user, workspaceId, fetchTree]);

  const addNoteToFolder = useCallback((note) => {
    setTree((prev) => addNoteToFolderTree(prev, note));
  }, []);

  const removeNoteFromFolder = useCallback((noteId) => {
    setTree((prev) => removeNoteFromFolderTree(prev, noteId));
  }, []);

  return {
    tree,
    loading,
    createFolder,
    updateFolder,
    deleteFolder,
    addNoteToFolder,
    removeNoteFromFolder,
    refresh: fetchTree,
  };
}