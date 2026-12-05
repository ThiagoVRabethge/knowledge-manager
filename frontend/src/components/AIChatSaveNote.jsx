import { useMemo, useState } from "react";
import { FilePlus2 } from "lucide-react";
import { Button } from "@/components/Button";
import { Modal } from "@/components/Modal";

function flattenFolders(folders, parentPath = "") {
  return folders.flatMap((folder) => {
    const path = parentPath ? `${parentPath} / ${folder.name}` : folder.name;
    return [
      { id: folder.id, path },
      ...flattenFolders(folder.children || [], path),
    ];
  });
}

function suggestTitle(content) {
  const firstLine = content
    .split(/\r?\n/)
    .map((line) => line.trim())
    .find(Boolean);
  return (firstLine || "Resposta da IA")
    .replace(/^#{1,6}\s*/, "")
    .slice(0, 120);
}

export function AIChatSaveNote({ message, folders, onCreateNote }) {
  const [open, setOpen] = useState(false);
  const [title, setTitle] = useState("");
  const [folderId, setFolderId] = useState("");
  const [saving, setSaving] = useState(false);
  const folderOptions = useMemo(() => flattenFolders(folders), [folders]);

  const openDialog = () => {
    setTitle(suggestTitle(message.content));
    setFolderId("");
    setOpen(true);
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    const trimmedTitle = title.trim();
    if (!trimmedTitle || saving) return;

    setSaving(true);
    try {
      const created = await onCreateNote(
        trimmedTitle,
        message.content,
        folderId || null
      );
      if (created !== false) setOpen(false);
    } finally {
      setSaving(false);
    }
  };

  return (
    <>
      <button
        type="button"
        className="ai-chat-save-note"
        onClick={openDialog}
        aria-label="Salvar resposta como nota"
      >
        <FilePlus2 size={14} />
        <span>Salvar como nota</span>
      </button>
      <Modal
        open={open}
        onClose={setOpen}
        title="Salvar resposta como nota"
        description="A resposta será salva em Markdown no espaço de trabalho."
        size="modal-dialog-narrow"
      >
        <form onSubmit={handleSubmit}>
          <div className="mb-3">
            <label className="form-label" htmlFor={`ai-note-title-${message.id}`}>
              Título
            </label>
            <input
              id={`ai-note-title-${message.id}`}
              className="form-control"
              value={title}
              onChange={(event) => setTitle(event.target.value)}
              maxLength={200}
              required
              autoFocus
            />
          </div>
          <div className="mb-3">
            <label className="form-label" htmlFor={`ai-note-folder-${message.id}`}>
              Diretório
            </label>
            <select
              id={`ai-note-folder-${message.id}`}
              className="form-select"
              value={folderId}
              onChange={(event) => setFolderId(event.target.value)}
            >
              <option value="">Raiz do espaço</option>
              {folderOptions.map((folder) => (
                <option key={folder.id} value={folder.id}>
                  {folder.path}
                </option>
              ))}
            </select>
          </div>
          <div className="d-flex justify-content-end gap-2">
            <Button
              variant="outline"
              disabled={saving}
              onClick={() => setOpen(false)}
            >
              Cancelar
            </Button>
            <Button type="submit" disabled={saving || !title.trim()}>
              {saving ? "Salvando..." : "Criar nota"}
            </Button>
          </div>
        </form>
      </Modal>
    </>
  );
}
