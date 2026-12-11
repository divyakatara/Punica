import React from 'react';
import { Link, NavLink, useNavigate } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext.jsx';
import Button from '../ui/Button.jsx';
import Icon from './Icon.jsx';
import { NAV_ITEMS } from './navigation.js';
import NotificationBell from './NotificationBell.jsx';

export default function AppNavbar() {
  const navigate = useNavigate();
  const { status, logout } = useAuth();
  const signedIn = status === 'authenticated';

  function handleLogout() {
    navigate('/');
    logout();
  }

  return (
    <header className="site-nav">
      <Link className="brand-mark" to={signedIn ? '/dashboard' : '/'}>
        <span className="brand-icon" aria-hidden="true">P</span>
        <span>Punica</span>
      </Link>

      <nav className="nav-links" aria-label="Primary">
        {signedIn && NAV_ITEMS.map((item) => <NavLink key={item.to} to={item.to}>{item.label}</NavLink>)}
      </nav>

      <div className="nav-actions">
        {signedIn ? (
          <>
            <NotificationBell />
            <NavLink className="nav-icon-link" to="/settings" aria-label="Settings" title="Settings">
              <Icon name="settings" />
            </NavLink>
            <Button variant="ghost" size="small" onClick={handleLogout}>Log out</Button>
          </>
        ) : (
          <>
            <Button variant="ghost" size="small" to="/login">Log in</Button>
            <Button size="small" to="/signup">Start free</Button>
          </>
        )}
      </div>
    </header>
  );
}
