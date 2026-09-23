import { createContext, useContext, useEffect, useState } from "react";

import { apiClient, clearTokens, getAccessToken, setTokens } from "../services/apiClient";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!getAccessToken()) {
      setLoading(false);
      return;
    }
    apiClient
      .get("/auth/me/")
      .then(({ data }) => setUser(data))
      .catch(() => clearTokens())
      .finally(() => setLoading(false));
  }, []);

  const login = async (email, password) => {
    const { data } = await apiClient.post("/auth/login/", { email, password });
    setTokens({ access: data.access, refresh: data.refresh });
    const me = await apiClient.get("/auth/me/");
    setUser(me.data);
    return me.data;
  };

  const loginWithGoogle = async (googleToken) => {
    const { data } = await apiClient.post("/auth/google/", { token: googleToken });
    setTokens({ access: data.access, refresh: data.refresh });
    const me = await apiClient.get("/auth/me/");
    setUser(me.data);
    return me.data;
  };

  const logout = () => {
    clearTokens();
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, loading, login, loginWithGoogle, logout, role: user?.role }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within an AuthProvider");
  return ctx;
}
