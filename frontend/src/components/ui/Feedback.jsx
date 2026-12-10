import React from 'react';
import { DISCLAIMER } from '../../data/disclaimer.js';
import Button from './Button.jsx';

export function EmptyState({ icon = '🌱', title, children, action }) {
  return (
    <div className="empty-state">
      <span className="empty-state__icon" aria-hidden="true">{icon}</span>
      <h2>{title}</h2>
      {children && <p>{children}</p>}
      {action}
    </div>
  );
}

export function ErrorState({ error, onRetry }) {
  return (
    <EmptyState icon="🫖" title="That didn't load" action={<Button variant="secondary" onClick={onRetry}>Try again</Button>}>
      {error.message}
    </EmptyState>
  );
}

export function Skeleton({ lines = 3, label = 'Loading' }) {
  return (
    <div className="skeleton" role="status" aria-label={label}>
      {Array.from({ length: lines }, (_, i) => <span key={i} />)}
    </div>
  );
}

export function DisclaimerNote({ className = '' }) {
  return <p className={`disclaimer ${className}`} role="note">{DISCLAIMER}</p>;
}
