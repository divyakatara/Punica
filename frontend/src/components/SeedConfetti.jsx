import React, { useMemo } from 'react';
import { motion, useReducedMotion } from 'framer-motion';

const COLOURS = ['#E8436A', '#B5254A', '#F7899E', '#D4A853', '#5E8A5E'];

/** A burst of pomegranate seeds. Re-mount (change `key`) to replay. */
export default function SeedConfetti({ count = 32 }) {
  const reduceMotion = useReducedMotion();
  const seeds = useMemo(
    () => Array.from({ length: count }, (_, i) => {
      const angle = (i / count) * Math.PI * 2 + Math.random();
      const distance = 90 + Math.random() * 170;
      return {
        x: Math.cos(angle) * distance,
        y: Math.sin(angle) * distance - 80,
        size: 7 + Math.random() * 7,
        rotate: Math.random() * 540,
        colour: COLOURS[i % COLOURS.length],
      };
    }),
    [count],
  );
  if (reduceMotion) return null;

  return (
    <div className="confetti" aria-hidden="true">
      {seeds.map((seed, i) => (
        <motion.span key={i}
          style={{ width: seed.size, height: seed.size * 1.35, background: seed.colour }}
          initial={{ x: 0, y: 0, opacity: 1, scale: 0.4 }}
          animate={{ x: seed.x, y: [0, seed.y, seed.y + 160], opacity: [1, 1, 0], rotate: seed.rotate, scale: 1 }}
          transition={{ duration: 1.3, ease: 'easeOut' }} />
      ))}
    </div>
  );
}
