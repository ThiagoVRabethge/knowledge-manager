import { API_URL } from "@/config/apiUrl";
import { authFetch } from "@/services/authFetch";
import { createContext, useCallback, useContext, useEffect, useState } from "react";
import { applyTheme } from "@/lib/theme";

const AuthContext = createContext(null);
const ACTIVE_WORKSPACE_KEY = "active_workspace_id";

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [workspaces, setWorkspaces] = useState([]);
  const [activeWorkspace, setActiveWorkspace] = useState(null);
  const [loading, setLoading] = useState(true);
  const [workspaceError, setWorkspaceError] = useState("");

  useEffect(() => {
    applyTheme(user?.theme);
  }, [user?.theme]);

  const loadWorkspaces = useCallback(async () => {
    setWorkspaceError("");
    const response = await authFetch(`${API_URL}/workspaces`);
    if (!response.ok) throw new Error("Falha ao carregar espaços de trabalho.");
    const data = await response.json();
    const savedWorkspaceId = localStorage.getItem(ACTIVE_WORKSPACE_KEY);
    const selected =
      data.find((workspace) => workspace.id === savedWorkspaceId) || data[0] || null;
    setWorkspaces(data);
    setActiveWorkspace(selected);
    if (selected) localStorage.setItem(ACTIVE_WORKSPACE_KEY, selected.id);
    else localStorage.removeItem(ACTIVE_WORKSPACE_KEY);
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
          await loadWorkspaces();
        } catch (error) {
          setWorkspaceError(error.message);
        }
      })
      .catch(() => {
        localStorage.removeItem("access_token");
        setUser(null);
      })
      .finally(() => setLoading(false));
  }, [loadWorkspaces]);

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
        await loadWorkspaces();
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

  const selectWorkspace = useCallback((workspace) => {
    if (!workspace) return;
    localStorage.setItem(ACTIVE_WORKSPACE_KEY, workspace.id);
    setActiveWorkspace(workspace);
  }, []);

  const createWorkspace = useCallback(async (name) => {
    const response = await authFetch(`${API_URL}/workspaces`, {
      method: "POST",
      body: JSON.stringify({ name }),
    });
    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || "Falha ao criar espaço de trabalho.");
    }
    const workspace = await response.json();
    setWorkspaces((current) => [...current, workspace]);
    selectWorkspace(workspace);
    return workspace;
  }, [selectWorkspace]);

  const updateWorkspace = useCallback(async (workspaceId, name) => {
    const response = await authFetch(`${API_URL}/workspaces/${workspaceId}`, {
      method: "PATCH",
      body: JSON.stringify({ name }),
    });
    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || "Falha ao renomear espaço de trabalho.");
    }
    const updatedWorkspace = await response.json();
    setWorkspaces((current) =>
      current.map((workspace) =>
        workspace.id === workspaceId ? updatedWorkspace : workspace
      )
    );
    setActiveWorkspace((current) =>
      current?.id === workspaceId ? updatedWorkspace : current
    );
    return updatedWorkspace;
  }, []);

  const updateWorkspaceSortOrder = useCallback(async (sortOrder) => {
    const workspaceId = activeWorkspace?.id;
    if (!workspaceId) {
      throw new Error("Nenhum espaço de trabalho está selecionado.");
    }

    const response = await authFetch(`${API_URL}/workspaces/${workspaceId}`, {
      method: "PATCH",
      body: JSON.stringify({ sort_order: sortOrder }),
    });
    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || "Falha ao salvar a ordenação.");
    }
    const updatedWorkspace = await response.json();
    setWorkspaces((current) =>
      current.map((workspace) =>
        workspace.id === workspaceId ? updatedWorkspace : workspace
      )
    );
    setActiveWorkspace((current) =>
      current?.id === workspaceId ? updatedWorkspace : current
    );
    return updatedWorkspace.sort_order;
  }, [activeWorkspace?.id]);

  const updateTheme = useCallback(async (theme) => {
    const response = await authFetch(`${API_URL}/auth/theme`, {
      method: "PATCH",
      body: JSON.stringify(theme),
    });
    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || "Falha ao salvar o tema.");
    }
    const updatedUser = await response.json();
    setUser(updatedUser);
    return updatedUser.theme;
  }, []);

  const deleteWorkspace = useCallback(async (workspaceId) => {
    const response = await authFetch(`${API_URL}/workspaces/${workspaceId}`, {
      method: "DELETE",
    });
    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || "Falha ao excluir espaço de trabalho.");
    }

    const remainingWorkspaces = workspaces.filter(
      (workspace) => workspace.id !== workspaceId
    );
    setWorkspaces(remainingWorkspaces);
    if (activeWorkspace?.id === workspaceId) {
      const nextWorkspace = remainingWorkspaces[0] || null;
      setActiveWorkspace(nextWorkspace);
      if (nextWorkspace) {
        localStorage.setItem(ACTIVE_WORKSPACE_KEY, nextWorkspace.id);
      } else {
        localStorage.removeItem(ACTIVE_WORKSPACE_KEY);
      }
    }
  }, [activeWorkspace, workspaces]);

  const logout = async () => {
    try {
      await authFetch(`${API_URL}/auth/logout`, { method: "POST" });
    } catch (e) {
      console.error("Logout failed", e);
    }

    localStorage.removeItem("access_token");
    localStorage.removeItem(ACTIVE_WORKSPACE_KEY);
    setUser(null);
    setWorkspaces([]);
    setActiveWorkspace(null);
    setWorkspaceError("");
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        workspaces,
        activeWorkspace,
        selectWorkspace,
        createWorkspace,
        updateWorkspace,
        updateWorkspaceSortOrder,
        updateTheme,
        deleteWorkspace,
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
