import React, { createContext, useContext, useState } from 'react';

const AppContext = createContext(null);

export function AppProvider({ children }) {
  const [user, setUser]       = useState(null);
  const [isOnboarded, setIsOnboarded] = useState(false);
  const [profile, setProfile] = useState(null);
  const [logs, setLogs]       = useState([]);
  const [streak, setStreak]   = useState(0);

  function login({ email }) {
    setUser({ email, name: email.split('@')[0] || 'GlowGuide User' });
    setIsOnboarded(true);
  }

  function signup({ name, email }) {
    setUser({ email, name });
    setIsOnboarded(false);
    setProfile(null);
  }

  function logout() {
    setUser(null);
    setIsOnboarded(false);
    setProfile(null);
    setLogs([]);
    setStreak(0);
  }

  function completeOnboarding(nextProfile) {
    setProfile(nextProfile);
    setIsOnboarded(true);
  }

  return (
    <AppContext.Provider
      value={{
        user,
        isAuthenticated: Boolean(user),
        isOnboarded,
        login,
        signup,
        logout,
        completeOnboarding,
        profile,
        setProfile,
        logs,
        setLogs,
        streak,
        setStreak,
      }}
    >
      {children}
    </AppContext.Provider>
  );
}

export function useApp() {
  return useContext(AppContext);
}
