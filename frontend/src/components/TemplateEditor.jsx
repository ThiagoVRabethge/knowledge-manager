import { Button } from "@/components/Button";
import { useTemplates } from "@/hooks/useTemplates";
import { Clock, Eye, ListTodo, Pencil, Save, X } from "lucide-react";
import { useCallback, useEffect, useRef, useState } from "react";
import { NoteViewer } from "./NoteViewer";

export function TemplateEditor({ template, onBack }) {
  const { updateTemplate } = useTemplates();

  const [name, setName] = useState(template.name);

  const [content, setContent] = useState(template.content);

  const [mode, setMode] = useState("preview");

  const [saving, setSaving] = useState(false);

  const [lastSaved, setLastSaved] = useState(template.updated_at);

  const textareaRef = useRef(null);

  const onUpdateRef = useRef(updateTemplate);

  onUpdateRef.current = updateTemplate;

  useEffect(() => {
    setName(template.name);

    setContent(template.content);

    setLastSaved(template.updated_at);
  }, [template.id]);

  useEffect(() => {
    if (name === template.name && content === template.content) return;

    const timer = setTimeout(async () => {
      setSaving(true);

      try {
        await onUpdateRef.current(template.id, { name, content });

        setLastSaved(new Date().toISOString());
      } finally {
        setSaving(false);
      }
    }, 2000);

    return () => clearTimeout(timer);
  }, [name, content, template.id, template.name, template.content]);

  const handleManualSave = useCallback(async () => {
    if (name === template.name && content === template.content) return;

    setSaving(true);

    try {
      await updateTemplate(template.id, { name, content });

      setLastSaved(new Date().toISOString());
    } finally {
      setSaving(false);
    }
  }, [name, content, template.id, template.name, template.content, updateTemplate]);

  const handleInsertChecklistItem = useCallback(() => {
    const ta = textareaRef.current;

    if (!ta) {
      setContent((prev) => prev + (prev.endsWith("\n") ? "" : "\n") + "- [ ] ");

      return;
    }

    const start = ta.selectionStart;

    const before = content.substring(0, start);

    const after = content.substring(start);

    const newContent = before + "- [ ] " + after;

    setContent(newContent);

    setTimeout(() => {
      const newPos = start + 6;

      ta.setSelectionRange(newPos, newPos);

      ta.focus();
    }, 0);
  }, [content]);

  const formatDate = (d) => {
    return new Date(d).toLocaleString("pt-BR", {
      day: "2-digit",
      month: "short",
      year: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    });
  };

  return (
    <div className="position-fixed top-0 start-0 end-0 bottom-0 z-layer bg-body d-flex flex-column">
      <div className="d-flex align-items-center justify-content-between px-4 px-sm-4 py-3 border-bottom gap-2">
        <div className="d-flex align-items-center gap-2 flex-grow-1 min-width-0">
          <Button
            variant="ghost"
            size="icon"
            onClick={onBack}
            className="control-height-sm control-width-sm"
            title="Voltar"
          >
            <X className="icon-sm" />
          </Button>

          <input
            value={name}
            onChange={(e) => setName(e.target.value)}
            className="fs-6 responsive-heading fw-semibold letter-tight bg-transparent border-0 placeholder-text-secondary w-100"
            placeholder="Nome do template"
          />
        </div>

        <div className="d-flex align-items-center gap-1 gap-sm-2 flex-shrink-0">
          <div className="d-none d-sm-flex align-items-center gap-1 small text-secondary me-2">
            <Clock className="icon-xs" />

            {saving ? "Salvando..." : `Salvo ${formatDate(lastSaved)}`}
          </div>

          <Button
            variant="ghost"
            size="icon"
            onClick={handleInsertChecklistItem}
            className="control-height-sm control-width-sm"
            title="Inserir item de checklist"
          >
            <ListTodo className="icon-xs" />
          </Button>

          <div className="d-flex align-items-center bg-body-secondary rounded-3 p-1">
            <Button
              variant={mode === "edit" ? "secondary" : "ghost"}
              size="sm"
              className="control-height-sm px-2 px-sm-2"
              onClick={() => setMode("edit")}
            >
              <Pencil className="icon-xs me-sm-2" />

              <span className="d-none d-sm-inline">Editar</span>
            </Button>

            <Button
              variant={mode === "preview" ? "secondary" : "ghost"}
              size="sm"
              className="control-height-sm px-2 px-sm-2"
              onClick={() => setMode("preview")}
            >
              <Eye className="icon-xs me-sm-2" />

              <span className="d-none d-sm-inline">Visualizar</span>
            </Button>
          </div>

          <Button size="sm" className="control-height-sm" onClick={handleManualSave} disabled={saving}>
            <Save className="icon-xs me-sm-2" />

            <span className="d-none d-sm-inline">Salvar</span>
          </Button>
        </div>
      </div>

      <hr className="my-2 border-secondary-subtle" />

      <div className="flex-grow-1 overflow-hidden position-relative">
        {
          mode === "edit" ? (
            <textarea
              ref={textareaRef}
              value={content}
              onChange={(e) => setContent(e.target.value)}
              className="w-100 h-100 resize-none border-0 p-4 p-sm-4 markdown-editor bg-transparent small"
              placeholder="Conteúdo em Markdown..."
              spellCheck={false}
            />
          ) : (
            <div className="h-100 overflow-y-auto p-4 p-sm-4">
              <NoteViewer content={content} onLinkClick={() => { }} />
            </div>
          )
        }
      </div>
    </div>
  );
}
