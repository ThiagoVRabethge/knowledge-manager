import { useState, useEffect } from "react";
import { Download, X } from "lucide-react";
import { Button } from "@/components/Button";

export function PWAInstallPrompt() {
  const [deferredPrompt, setDeferredPrompt] = useState(null);
  const [visible, setVisible] = useState(false);
  const [dismissed, setDismissed] = useState(false);

  useEffect(() => {
    const dismissedAt = localStorage.getItem("pwa-prompt-dismissed");
    if (dismissedAt) {
      const daysSince = (Date.now() - parseInt(dismissedAt)) / (1000 * 60 * 60 * 24);
      if (daysSince < 7) {
        setDismissed(true);
        return;
      }
    }

    const handler = (e) => {
      e.preventDefault();
      setDeferredPrompt(e);
      setVisible(true);
    };

    window.addEventListener("beforeinstallprompt", handler);
    return () => window.removeEventListener("beforeinstallprompt", handler);
  }, []);

  const handleInstall = async () => {
    if (!deferredPrompt) return;
    deferredPrompt.prompt();
    const { outcome } = await deferredPrompt.userChoice;
    if (outcome === "accepted") {
      setVisible(false);
    }
    setDeferredPrompt(null);
  };

  const handleDismiss = () => {
    setVisible(false);
    setDismissed(true);
    localStorage.setItem("pwa-prompt-dismissed", Date.now().toString());
  };

  if (!visible || dismissed) return null;

  return (
    <div className="position-fixed toast-bottom-offset inset-start-4 end-4 z-layer start-lg-auto end-lg-4 install-prompt-width">
      <div className="surface border rounded-3 shadow p-4 d-flex align-items-start gap-3">
        <div className="control-width-lg control-height-lg rounded-3 bg-primary d-flex align-items-center justify-content-center flex-shrink-0">
          <Download className="icon-md text-on-primary" />
        </div>
        <div className="flex-grow-1 min-width-0">
          <p className="small fw-medium">Instalar Knowledge</p>
          <p className="small text-secondary mt-1">
            Adicione à tela inicial para acesso rápido, mesmo offline.
          </p>
          <div className="d-flex align-items-center gap-2 mt-2">
            <Button size="sm" className="control-height-sm" onClick={handleInstall}>
              Instalar
            </Button>
            <Button size="sm" variant="ghost" className="control-height-sm" onClick={handleDismiss}>
              Agora não
            </Button>
          </div>
        </div>
        <button
          onClick={handleDismiss}
          className="p-1 rounded hover-surface flex-shrink-0"
        >
          <X className="icon-sm text-secondary" />
        </button>
      </div>
    </div>
  );
}
