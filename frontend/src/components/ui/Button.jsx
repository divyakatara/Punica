import React from 'react';
import { Link } from 'react-router-dom';

const VARIANTS = {
  primary: 'primary-button',
  secondary: 'secondary-button',
  ghost: 'ghost-button',
};

/** A button, or a router link when `to` is given. */
export default function Button({ variant = 'primary', size, block, to, className = '', loading, children, ...props }) {
  const classes = [VARIANTS[variant], size === 'small' && 'button--small', block && 'button--block', className]
    .filter(Boolean)
    .join(' ');

  if (to) {
    return <Link className={classes} to={to} {...props}>{children}</Link>;
  }
  return (
    <button type="button" {...props} className={classes} disabled={props.disabled || loading} aria-busy={loading || undefined}>
      {loading ? 'One moment…' : children}
    </button>
  );
}
