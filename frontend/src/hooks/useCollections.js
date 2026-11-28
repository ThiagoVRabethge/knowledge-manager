import { useState, useEffect, useCallback } from "react";
import { API_URL } from "@/config/apiUrl";
import { authFetch } from "@/services/authFetch";
import { getApiErrorMessage } from "@/services/getApiErrorMessage";
import { useAuth } from "@/contexts/AuthContext";

export function useCollections() {
  const { user } = useAuth();
  const [collections, setCollections] = useState([]);
  const [loading, setLoading] = useState(false);

  const fetchCollections = useCallback(async () => {
    if (!user) return;
    setLoading(true);
    try {
      const res = await authFetch(`${API_URL}/collections`);
      if (!res.ok) throw new Error(await getApiErrorMessage(res, "Falha ao carregar coleções"));
      const data = await res.json();
      setCollections(data);
    } finally {
      setLoading(false);
    }
  }, [user]);

  const createCollection = useCallback(async (name) => {
    const res = await authFetch(`${API_URL}/collections`, {
      method: "POST",
      body: JSON.stringify({ name }),
    });
    if (!res.ok) throw new Error(await getApiErrorMessage(res, "Falha ao criar coleção"));
    const created = await res.json();
    setCollections((prev) => [created, ...prev]);
    return created;
  }, []);

  const deleteCollection = useCallback(async (id) => {
    const res = await authFetch(`${API_URL}/collections/${id}`, {
      method: "DELETE",
    });
    if (!res.ok) throw new Error(await getApiErrorMessage(res, "Falha ao excluir coleção"));
    setCollections((prev) => prev.filter((c) => c.id !== id));
  }, []);

  const updateCollection = useCallback(async (id, name) => {
    const res = await authFetch(`${API_URL}/collections/${id}`, {
      method: "PATCH",
      body: JSON.stringify({ name }),
    });
    if (!res.ok) throw new Error(await getApiErrorMessage(res, "Falha ao renomear coleção"));
    const updated = await res.json();
    setCollections((prev) => prev.map((c) => (c.id === id ? updated : c)));
    return updated;
  }, []);

  const createItem = useCallback(async (collectionId, title, url, description) => {
    const res = await authFetch(`${API_URL}/collections/${collectionId}/items`, {
      method: "POST",
      body: JSON.stringify({ title, url, description }),
    });
    if (!res.ok) throw new Error(await getApiErrorMessage(res, "Falha ao adicionar link"));
    return res.json();
  }, []);

  const deleteItem = useCallback(async (itemId) => {
    const res = await authFetch(`${API_URL}/collections/items/${itemId}`, {
      method: "DELETE",
    });
    if (!res.ok) throw new Error(await getApiErrorMessage(res, "Falha ao excluir link"));
  }, []);

  const getCollection = useCallback(async (id) => {
    const res = await authFetch(`${API_URL}/collections/${id}`);
    if (!res.ok) throw new Error(await getApiErrorMessage(res, "Coleção não encontrada"));
    return res.json();
  }, []);

  useEffect(() => {
    if (user) {
      fetchCollections().catch((error) =>
        console.error("Failed to load collections", error)
      );
    }
  }, [user, fetchCollections]);

  return {
    collections, loading, fetchCollections,
    createCollection, deleteCollection, updateCollection,
    createItem, deleteItem, getCollection,
  };
}