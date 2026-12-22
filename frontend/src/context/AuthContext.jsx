import { createContext, useCallback, useContext, useEffect, useState } from 'react';
import {
  loginUser,
  refreshAccessToken,
  registerUser,
} from '../services/authService';
import {
  clearTokens,
  getAccessToken,
  getRefreshToken,
  getStoredUser,
  isTokenExpired,
  parseJwtPayload,
  setStoredUser,
  setTokens,
} from '../utils/tokenStorage';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => getStoredUser());
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [isInitializing, setIsInitializing] = useState(true);

  const logout = useCallback(() => {
    clearTokens();
    setUser(null);
    setIsAuthenticated(false);
  }, []);

  useEffect(() => {
    let isMounted = true;

    async function initAuth() {
      const access = getAccessToken();
      const refresh = getRefreshToken();

      if (!access && !refresh) {
        if (isMounted) {
          setIsAuthenticated(false);
          setIsInitializing(false);
        }
        return;
      }

      if (access && !isTokenExpired(access)) {
        const stored = getStoredUser();
        if (!stored) {
          const payload = parseJwtPayload(access);
          if (payload?.user_id) {
            const fallbackUser = { id: payload.user_id, username: 'User' };
            setStoredUser(fallbackUser);
            if (isMounted) setUser(fallbackUser);
          }
        }
        if (isMounted) {
          setIsAuthenticated(true);
          setIsInitializing(false);
        }
        return;
      }

      if (refresh) {
        try {
          const data = await refreshAccessToken(refresh);
          setTokens({ access: data.access, refresh: data.refresh });
          if (isMounted) {
            setIsAuthenticated(true);
          }
        } catch {
          clearTokens();
          if (isMounted) {
            setUser(null);
            setIsAuthenticated(false);
          }
        } finally {
          if (isMounted) {
            setIsInitializing(false);
          }
        }
        return;
      }

      clearTokens();
      if (isMounted) {
        setUser(null);
        setIsAuthenticated(false);
        setIsInitializing(false);
      }
    }

    initAuth();

    const handleForcedLogout = () => {
      logout();
    };
    window.addEventListener('auth:logout', handleForcedLogout);

    return () => {
      isMounted = false;
      window.removeEventListener('auth:logout', handleForcedLogout);
    };
  }, [logout]);

  const login = useCallback(async ({ username, password }) => {
    const data = await loginUser({ username, password });
    setTokens({ access: data.access, refresh: data.refresh });
    const payload = parseJwtPayload(data.access);
    const nextUser = {
      id: payload?.user_id ?? null,
      username,
    };
    setStoredUser(nextUser);
    setUser(nextUser);
    setIsAuthenticated(true);
    return data;
  }, []);

  const register = useCallback(
    async ({ username, email, password }) => {
      const registered = await registerUser({ username, email, password });
      // Automatically sign in after successful registration
      await login({ username, password });
      const payload = parseJwtPayload(getAccessToken());
      const nextUser = {
        id: payload?.user_id ?? null,
        username: registered.username || username,
        email: registered.email || email,
      };
      setStoredUser(nextUser);
      setUser(nextUser);
      return registered;
    },
    [login]
  );

  return (
    <AuthContext.Provider
      value={{
        user,
        isAuthenticated,
        isInitializing,
        login,
        register,
        logout,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return ctx;
}
