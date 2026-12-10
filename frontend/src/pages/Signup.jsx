import React from 'react';
import { Link } from 'react-router-dom';
import AppNavbar from '../components/layout/AppNavbar.jsx';
import { useAuth } from '../context/AuthContext.jsx';
import AuthForm from './AuthForm.jsx';
import '../styles/auth.css';

export default function Signup() {
  const { signup } = useAuth();
  return (
    <div className="auth-page">
      <AppNavbar />
      <main className="auth-shell auth-shell--split">
        <section className="signup-panel">
          <span className="mini-label">Your skin journal</span>
          <h2>Your skin story starts with a few gentle questions.</h2>
          <div className="signup-routine-list">
            <span>Routine consistency</span>
            <span>60-second daily check-ins</span>
            <span>Your own trigger patterns</span>
          </div>
        </section>

        <section className="auth-card" aria-labelledby="signup-title">
          <p className="eyebrow">Create your account</p>
          <h1 id="signup-title">Sign up for Punica</h1>
          <p className="auth-copy">A few gentle questions come next.</p>
          <AuthForm submitLabel="Continue" minPassword={8} onSubmit={signup} />
          <p className="auth-switch">Already have an account? <Link to="/login">Log in</Link></p>
        </section>
      </main>
    </div>
  );
}
