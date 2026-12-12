export const AUTH_TOKEN_STORAGE_KEY = "auth_access_token";

export function authFetch(url, options = {}) {
  const headers = new Headers(options.headers || {});
  const token = sessionStorage.getItem(AUTH_TOKEN_STORAGE_KEY);
  const workspaceId = localStorage.getItem("active_workspace_id");

  if (token) headers.set("Authorization", `Bearer ${token}`);
  if (workspaceId) headers.set("X-Workspace-ID", workspaceId);
  if (options.body && !(options.body instanceof FormData)) {
    headers.set("Content-Type", "application/json");
  }

  return fetch(url, { ...options, headers, credentials: "omit" });
}
