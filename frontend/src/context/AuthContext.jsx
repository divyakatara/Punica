import React, { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react';
import { api, setUnauthorizedHandler, tokenStore } from '../api/client.js';
import { unsubscribeBrowser } from '../utils/notifications.js';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [status, setStatus] = useState(tokenStore.get() ? 'loading' : 'anonymous');
  const [attempt, setAttempt] = useState(0);

  const logout = useCallback(() => {
    // The next person on this browser must not get this account's product names.
    unsubscribeBrowser().catch(() => {});
    tokenStore.clear();
    setUser(null);
    setStatus('anonymous');
  }, []);

  useEffect(() => setUnauthorizedHandler(logout), [logout]);

  // Restore the session after a refresh.
  useEffect(() => {
    if (!tokenStore.get()) return undefined;
    let cancelled = false;
    setStatus('loading');
    api.get('/auth/me')
      .then((me) => {
        if (cancelled) return;
        setUser(me);
        setStatus('authenticated');
      })
      .catch((error) => {
        // 401 already logged us out; anything else means the server is unreachable.
        if (!cancelled && error.status !== 401) setStatus('offline');
      });
    return () => { cancelled = true; };
  }, [attempt]);

  const value = useMemo(() => {
    async function authenticate(path, credentials) {
      const { access_token: token, user: me } = await api.post(path, credentials);
      tokenStore.set(token);
      setUser(me);
      setStatus('authenticated');
    }
    return {
      user,
      status,
      logout,
      retry: () => setAttempt((n) => n + 1),
      login: (credentials) => authenticate('/auth/login', credentials),
      signup: (credentials) => authenticate('/auth/signup', credentials),
      async updateProfile(changes) {
        const me = await api.put('/profile', changes);
        setUser(me);
        return me;
      },
    };
  }, [user, status, logout]);

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export const useAuth = () => useContext(AuthContext);
