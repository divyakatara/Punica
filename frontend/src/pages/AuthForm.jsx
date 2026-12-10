import React, { useState } from 'react';
import Button from '../components/ui/Button.jsx';
import Input from '../components/ui/Input.jsx';

/** Email and password form shared by log in and sign up. */
export default function AuthForm({ submitLabel, minPassword, onSubmit }) {
  const [form, setForm] = useState({ email: '', password: '' });
  const [errors, setErrors] = useState({});
  const [formError, setFormError] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [busy, setBusy] = useState(false);

  function update(event) {
    const { name, value } = event.target;
    setForm((current) => ({ ...current, [name]: value }));
    setErrors((current) => ({ ...current, [name]: '' }));
  }

  async function submit(event) {
    event.preventDefault();
    const next = {};
    if (!/^\S+@\S+\.\S+$/.test(form.email)) next.email = 'Enter a valid email address.';
    if (form.password.length < minPassword) {
      next.password = minPassword > 1 ? `Use at least ${minPassword} characters.` : 'Enter your password.';
    }
    setErrors(next);
    setFormError('');
    if (Object.keys(next).length) return;

    setBusy(true);
    try {
      await onSubmit(form); // success redirects away through the route guard
    } catch (error) {
      setFormError(error.fields?.length ? error.fields.map((f) => f.message).join(' ') : error.message);
      setBusy(false);
    }
  }

  return (
    <form className="auth-form" onSubmit={submit} noValidate>
      <Input label="Email" name="email" type="email" autoComplete="email" placeholder="you@example.com"
        value={form.email} onChange={update} error={errors.email} />
      <Input label="Password" name="password" type={showPassword ? 'text' : 'password'}
        autoComplete={minPassword > 1 ? 'new-password' : 'current-password'}
        value={form.password} onChange={update} error={errors.password} />
      <button type="button" className="link-button password-toggle" aria-pressed={showPassword}
        onClick={() => setShowPassword((v) => !v)}>
        {showPassword ? 'Hide password' : 'Show password'}
      </button>
      {formError && <p className="field__error" role="alert">{formError}</p>}
      <Button type="submit" className="auth-submit" block loading={busy}>{submitLabel}</Button>
    </form>
  );
}
