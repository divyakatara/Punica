import React from 'react';
import { motion } from 'framer-motion';
import Seed from './Seed.jsx';

const MAX_DRAWN = 14;

/** A newly filled seed gets a new key, so it pops in when the count goes up. */
function Pop({ filled, index, size }) {
  return (
    <motion.span key={filled ? 'full' : 'empty'} className="seeds__one"
      initial={filled ? { scale: 0 } : false} animate={{ scale: 1 }}
      transition={{ type: 'spring', stiffness: 520, damping: 16, delay: index * 0.03 }}>
      <Seed size={size} filled={filled} />
    </motion.span>
  );
}

/**
 * A count drawn as pomegranate seeds. Decorative: always show the number in text nearby.
 * With `total`, unfilled seeds are drawn too (3 of 5). Large counts become a cluster.
 */
export default function SeedCount({ value, total, size = 12 }) {
  const slots = total ?? value;
  if (slots > MAX_DRAWN) {
    return (
      <span className="seeds seeds--cluster" aria-hidden="true">
        {[0, 1, 2, 3, 4].map((i) => <Pop key={i} index={i} size={size} filled />)}
        <b>{total ? `${value}/${total}` : `×${value}`}</b>
      </span>
    );
  }
  return (
    <span className="seeds" aria-hidden="true">
      {Array.from({ length: Math.max(slots, 1) }, (_, i) => <Pop key={i} index={i} size={size} filled={i < value} />)}
    </span>
  );
}
