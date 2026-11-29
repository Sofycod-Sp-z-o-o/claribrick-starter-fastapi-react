import { useCallback, useEffect, useMemo, useState, type ReactNode } from "react";
import { ApiError, authApi } from "../api/client";
import { AuthContext, type AuthState } from "./context";

export function AuthProvider({ children }: { children: ReactNode }) {
  const [state, setState] = useState<AuthState>({ status: "loading", user: null });

  useEffect(() => {
    let cancelled = false;
    authApi
      .session()
      .then(({ user }) => !cancelled && setState({ status: "authenticated", user }))
      .catch((error: unknown) => {
        if (cancelled) return;
        // 401 is the normal "not signed in"; any other failure also leaves the person at the sign-in page.
        if (!(error instanceof ApiError) || error.status !== 401)
          console.warn("session check failed");
        setState({ status: "anonymous", user: null });
      });
    return () => {
      cancelled = true;
    };
  }, []);

  const login = useCallback(async (email: string, password: string) => {
    const { user } = await authApi.login(email, password);
    setState({ status: "authenticated", user });
  }, []);

  const logout = useCallback(async () => {
    try {
      await authApi.logout();
    } finally {
      setState({ status: "anonymous", user: null });
    }
  }, []);

  const value = useMemo(() => ({ state, login, logout }), [state, login, logout]);
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}
