export function authFetch(url, options = {}) {
  const headers = new Headers(options.headers || {});
  const workspaceId = localStorage.getItem("active_workspace_id");

  if (workspaceId) headers.set("X-Workspace-ID", workspaceId);
  if (options.body && !(options.body instanceof FormData)) {
    headers.set("Content-Type", "application/json");
  }

  return fetch(url, { ...options, headers, credentials: "include" });
}
