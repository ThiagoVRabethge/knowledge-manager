import { Bookmark, Trash2, X } from "lucide-react";
import { CreateCollectionDialog } from "./CreateCollectionDialog";
import { cn } from "@/lib/cn";

export function CollectionsSidebar({
  collections, selectedCollectionId, onSelectCollection,
  onCreateCollection, onDeleteCollection, mobileOpen, onMobileClose,
}) {
  const sidebarContent = (
    <>
      <div className="d-flex align-items-center justify-content-between px-4 py-3">
        <h1 className="small fw-semibold letter-tight d-flex align-items-center gap-2">
          <Bookmark className="icon-sm" />
          Coleções
        </h1>
        <div className="d-flex align-items-center gap-1">
          <CreateCollectionDialog
            onCreate={onCreateCollection}
            trigger={
              <button className="control-height-sm control-width-sm d-flex align-items-center justify-content-center rounded-2 hover-surface" title="Nova coleção">
                <Bookmark className="icon-sm text-secondary" />
              </button>
            }
          />
          <button
            onClick={onMobileClose}
            className="d-lg-none square-control d-flex align-items-center justify-content-center rounded-2 hover-surface"
          >
            <X className="icon-sm" />
          </button>
        </div>
      </div>
      <hr className="my-2 border-secondary-subtle" />

      <div className="flex-grow-1 px-3 overflow-y-auto">
        <div className="d-grid gap-1 py-2 pb-4">
          {collections.length === 0 && (
            <p className="small text-secondary px-2 py-4 text-center">
              Nenhuma coleção ainda. Crie uma para começar.
            </p>
          )}
          {collections.map((collection) => (
            <div
              key={collection.id}
              className="d-flex align-items-center"
            >
              <button
                onClick={() => onSelectCollection(collection.id)}
                className={cn(
                  "d-flex align-items-center gap-2 flex-grow-1 py-2 px-2 rounded-2 small transition-fast",
                  selectedCollectionId === collection.id
                    ? "bg-body-secondary text-body"
                    : "text-secondary hover-surface hover-text-body"
                )}
              >
                <Bookmark className="icon-xs flex-shrink-0" />
                <span className="text-truncate">{collection.name}</span>
              </button>
              <button
                onClick={() => onDeleteCollection(collection.id)}
                className="delete-action"
                title="Excluir coleção"
                aria-label={`Excluir coleção ${collection.name}`}
              >
                <Trash2 className="icon-xs" />
              </button>
            </div>
          ))}
        </div>
      </div>
    </>
  );

  return (
    <>
      <div className="d-none d-lg-flex flex-column h-100 sidebar-width border-end surface">
        {sidebarContent}
      </div>
      {mobileOpen && (
        <div className="position-fixed top-0 start-0 end-0 bottom-0 z-layer d-lg-none">
          <div className="position-absolute top-0 start-0 end-0 bottom-0 overlay-scrim" onClick={onMobileClose} />
          <div className="position-absolute start-0 top-0 h-100 sidebar-width surface border-end d-flex flex-column shadow">
            {sidebarContent}
          </div>
        </div>
      )}
    </>
  );
}
