import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import AppNavbar from '../components/AppNavbar.jsx';
import { useApp } from '../context/AppContext.jsx';
import '../styles/auth.css';

export default function Signup() {
  const navigate = useNavigate();
  const { signup } = useApp();
  const [form, setForm] = useState({ name: '', email: '', password: '', confirmPassword: '' });
  const [errors, setErrors] = useState({});
  const [showPassword, setShowPassword] = useState(false);
  const [isLoading, setIsLoading] = useState(false);

  function validate() {
    const nextErrors = {};
    if (form.name.trim().length < 2) nextErrors.name = 'Enter your name.';
    if (!/^\S+@\S+\.\S+$/.test(form.email)) nextErrors.email = 'Enter a valid email address.';
    if (form.password.length < 6) nextErrors.password = 'Use at least 6 characters.';
    if (form.confirmPassword !== form.password) nextErrors.confirmPassword = 'Passwords do not match.';
    return nextErrors;
  }

  function updateField(event) {
    const { name, value } = event.target;
    setForm(current => ({ ...current, [name]: value }));
    setErrors(current => ({ ...current, [name]: '' }));
  }

  function handleSubmit(event) {
    event.preventDefault();
    const nextErrors = validate();
    setErrors(nextErrors);

    if (Object.keys(nextErrors).length > 0) return;

    setIsLoading(true);
    window.setTimeout(() => {
      signup({ name: form.name.trim(), email: form.email });
      navigate('/onboarding');
    }, 700);
  }

  return (
    <div className="auth-page auth-page--signup">
      <AppNavbar />
      <main className="auth-shell auth-shell--split">
        <section className="signup-panel" aria-hidden="true">
          <span className="mini-label">Glow plan</span>
          <h2>Your skin story starts with a few gentle questions.</h2>
          <div className="signup-routine-list">
            <span>Routine consistency</span>
            <span>Daily skin notes</span>
            <span>Future AI insights</span>
          </div>
        </section>

        <section className="auth-card" aria-labelledby="signup-title">
          <p className="eyebrow">Create your profile</p>
          <h1 id="signup-title">Sign up for GlowGuide</h1>
          <p className="auth-copy">Mock auth for now. Your signup takes you straight into onboarding.</p>

          <form className="auth-form" onSubmit={handleSubmit} noValidate>
            <label className="field-group">
              <span>Name</span>
              <input
                className={errors.name ? 'field-error' : ''}
                type="text"
                name="name"
                value={form.name}
                onChange={updateField}
                placeholder="Your name"
              />
              {errors.name && <small>{errors.name}</small>}
            </label>

            <label className="field-group">
              <span>Email</span>
              <input
                className={errors.email ? 'field-error' : ''}
                type="text"
                inputMode="email"
                name="email"
                value={form.email}
                onChange={updateField}
                placeholder="you@example.com"
              />
              {errors.email && <small>{errors.email}</small>}
            </label>

            <label className="field-group">
              <span>Password</span>
              <div className={`password-field ${errors.password ? 'field-error' : ''}`}>
                <input
                  type={showPassword ? 'text' : 'password'}
                  name="password"
                  value={form.password}
                  onChange={updateField}
                  placeholder="Create a password"
                />
                <button type="button" onClick={() => setShowPassword(value => !value)}>
                  {showPassword ? 'Hide' : 'Show'}
                </button>
              </div>
              {errors.password && <small>{errors.password}</small>}
            </label>

            <label className="field-group">
              <span>Confirm password</span>
              <input
                className={errors.confirmPassword ? 'field-error' : ''}
                type={showPassword ? 'text' : 'password'}
                name="confirmPassword"
                value={form.confirmPassword}
                onChange={updateField}
                placeholder="Repeat password"
              />
              {errors.confirmPassword && <small>{errors.confirmPassword}</small>}
            </label>

            <button className="primary-button auth-submit" type="submit" disabled={isLoading}>
              {isLoading ? 'Creating profile...' : 'Continue to onboarding'}
            </button>
          </form>

          <p className="auth-switch">
            Already have an account? <Link to="/login">Log in</Link>
          </p>
        </section>
      </main>
    </div>
  );
}
