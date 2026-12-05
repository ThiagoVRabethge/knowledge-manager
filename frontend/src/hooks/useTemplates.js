import { useState, useEffect, useCallback, useRef } from "react";
import { API_URL } from "@/config/apiUrl";
import { authFetch } from "@/services/authFetch";
import { getApiErrorMessage } from "@/services/getApiErrorMessage";
import { useAuth } from "@/contexts/AuthContext";

export function useTemplates() {
  const { user, activeWorkspace } = useAuth();
  const workspaceId = activeWorkspace?.id;
  const [templates, setTemplates] = useState([]);
  const [loading, setLoading] = useState(false);
  const currentWorkspaceId = useRef(workspaceId);
  currentWorkspaceId.current = workspaceId;

  const fetchTemplates = useCallback(async () => {
    if (!user) return;
    const requestWorkspaceId = workspaceId;
    setLoading(true);
    try {
      const res = await authFetch(`${API_URL}/templates`);
      if (!res.ok) {
        throw new Error(await getApiErrorMessage(res, "Falha ao carregar templates"));
      }
      const data = await res.json();
      if (currentWorkspaceId.current === requestWorkspaceId) setTemplates(data);
    } finally {
      setLoading(false);
    }
  }, [user, workspaceId]);

  const createTemplate = useCallback(async (name, content = "") => {
    const requestWorkspaceId = workspaceId;
    const res = await authFetch(`${API_URL}/templates`, {
      method: "POST",
      body: JSON.stringify({ name, content }),
    });
    if (!res.ok) throw new Error(await getApiErrorMessage(res, "Falha ao criar template"));
    const created = await res.json();
    if (currentWorkspaceId.current === requestWorkspaceId) {
      setTemplates((prev) => [created, ...prev]);
    }
    return created;
  }, [workspaceId]);

  const updateTemplate = useCallback(async (id, updates) => {
    const requestWorkspaceId = workspaceId;
    const res = await authFetch(`${API_URL}/templates/${id}`, {
      method: "PATCH",
      body: JSON.stringify(updates),
    });
    if (!res.ok) throw new Error(await getApiErrorMessage(res, "Falha ao salvar template"));
    const updated = await res.json();
    if (currentWorkspaceId.current === requestWorkspaceId) {
      setTemplates((prev) => prev.map((t) => (t.id === id ? updated : t)));
    }
    return updated;
  }, [workspaceId]);

  const deleteTemplate = useCallback(async (id) => {
    const requestWorkspaceId = workspaceId;
    const res = await authFetch(`${API_URL}/templates/${id}`, {
      method: "DELETE",
    });
    if (!res.ok) throw new Error(await getApiErrorMessage(res, "Falha ao excluir template"));
    if (currentWorkspaceId.current === requestWorkspaceId) {
      setTemplates((prev) => prev.filter((t) => t.id !== id));
    }
  }, [workspaceId]);

  useEffect(() => {
    setTemplates([]);
    if (user) {
      fetchTemplates().catch((error) =>
        console.error("Failed to load templates", error)
      );
    }
  }, [user, workspaceId, fetchTemplates]);

  return {
    templates,
    loading,
    fetchTemplates,
    createTemplate,
    updateTemplate,
    deleteTemplate,
  };
}