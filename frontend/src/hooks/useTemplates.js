import { useState, useEffect, useCallback, useRef } from "react";
import { API_URL } from "@/config/apiUrl";
import { authFetch } from "@/services/authFetch";
import { getApiErrorMessage } from "@/services/getApiErrorMessage";
import { useAuth } from "@/contexts/AuthContext";

export function useTemplates() {
  const { user, activeBox } = useAuth();
  const boxId = activeBox?.id;
  const [templates, setTemplates] = useState([]);
  const [loading, setLoading] = useState(false);
  const currentBoxId = useRef(boxId);
  currentBoxId.current = boxId;

  const fetchTemplates = useCallback(async () => {
    if (!user) return;
    const requestBoxId = boxId;
    setLoading(true);
    try {
      const res = await authFetch(`${API_URL}/templates`);
      if (!res.ok) {
        throw new Error(await getApiErrorMessage(res, "Falha ao carregar templates"));
      }
      const data = await res.json();
      if (currentBoxId.current === requestBoxId) setTemplates(data);
    } finally {
      setLoading(false);
    }
  }, [user, boxId]);

  const createTemplate = useCallback(async (name, content = "") => {
    const requestBoxId = boxId;
    const res = await authFetch(`${API_URL}/templates`, {
      method: "POST",
      body: JSON.stringify({ name, content }),
    });
    if (!res.ok) throw new Error(await getApiErrorMessage(res, "Falha ao criar template"));
    const created = await res.json();
    if (currentBoxId.current === requestBoxId) {
      setTemplates((prev) => [created, ...prev]);
    }
    return created;
  }, [boxId]);

  const updateTemplate = useCallback(async (id, updates) => {
    const requestBoxId = boxId;
    const res = await authFetch(`${API_URL}/templates/${id}`, {
      method: "PATCH",
      body: JSON.stringify(updates),
    });
    if (!res.ok) throw new Error(await getApiErrorMessage(res, "Falha ao salvar template"));
    const updated = await res.json();
    if (currentBoxId.current === requestBoxId) {
      setTemplates((prev) => prev.map((t) => (t.id === id ? updated : t)));
    }
    return updated;
  }, [boxId]);

  const deleteTemplate = useCallback(async (id) => {
    const requestBoxId = boxId;
    const res = await authFetch(`${API_URL}/templates/${id}`, {
      method: "DELETE",
    });
    if (!res.ok) throw new Error(await getApiErrorMessage(res, "Falha ao excluir template"));
    if (currentBoxId.current === requestBoxId) {
      setTemplates((prev) => prev.filter((t) => t.id !== id));
    }
  }, [boxId]);

  useEffect(() => {
    setTemplates([]);
    if (user) {
      fetchTemplates().catch((error) =>
        console.error("Failed to load templates", error)
      );
    }
  }, [user, boxId, fetchTemplates]);

  return {
    templates,
    loading,
    fetchTemplates,
    createTemplate,
    updateTemplate,
    deleteTemplate,
  };
}