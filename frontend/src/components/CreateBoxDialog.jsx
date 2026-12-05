import { useState } from "react";
import { Boxes } from "lucide-react";
import { Button } from "./Button";
import { Modal } from "./Modal";

export function CreateBoxDialog({ onCreate, trigger }) {
  const [open, setOpen] = useState(false);
  const [name, setName] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (event) => {
    event.preventDefault();
    if (!name.trim()) return;
    setLoading(true);
    setError("");
    try {
      await onCreate(name.trim());
      setName("");
      setOpen(false);
    } catch (createError) {
      setError(createError.message || "Não foi possível criar a box.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <Modal
      open={open}
      onClose={setOpen}
      title="Criar nova box"
      description="Cada box mantém suas notas, pastas e coleções separadas."
      size="modal-dialog-narrow"
      trigger={trigger || (
        <Button variant="ghost" size="icon" className="square-control-sm">
          <Boxes className="icon-sm" />
        </Button>
      )}
    >
      <form onSubmit={handleSubmit}>
        <div className="mb-3">
          <input
            className="form-control"
            placeholder="Nome da box"
            aria-label="Nome da box"
            maxLength={100}
            value={name}
            onChange={(event) => setName(event.target.value)}
            autoFocus
          />
        </div>
        {error && <p className="small text-danger" role="alert">{error}</p>}
        <div className="d-flex justify-content-end">
          <Button type="submit" disabled={loading || !name.trim()}>
            {loading ? "Criando..." : "Criar box"}
          </Button>
        </div>
      </form>
    </Modal>
  );
}
