import { useState, useEffect } from "react";
import { Github } from "lucide-react";
import { useGithubAuth } from "@/hooks/useGithubAuth";
import { useAuth } from "@/contexts/AuthContext";

export function LoginScreen() {
  const { login } = useAuth();
  const { ready, redirectToGithub, getCodeFromUrl, clearCodeFromUrl } = useGithubAuth();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    const handleOAuthError = (event) => {
      setError(event.detail || "Falha ao iniciar login");
    };
    window.addEventListener("github-oauth-error", handleOAuthError);
    return () => window.removeEventListener("github-oauth-error", handleOAuthError);
  }, []);

  useEffect(() => {
    if (window.opener) return;

    const oauth = getCodeFromUrl();
    if (!oauth) return;
    const { code, state } = oauth;
    clearCodeFromUrl();
    setLoading(true);
    setError("");
    login(code, state)
      .catch((err) => setError(err.message || "Falha no login com GitHub"))
      .finally(() => setLoading(false));
  }, [getCodeFromUrl, clearCodeFromUrl, login]);

  return (
    <main className="container min-vh-100 d-flex align-items-center justify-content-center py-4">
      <section className="login-panel w-100">
        <div className="d-flex flex-column align-items-center gap-2 mb-4">
          <img
            className="login-brand-icon rounded-3"
            src="/icon-192.png"
            alt=""
            aria-hidden="true"
          />
          <h1 className="h4 fw-semibold mb-0">Sapien</h1>
          <p className="small text-secondary mb-0">Entre com sua conta GitHub</p>
        </div>

        {error && (
          <p className="login-error small text-center mb-3" role="alert">
            {error}
          </p>
        )}

        <button
          type="button"
          className="btn btn-outline-light w-100 d-flex align-items-center justify-content-center gap-2"
          style={{ minHeight: "44px" }}
          onClick={redirectToGithub}
          disabled={!ready || loading}
        >
          <Github aria-hidden="true" size={16} />
          {loading ? "Carregando..." : "Entrar com GitHub"}
        </button>
      </section>
    </main>
  );
}