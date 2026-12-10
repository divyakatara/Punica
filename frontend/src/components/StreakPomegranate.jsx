import React from 'react';
import { motion } from 'framer-motion';

const MAX_SEEDS = 24;
// Sunflower spiral keeps the seeds evenly packed.
const SEEDS = Array.from({ length: MAX_SEEDS }, (_, i) => {
  const radius = 6.6 * Math.sqrt(i + 0.5);
  const angle = i * 2.39996;
  return [50 + radius * Math.cos(angle), 58 + radius * Math.sin(angle)];
});

export default function StreakPomegranate({ days, size = 104 }) {
  const filled = Math.min(days, MAX_SEEDS);
  return (
    <svg width={size} height={size} viewBox="0 0 100 100" role="img" aria-label={`${days} day streak`}>
      <path d="M38 22 34 7l9 7 7-10 7 10 9-7-4 15Z" fill="#B5254A" />
      <circle cx="50" cy="58" r="39" fill="#FFF0F3" stroke="#B5254A" strokeWidth="4" />
      {SEEDS.map(([x, y], i) =>
        i < filled ? (
          <motion.circle key={i} cx={x} cy={y} r="4.2" fill={i % 3 === 0 ? '#B5254A' : '#E8436A'}
            initial={{ scale: 0 }} animate={{ scale: 1 }} transition={{ delay: i * 0.025 }}
            style={{ originX: '50%', originY: '50%' }} />
        ) : (
          <circle key={i} cx={x} cy={y} r="1.6" fill="#C4A4A4" opacity="0.5" />
        ),
      )}
    </svg>
  );
}
