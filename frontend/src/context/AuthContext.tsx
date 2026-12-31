import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from "react";
import { apiRequest, configureApiAuth } from "../lib/apiClient";

export interface UserProfile {
  id: string;
  email: string;
  display_name: string;
  role: "user" | "admin";
}

interface AuthSession {
  accessToken: string;
  refreshToken: string;
  profile: UserProfile;
}

interface AuthContextValue {
  user: UserProfile | null;
  accessToken: string | null;
  isAuthenticated: boolean;
  isAdmin: boolean;
  isLoading: boolean;
  setSession: (session: AuthSession) => void;
  clearSession: () => void;
  refreshProfile: () => Promise<void>;
}

const SESSION_KEY = "specwise_session";
const AuthContext = createContext<AuthContextValue | undefined>(undefined);

function readStoredSession(): AuthSession | null {
  try {
    const raw = sessionStorage.getItem(SESSION_KEY);
    return raw ? (JSON.parse(raw) as AuthSession) : null;
  } catch {
    return null;
  }
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const [session, setSessionState] = useState<AuthSession | null>(() => readStoredSession());
  const [isLoading, setIsLoading] = useState<boolean>(false);

  const setSession = useCallback((next: AuthSession) => {
    setSessionState(next);
    sessionStorage.setItem(SESSION_KEY, JSON.stringify(next));
  }, []);

  const clearSession = useCallback(() => {
    setSessionState(null);
    sessionStorage.removeItem(SESSION_KEY);
  }, []);

  useEffect(() => {
    configureApiAuth(() => session?.accessToken ?? null, clearSession);
  }, [session, clearSession]);

  const refreshProfile = useCallback(async () => {
    if (!session?.accessToken) return;
    setIsLoading(true);
    try {
      const profile = await apiRequest<UserProfile>("/users/me");
      setSession({ ...session, profile });
    } finally {
      setIsLoading(false);
    }
  }, [session, setSession]);

  const value = useMemo<AuthContextValue>(
    () => ({
      user: session?.profile ?? null,
      accessToken: session?.accessToken ?? null,
      isAuthenticated: Boolean(session?.accessToken),
      isAdmin: session?.profile.role === "admin",
      isLoading,
      setSession,
      clearSession,
      refreshProfile,
    }),
    [session, isLoading, setSession, clearSession, refreshProfile]
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error("useAuth must be used inside AuthProvider");
  }
  return ctx;
}