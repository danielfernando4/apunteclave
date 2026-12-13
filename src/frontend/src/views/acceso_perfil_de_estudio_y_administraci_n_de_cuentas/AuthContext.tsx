import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from 'react';

import { setAuthToken } from '@/api/client';
import type { User } from '@/api/types';

import { getMe, logoutUser } from './moduleApi';

export interface AuthContextValue {
  user: User | null;
  loading: boolean;
  setUser: (user: User | null) => void;
  refresh: () => Promise<User | null>;
  logout: () => Promise<void>;
}

export const AuthContext = createContext<AuthContextValue | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUserState] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  const setUser = useCallback((nextUser: User | null) => {
    setUserState(nextUser);
    if (!nextUser) {
      setAuthToken(null);
    }
  }, []);

  const refresh = useCallback(async (): Promise<User | null> => {
    try {
      const current = await getMe();
      setUserState(current);
      return current;
    } catch {
      setUserState(null);
      return null;
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void refresh();
  }, [refresh]);

  const logout = useCallback(async () => {
    try {
      await logoutUser();
    } catch {
      // La sesión puede haberse revocado ya; el estado local se limpia igualmente.
    } finally {
      setUserState(null);
      setAuthToken(null);
    }
  }, []);

  const value = useMemo<AuthContextValue>(
    () => ({ user, loading, setUser, refresh, logout }),
    [user, loading, setUser, refresh, logout],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthContextValue {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth debe utilizarse dentro de AuthProvider');
  }
  return context;
}
