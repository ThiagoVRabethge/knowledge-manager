import { useState } from "react";
import { FilePlus } from "lucide-react";
import { Button } from "./Button";
import { Modal } from "./Modal";

export function CreateNoteDialog({ folderId, onCreate, trigger }) {
  const [open, setOpen] = useState(false);
  const [title, setTitle] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!title.trim()) return;
    setLoading(true);
    try {
      const created = await onCreate(title.trim(), "", folderId);
      if (created === false) return;
      setTitle("");
      setOpen(false);
    } finally {
      setLoading(false);
    }
  };

  return (
    <Modal
      open={open}
      onClose={setOpen}
      title="Nova Nota"
      description="Crie uma nova nota em Markdown."
      size="modal-dialog-narrow"
      trigger={trigger || (
        <Button variant="ghost" size="icon" className="square-control-sm">
          <FilePlus className="icon-sm" />
        </Button>
      )}
    >
      <form onSubmit={handleSubmit}>
        <div className="mb-3">
          <input
              className="form-control"
              placeholder="Título da nota"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              autoFocus
            />
        </div>
        <div className="d-flex justify-content-end">
          <Button type="submit" disabled={loading || !title.trim()}>
            {loading ? "Criando..." : "Criar"}
          </Button>
        </div>
      </form>
    </Modal>
  );
}
