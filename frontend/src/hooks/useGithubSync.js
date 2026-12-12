import { API_URL } from "@/config/apiUrl";
import { authFetch } from "@/services/authFetch";

export function useGithubSync() {
  const syncUpload = async (code) => {
    const res = await authFetch(`${API_URL}/sync/github`, {
      method: "POST",
      body: JSON.stringify({ code }),
    });
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || "Sync failed");
    }
    return res.json();
  };

  const getStatus = async () => {
    const res = await authFetch(`${API_URL}/sync/github/status`);
    if (!res.ok) throw new Error("Failed to get status");
    return res.json();
  };

  return { syncUpload, getStatus };
}