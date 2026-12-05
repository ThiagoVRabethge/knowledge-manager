import { useEffect, useRef, useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { ArrowUp, Bot, LoaderCircle } from "lucide-react";
import { Button } from "@/components/Button";

export function AIChatPanel({ chat, loadingChat, onSend }) {
  const [draft, setDraft] = useState("");
  const [sending, setSending] = useState(false);
  const messagesEndRef = useRef(null);

  useEffect(() => {
    setDraft("");
  }, [chat?.id]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [chat?.messages, sending]);

  const send = async () => {
    const content = draft.trim();
    if (!content || sending) return;
    setSending(true);
    try {
      const sent = await onSend(content);
      if (sent) setDraft("");
    } finally {
      setSending(false);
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
        {chat.messages.length === 0 && (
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
            </div>
          </article>
        ))}
        {sending && (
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
            if (event.key === "Enter" && !event.shiftKey) {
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
      <p className="ai-chat-disclaimer">
        A IA pode cometer erros. Confira informações importantes nas notas.
      </p>
    </section>
  );
}
