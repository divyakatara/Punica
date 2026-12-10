import React, { useId } from 'react';

/** Labelled input, textarea or select with an error message tied to it. */
export default function Input({ label, error, hint, as: Tag = 'input', children, ...props }) {
  const id = useId();
  const messageId = `${id}-message`;
  return (
    <div className="field">
      <label htmlFor={id}>{label}</label>
      <Tag id={id} aria-invalid={error ? true : undefined} aria-describedby={error || hint ? messageId : undefined} {...props}>
        {children}
      </Tag>
      {(error || hint) && <small id={messageId} className={error ? 'field__error' : 'field__hint'}>{error || hint}</small>}
    </div>
  );
}
