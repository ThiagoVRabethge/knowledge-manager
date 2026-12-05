import { useCallback, useEffect, useState } from "react";
import { Button } from "./Button";
import { Modal } from "./Modal";

export function ManageWorkspaceDialog({
  workspace,
  canDelete,
  onRename,
  onDelete,
  trigger,
}) {
  const [open, setOpen] = useState(false);
  const [name, setName] = useState(workspace.name);
  const [confirmation, setConfirmation] = useState("");
  const [confirmingDelete, setConfirmingDelete] = useState(false);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    setName(workspace.name);
    setConfirmation("");
    setConfirmingDelete(false);
    setError("");
  }, [workspace.id, workspace.name]);

  const close = useCallback((nextOpen) => {
    setOpen(nextOpen);
    if (!nextOpen) {
      setConfirmation("");
      setConfirmingDelete(false);
      setError("");
    }
  }, []);

  const handleRename = async (event) => {
    event.preventDefault();
    const newName = name.trim();
    if (!newName || newName === workspace.name) return;
    setLoading(true);
    setError("");
    try {
      await onRename(workspace.id, newName);
    } catch (renameError) {
      setError(renameError.message || "Não foi possível renomear o espaço.");
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async () => {
    if (confirmation !== workspace.name) return;
    setLoading(true);
    setError("");
    try {
      await onDelete(workspace.id);
      close(false);
    } catch (deleteError) {
      setError(deleteError.message || "Não foi possível excluir o espaço.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <Modal
      open={open}
      onClose={close}
      title="Gerenciar espaço de trabalho"
      description={workspace.name}
      size="modal-dialog-narrow"
      trigger={trigger}
    >
      <form onSubmit={handleRename}>
        <label className="form-label" htmlFor="workspace-name">
          Nome
        </label>
        <div className="d-flex gap-2 mb-4">
          <input
            id="workspace-name"
            className="form-control"
            maxLength={100}
            value={name}
            onChange={(event) => setName(event.target.value)}
            autoFocus
          />
          <Button
            type="submit"
            disabled={loading || !name.trim() || name.trim() === workspace.name}
          >
            Renomear
          </Button>
        </div>
      </form>

      <div className="border-top pt-3">
        <h3 className="small fw-semibold">Excluir espaço de trabalho</h3>
        {!canDelete ? (
          <p className="small text-secondary mb-0">
            O último espaço de trabalho não pode ser excluído.
          </p>
        ) : confirmingDelete ? (
          <>
            <p className="small text-secondary">
              A exclusão é permanente e remove todas as notas, pastas, imagens,
              coleções e templates deste espaço.
            </p>
            <label className="form-label small" htmlFor="workspace-delete-confirmation">
              Digite <strong>{workspace.name}</strong> para confirmar.
            </label>
            <input
              id="workspace-delete-confirmation"
              className="form-control mb-3"
              value={confirmation}
              onChange={(event) => setConfirmation(event.target.value)}
              autoComplete="off"
            />
            <div className="d-flex justify-content-end gap-2">
              <Button
                variant="outline"
                disabled={loading}
                onClick={() => setConfirmingDelete(false)}
              >
                Cancelar
              </Button>
              <Button
                variant="destructive"
                disabled={loading || confirmation !== workspace.name}
                onClick={handleDelete}
              >
                {loading ? "Excluindo..." : "Excluir permanentemente"}
              </Button>
            </div>
          </>
        ) : (
          <Button
            variant="destructive"
            disabled={loading || !canDelete}
            onClick={() => setConfirmingDelete(true)}
          >
            Excluir espaço de trabalho
          </Button>
        )}
      </div>
      {error && <p className="small text-danger mt-3 mb-0" role="alert">{error}</p>}
    </Modal>
  );
}
