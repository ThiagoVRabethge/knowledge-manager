import { useCallback, useEffect, useRef, useState } from "react";
import { API_URL } from "@/config/apiUrl";
import { authFetch } from "@/services/authFetch";
import { getApiErrorMessage } from "@/services/getApiErrorMessage";

export function useAIChats(workspaceId) {
  const [chatState, setChatState] = useState({ workspaceId: null, chats: [] });
  const [loading, setLoading] = useState(false);
  const [loadError, setLoadError] = useState("");
  const workspaceIdRef = useRef(workspaceId);
  workspaceIdRef.current = workspaceId;
  const chats = chatState.workspaceId === workspaceId ? chatState.chats : [];

  useEffect(() => {
    let active = true;
    setChatState({ workspaceId, chats: [] });
    setLoadError("");
    if (!workspaceId) {
      setLoading(false);
      return undefined;
    }

    setLoading(true);
    authFetch(`${API_URL}/ai/chats`)
      .then(async (response) => {
        if (!response.ok) {
          throw new Error(
            await getApiErrorMessage(response, "Falha ao carregar conversas.")
          );
        }
        return response.json();
      })
      .then((data) => {
        if (active) setChatState({ workspaceId, chats: data });
      })
      .catch((error) => {
        if (active) setLoadError(error.message || "Falha ao carregar conversas.");
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
    };
  }, [workspaceId]);

  const createChat = useCallback(async () => {
    const response = await authFetch(`${API_URL}/ai/chats`, { method: "POST" });
    if (!response.ok) {
      throw new Error(
        await getApiErrorMessage(response, "Falha ao criar conversa.")
      );
    }
    const chat = await response.json();
    if (workspaceIdRef.current === workspaceId) {
      setChatState((current) => ({
        workspaceId,
        chats: [chat, ...(current.workspaceId === workspaceId ? current.chats : [])],
      }));
    }
    return { ...chat, messages: [] };
  }, [workspaceId]);

  const getChat = useCallback(async (chatId) => {
    const response = await authFetch(`${API_URL}/ai/chats/${chatId}`);
    if (!response.ok) {
      throw new Error(
        await getApiErrorMessage(response, "Falha ao carregar conversa.")
      );
    }
    return response.json();
  }, []);

  const sendMessage = useCallback(async (chatId, content) => {
    const response = await authFetch(`${API_URL}/ai/chats/${chatId}/messages`, {
      method: "POST",
      body: JSON.stringify({ content }),
    });
    if (!response.ok) {
      throw new Error(
        await getApiErrorMessage(response, "Falha ao enviar mensagem.")
      );
    }
    const detail = await response.json();
    if (workspaceIdRef.current === workspaceId) {
      setChatState((current) => ({
        workspaceId,
        chats: (current.workspaceId === workspaceId ? current.chats : [])
          .map((chat) =>
            chat.id === detail.id
              ? {
                  id: detail.id,
                  title: detail.title,
                  created_at: detail.created_at,
                  updated_at: detail.updated_at,
                }
              : chat
          )
          .sort((left, right) => right.updated_at.localeCompare(left.updated_at)),
      }));
    }
    return detail;
  }, [workspaceId]);

  const sendMessageStream = useCallback(async (chatId, content, onChunk) => {
    const response = await authFetch(`${API_URL}/ai/chats/${chatId}/messages/stream`, {
      method: "POST",
      body: JSON.stringify({ content }),
    });
    if (!response.ok) {
      throw new Error(
        await getApiErrorMessage(response, "Falha ao enviar mensagem.")
      );
    }
    if (!response.body) {
      throw new Error("O navegador não suportou a resposta em tempo real.");
    }

    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    let buffer = "";

    const processEvent = (eventBlock) => {
      const lines = eventBlock.split("\n");
      let eventType = "message";
      let data = "";
      for (const line of lines) {
        if (line.startsWith("event:")) eventType = line.slice(6).trim();
        if (line.startsWith("data:")) data += line.slice(5).trim();
      }
      if (!data) return null;
      return { eventType, payload: JSON.parse(data) };
    };

    while (true) {
      const { value, done } = await reader.read();
      buffer += decoder.decode(value || new Uint8Array(), { stream: !done });
      let separatorIndex = buffer.indexOf("\n\n");
      while (separatorIndex >= 0) {
        const eventBlock = buffer.slice(0, separatorIndex);
        buffer = buffer.slice(separatorIndex + 2);
        separatorIndex = buffer.indexOf("\n\n");
        const event = processEvent(eventBlock);
        if (!event) continue;
        if (event.eventType === "chunk") {
          onChunk(event.payload.text);
        } else if (event.eventType === "error") {
          throw new Error(event.payload.message);
        } else if (event.eventType === "done") {
          const detail = event.payload.detail;
          if (workspaceIdRef.current === workspaceId) {
            setChatState((current) => ({
              workspaceId,
              chats: (current.workspaceId === workspaceId ? current.chats : [])
                .map((chat) =>
                  chat.id === detail.id
                    ? {
                        id: detail.id,
                        title: detail.title,
                        created_at: detail.created_at,
                        updated_at: detail.updated_at,
                      }
                    : chat
                )
                .sort((left, right) =>
                  right.updated_at.localeCompare(left.updated_at)
                ),
            }));
          }
          return detail;
        }
      }
      if (done) break;
    }
    throw new Error("A resposta da IA foi interrompida antes de terminar.");
  }, [workspaceId]);

  const saveMessageAsNote = useCallback(async (chatId, messageId, data) => {
    const response = await authFetch(
      `${API_URL}/ai/chats/${chatId}/messages/${messageId}/save-as-note`,
      {
        method: "POST",
        body: JSON.stringify(data),
      }
    );
    if (!response.ok) {
      throw new Error(
        await getApiErrorMessage(response, "Falha ao salvar a resposta como nota.")
      );
    }
    return response.json();
  }, []);

  const deleteChat = useCallback(async (chatId) => {
    const response = await authFetch(`${API_URL}/ai/chats/${chatId}`, {
      method: "DELETE",
    });
    if (!response.ok) {
      throw new Error(
        await getApiErrorMessage(response, "Falha ao excluir conversa.")
      );
    }
    if (workspaceIdRef.current === workspaceId) {
      setChatState((current) => ({
        workspaceId,
        chats:
          current.workspaceId === workspaceId
            ? current.chats.filter((chat) => chat.id !== chatId)
            : [],
      }));
    }
  }, [workspaceId]);

  return {
    chats,
    loading,
    loadError,
    createChat,
    getChat,
    sendMessage,
    sendMessageStream,
    saveMessageAsNote,
    deleteChat,
  };
}
