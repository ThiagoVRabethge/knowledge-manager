import { X, FileText, Link2 } from "lucide-react";

export function MobileConnections({ links, backlinks, onSelectNote, onClose }) {
  return (
    <div className="position-fixed top-0 start-0 end-0 bottom-0 z-layer d-lg-none">
      <div className="position-absolute top-0 start-0 end-0 bottom-0 overlay-scrim" onClick={onClose} />
      <div className="position-absolute bottom-0 start-0 end-0 surface border-top rounded-top-3 max-height-mobile d-flex flex-column">
        <div className="d-flex align-items-center justify-content-between px-4 py-3 border-bottom">
          <h3 className="small fw-semibold letter-tight d-flex align-items-center gap-2">
            <Link2 className="icon-sm" />
            Conexões
          </h3>
          <button onClick={onClose} className="p-1 rounded hover-surface">
            <X className="icon-sm" />
          </button>
        </div>
        <div className="overflow-y-auto p-4 d-grid gap-3">
          {links.length > 0 && (
            <div>
              <p className="small fw-medium text-secondary text-uppercase letter-wide mb-2">
                Links para
              </p>
              <div className="d-grid gap-1">
                {links.map((link) => (
                  <button
                    key={link.id}
                    onClick={() => { onSelectNote(link.id); onClose(); }}
                    className="d-flex align-items-center gap-2 w-100 px-2 py-2 rounded-2 small text-secondary hover-surface hover-text-body transition-fast"
                  >
                    <FileText className="icon-xs" />
                    <span className="text-truncate">{link.title}</span>
                  </button>
                ))}
              </div>
            </div>
          )}

          {backlinks.length > 0 && (
            <div>
              <p className="small fw-medium text-secondary text-uppercase letter-wide mb-2">
                Referenciado por
              </p>
              <div className="d-grid gap-1">
                {backlinks.map((link) => (
                  <button
                    key={link.id}
                    onClick={() => { onSelectNote(link.id); onClose(); }}
                    className="d-flex align-items-center gap-2 w-100 px-2 py-2 rounded-2 small text-secondary hover-surface hover-text-body transition-fast"
                  >
                    <FileText className="icon-xs" />
                    <span className="text-truncate">{link.title}</span>
                  </button>
                ))}
              </div>
            </div>
          )}

          {links.length === 0 && backlinks.length === 0 && (
            <p className="small text-secondary text-center py-4">
              Nenhuma conexão encontrada. Use [[Título]] para linkar notas.
            </p>
          )}
        </div>
      </div>
    </div>
  );
}
