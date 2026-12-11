import React from 'react';
import { motion } from 'framer-motion';
import { CATEGORIES, labelFor } from '../../data/options.js';
import { daysLeft, expiryLabel, freshness, liquidLevel, patchTestLabel, SOON_DAYS } from '../../utils/shelf.js';

// One wave every 50 units, so sliding by 50 loops without a seam.
const WAVE = `M0 0 q12.5 -3.5 25 0 ${'t25 0 '.repeat(7)}V120 H0Z`;
const BUBBLES = [[28, 2.6, 0], [55, 1.8, 0.45], [74, 2.2, 0.9]];

function Liquid({ level }) {
  const surface = 100 - level * 88;
  return (
    <svg className="liquid" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">
      <g transform={`translate(0 ${surface})`}>
        <g className="liquid__slosh">
          <path className="liquid__wave liquid__wave--back" d={WAVE} />
          <path className="liquid__wave" d={WAVE} />
        </g>
      </g>
      {BUBBLES.map(([x, r, delay]) => (
        <circle key={x} className="liquid__bubble" cx={x} cy="94" r={r}
          style={{ '--rise': `${surface - 92}px`, animationDelay: `${delay}s` }} />
      ))}
    </svg>
  );
}

export default function Jar({ entry, onOpen }) {
  const { product } = entry;
  const flagged = product.ingredients.some((i) => i.allergy_match);
  const left = daysLeft(entry);
  const tag = left === null || left > SOON_DAYS ? null : left < 0 ? 'Past its date' : 'Expiring soon';
  const note = entry.status !== 'active' ? entry.status : patchTestLabel(entry) ?? (entry.expires_on ? expiryLabel(entry) : '');

  return (
    <motion.li className="jar-slot" layout>
      <button type="button" className={`jar jar--${product.category} ${entry.status !== 'active' ? 'jar--idle' : ''}`}
        onClick={() => onOpen(entry.id)}
        aria-label={`${product.name}${flagged ? ', contains an ingredient you flagged' : ''}${tag ? `, ${tag.toLowerCase()}` : ''}. ${note}`}>
        <span className="jar__body" style={{ opacity: freshness(entry) }}>
          <span className="jar__lid" />
          <span className="jar__glass">
            <Liquid level={liquidLevel(entry)} />
            <span className="jar__label">
              <small>{labelFor(CATEGORIES, product.category)}</small>
              <strong>{product.name}</strong>
            </span>
          </span>
        </span>
        {flagged && <span className="jar__flag" aria-hidden="true">!</span>}
        {tag && <span className="jar__tag" aria-hidden="true">{tag}</span>}
      </button>
      <small className="jar__note">{note}</small>
    </motion.li>
  );
}
