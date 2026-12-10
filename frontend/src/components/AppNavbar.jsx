import React from 'react';
import { Link, NavLink, useNavigate } from 'react-router-dom';
import { useApp } from '../context/AppContext.jsx';
import '../styles/marketing.css';

export default function AppNavbar() {
  const navigate = useNavigate();
  const { isAuthenticated, logout } = useApp();

  function handleLogout() {
    logout();
    navigate('/');
  }

  return (
    <header className="site-nav">
      <Link className="brand-mark" to="/">
        <span className="brand-icon" aria-hidden="true">G</span>
        <span>GlowGuide</span>
      </Link>

      <nav className="nav-links" aria-label="Primary navigation">
        <NavLink to="/" end>Home</NavLink>
        {isAuthenticated && <NavLink to="/dashboard">Dashboard</NavLink>}
      </nav>

      <div className="nav-actions">
        {isAuthenticated ? (
          <button className="ghost-button" type="button" onClick={handleLogout}>Log out</button>
        ) : (
          <>
            <Link className="ghost-button" to="/login">Log in</Link>
            <Link className="primary-button primary-button--small" to="/signup">Start free</Link>
          </>
        )}
      </div>
    </header>
  );
}
