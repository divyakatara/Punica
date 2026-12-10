import React from 'react';
import { NavLink } from 'react-router-dom';
import Icon from './Icon.jsx';
import { NAV_ITEMS } from './navigation.js';

export default function BottomNav() {
  return (
    <nav className="bottom-nav" aria-label="Sections">
      {NAV_ITEMS.filter((item) => item.tab).map((item) => (
        <NavLink key={item.to} to={item.to}>
          <Icon name={item.icon} />
          <span>{item.label}</span>
        </NavLink>
      ))}
    </nav>
  );
}
