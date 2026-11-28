import { cloneElement, useEffect, useId, useRef } from "react";

export function Modal({
  open,
  onClose,
  trigger,
  title,
  description,
  size = "",
  children,
}) {
  const titleId = useId();
  const modalRef = useRef(null);

  useEffect(() => {
    if (!open) return undefined;

    const previousFocus = document.activeElement;
    const previousOverflow = document.body.style.overflow;
    document.body.style.overflow = "hidden";

    const focusableElements = modalRef.current?.querySelectorAll(
      'button:not([disabled]), input:not([disabled]), textarea:not([disabled]), select:not([disabled]), a[href], [tabindex]:not([tabindex="-1"])'
    );
    const firstFocusable = focusableElements?.[0];
    const lastFocusable = focusableElements?.[focusableElements.length - 1];
    const initialFocus = modalRef.current?.querySelector("[autofocus]") || firstFocusable;
    initialFocus?.focus();

    const handleKeyDown = (event) => {
      if (event.key === "Escape") {
        onClose(false);
      } else if (event.key === "Tab" && firstFocusable) {
        if (event.shiftKey && document.activeElement === firstFocusable) {
          event.preventDefault();
          lastFocusable?.focus();
        } else if (!event.shiftKey && document.activeElement === lastFocusable) {
          event.preventDefault();
          firstFocusable.focus();
        }
      }
    };

    document.addEventListener("keydown", handleKeyDown);
    return () => {
      document.removeEventListener("keydown", handleKeyDown);
      document.body.style.overflow = previousOverflow;
      previousFocus?.focus?.();
    };
  }, [open, onClose]);
  const triggerElement = trigger
    ? cloneElement(trigger, {
        onClick: (event) => {
          trigger.props.onClick?.(event);
          if (!event.defaultPrevented) onClose(true);
        },
      })
    : null;

  return (
    <>
      {triggerElement}
      {open && (
        <>
          <div className="modal-backdrop fade show" onClick={() => onClose(false)} />
          <div
            className="modal d-block"
            role="dialog"
            aria-modal="true"
            aria-labelledby={titleId}
            tabIndex="-1"
            ref={modalRef}
            onMouseDown={(event) => {
              if (event.target === event.currentTarget) onClose(false);
            }}
          >
            <div className={`modal-dialog modal-dialog-centered ${size}`}>
              <div className="modal-content">
                <div className="modal-header">
                  <div>
                    <h2 id={titleId} className="modal-title fs-5">{title}</h2>
                    {description && <p className="small text-secondary mb-0 mt-1">{description}</p>}
                  </div>
                  <button
                    type="button"
                    className="btn-close ms-3"
                    aria-label="Fechar"
                    onClick={() => onClose(false)}
                  />
                </div>
                <div className="modal-body">{children}</div>
              </div>
            </div>
          </div>
        </>
      )}
    </>
  );
}
