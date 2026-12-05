import { useState, useEffect, useCallback, useRef } from "react";
import { API_URL } from "@/config/apiUrl";
import { authFetch } from "@/services/authFetch";
import { getApiErrorMessage } from "@/services/getApiErrorMessage";
import { useAuth } from "@/contexts/AuthContext";

export function useCollections() {
  const { user, activeBox } = useAuth();
  const boxId = activeBox?.id;
  const [collections, setCollections] = useState([]);
  const [loading, setLoading] = useState(false);
  const currentBoxId = useRef(boxId);
  currentBoxId.current = boxId;

  const fetchCollections = useCallback(async () => {
    if (!user) return;
    const requestBoxId = boxId;
    setLoading(true);
    try {
      const res = await authFetch(`${API_URL}/collections`);
      if (!res.ok) throw new Error(await getApiErrorMessage(res, "Falha ao carregar coleções"));
      const data = await res.json();
      if (currentBoxId.current === requestBoxId) setCollections(data);
    } finally {
      setLoading(false);
    }
  }, [user, boxId]);

  const createCollection = useCallback(async (name) => {
    const requestBoxId = boxId;
    const res = await authFetch(`${API_URL}/collections`, {
      method: "POST",
      body: JSON.stringify({ name }),
    });
    if (!res.ok) throw new Error(await getApiErrorMessage(res, "Falha ao criar coleção"));
    const created = await res.json();
    if (currentBoxId.current === requestBoxId) {
      setCollections((prev) => [created, ...prev]);
    }
    return created;
  }, [boxId]);

  const deleteCollection = useCallback(async (id) => {
    const requestBoxId = boxId;
    const res = await authFetch(`${API_URL}/collections/${id}`, {
      method: "DELETE",
    });
    if (!res.ok) throw new Error(await getApiErrorMessage(res, "Falha ao excluir coleção"));
    if (currentBoxId.current === requestBoxId) {
      setCollections((prev) => prev.filter((c) => c.id !== id));
    }
  }, [boxId]);

  const updateCollection = useCallback(async (id, name) => {
    const requestBoxId = boxId;
    const res = await authFetch(`${API_URL}/collections/${id}`, {
      method: "PATCH",
      body: JSON.stringify({ name }),
    });
    if (!res.ok) throw new Error(await getApiErrorMessage(res, "Falha ao renomear coleção"));
    const updated = await res.json();
    if (currentBoxId.current === requestBoxId) {
      setCollections((prev) => prev.map((c) => (c.id === id ? updated : c)));
    }
    return updated;
  }, [boxId]);

  const createItem = useCallback(async (collectionId, title, url, description) => {
    const res = await authFetch(`${API_URL}/collections/${collectionId}/items`, {
      method: "POST",
      body: JSON.stringify({ title, url, description }),
    });
    if (!res.ok) throw new Error(await getApiErrorMessage(res, "Falha ao adicionar link"));
    return res.json();
  }, [boxId]);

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
    setCollections([]);
    if (user) {
      fetchCollections().catch((error) =>
        console.error("Failed to load collections", error)
      );
    }
  }, [user, boxId, fetchCollections]);

  return {
    collections, loading, fetchCollections,
    createCollection, deleteCollection, updateCollection,
    createItem, deleteItem, getCollection,
  };
}