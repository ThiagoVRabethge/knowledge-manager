import { useState, useCallback } from "react";
import { API_URL } from "@/config/apiUrl";

const GITHUB_CLIENT_ID = import.meta.env?.VITE_GITHUB_CLIENT_ID || "";
const REDIRECT_URI = window.location.origin;
const OAUTH_STATE_KEY = "github-oauth-state";

export function useGithubAuth() {
  const [ready] = useState(!!GITHUB_CLIENT_ID);

  const redirectToGithub = useCallback(async () => {
    if (!GITHUB_CLIENT_ID) return;
    try {
      const stateResponse = await fetch(`${API_URL}/auth/oauth/state`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        credentials: "include",
        body: JSON.stringify({ purpose: "login" }),
      });
      if (!stateResponse.ok) throw new Error("Falha ao iniciar login");
      const { state } = await stateResponse.json();
      if (!state) throw new Error("Falha ao iniciar login");
      sessionStorage.setItem(OAUTH_STATE_KEY, state);
      const params = new URLSearchParams({
        client_id: GITHUB_CLIENT_ID,
        redirect_uri: REDIRECT_URI,
        scope: "repo user:email",
        state,
      });
      window.location.href = `https://github.com/login/oauth/authorize?${params.toString()}`;
    } catch (error) {
      window.dispatchEvent(
        new CustomEvent("github-oauth-error", {
          detail: error instanceof Error ? error.message : "Falha ao iniciar login",
        })
      );
    }
  }, []);

  const getCodeFromUrl = useCallback(() => {
    const urlParams = new URLSearchParams(window.location.search);
    const code = urlParams.get("code");
    const state = urlParams.get("state");
    const expectedState = sessionStorage.getItem(OAUTH_STATE_KEY);
    if (!code || !state || state !== expectedState) return null;
    return { code, state };
  }, []);

  const clearCodeFromUrl = useCallback(() => {
    const url = new URL(window.location.href);
    url.searchParams.delete("code");
    url.searchParams.delete("state");
    sessionStorage.removeItem(OAUTH_STATE_KEY);
    window.history.replaceState({}, "", url.toString());
  }, []);

  return { ready, redirectToGithub, getCodeFromUrl, clearCodeFromUrl };
}