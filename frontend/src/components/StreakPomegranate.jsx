import React, { useId } from 'react';
import { motion } from 'framer-motion';
import { CROWN, FRUIT } from './brand/Pomegranate.jsx';
import { SeedShape } from './brand/Seed.jsx';

const CAPACITY = 30;
// A sunflower spiral keeps the seeds evenly packed, centre outwards.
const PLACES = Array.from({ length: CAPACITY }, (_, i) => {
  const radius = 11.8 * Math.sqrt(i + 0.5);
  const angle = i * 2.39996;
  return {
    x: 100 + radius * Math.cos(angle),
    y: 117 + radius * Math.sin(angle) * 0.93,
    turn: (angle * 180) / Math.PI - 90,
  };
});

/** A cut-open pomegranate that gains one seed for each day of the streak. */
export default function StreakPomegranate({ days }) {
  const id = useId();
  const filled = Math.min(days, CAPACITY);
  return (
    <svg className="streak-fruit" viewBox="0 0 200 200" role="img" aria-label={`${days} day streak`}>
      <defs>
        <radialGradient id={`${id}-rind`} cx="0.35" cy="0.3" r="0.8">
          <stop offset="0" stopColor="#F2607F" />
          <stop offset="0.55" stopColor="#C92C54" />
          <stop offset="1" stopColor="#8E1B39" />
        </radialGradient>
      </defs>
      <g transform="scale(2)">
        <path d={CROWN} fill="#A62243" />
        <path d={FRUIT} fill={`url(#${id}-rind)`} />
        <path d={FRUIT} fill="#FFF3EA" transform="translate(50 58.5) scale(0.87) translate(-50 -58)" />
      </g>
      {PLACES.map(({ x, y, turn }, i) => (
        <g key={i} transform={`translate(${x} ${y})`}>
          {i < filled ? (
            <motion.g initial={{ scale: 0 }} animate={{ scale: 1 }}
              transition={{ type: 'spring', stiffness: 420, damping: 15, delay: i * 0.025 }}>
              <g transform={`rotate(${turn}) scale(0.82)`}><SeedShape /></g>
            </motion.g>
          ) : (
            <circle r="2.2" fill="#EBC3B8" />
          )}
        </g>
      ))}
    </svg>
  );
}
