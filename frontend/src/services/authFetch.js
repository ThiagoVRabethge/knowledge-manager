export function authFetch(url, options = {}) {
  const token = localStorage.getItem("access_token");
  const headers = new Headers(options.headers || {});
  const boxId = localStorage.getItem("active_box_id");

  if (token) headers.set("Authorization", `Bearer ${token}`);
  if (boxId) headers.set("X-Box-ID", boxId);
  if (options.body && !(options.body instanceof FormData)) {
    headers.set("Content-Type", "application/json");
  }

  return fetch(url, { ...options, headers, credentials: "include" });
}
