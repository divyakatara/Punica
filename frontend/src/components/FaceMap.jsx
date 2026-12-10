import React from 'react';
import { BREAKOUT_TYPES, SEVERITIES, ZONES, labelFor } from '../data/options.js';
import { ChipGroup, ToggleChip } from './ui/Chips.jsx';

// Mirror view: your left cheek is on the left of the screen, like a selfie preview.
const SHAPES = {
  forehead: { center: [110, 76], parts: [<ellipse key="a" cx="110" cy="76" rx="46" ry="21" />] },
  left_cheek: { center: [68, 162], parts: [<ellipse key="a" cx="68" cy="162" rx="20" ry="22" />] },
  right_cheek: { center: [152, 162], parts: [<ellipse key="a" cx="152" cy="162" rx="20" ry="22" />] },
  nose: { center: [110, 152], parts: [<ellipse key="a" cx="110" cy="152" rx="12" ry="28" />] },
  jaw: {
    center: [71, 200],
    parts: [
      <ellipse key="a" cx="71" cy="200" rx="15" ry="9" transform="rotate(38 71 200)" />,
      <ellipse key="b" cx="149" cy="200" rx="15" ry="9" transform="rotate(-38 149 200)" />,
    ],
  },
  chin: { center: [110, 224], parts: [<ellipse key="a" cx="110" cy="224" rx="21" ry="12" />] },
  neck: { center: [110, 267], parts: [<ellipse key="a" cx="110" cy="267" rx="23" ry="17" />] },
};

const LINES = [
  'M110 28C62 28 40 66 40 118c0 60 22 96 48 114 8 6 15 9 22 9s14-3 22-9c26-18 48-54 48-114 0-52-22-90-70-90Z', // face
  'M41 128C26 52 68 12 116 14c52 2 78 44 63 112', // hair
  'M126 29C108 56 76 68 45 84', // parting
  'M62 113q14-9 30-2M128 111q16-7 30 2', // brows
  'M64 127q13 8 26 0M130 127q13 8 26 0M66 130l-4 3M154 130l4 3', // closed eyes
  'M108 132q0 22-8 36 8 8 19 3', // nose
  'M93 196q9-8 17-3 8-5 17 3-17 15-34 0ZM93 196q17 4 34 0', // lips
  'M86 232q1 28-6 56M134 232q-1 28 6 56', // neck
];

/** Tap a zone to cycle none → mild → moderate → severe. `value` is null until something is recorded. */
export default function FaceMap({ value, onChange }) {
  const spots = value ?? [];
  const find = (zone) => spots.find((s) => s.zone === zone);

  function cycle(zone) {
    const spot = find(zone);
    if (!spot) return onChange([...spots, { zone, severity: 1, type: 'other' }]);
    if (spot.severity < 3) return onChange(spots.map((s) => (s === spot ? { ...s, severity: s.severity + 1 } : s)));
    return onChange(spots.filter((s) => s !== spot));
  }

  const setType = (zone, type) => onChange(spots.map((s) => (s.zone === zone ? { ...s, type: type ?? 'other' } : s)));
  const describe = (zone) => `${labelFor(ZONES, zone)}: ${find(zone) ? SEVERITIES[find(zone).severity] : 'clear'}`;

  return (
    <div className="face-map">
      <svg viewBox="0 0 220 292" role="group" aria-label="Face map, mirror view. Tap or press Enter on an area to mark a breakout.">
        {Object.entries(SHAPES).map(([zone, shape]) => (
          <g
            key={zone}
            className={`zone zone--${find(zone)?.severity ?? 0}`}
            role="button"
            tabIndex={0}
            aria-label={describe(zone)}
            onClick={() => cycle(zone)}
            onKeyDown={(e) => {
              if (e.key === 'Enter' || e.key === ' ') {
                e.preventDefault();
                cycle(zone);
              }
            }}
          >
            {shape.parts}
          </g>
        ))}
        <g className="line" pointerEvents="none" aria-hidden="true">
          {LINES.map((d) => <path key={d} d={d} />)}
        </g>
        {/* Dots repeat the severity, so it never depends on colour alone. */}
        {spots.filter((s) => SHAPES[s.zone]).map((s) => {
          const [x, y] = SHAPES[s.zone].center;
          return Array.from({ length: s.severity }, (_, i) => (
            <circle key={`${s.zone}-${i}`} className="seed" cx={x + (i - (s.severity - 1) / 2) * 7} cy={y} r="2.6" />
          ));
        })}
      </svg>

      <div className="row">
        <ToggleChip pressed={Boolean(find('other'))} onClick={() => cycle('other')}>
          Elsewhere{find('other') ? ` · ${SEVERITIES[find('other').severity]}` : ''}
        </ToggleChip>
        <ToggleChip pressed={value !== null && spots.length === 0} onClick={() => onChange(value?.length === 0 ? null : [])}>
          ✨ Clear skin today
        </ToggleChip>
      </div>

      {spots.length > 0 && (
        <div className="spot-list">
          {spots.map((spot) => (
            <div className="spot" key={spot.zone}>
              <strong>{labelFor(ZONES, spot.zone)} · {SEVERITIES[spot.severity]}</strong>
              <ChipGroup label={`Type on ${labelFor(ZONES, spot.zone)}`} options={BREAKOUT_TYPES}
                value={spot.type} onChange={(type) => setType(spot.zone, type)} />
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
