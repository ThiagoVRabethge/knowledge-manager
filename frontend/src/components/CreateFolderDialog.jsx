import { useState } from "react";
import { FolderPlus } from "lucide-react";
import { Button } from "./Button";
import { Modal } from "./Modal";

export function CreateFolderDialog({ parentId, onCreate, trigger }) {
  const [open, setOpen] = useState(false);
  const [name, setName] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!name.trim()) return;
    setLoading(true);
    try {
      const created = await onCreate(name.trim(), parentId);
      if (created === false) return;
      setName("");
      setOpen(false);
    } finally {
      setLoading(false);
    }
  };

  return (
    <Modal
      open={open}
      onClose={setOpen}
      title="Nova Pasta"
      description="Crie uma nova pasta para organizar suas notas."
      size="modal-dialog-narrow"
      trigger={trigger || (
        <Button variant="ghost" size="icon" className="square-control-sm">
          <FolderPlus className="icon-sm" />
        </Button>
      )}
    >
      <form onSubmit={handleSubmit}>
        <div className="mb-3">
          <input
              className="form-control"
              placeholder="Nome da pasta"
              value={name}
              onChange={(e) => setName(e.target.value)}
              autoFocus
            />
        </div>
        <div className="d-flex justify-content-end">
          <Button type="submit" disabled={loading || !name.trim()}>
            {loading ? "Criando..." : "Criar"}
          </Button>
        </div>
      </form>
    </Modal>
  );
}
