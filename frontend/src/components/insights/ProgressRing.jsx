import React from 'react';

const R = 52;
const LENGTH = 2 * Math.PI * R;

export default function ProgressRing({ value, max }) {
  const share = Math.min(value / max, 1);
  return (
    <svg className="ring" viewBox="0 0 120 120" role="img" aria-label={`${value} of ${max} days logged`}>
      <circle className="ring__track" cx="60" cy="60" r={R} />
      <circle className="ring__fill" cx="60" cy="60" r={R} strokeDasharray={LENGTH} strokeDashoffset={LENGTH * (1 - share)} />
      <text x="60" y="60">{value}/{max}</text>
    </svg>
  );
}
