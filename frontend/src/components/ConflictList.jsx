import React from 'react';

const SLOT_LABELS = { am: 'Morning', pm: 'Evening', shelf: 'If layered together' };

export default function ConflictList({ conflicts }) {
  return (
    <ul className="stack" style={{ listStyle: 'none' }}>
      {conflicts.map((c) => (
        <li key={`${c.slot}-${c.rule_id}-${c.product_ids.join('-')}`} className={`conflict conflict--${c.severity}`}>
          <span className="badge badge--gold">{SLOT_LABELS[c.slot]}</span>
          <strong>{c.title}</strong>
          <small>{c.product_names.join(' + ')}</small>
          {c.explanation} <em>{c.suggestion}</em>
        </li>
      ))}
    </ul>
  );
}
