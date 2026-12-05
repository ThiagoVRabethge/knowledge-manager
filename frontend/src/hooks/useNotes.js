import { useState, useEffect, useCallback, useRef } from "react";
import { API_URL } from "@/config/apiUrl";
import { authFetch } from "@/services/authFetch";
import { getApiErrorMessage } from "@/services/getApiErrorMessage";
import { useAuth } from "@/contexts/AuthContext";

const MAX_IMAGE_CACHE_CHARS = 16 * 1024 * 1024;

export function useNotes() {
  const { user, activeWorkspace } = useAuth();
  const workspaceId = activeWorkspace?.id;
  const [notes, setNotes] = useState([]);
  const [loading, setLoading] = useState(false);
  const notesRef = useRef([]);
  const imageSourceCache = useRef(new Map());
  const pendingImageRequests = useRef(new Map());
  const imageCacheVersions = useRef(new Map());
  const imageCacheSize = useRef(0);
  const imageCacheEpoch = useRef(0);
  const imageCacheOwner = useRef(`${user?.id}:${workspaceId}`);
  const currentWorkspaceId = useRef(workspaceId);
  notesRef.current = notes;
  currentWorkspaceId.current = workspaceId;

  useEffect(() => {
    const cacheOwner = `${user?.id}:${workspaceId}`;
    if (imageCacheOwner.current === cacheOwner) return;
    imageCacheOwner.current = cacheOwner;
    setNotes([]);
    imageCacheEpoch.current += 1;
    imageSourceCache.current.clear();
    pendingImageRequests.current.clear();
    imageCacheVersions.current.clear();
    imageCacheSize.current = 0;
  }, [user?.id, workspaceId]);

  const fetchNotes = useCallback(async (folderId) => {
    if (!user) return;
    const requestWorkspaceId = workspaceId;
    setLoading(true);
    try {
      const url = folderId
        ? `${API_URL}/notes?folder_id=${folderId}`
        : `${API_URL}/notes`;
      const res = await authFetch(url);
      if (!res.ok) throw new Error(await getApiErrorMessage(res, "Falha ao carregar notas"));
      const data = await res.json();
      if (currentWorkspaceId.current === requestWorkspaceId) setNotes(data);
    } finally {
      setLoading(false);
    }
  }, [user, workspaceId]);

  const refreshNotes = useCallback(async () => {
    if (!user) return;
    const requestWorkspaceId = workspaceId;
    const res = await authFetch(`${API_URL}/notes`);
    if (!res.ok) throw new Error(await getApiErrorMessage(res, "Falha ao atualizar notas"));
    const data = await res.json();
    if (currentWorkspaceId.current === requestWorkspaceId) setNotes(data);
  }, [user, workspaceId]);

  const searchNotes = useCallback(async (q) => {
    if (!user || !q.trim()) return [];
    const res = await authFetch(`${API_URL}/notes/search?q=${encodeURIComponent(q)}`);
    if (!res.ok) throw new Error(await getApiErrorMessage(res, "Falha ao buscar notas"));
    return res.json();
  }, [user, workspaceId]);

  const getNote = useCallback(async (id) => {
    const cached = notesRef.current.find((n) => n.id === id);
    if (cached) return cached;
    const res = await authFetch(`${API_URL}/notes/${id}`);
    if (!res.ok) throw new Error(await getApiErrorMessage(res, "Nota não encontrada"));
    return res.json();
  }, []);

  const refreshNote = useCallback(async (id) => {
    const requestWorkspaceId = workspaceId;
    const res = await authFetch(`${API_URL}/notes/${id}`);
    if (!res.ok) throw new Error(await getApiErrorMessage(res, "Nota não encontrada"));
    const note = await res.json();
    if (currentWorkspaceId.current === requestWorkspaceId) {
      setNotes((prev) => prev.map((item) => (item.id === id ? note : item)));
    }
    return note;
  }, [workspaceId]);

  const createNote = useCallback(async (title, content, folderId) => {
    const requestWorkspaceId = workspaceId;
    const res = await authFetch(`${API_URL}/notes`, {
      method: "POST",
      body: JSON.stringify({ title, content, folder_id: folderId || null }),
    });
    if (!res.ok) throw new Error(await getApiErrorMessage(res, "Falha ao criar nota"));
    const note = await res.json();
    if (currentWorkspaceId.current === requestWorkspaceId) {
      setNotes((prev) => [note, ...prev]);
    }
    return note;
  }, [workspaceId]);

  const updateNote = useCallback(async (id, updates) => {
    const requestWorkspaceId = workspaceId;
    const res = await authFetch(`${API_URL}/notes/${id}`, {
      method: "PATCH",
      body: JSON.stringify(updates),
    });
    if (!res.ok) throw new Error(await getApiErrorMessage(res, "Falha ao salvar nota"));
    const updated = await res.json();
    if (currentWorkspaceId.current === requestWorkspaceId) {
      setNotes((prev) => prev.map((n) => (n.id === id ? updated : n)));
    }
    return updated;
  }, [workspaceId]);

  const deleteNote = useCallback(async (id) => {
    const requestWorkspaceId = workspaceId;
    const res = await authFetch(`${API_URL}/notes/${id}`, {
      method: "DELETE",
    });
    if (!res.ok) throw new Error(await getApiErrorMessage(res, "Falha ao excluir nota"));
    if (currentWorkspaceId.current === requestWorkspaceId) {
      setNotes((prev) => prev.filter((n) => n.id !== id));
    }
  }, [workspaceId]);

  const getLinks = useCallback(async (id) => {
    const res = await authFetch(`${API_URL}/notes/${id}/links`);
    if (!res.ok) throw new Error(await getApiErrorMessage(res, "Falha ao carregar links"));
    return res.json();
  }, []);

  const getBacklinks = useCallback(async (id) => {
    const res = await authFetch(`${API_URL}/notes/${id}/backlinks`);
    if (!res.ok) throw new Error(await getApiErrorMessage(res, "Falha ao carregar referências"));
    return res.json();
  }, []);

  const uploadImage = useCallback(async (noteId, file) => {
    const formData = new FormData();
    formData.append("file", file);
    const res = await authFetch(`${API_URL}/notes/${noteId}/images`, {
      method: "POST",
      body: formData,
    });
    if (!res.ok) throw new Error(await getApiErrorMessage(res, "Falha ao enviar imagem"));
    return res.json();
  }, []);

  const deleteImage = useCallback(async (imageId) => {
    const requestWorkspaceId = workspaceId;
    const res = await authFetch(`${API_URL}/notes/images/${imageId}`, {
      method: "DELETE",
    });
    if (!res.ok) throw new Error(await getApiErrorMessage(res, "Falha ao excluir imagem"));
    const result = await res.json();
    const cachedSource = imageSourceCache.current.get(imageId);
    if (cachedSource) {
      imageCacheSize.current -= cachedSource.length;
      imageSourceCache.current.delete(imageId);
    }
    imageCacheVersions.current.set(
      imageId,
      (imageCacheVersions.current.get(imageId) || 0) + 1
    );
    pendingImageRequests.current.delete(imageId);
    // Update local notes cache with the updated note from response
    if (result.note && currentWorkspaceId.current === requestWorkspaceId) {
      setNotes((prev) => prev.map((n) => (n.id === result.note.id ? result.note : n)));
    }
    return result;
  }, [workspaceId]);

  const getImageUrl = useCallback((imageId) => {
    const activeWorkspaceId = localStorage.getItem("active_workspace_id");
    const workspaceQuery = activeWorkspaceId
      ? `?workspace_id=${encodeURIComponent(activeWorkspaceId)}`
      : "";
    return `${API_URL}/notes/images/${imageId}/file${workspaceQuery}`;
  }, []);

  const getImageBaseUrl = useCallback(async (imageId) => {
    const res = await authFetch(`${API_URL}/notes/images/${imageId}/data`);
    if (!res.ok) throw new Error(await getApiErrorMessage(res, "Falha ao carregar imagem"));
    return res.json();
  }, []);

  const getImageBase64Src = useCallback(async (imageId) => {
    const cachedSource = imageSourceCache.current.get(imageId);
    if (cachedSource) {
      imageSourceCache.current.delete(imageId);
      imageSourceCache.current.set(imageId, cachedSource);
      return cachedSource;
    }

    const pendingRequest = pendingImageRequests.current.get(imageId);
    if (pendingRequest) return pendingRequest;

    const cacheVersion = imageCacheVersions.current.get(imageId) || 0;
    const cacheEpoch = imageCacheEpoch.current;
    const request = (async () => {
      const data = await getImageBaseUrl(imageId);
      const source = `data:${data.content_type};base64,${data.data}`;

      if (
        source.length <= MAX_IMAGE_CACHE_CHARS &&
        imageCacheEpoch.current === cacheEpoch &&
        (imageCacheVersions.current.get(imageId) || 0) === cacheVersion
      ) {
        while (
          imageSourceCache.current.size > 0 &&
          imageCacheSize.current + source.length > MAX_IMAGE_CACHE_CHARS
        ) {
          const oldestEntry = imageSourceCache.current.entries().next().value;
          if (!oldestEntry) break;
          imageSourceCache.current.delete(oldestEntry[0]);
          imageCacheSize.current -= oldestEntry[1].length;
        }
        imageSourceCache.current.set(imageId, source);
        imageCacheSize.current += source.length;
      }

      return source;
    })();

    pendingImageRequests.current.set(imageId, request);
    try {
      return await request;
    } finally {
      if (pendingImageRequests.current.get(imageId) === request) {
        pendingImageRequests.current.delete(imageId);
      }
    }
  }, [getImageBaseUrl]);

  useEffect(() => {
    if (user) fetchNotes().catch((error) => console.error("Failed to load notes", error));
  }, [user, workspaceId, fetchNotes]);

  return {
    notes, loading, fetchNotes, refreshNotes, searchNotes, getNote, refreshNote,
    createNote, updateNote, deleteNote, getLinks, getBacklinks,
    uploadImage, deleteImage, getImageUrl, getImageBase64Src,
  };
}