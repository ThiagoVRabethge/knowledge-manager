import { useMemo, useState } from "react";
import { FilePlus2 } from "lucide-react";
import { Button } from "@/components/Button";
import { Modal } from "@/components/Modal";

const MAX_BACKLINK_NOTES = 50;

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

export function AIChatSaveNote({
  message,
  folders,
  notes,
  onSaveAsNote,
}) {
  const [open, setOpen] = useState(false);
  const [title, setTitle] = useState("");
  const [destinationType, setDestinationType] = useState("existing");
  const [folderId, setFolderId] = useState("");
  const [newPath, setNewPath] = useState("");
  const [backlinkSearch, setBacklinkSearch] = useState("");
  const [backlinkNoteIds, setBacklinkNoteIds] = useState([]);
  const [saving, setSaving] = useState(false);
  const folderOptions = useMemo(() => flattenFolders(folders), [folders]);
  const folderPaths = useMemo(
    () => new Map(folderOptions.map((folder) => [folder.id, folder.path])),
    [folderOptions]
  );
  const duplicateTitles = useMemo(() => {
    const counts = new Map();
    notes.forEach((note) => {
      const key = note.title.toLocaleLowerCase();
      counts.set(key, (counts.get(key) || 0) + 1);
    });
    return new Set(
      [...counts.entries()]
        .filter(([, count]) => count > 1)
        .map(([titleKey]) => titleKey)
    );
  }, [notes]);
  const filteredNotes = useMemo(() => {
    const query = backlinkSearch.trim().toLocaleLowerCase();
    return notes.filter((note) => {
      if (!query) return true;
      const folderPath = folderPaths.get(note.folder_id) || "Raiz do espaço";
      return `${note.title} ${folderPath}`.toLocaleLowerCase().includes(query);
    });
  }, [backlinkSearch, folderPaths, notes]);

  const openDialog = () => {
    setTitle(suggestTitle(message.content));
    setDestinationType("existing");
    setFolderId("");
    setNewPath("");
    setBacklinkSearch("");
    setBacklinkNoteIds([]);
    setOpen(true);
  };

  const toggleBacklink = (noteId, checked) => {
    setBacklinkNoteIds((current) => {
      if (checked) {
        return current.length < MAX_BACKLINK_NOTES
          ? [...current, noteId]
          : current;
      }
      return current.filter((id) => id !== noteId);
    });
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    const trimmedTitle = title.trim();
    if (!trimmedTitle || saving) return;

    const destination =
      destinationType === "new"
        ? { new_path: newPath.trim() }
        : { folder_id: folderId || null };
    setSaving(true);
    try {
      const created = await onSaveAsNote(message.id, {
        title: trimmedTitle,
        ...destination,
        backlink_note_ids: backlinkNoteIds,
      });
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
            <label
              className="form-label"
              htmlFor={`ai-note-destination-${message.id}`}
            >
              Diretório
            </label>
            <select
              id={`ai-note-destination-${message.id}`}
              className="form-select"
              value={destinationType}
              onChange={(event) => setDestinationType(event.target.value)}
            >
              <option value="existing">Pasta existente</option>
              <option value="new">Criar novo caminho</option>
            </select>
          </div>
          {destinationType === "existing" ? (
            <div className="mb-3">
              <label
                className="form-label"
                htmlFor={`ai-note-folder-${message.id}`}
              >
                Pasta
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
          ) : (
            <div className="mb-3">
              <label
                className="form-label"
                htmlFor={`ai-note-new-path-${message.id}`}
              >
                Novo caminho desde a raiz
              </label>
              <input
                id={`ai-note-new-path-${message.id}`}
                className="form-control"
                value={newPath}
                onChange={(event) => setNewPath(event.target.value)}
                placeholder="Projetos/IA/Notas"
                maxLength={1000}
                required
              />
              <div className="form-text">
                Use / entre as pastas. As pastas ausentes serão criadas.
              </div>
            </div>
          )}
          <fieldset className="mb-3">
            <legend className="form-label">Adicionar backlink em</legend>
            <label
              className="visually-hidden"
              htmlFor={`ai-note-backlink-search-${message.id}`}
            >
              Buscar notas para adicionar backlink
            </label>
            <input
              id={`ai-note-backlink-search-${message.id}`}
              className="form-control form-control-sm mb-2"
              value={backlinkSearch}
              onChange={(event) => setBacklinkSearch(event.target.value)}
              placeholder="Buscar notas..."
            />
            <div className="ai-chat-backlink-list">
              {filteredNotes.length === 0 ? (
                <span className="form-text">Nenhuma nota encontrada.</span>
              ) : (
                filteredNotes.map((note) => {
                  const ambiguous = duplicateTitles.has(
                    note.title.toLocaleLowerCase()
                  );
                  const selected = backlinkNoteIds.includes(note.id);
                  const checkboxId =
                    `ai-note-backlink-${message.id}-${note.id}`;
                  const folderPath =
                    folderPaths.get(note.folder_id) || "Raiz do espaço";
                  return (
                    <label
                      className="ai-chat-backlink-option"
                      htmlFor={checkboxId}
                      key={note.id}
                      title={
                        ambiguous
                          ? "O título duplicado impede um backlink sem ambiguidade."
                          : undefined
                      }
                    >
                      <input
                        id={checkboxId}
                        type="checkbox"
                        checked={selected}
                        disabled={
                          ambiguous ||
                          (!selected &&
                            backlinkNoteIds.length >= MAX_BACKLINK_NOTES)
                        }
                        onChange={(event) =>
                          toggleBacklink(note.id, event.target.checked)
                        }
                      />
                      <span>
                        <strong>{note.title}</strong>
                        <small>{folderPath}</small>
                      </span>
                      {ambiguous && <small>Título duplicado</small>}
                    </label>
                  );
                })
              )}
            </div>
            <div className="form-text">
              A referência [[{title.trim() || "título da nota"}]] será
              acrescentada às notas selecionadas. {backlinkNoteIds.length}/
              {MAX_BACKLINK_NOTES} selecionadas.
            </div>
          </fieldset>
          <div className="d-flex justify-content-end gap-2">
            <Button
              variant="outline"
              disabled={saving}
              onClick={() => setOpen(false)}
            >
              Cancelar
            </Button>
            <Button
              type="submit"
              disabled={
                saving ||
                !title.trim() ||
                (destinationType === "new" && !newPath.trim())
              }
            >
              {saving ? "Salvando..." : "Criar nota"}
            </Button>
          </div>
        </form>
      </Modal>
    </>
  );
}
