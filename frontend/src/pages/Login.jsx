import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import AppNavbar from '../components/AppNavbar.jsx';
import { useApp } from '../context/AppContext.jsx';
import '../styles/auth.css';

export default function Login() {
  const navigate = useNavigate();
  const { login } = useApp();
  const [form, setForm] = useState({ email: '', password: '' });
  const [errors, setErrors] = useState({});
  const [showPassword, setShowPassword] = useState(false);
  const [isLoading, setIsLoading] = useState(false);

  function validate() {
    const nextErrors = {};
    if (!/^\S+@\S+\.\S+$/.test(form.email)) nextErrors.email = 'Enter a valid email address.';
    if (form.password.length < 6) nextErrors.password = 'Password must be at least 6 characters.';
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
      login({ email: form.email });
      navigate('/dashboard');
    }, 650);
  }

  return (
    <div className="auth-page">
      <AppNavbar />
      <main className="auth-shell">
        <section className="auth-card" aria-labelledby="login-title">
          <p className="eyebrow">Welcome back</p>
          <h1 id="login-title">Log in to GlowGuide</h1>
          <p className="auth-copy">Continue tracking your routine, streaks, and skin patterns.</p>

          <form className="auth-form" onSubmit={handleSubmit} noValidate>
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
                  placeholder="Your password"
                />
                <button type="button" onClick={() => setShowPassword(value => !value)}>
                  {showPassword ? 'Hide' : 'Show'}
                </button>
              </div>
              {errors.password && <small>{errors.password}</small>}
            </label>

            <button className="primary-button auth-submit" type="submit" disabled={isLoading}>
              {isLoading ? 'Logging in...' : 'Log in'}
            </button>
          </form>

          <p className="auth-switch">
            New to GlowGuide? <Link to="/signup">Create an account</Link>
          </p>
        </section>
      </main>
    </div>
  );
}
