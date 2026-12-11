import React from 'react';
import { Navigate, Outlet, Route, Routes } from 'react-router-dom';
import { MotionConfig } from 'framer-motion';
import AppShell from './components/layout/AppShell.jsx';
import { ErrorState, Skeleton } from './components/ui/Feedback.jsx';
import { ToastProvider } from './components/ui/Toast.jsx';
import { AuthProvider, useAuth } from './context/AuthContext.jsx';
import CheckIn from './pages/CheckIn.jsx';
import Dashboard from './pages/Dashboard.jsx';
import Landing from './pages/Landing.jsx';
import Login from './pages/Login.jsx';
import Onboarding from './pages/Onboarding.jsx';
import Routine from './pages/Routine.jsx';
import Shelf from './pages/Shelf.jsx';
import Insights from './pages/Insights.jsx';
import Settings from './pages/Settings.jsx';
import Chat from './pages/Chat.jsx';
import Signup from './pages/Signup.jsx';

/** Hold routing until we know whether the saved session is still valid. */
function SessionGate() {
  const { status, retry } = useAuth();
  if (status === 'loading') return <div className="app-main"><Skeleton label="Opening Punica" /></div>;
  if (status === 'offline') {
    return <ErrorState error={new Error("Can't reach Punica's server.")} onRetry={retry} />;
  }
  return <Outlet />;
}

const homeFor = (user) => (user.onboarded ? '/dashboard' : '/onboarding');

function PublicOnly() {
  const { user } = useAuth();
  return user ? <Navigate to={homeFor(user)} replace /> : <Outlet />;
}

function RequireUser({ onboarded }) {
  const { user } = useAuth();
  if (!user) return <Navigate to="/login" replace />;
  return user.onboarded === onboarded ? <Outlet /> : <Navigate to={homeFor(user)} replace />;
}

export default function App() {
  return (
    <MotionConfig reducedMotion="user">
      <AuthProvider>
        <ToastProvider>
          <Routes>
            <Route element={<SessionGate />}>
              <Route path="/" element={<Landing />} />
              <Route element={<PublicOnly />}>
                <Route path="/login" element={<Login />} />
                <Route path="/signup" element={<Signup />} />
              </Route>
              <Route element={<RequireUser onboarded={false} />}>
                <Route path="/onboarding" element={<Onboarding />} />
              </Route>
              <Route element={<RequireUser onboarded />}>
                <Route element={<AppShell />}>
                  <Route path="/dashboard" element={<Dashboard />} />
                  <Route path="/check-in" element={<CheckIn />} />
                  <Route path="/routine" element={<Routine />} />
                  <Route path="/shelf" element={<Shelf />} />
                  <Route path="/insights" element={<Insights />} />
                  <Route path="/settings" element={<Settings />} />
                  <Route path="/chat" element={<Chat />} />
                </Route>
              </Route>
              <Route path="*" element={<Navigate to="/" replace />} />
            </Route>
          </Routes>
        </ToastProvider>
      </AuthProvider>
    </MotionConfig>
  );
}
