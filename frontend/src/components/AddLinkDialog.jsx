import { useState } from "react";
import { Link } from "lucide-react";
import { Button } from "./Button";
import { Modal } from "./Modal";

export function AddLinkDialog({ collectionId, onAdd, trigger }) {
  const [open, setOpen] = useState(false);
  const [title, setTitle] = useState("");
  const [url, setUrl] = useState("");
  const [description, setDescription] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!title.trim() || !url.trim()) return;
    setLoading(true);
    try {
      const created = await onAdd(
        collectionId,
        title.trim(),
        url.trim(),
        description.trim()
      );
      if (created === false) return;
      setTitle("");
      setUrl("");
      setDescription("");
      setOpen(false);
    } finally {
      setLoading(false);
    }
  };

  return (
    <Modal
      open={open}
      onClose={setOpen}
      title="Adicionar Link"
      description="Salve um link nesta coleção."
      size="modal-dialog-narrow"
      trigger={trigger || (
        <Button variant="ghost" size="sm" className="gap-2">
          <Link className="icon-xs" />
          <span className="d-none d-sm-inline">Adicionar link</span>
        </Button>
      )}
    >
      <form onSubmit={handleSubmit}>
        <div className="d-grid gap-3 mb-3">
          <input
              className="form-control"
              placeholder="Título"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              autoFocus
              required
            />
            <input
              className="form-control"
              placeholder="URL (https://...)"
              value={url}
              onChange={(e) => setUrl(e.target.value)}
              required
            />
            <input
              className="form-control"
              placeholder="Descrição (opcional)"
              value={description}
              onChange={(e) => setDescription(e.target.value)}
            />
        </div>
        <div className="d-flex justify-content-end">
          <Button type="submit" disabled={loading || !title.trim() || !url.trim()}>
            {loading ? "Adicionando..." : "Adicionar"}
          </Button>
        </div>
      </form>
    </Modal>
  );
}
