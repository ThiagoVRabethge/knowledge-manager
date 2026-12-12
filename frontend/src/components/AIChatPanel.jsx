import { useEffect, useRef, useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { ArrowUp, Bot, Check, Copy, LoaderCircle } from "lucide-react";
import { Button } from "@/components/Button";
import { AIChatSaveNote } from "@/components/AIChatSaveNote";

export function AIChatPanel({
  chat,
  loadingChat,
  folders = [],
  notes = [],
  onSend,
  onSaveAsNote,
}) {
  const [draft, setDraft] = useState("");
  const [sending, setSending] = useState(false);
  const [pendingMessage, setPendingMessage] = useState("");
  const [pendingAssistant, setPendingAssistant] = useState("");
  const [copiedMessageId, setCopiedMessageId] = useState(null);
  const [copyErrorId, setCopyErrorId] = useState(null);
  const messagesEndRef = useRef(null);

  useEffect(() => {
    setDraft("");
  }, [chat?.id]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [chat?.messages, pendingAssistant, sending]);

  const send = async () => {
    const content = draft.trim();
    if (!content || sending) return;
    setSending(true);
    setPendingMessage(content);
    setPendingAssistant("");
    try {
      const sent = await onSend(content, (text) => {
        setPendingAssistant((current) => current + text);
      });
      if (sent) setDraft("");
    } finally {
      setPendingMessage("");
      setPendingAssistant("");
      setSending(false);
    }
  };

  const copyAnswer = async (message) => {
    try {
      if (!navigator.clipboard?.writeText) {
        throw new Error("A área de transferência não está disponível.");
      }
      await navigator.clipboard.writeText(message.content);
      setCopiedMessageId(message.id);
      setCopyErrorId(null);
      window.setTimeout(() => setCopiedMessageId(null), 1800);
    } catch {
      setCopyErrorId(message.id);
    }
  };

  if (loadingChat || !chat) {
    return (
      <div className="ai-chat-loading" role="status">
        <LoaderCircle size={20} className="ai-chat-spinner" />
        <span>Carregando conversa...</span>
      </div>
    );
  }

  return (
    <section className="ai-chat-panel" aria-label="Conversa com a IA">
      <header className="ai-chat-heading">
        <div className="ai-chat-avatar"><Bot size={19} /></div>
        <div className="min-width-0">
          <h2>{chat.title === "Nova conversa" ? "Assistente do espaço" : chat.title}</h2>
          <p>Respostas baseadas nas pastas e notas deste espaço de trabalho.</p>
        </div>
      </header>

      <div className="ai-chat-messages" aria-live="polite">
        {chat.messages.length === 0 && !pendingMessage && (
          <div className="ai-chat-welcome">
            <Bot size={24} />
            <h3>O que você quer explorar?</h3>
            <p>Pergunte sobre suas notas, conteúdo ou organização deste espaço.</p>
          </div>
        )}
        {chat.messages.map((message) => (
          <article
            key={message.id}
            className={`ai-chat-message ai-chat-message-${message.role}`}
          >
            <div className="ai-chat-message-content">
              {message.role === "assistant" ? (
                <ReactMarkdown remarkPlugins={[remarkGfm]}>
                  {message.content}
                </ReactMarkdown>
              ) : (
                <p>{message.content}</p>
              )}
              {message.role === "assistant" && (
                <div className="ai-chat-message-actions">
                  <button
                    type="button"
                    className="ai-chat-copy"
                    onClick={() => copyAnswer(message)}
                    aria-label="Copiar resposta da IA"
                    title="Copiar resposta"
                  >
                    {copiedMessageId === message.id ? (
                      <Check size={14} />
                    ) : (
                      <Copy size={14} />
                    )}
                    <span>
                      {copyErrorId === message.id
                        ? "Falha ao copiar"
                        : copiedMessageId === message.id
                          ? "Copiado"
                          : "Copiar"}
                    </span>
                  </button>
                  {onSaveAsNote && (
                    <AIChatSaveNote
                      message={message}
                      folders={folders}
                      notes={notes}
                      onSaveAsNote={onSaveAsNote}
                    />
                  )}
                </div>
              )}
            </div>
          </article>
        ))}
        {pendingMessage && (
          <article className="ai-chat-message ai-chat-message-user">
            <div className="ai-chat-message-content">
              <p>{pendingMessage}</p>
            </div>
          </article>
        )}
        {pendingAssistant && (
          <article className="ai-chat-message ai-chat-message-assistant">
            <div className="ai-chat-message-content">
              <ReactMarkdown remarkPlugins={[remarkGfm]}>
                {pendingAssistant}
              </ReactMarkdown>
            </div>
          </article>
        )}
        {sending && !pendingAssistant && (
          <div className="ai-chat-thinking" role="status">
            <LoaderCircle size={16} className="ai-chat-spinner" />
            <span>Pensando...</span>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      <form
        className="ai-chat-composer"
        onSubmit={(event) => {
          event.preventDefault();
          send();
        }}
      >
        <textarea
          value={draft}
          onChange={(event) => setDraft(event.target.value)}
          onKeyDown={(event) => {
            if (event.key === "Enter" && (event.ctrlKey || event.metaKey)) {
              event.preventDefault();
              send();
            }
          }}
          placeholder="Pergunte algo sobre este espaço..."
          aria-label="Mensagem para a IA"
          rows={2}
          maxLength={8000}
          disabled={sending}
        />
        <Button
          type="submit"
          className="ai-chat-send"
          aria-label="Enviar mensagem"
          disabled={sending || !draft.trim()}
        >
          <ArrowUp size={18} />
        </Button>
      </form>
      <p className="ai-chat-composer-hint">
        Enter para nova linha · Ctrl/⌘+Enter para enviar
      </p>
      <p className="ai-chat-disclaimer">
        A IA pode cometer erros. Confira informações importantes nas notas.
      </p>
    </section>
  );
}
