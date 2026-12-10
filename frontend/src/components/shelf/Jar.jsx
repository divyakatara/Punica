import React from 'react';
import { motion } from 'framer-motion';
import { CATEGORIES, labelFor } from '../../data/options.js';
import { expiryLabel, freshness, patchTestLabel } from '../../utils/shelf.js';

export default function Jar({ entry, onOpen }) {
  const { product } = entry;
  const flagged = product.ingredients.some((i) => i.allergy_match);
  const note = entry.status !== 'active' ? entry.status : patchTestLabel(entry) ?? (entry.expires_on ? expiryLabel(entry) : '');

  return (
    <motion.li className="jar-slot" whileHover={{ y: -4 }} layout>
      <button type="button" className={`jar jar--${product.category} ${entry.status !== 'active' ? 'jar--idle' : ''}`}
        onClick={() => onOpen(entry.id)}
        aria-label={`${product.name}${flagged ? ', contains an ingredient you flagged' : ''}. ${note}`}>
        <span className="jar__lid" style={{ opacity: freshness(entry) }} />
        <span className="jar__glass" style={{ opacity: freshness(entry) }}>
          <span className="jar__label">
            <small>{labelFor(CATEGORIES, product.category)}</small>
            <strong>{product.name}</strong>
          </span>
        </span>
        {flagged && <span className="jar__flag" aria-hidden="true">!</span>}
      </button>
      <small className="jar__note">{note}</small>
    </motion.li>
  );
}
