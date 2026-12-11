import React from 'react';
import { motion } from 'framer-motion';
import { ALLERGIES, CONCERNS, SKIN_TYPES } from '../../data/options.js';
import { sentenceCase } from '../../utils/insights.js';
import PomegranateBurst from '../brand/PomegranateBurst.jsx';
import SeedConfetti from '../SeedConfetti.jsx';
import { DisclaimerNote } from '../ui/Feedback.jsx';

const TOP_CONCERNS = 4;

function describe(options, value) {
  const option = options.find((o) => o.value === value);
  return option ? { value, label: option.label, emoji: option.emoji } : { value, label: sentenceCase(value), emoji: '🌺' };
}

function Summary({ title, options, values, limit }) {
  if (!values.length) return null;
  const shown = values.slice(0, limit ?? values.length);
  return (
    <div className="finale__row">
      <h2>{title}</h2>
      <ul>
        {shown.map((value) => {
          const { label, emoji } = describe(options, value);
          return <li key={value}><span aria-hidden="true">{emoji}</span> {label}</li>;
        })}
        {values.length > shown.length && <li>+{values.length - shown.length} more</li>}
      </ul>
    </div>
  );
}

const rise = (delay) => ({ initial: { opacity: 0, y: 12 }, animate: { opacity: 1, y: 0 }, transition: { delay } });

export default function Finale({ name, answers, error, onContinue }) {
  return (
    <div className="finale">
      <SeedConfetti count={26} />
      <PomegranateBurst />
      <motion.h1 className="ob-question" {...rise(0.3)}>Lovely to meet you, {name}&nbsp;🌸</motion.h1>
      <motion.p className="finale__lead" {...rise(0.45)}>Your skin has a story — let&apos;s read it together ✨</motion.p>

      <motion.div className="finale__summary" {...rise(0.6)}>
        <Summary title="Your skin" options={SKIN_TYPES} values={answers.skin_types} />
        <Summary title="On your mind" options={CONCERNS} values={answers.concerns} limit={TOP_CONCERNS} />
        <Summary title="Skin dislikes" options={ALLERGIES} values={answers.allergies} />
      </motion.div>

      <motion.p className="finale__next" {...rise(0.75)}>
        Log daily → Punica spots your patterns in a few weeks 🌺
      </motion.p>
      <DisclaimerNote />
      {error && <p className="field__error" role="alert">{error}</p>}
      <motion.button type="button" className="ob-cta finale__cta" onClick={onContinue} {...rise(0.9)}>
        Plant my first seed 🌱
      </motion.button>
    </div>
  );
}
