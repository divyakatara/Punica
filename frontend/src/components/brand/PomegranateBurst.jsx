import React from 'react';
import { motion, useReducedMotion } from 'framer-motion';
import { CROWN, FRUIT } from './Pomegranate.jsx';
import { SeedShape } from './Seed.jsx';

// Arils packed in the cut face, then flung outwards.
const INSIDE = Array.from({ length: 22 }, (_, i) => {
  const radius = 5.6 * Math.sqrt(i + 0.4);
  const angle = i * 2.39996;
  return { x: 50 + radius * Math.cos(angle), y: 59 + radius * Math.sin(angle), turn: (angle * 57.3) % 60 - 30 };
});
const FLYING = Array.from({ length: 12 }, (_, i) => {
  const angle = -Math.PI / 2 + (i - 5.5) * 0.42;
  const reach = 48 + (i % 3) * 9;
  return { x: Math.cos(angle) * reach, y: Math.sin(angle) * reach };
});

function Half({ side, still }) {
  const sign = side === 'left' ? -1 : 1;
  const open = { x: sign * 19, rotate: sign * 17, y: 3 };
  return (
    <motion.g initial={still ? open : { x: 0, rotate: 0, y: 0 }} animate={open}
      transition={{ delay: 0.55, type: 'spring', stiffness: 120, damping: 12 }} style={{ originX: 0.5, originY: 1 }}>
      <g clipPath={`url(#burst-${side})`}>
        <path d={CROWN} fill="#A62243" />
        <path d={FRUIT} fill="#B5254A" />
        <ellipse cx="32" cy="42" rx="12" ry="7" transform="rotate(-38 32 42)" fill="#fff" opacity="0.35" />
      </g>
    </motion.g>
  );
}

/** A pomegranate that cracks open and scatters seeds. Shows the opened fruit if motion is reduced. */
export default function PomegranateBurst({ size = 180 }) {
  const still = useReducedMotion();
  return (
    <motion.svg width={size} height={size} viewBox="-30 -30 160 160" role="img" aria-label="A pomegranate cracking open"
      initial={still ? false : { scale: 0.6, opacity: 0 }} animate={{ scale: 1, opacity: 1, rotate: still ? 0 : [0, -4, 4, -3, 0] }}
      transition={{ duration: 0.5 }}>
      <defs>
        <clipPath id="burst-left"><path d="M-10 -10H50l-5 22 8 16-9 17 8 18-7 16 6 31H-10Z" /></clipPath>
        <clipPath id="burst-right"><path d="M110 -10H50l-5 22 8 16-9 17 8 18-7 16 6 31h64Z" /></clipPath>
      </defs>
      <circle cx="50" cy="59" r="34" fill="#FBEBDD" stroke="#C92C54" strokeWidth="3" />
      {INSIDE.map((s, i) => (
        <g key={i} transform={`translate(${s.x} ${s.y}) rotate(${s.turn}) scale(0.38)`}><SeedShape /></g>
      ))}
      <Half side="left" still={still} />
      <Half side="right" still={still} />
      {!still && FLYING.map((s, i) => (
        <motion.g key={i} initial={{ x: 50, y: 55, scale: 0, opacity: 0 }}
          animate={{ x: 50 + s.x, y: [55, 55 + s.y, 62 + s.y], scale: 0.42, opacity: [0, 1, 1] }}
          transition={{ delay: 0.6 + (i % 4) * 0.05, duration: 0.85, ease: 'easeOut' }}>
          <SeedShape />
        </motion.g>
      ))}
    </motion.svg>
  );
}
