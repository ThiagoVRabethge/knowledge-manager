import { useState } from "react";
import { ExternalLink, Trash2, Link as LinkIcon } from "lucide-react";
import { Button } from "@/components/Button";
import { AddLinkDialog } from "./AddLinkDialog";

export function CollectionItemsPanel({
  collection, onAddLink, onDeleteLink,
}) {
  const [deletingId, setDeletingId] = useState(null);

  const handleDelete = async (itemId) => {
    setDeletingId(itemId);
    try {
      await onDeleteLink(itemId);
    } finally {
      setDeletingId(null);
    }
  };

  const formatDate = (d) => {
    return new Date(d).toLocaleString("pt-BR", {
      day: "2-digit", month: "short", year: "numeric",
      hour: "2-digit", minute: "2-digit",
    });
  };

  return (
    <div className="d-flex flex-column h-100">
      <div className="collection-toolbar">
        <div>
          <strong>{collection.items.length} links salvos</strong>
          <span>Links úteis reunidos em um só lugar.</span>
        </div>
        <AddLinkDialog
          collectionId={collection.id}
          onAdd={onAddLink}
          trigger={
            <Button size="sm" className="collection-add-button">
              <LinkIcon size={15} />
              <span>Adicionar link</span>
            </Button>
          }
        />
      </div>

      <hr className="my-2 border-secondary-subtle" />

      <div className="flex-grow-1 overflow-y-auto">
        <div className="p-4 p-sm-4">
          {collection.items.length === 0 ? (
            <div className="d-flex flex-column align-items-center justify-content-center py-5 text-secondary">
              <div className="empty-state-icon rounded-3 bg-body-secondary d-flex align-items-center justify-content-center mb-3">
                <LinkIcon className="icon-md text-secondary" />
              </div>
              <p className="small fw-medium">Nenhum link nesta coleção</p>
              <p className="small mt-1">Adicione seu primeiro link acima</p>
            </div>
          ) : (
            <div className="cards-grid">
              {collection.items.map((item) => (
                <div
                  key={item.id}
                  className="reveal-parent position-relative border rounded-3 p-4 surface hover-border-strong transition-fast"
                >
                  <div className="d-flex align-items-start justify-content-between gap-2 mb-2">
                    <h3 className="small fw-medium text-clamp-2 flex-grow-1">{item.title}</h3>
                    <button
                      onClick={() => handleDelete(item.id)}
                      disabled={deletingId === item.id}
                      className="delete-action flex-shrink-0"
                      title="Excluir link"
                      aria-label={`Excluir link ${item.title}`}
                    >
                      <Trash2 className="icon-xs" />
                    </button>
                  </div>
                  {item.description && (
                    <p className="small text-secondary mb-3 text-clamp-2">{item.description}</p>
                  )}
                  <a
                    href={item.url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="d-inline-flex align-items-center gap-2 small text-primary hover-underline text-underline-offset"
                  >
                    <ExternalLink className="icon-xs" />
                    <span className="text-truncate content-width-xs">{item.url}</span>
                  </a>
                  <p className="tiny-text text-secondary mt-2">
                    Adicionado em {formatDate(item.created_at)}
                  </p>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}