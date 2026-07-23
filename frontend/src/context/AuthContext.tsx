import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from "react";

import {
  fetchCurrentUser,
  hasStoredSession,
  login as loginRequest,
  logout as logoutRequest,
  refreshAccessToken,
  setSessionExpiredListener,
} from "@/services/auth";
import { clearTokens } from "@/services/auth/tokenStorage";
import type { LoginCredentials } from "@/types/auth";
import type { UserSummary } from "@/types/user";
import { toApiError } from "@/utils/apiError";

type AuthContextValue = {
  user: UserSummary | null;
  isAuthenticated: boolean;
  isBootstrapping: boolean;
  login: (credentials: LoginCredentials) => Promise<void>;
  logout: () => Promise<void>;
};

const AuthContext = createContext<AuthContextValue | null>(null);

type AuthProviderProps = {
  children: ReactNode;
};

export function AuthProvider({ children }: AuthProviderProps) {
  const [user, setUser] = useState<UserSummary | null>(null);
  const [isBootstrapping, setIsBootstrapping] = useState(true);

  const clearSession = useCallback(() => {
    clearTokens();
    setUser(null);
  }, []);

  const logout = useCallback(async () => {
    await logoutRequest();
    setUser(null);
  }, []);

  const login = useCallback(async (credentials: LoginCredentials) => {
    const response = await loginRequest(credentials);
    setUser(response.user);
  }, []);

  useEffect(() => {
    setSessionExpiredListener(() => {
      clearSession();
    });

    return () => {
      setSessionExpiredListener(null);
    };
  }, [clearSession]);

  useEffect(() => {
    let cancelled = false;

    async function bootstrap() {
      if (!hasStoredSession()) {
        if (!cancelled) {
          setIsBootstrapping(false);
        }
        return;
      }

      try {
        try {
          const profile = await fetchCurrentUser();
          if (!cancelled) {
            setUser(profile);
          }
        } catch (error) {
          const apiError = toApiError(error, "Unable to restore session.");
          if (apiError.status !== 401) {
            throw error;
          }

          await refreshAccessToken();
          const profile = await fetchCurrentUser();
          if (!cancelled) {
            setUser(profile);
          }
        }
      } catch {
        if (!cancelled) {
          clearSession();
        }
      } finally {
        if (!cancelled) {
          setIsBootstrapping(false);
        }
      }
    }

    void bootstrap();

    return () => {
      cancelled = true;
    };
  }, [clearSession]);

  const value = useMemo<AuthContextValue>(
    () => ({
      user,
      isAuthenticated: user !== null,
      isBootstrapping,
      login,
      logout,
    }),
    [user, isBootstrapping, login, logout],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthContextValue {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error("useAuth must be used within an AuthProvider.");
  }
  return context;
}
