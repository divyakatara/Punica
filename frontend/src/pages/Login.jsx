import React from 'react';
import { Link } from 'react-router-dom';
import AppNavbar from '../components/layout/AppNavbar.jsx';
import { useAuth } from '../context/AuthContext.jsx';
import AuthForm from './AuthForm.jsx';
import '../styles/auth.css';

export default function Login() {
  const { login } = useAuth();
  return (
    <div className="auth-page">
      <AppNavbar />
      <main className="auth-shell">
        <section className="auth-card" aria-labelledby="login-title">
          <p className="eyebrow">Welcome back</p>
          <h1 id="login-title">Log in to Punica</h1>
          <p className="auth-copy">Your routine, streak and skin notes are where you left them.</p>
          <AuthForm submitLabel="Log in" minPassword={1} onSubmit={login} />
          <p className="auth-switch">New to Punica? <Link to="/signup">Create an account</Link></p>
        </section>
      </main>
    </div>
  );
}
