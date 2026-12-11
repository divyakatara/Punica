import React from 'react';

/** One glossy aril. Draw inside an <svg>, centred on (0, 0) in a 20x24 box. */
export function SeedShape({ filled = true }) {
  return (
    <>
      <path d="M0 -11C6 -8 9 -1 9 3.5 9 8.5 5 11 0 11S-9 8.5 -9 3.5C-9 -1 -6 -8 0 -11Z"
        fill={filled ? '#C92C54' : '#F6DDE3'} stroke={filled ? '#8E1B39' : '#E3B7C2'} strokeWidth="1" />
      {filled && <ellipse cx="-3.4" cy="0" rx="2.2" ry="4" transform="rotate(24 -3.4 0)" fill="#fff" opacity="0.55" />}
    </>
  );
}

export default function Seed({ size = 14, filled = true, className = '' }) {
  return (
    <svg className={className} width={size} height={size * 1.2} viewBox="-10 -12 20 24" aria-hidden="true">
      <SeedShape filled={filled} />
    </svg>
  );
}
