import { API_URL } from "@/config/apiUrl";
import { authFetch } from "@/services/authFetch";
import { createContext, useCallback, useContext, useEffect, useState } from "react";

const AuthContext = createContext(null);
const ACTIVE_BOX_KEY = "active_box_id";

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [boxes, setBoxes] = useState([]);
  const [activeBox, setActiveBox] = useState(null);
  const [loading, setLoading] = useState(true);
  const [workspaceError, setWorkspaceError] = useState("");

  const loadBoxes = useCallback(async () => {
    setWorkspaceError("");
    const response = await authFetch(`${API_URL}/boxes`);
    if (!response.ok) throw new Error("Falha ao carregar boxes.");
    const data = await response.json();
    const savedBoxId = localStorage.getItem(ACTIVE_BOX_KEY);
    const selected = data.find((box) => box.id === savedBoxId) || data[0] || null;
    setBoxes(data);
    setActiveBox(selected);
    if (selected) localStorage.setItem(ACTIVE_BOX_KEY, selected.id);
    else localStorage.removeItem(ACTIVE_BOX_KEY);
  }, []);

  useEffect(() => {
    const token = localStorage.getItem("access_token");
    if (!token) {
      setLoading(false);
      return;
    }

    authFetch(`${API_URL}/auth/me`)
      .then((r) => {
        if (!r.ok) throw new Error("Invalid token");
        return r.json();
      })
      .then(async (data) => {
        setUser(data);
        try {
          await loadBoxes();
        } catch (error) {
          setWorkspaceError(error.message);
        }
      })
      .catch(() => {
        localStorage.removeItem("access_token");
        setUser(null);
      })
      .finally(() => setLoading(false));
  }, [loadBoxes]);

  const login = async (code) => {
    setLoading(true);
    try {
      const res = await fetch(`${API_URL}/auth/github`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ code }),
      });
      if (!res.ok) {
        const err = await res.json();
        throw new Error(err.detail || "Login failed");
      }

      const data = await res.json();
      localStorage.setItem("access_token", data.access_token);
      const meRes = await authFetch(`${API_URL}/auth/me`);
      if (!meRes.ok) throw new Error("Failed to fetch user");
      const userData = await meRes.json();
      setUser(userData);
      try {
        await loadBoxes();
      } catch (error) {
        setWorkspaceError(error.message);
      }
    } catch (error) {
      localStorage.removeItem("access_token");
      setUser(null);
      throw error;
    } finally {
      setLoading(false);
    }
  };

  const selectBox = useCallback((box) => {
    if (!box) return;
    localStorage.setItem(ACTIVE_BOX_KEY, box.id);
    setActiveBox(box);
  }, []);

  const createBox = useCallback(async (name) => {
    const response = await authFetch(`${API_URL}/boxes`, {
      method: "POST",
      body: JSON.stringify({ name }),
    });
    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || "Falha ao criar box.");
    }
    const box = await response.json();
    setBoxes((current) => [...current, box]);
    selectBox(box);
    return box;
  }, [selectBox]);

  const logout = async () => {
    try {
      await authFetch(`${API_URL}/auth/logout`, { method: "POST" });
    } catch (e) {
      console.error("Logout failed", e);
    }

    localStorage.removeItem("access_token");
    localStorage.removeItem(ACTIVE_BOX_KEY);
    setUser(null);
    setBoxes([]);
    setActiveBox(null);
    setWorkspaceError("");
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        boxes,
        activeBox,
        selectBox,
        createBox,
        login,
        logout,
        loading,
        workspaceError,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);

  if (!ctx) throw new Error("useAuth must be used within AuthProvider");

  return ctx;
}
