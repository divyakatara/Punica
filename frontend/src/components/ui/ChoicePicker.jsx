import React, { useState } from 'react';
import { sentenceCase } from '../../utils/insights.js';
import { ToggleChip } from './Chips.jsx';

const MAX_CUSTOM_LENGTH = 40;

/**
 * Multi-select chips. `exclusive` is a value that cannot be combined with others;
 * `allowOther` adds free-text entries, shown as removable chips.
 */
export default function ChoicePicker({ label, labelledBy, options, value, onChange, exclusive, allowOther }) {
  const [adding, setAdding] = useState(false);
  const [draft, setDraft] = useState('');
  const custom = value.filter((v) => !options.some((o) => o.value === v));
  const keepWithOthers = (list) => list.filter((v) => v !== exclusive);

  function toggle(option) {
    if (value.includes(option)) return onChange(value.filter((v) => v !== option));
    return onChange(option === exclusive ? [option] : [...keepWithOthers(value), option]);
  }

  function add() {
    const items = draft.split(',').map((s) => s.trim().toLowerCase().slice(0, MAX_CUSTOM_LENGTH)).filter(Boolean);
    setDraft('');
    if (!items.length) return;
    onChange([...new Set([...keepWithOthers(value), ...items])]);
  }

  return (
    <div className="picker">
      <div className="chip-group" role="group" aria-label={label} aria-labelledby={labelledBy}>
        {options.map((option) => (
          <ToggleChip key={option.value} emoji={option.emoji} pressed={value.includes(option.value)}
            onClick={() => toggle(option.value)}>
            {option.label}
          </ToggleChip>
        ))}
        {custom.map((item) => (
          <button key={item} type="button" className="chip chip--on" aria-label={`Remove ${item}`}
            onClick={() => onChange(value.filter((v) => v !== item))}>
            {sentenceCase(item)} <span aria-hidden="true">×</span>
          </button>
        ))}
        {allowOther && (
          <button type="button" className="chip chip--other" aria-expanded={adding} onClick={() => setAdding(!adding)}>
            <span aria-hidden="true">✏️</span> Other
          </button>
        )}
      </div>
      {adding && (
        <div className="picker__other">
          <input className="text-input" aria-label="Add your own" placeholder="Type your own, then press Enter"
            maxLength={120} value={draft} autoFocus onChange={(e) => setDraft(e.target.value)} onBlur={add}
            onKeyDown={(e) => {
              if (e.key !== 'Enter') return;
              e.preventDefault(); // don't submit the surrounding form
              add();
            }} />
          <button type="button" className="secondary-button button--small" onClick={add}>Add</button>
        </div>
      )}
    </div>
  );
}
