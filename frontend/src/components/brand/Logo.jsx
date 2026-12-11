import React from 'react';
import Pomegranate from './Pomegranate.jsx';
import Seed from './Seed.jsx';

const SPARKLE = 'M10 0 12 8 20 10 12 12 10 20 8 12 0 10 8 8Z';

/** The animated mark beside the wordmark. Its hover motion is in brand.css. */
export default function Logo({ size = 38 }) {
  return (
    <span className="logo" aria-hidden="true">
      <Pomegranate size={size} className="logo__fruit" />
      {[1, 2, 3].map((n) => <Seed key={n} size={7} className={`logo__seed logo__seed--${n}`} />)}
      {[1, 2].map((n) => (
        <svg key={n} className={`logo__sparkle logo__sparkle--${n}`} viewBox="0 0 20 20"><path d={SPARKLE} /></svg>
      ))}
    </span>
  );
}
