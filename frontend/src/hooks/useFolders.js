import { useState, useEffect, useCallback, useRef } from "react";
import { API_URL } from "@/config/apiUrl";
import { authFetch } from "@/services/authFetch";
import { getApiErrorMessage } from "@/services/getApiErrorMessage";
import { useAuth } from "@/contexts/AuthContext";
import { addFolderToTree } from "@/lib/addFolderToTree";
import { addNoteToFolderTree } from "@/lib/addNoteToFolderTree";
import { removeNoteFromFolderTree } from "@/lib/removeNoteFromFolderTree";

export function useFolders() {
  const { user, activeBox } = useAuth();
  const boxId = activeBox?.id;
  const [tree, setTree] = useState([]);
  const [loading, setLoading] = useState(false);
  const currentBoxId = useRef(boxId);
  currentBoxId.current = boxId;

  const fetchTree = useCallback(async () => {
    if (!user) return;
    const requestBoxId = boxId;
    setLoading(true);
    try {
      const res = await authFetch(`${API_URL}/folders/tree`);
      if (!res.ok) throw new Error(await getApiErrorMessage(res, "Falha ao carregar pastas"));
      const data = await res.json();
      if (currentBoxId.current === requestBoxId) setTree(data);
    } finally {
      setLoading(false);
    }
  }, [user, boxId]);

  const createFolder = useCallback(async (name, parentId) => {
    const requestBoxId = boxId;
    const res = await authFetch(`${API_URL}/folders`, {
      method: "POST",
      body: JSON.stringify({ name, parent_id: parentId || null }),
    });
    if (!res.ok) throw new Error(await getApiErrorMessage(res, "Falha ao criar pasta"));
    const folder = await res.json();
    if (currentBoxId.current === requestBoxId) {
      setTree((prev) => addFolderToTree(prev, parentId, folder));
    }
    return folder;
  }, [boxId]);

  const deleteFolder = useCallback(async (id) => {
    const res = await authFetch(`${API_URL}/folders/${id}`, {
      method: "DELETE",
    });
    if (!res.ok) throw new Error(await getApiErrorMessage(res, "Falha ao excluir pasta"));
    await fetchTree();
  }, [fetchTree, boxId]);

  useEffect(() => {
    setTree([]);
    if (user) {
      fetchTree().catch((error) =>
        console.error("Failed to load folder tree", error)
      );
    }
  }, [user, boxId, fetchTree]);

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
    deleteFolder,
    addNoteToFolder,
    removeNoteFromFolder,
    refresh: fetchTree,
  };
}