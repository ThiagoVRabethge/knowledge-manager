import { useEffect, useId, useState } from "react";
import { MoveRight } from "lucide-react";
import { Button } from "./Button";
import { Modal } from "./Modal";

function flattenFolders(tree, depth = 0, excludedIds = new Set()) {
  return tree.flatMap((folder) => {
    if (excludedIds.has(folder.id)) return [];
    return [
      { id: folder.id, name: folder.name, depth },
      ...flattenFolders(folder.children || [], depth + 1, excludedIds),
    ];
  });
}

function collectFolderIds(folder, ids = new Set()) {
  ids.add(folder.id);
  for (const child of folder.children || []) {
    collectFolderIds(child, ids);
  }
  return ids;
}

export function MoveItemDialog({
  kind,
  item,
  tree,
  currentParentId,
  onMove,
  trigger,
}) {
  const [open, setOpen] = useState(false);
  const [destinationId, setDestinationId] = useState(currentParentId || "");
  const [loading, setLoading] = useState(false);
  const destinationInputId = useId();
  const excludedIds = kind === "folder" ? collectFolderIds(item) : new Set();
  const folders = flattenFolders(tree, 0, excludedIds);
  const itemName = kind === "folder" ? item.name : item.title;
  const itemType = kind === "folder" ? "pasta" : "nota";

  useEffect(() => {
    if (open) setDestinationId(currentParentId || "");
  }, [open, currentParentId]);

  const handleSubmit = async (event) => {
    event.preventDefault();
    if (destinationId === (currentParentId || "")) return;
    setLoading(true);
    try {
      const moved = await onMove(item, destinationId || null);
      if (moved !== false) setOpen(false);
    } finally {
      setLoading(false);
    }
  };

  return (
    <Modal
      open={open}
      onClose={setOpen}
      title={`Mover ${itemType}`}
      description={`Escolha onde deseja colocar "${itemName}".`}
      size="modal-dialog-narrow"
      trigger={trigger || (
        <Button variant="ghost" size="icon" className="square-control-sm">
          <MoveRight className="icon-sm" />
        </Button>
      )}
    >
      <form onSubmit={handleSubmit}>
        <div className="mb-3">
          <label className="form-label" htmlFor={destinationInputId}>
            Destino
          </label>
          <select
            id={destinationInputId}
            className="form-select"
            value={destinationId}
            onChange={(event) => setDestinationId(event.target.value)}
          >
            <option value="">Raiz do espaço</option>
            {folders.map((folder) => (
              <option key={folder.id} value={folder.id}>
                {`${"— ".repeat(folder.depth)}${folder.name}`}
              </option>
            ))}
          </select>
        </div>
        <div className="d-flex justify-content-end">
          <Button
            type="submit"
            disabled={loading || destinationId === (currentParentId || "")}
          >
            {loading ? "Movendo..." : "Mover"}
          </Button>
        </div>
      </form>
    </Modal>
  );
}
