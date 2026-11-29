import { Button } from "@/components/Button";
import { Clock, Eye, ListTodo, Pencil, Save } from "lucide-react";
import { useCallback, useEffect, useRef, useState } from "react";
import { AIGenerateDialog } from "./AIGenerateDialog";
import { NoteViewer } from "./NoteViewer";
import { WikiAutocomplete } from "./WikiAutocomplete";
import { useTemplates } from "@/hooks/useTemplates";
import { LayoutTemplate } from "lucide-react";
import { ImageUploader } from "./ImageUploader";

export function NoteEditor({ note, onSave, onLinkClick, onCreateNote, allNotes, uploadImage, deleteImage, getImageUrl, getImageBase64Src, images = [], onImagesChange }) {
  const [title, setTitle] = useState(note.title);

  const [content, setContent] = useState(note.content);

  const [mode, setMode] = useState(note.content.trim() ? "preview" : "edit");

  const [saving, setSaving] = useState(false);

  const [lastSaved, setLastSaved] = useState(note.updated_at);

  const [imageAlignment, setImageAlignment] = useState("left");

  const textareaRef = useRef(null);
  const selectionRef = useRef(0);
  const contentRef = useRef(content);
  contentRef.current = content;

  const onSaveRef = useRef(onSave);

  onSaveRef.current = onSave;

  const { templates } = useTemplates();

  const [templatesOpen, setTemplatesOpen] = useState(false);
  const [saveFailed, setSaveFailed] = useState(false);

  const handleInsertImage = useCallback((image, alignment = imageAlignment) => {
    const ta = textareaRef.current;
    const cursorPos = ta ? ta.selectionStart : selectionRef.current;
    const altText = image.original_filename.replace(/[\]\\]/g, "\\$&");
    const markdownImg = `![${altText}](${getImageUrl(image.id)} "align:${alignment}")`;
    const insertionPoint = Math.min(cursorPos, contentRef.current.length);
    const newContent =
      contentRef.current.substring(0, insertionPoint) +
      markdownImg +
      contentRef.current.substring(insertionPoint);
    contentRef.current = newContent;
    selectionRef.current = insertionPoint + markdownImg.length;
    setContent(newContent);
    setMode("edit");

    setTimeout(() => {
      const newPos = insertionPoint + markdownImg.length;
      const editor = textareaRef.current;
      if (editor) {
        editor.setSelectionRange(newPos, newPos);
        editor.focus();
      }
      selectionRef.current = newPos;
    }, 100);
  }, [getImageUrl, imageAlignment]);

  const handleUpload = useCallback(async (noteId, file) => {
    return uploadImage(noteId, file);
  }, [uploadImage]);

  const handleImageDelete = useCallback(async (imageId) => {
    return deleteImage(imageId);
  }, [deleteImage]);

  useEffect(() => {
    setTitle(note.title);

    setContent(note.content);

    setLastSaved(note.updated_at);
    setMode(note.content.trim() ? "preview" : "edit");
  }, [note.id]);

  useEffect(() => {
    if (title === note.title && content === note.content) return;

    const timer = setTimeout(async () => {
      setSaving(true);

      try {
        const saved = await onSaveRef.current(note.id, { title, content });
        if (saved === false) {
          setSaveFailed(true);
          return;
        }

        setLastSaved(new Date().toISOString());
        setSaveFailed(false);
      } catch {
        setSaveFailed(true);
      } finally {
        setSaving(false);
      }
    }, 2000);

    return () => clearTimeout(timer);
  }, [title, content, note.id, note.title, note.content]);

  const handleManualSave = useCallback(async () => {
    if (title === note.title && content === note.content) return;

    setSaving(true);

    try {
      const saved = await onSave(note.id, { title, content });
      if (saved === false) {
        setSaveFailed(true);
        return;
      }

      setLastSaved(new Date().toISOString());
      setSaveFailed(false);
    } catch {
      setSaveFailed(true);
    } finally {
      setSaving(false);
    }
  }, [note.id, title, content, note.title, note.content, onSave]);

  const handleInsertAI = useCallback(
    (text) => {
      const ta = textareaRef.current;

      if (!ta) {
        setContent((prev) => prev + "\n\n" + text);

        return;
      }

      const start = ta.selectionStart;

      const before = content.substring(0, start);

      const after = content.substring(start);

      const newContent = before + "\n\n" + text + after;

      setContent(newContent);

      setTimeout(() => {
        const newPos = start + text.length + 2;

        ta.setSelectionRange(newPos, newPos);

        ta.focus();
      }, 0);
    },
    [content]
  );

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

  const handleContentChange = useCallback((newContent) => {
    setContent(newContent);
  }, []);

  const handleKeyDown = useCallback(
    (e) => {
      const ta = textareaRef.current;

      if (!ta || e.key !== "Enter" || e.shiftKey) return;

      const start = ta.selectionStart;

      const end = ta.selectionEnd;

      if (start !== end) return;

      const lineStart = content.lastIndexOf("\n", start - 1) + 1;

      const line = content.slice(lineStart, start);

      const match = line.match(/^(\s*)-\s\[([ x])\]\s(.*)$/);

      if (!match) return;

      const indentation = match[1] || "";

      const itemText = match[3] || "";

      e.preventDefault();

      let newContent;

      let newCursorPos;

      if (itemText.length === 0) {
        const before = content.slice(0, lineStart);

        const after = content.slice(end);

        newContent = before + "\n" + after;

        newCursorPos = lineStart + 1;
      } else {
        const before = content.slice(0, start);

        const after = content.slice(end);

        newContent = before + "\n" + indentation + "- [ ] " + after;

        newCursorPos = start + 1 + indentation.length + 6;
      }

      setContent(newContent);

      setTimeout(() => {
        ta.setSelectionRange(newCursorPos, newCursorPos);

        ta.focus();
      }, 0);
    },
    [content]
  );

  const formatDate = (d) => {
    return new Date(d).toLocaleString("pt-BR", {
      day: "2-digit",
      month: "short",
      year: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    });
  };

  const handleInsertTemplate = useCallback((templateContent) => {
    const ta = textareaRef.current;
    if (!ta) {
      setContent((prev) => prev + "\n\n" + templateContent);
      return;
    }
    const start = ta.selectionStart;
    const before = content.substring(0, start);
    const after = content.substring(start);
    const newContent = before + "\n\n" + templateContent + after;
    setContent(newContent);
    setMode("edit");
    setTimeout(() => {
      const newPos = start + templateContent.length + 2;
      ta.setSelectionRange(newPos, newPos);
      ta.focus();
    }, 0);
    setTemplatesOpen(false);
  }, [content]);

  return (
    <div className="d-flex flex-column h-100">
      <div className="note-editor-toolbar d-flex align-items-center justify-content-between px-4 py-3 border-bottom gap-2">
        <div className="note-editor-title d-flex align-items-center gap-3 flex-grow-1 min-width-0">
          <input
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            className="fs-6 responsive-heading fw-semibold letter-tight bg-transparent border-0 placeholder-text-secondary w-100"
            placeholder="Título da nota"
          />
        </div>

        <div className="note-editor-actions d-flex align-items-center gap-1 gap-sm-2 flex-shrink-0">
          <div className="d-none d-sm-flex align-items-center gap-1 small text-secondary me-2">
            <Clock className="icon-xs" />

            {saving
              ? "Salvando..."
              : saveFailed
                ? "Falha ao salvar"
                : `Salvo ${formatDate(lastSaved)}`}
          </div>

          <AIGenerateDialog context={content} onInsert={handleInsertAI} />

          <ImageUploader
            noteId={note.id}
            onUpload={handleUpload}
            onImageDelete={handleImageDelete}
            images={images}
            disabled={!note.id}
            onImageInsert={handleInsertImage}
            onImagesChange={onImagesChange}
            alignment={imageAlignment}
            onAlignmentChange={setImageAlignment}
          />

          <div className="position-relative">
            <Button
              variant="ghost"
              size="icon"
              className="control-height-sm control-width-sm"
              title="Inserir template"
              onClick={() => setTemplatesOpen(!templatesOpen)}
            >
              <LayoutTemplate className="icon-xs" />
            </Button>
            {templatesOpen && (
              <>
                <div className="position-fixed top-0 start-0 end-0 bottom-0 z-content" onClick={() => setTemplatesOpen(false)} />
                <div className="position-absolute end-0 inset-top-full mt-1 popover-width rounded-2 border surface shadow z-dropdown">
                  <div className="p-1">
                    {templates.length === 0 && (
                      <p className="small text-secondary px-2 py-2">
                        Nenhum template criado.
                      </p>
                    )}
                    {templates.map((template) => (
                      <button
                        key={template.id}
                        onClick={() => handleInsertTemplate(template.content)}
                        className="w-100 text-start px-2 py-2 small rounded hover-surface hover-text-body transition-fast"
                      >
                        {template.name}
                      </button>
                    ))}
                  </div>
                </div>
              </>
            )}
          </div>

          <Button
            variant="ghost"
            size="icon"
            className="control-height-sm control-width-sm"
            onClick={handleInsertChecklistItem}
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

      <div className="flex-grow-1 overflow-hidden position-relative min-h-0">
        {mode === "edit" ? (
          <>
            <textarea
              ref={textareaRef}
              value={content}
              onChange={(e) => setContent(e.target.value)}
              onSelect={(e) => { selectionRef.current = e.currentTarget.selectionStart; }}
              onKeyDown={handleKeyDown}
              className="w-100 h-100 resize-none border-0 p-4 p-sm-4 markdown-editor bg-transparent small"
              placeholder="Escreva em Markdown... Use [[Título da Nota]] para criar links."
              spellCheck={false}
            />

            <WikiAutocomplete
              textareaRef={textareaRef}
              onSelect={setContent}
              onCreateNote={onCreateNote}
              allNotes={allNotes}
              folderId={note.folder_id}
            />
          </>
        ) : (
          <div className="h-100 overflow-y-auto p-4 p-sm-4">
            <NoteViewer
              content={content}
              onLinkClick={onLinkClick}
              onContentChange={handleContentChange}
              images={images}
              getImageBase64Src={getImageBase64Src}
            />
          </div>
        )}
      </div>
    </div>
  );
}