import React from 'react';

export function ToggleChip({ pressed, onClick, emoji, children }) {
  return (
    <button type="button" className={`chip ${pressed ? 'chip--on' : ''}`} aria-pressed={pressed} onClick={onClick}>
      {emoji && <span aria-hidden="true">{emoji}</span>}
      {children}
    </button>
  );
}

/**
 * A row of toggle chips. `multiple` keeps an array; otherwise a single value.
 * An untouched group stays null, so "not logged" is never saved as "none".
 */
export function ChipGroup({ label, options, value, onChange, multiple }) {
  function toggle(option) {
    if (!multiple) return onChange(value === option ? null : option);
    const current = value ?? [];
    const next = current.includes(option) ? current.filter((v) => v !== option) : [...current, option];
    return onChange(next.length ? next : null);
  }

  return (
    <div className="chip-group" role="group" aria-label={label}>
      {options.map((option) => (
        <ToggleChip
          key={option.value}
          emoji={option.emoji}
          pressed={multiple ? Boolean(value?.includes(option.value)) : value === option.value}
          onClick={() => toggle(option.value)}
        >
          {option.label}
        </ToggleChip>
      ))}
    </div>
  );
}
