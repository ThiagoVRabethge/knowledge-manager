import { Button } from "@/components/Button";
import { API_URL } from "@/config/apiUrl";
import { authFetch } from "@/services/authFetch";
import { CheckCircle2, Github, Loader2 } from "lucide-react";
import { useCallback, useState } from "react";

const GITHUB_CLIENT_ID = import.meta.env?.VITE_GITHUB_CLIENT_ID || "";
const SYNC_STATE_KEY = "github-sync-state";

export function GithubSyncButton() {
  const [syncing, setSyncing] = useState(false);
  const [lastSync, setLastSync] = useState(null);

  const performSync = useCallback(async (code, state) => {
    try {
      const res = await authFetch(`${API_URL}/sync/github`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        credentials: "include",
        body: JSON.stringify({ code, state }),
      });
      if (!res.ok) throw new Error("Sync failed");
      const result = await res.json();
      if (result.ok) {
        setLastSync(new Date().toLocaleTimeString("pt-BR"));
      }
    } catch (e) {
      alert(e.message || "Erro ao sincronizar com GitHub");
    } finally {
      setSyncing(false);
    }
  }, []);

  const handleSync = useCallback(async () => {
    if (!GITHUB_CLIENT_ID || syncing) return;
    const stateResponse = await authFetch(`${API_URL}/sync/github/oauth/state`, {
      method: "POST",
    });
    if (!stateResponse.ok) {
      alert("Falha ao iniciar sincronização");
      return;
    }
    const { state } = await stateResponse.json();
    sessionStorage.setItem(SYNC_STATE_KEY, state);
    const width = 500;
    const height = 600;
    const left = window.screenX + (window.outerWidth - width) / 2;
    const top = window.screenY + (window.outerHeight - height) / 2;
    const params = new URLSearchParams({
      client_id: GITHUB_CLIENT_ID,
      redirect_uri: window.location.origin,
      scope: "repo user:email",
      state,
    });
    const popup = window.open(
      `https://github.com/login/oauth/authorize?${params.toString()}`,
      "github-oauth-sync",
      `width=${width},height=${height},left=${left},top=${top},popup=1`
    );
    if (!popup) {
      alert("Permita popups para sincronizar com GitHub");
      return;
    }
    setSyncing(true);
    const handler = (event) => {
      if (
        event.origin !== window.location.origin ||
        event.data?.type !== "GITHUB_SYNC_CODE" ||
        event.data.state !== sessionStorage.getItem(SYNC_STATE_KEY) ||
        !event.data.code
      ) {
        return;
      }
      sessionStorage.removeItem(SYNC_STATE_KEY);
      if (event.data.code) {
        window.removeEventListener("message", handler);
        performSync(event.data.code, event.data.state);
      }
    };
    window.addEventListener("message", handler);
    const checkClosed = setInterval(() => {
      if (popup.closed) {
        clearInterval(checkClosed);
        window.removeEventListener("message", handler);
        setSyncing(false);
      }
    }, 1000);
  }, [syncing, performSync]);

  return (
    <Button
      variant="ghost"
      size="icon"
      onClick={handleSync}
      disabled={!GITHUB_CLIENT_ID || syncing}
      className="square-control"
      title={lastSync ? `Último sync: ${lastSync}` : "Reautorizar GitHub"}
    >
      {syncing ? <Loader2 className="icon-sm animate-spin" /> : lastSync ? <CheckCircle2 className="icon-sm text-body" /> : <Github className="icon-sm" />}
      <span className="visually-hidden">Sync GitHub</span>
    </Button>
  );
}