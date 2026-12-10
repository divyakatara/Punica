import React from 'react';

export default function Card({ as: Tag = 'section', title, label, action, accent, className = '', children, ...props }) {
  return (
    <Tag className={`card ${accent ? 'card--accent' : ''} ${className}`} {...props}>
      {(label || action) && (
        <div className="card__top">
          {label && <span className="mini-label">{label}</span>}
          {action}
        </div>
      )}
      {title && <h2 className="card__title">{title}</h2>}
      {children}
    </Tag>
  );
}
