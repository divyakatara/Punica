import React, { useEffect, useRef, useState } from 'react';
import { AnimatePresence, motion } from 'framer-motion';
import Finale from '../components/onboarding/Finale.jsx';
import ChoicePicker from '../components/ui/ChoicePicker.jsx';
import { useAuth } from '../context/AuthContext.jsx';
import { ALLERGIES, CONCERNS, ROUTINE_TIMES, SKIN_TYPES } from '../data/options.js';
import { properName } from '../utils/text.js';
import './Onboarding.css';

const STEPS = [
  { field: 'name', type: 'text', question: "What's your name?", subtitle: "Let's make this personal 🌸" },
  { field: 'skin_types', type: 'multi', exclusive: 'not_sure', question: 'What is your skin type?', subtitle: 'Pick all that fit', options: SKIN_TYPES },
  { field: 'concerns', type: 'multi', allowOther: true, question: 'What are your skin concerns?', subtitle: 'Pick all that apply', options: CONCERNS },
  { field: 'allergies', type: 'multi', optional: true, exclusive: 'none', allowOther: true, question: 'Anything your skin dislikes?', subtitle: 'Punica will flag these on products. Skip if unsure.', options: ALLERGIES },
  { field: 'routine_time', type: 'choice', question: 'How much time can you spend daily?', subtitle: 'Consistency beats complexity', options: ROUTINE_TIMES },
];
const TRANSITION_MS = 320;

export default function Onboarding() {
  const { user, updateProfile } = useAuth();
  const [step, setStep] = useState(0);
  const [answers, setAnswers] = useState({
    name: user.name ?? '',
    skin_types: user.skin_types ?? [],
    concerns: user.concerns ?? [],
    allergies: user.allergies ?? [],
    routine_time: user.routine_time ?? '',
  });
  const [locked, setLocked] = useState(false);
  // The card that is animating out keeps its old handlers, so the lock must be a ref.
  const lockRef = useRef(false);
  const lock = (value) => {
    lockRef.current = value;
    setLocked(value);
  };
  const [done, setDone] = useState(false);
  const [error, setError] = useState('');

  // Ignore taps while the card is animating, so a double click can't skip steps.
  useEffect(() => {
    if (!locked) return undefined;
    const timer = setTimeout(() => lock(false), TRANSITION_MS);
    return () => clearTimeout(timer);
  }, [locked, step]);

  const current = STEPS[step];
  const value = answers[current.field];
  const canAdvance = current.optional || (current.type === 'text' ? value.trim() !== '' : value.length > 0);

  const set = (next) => setAnswers((a) => ({ ...a, [current.field]: next }));

  function move(delta) {
    lock(true);
    setStep((s) => Math.min(STEPS.length - 1, Math.max(0, s + delta)));
  }

  async function next(event) {
    event.preventDefault();
    if (!canAdvance || lockRef.current) return;
    if (step < STEPS.length - 1) return move(1);

    lock(true);
    setError('');
    try {
      await updateProfile({
        ...answers,
        name: properName(answers.name),
        timezone: Intl.DateTimeFormat().resolvedOptions().timeZone,
      });
      setDone(true);
    } catch (e) {
      setError(e.message);
    }
    return undefined;
  }

  async function finish() {
    setError('');
    try {
      await updateProfile({ onboarded: true }); // the route guard then opens the dashboard
    } catch (e) {
      setError(e.message);
    }
  }

  return (
    <main className="ob-shell">
      <div className="ob-blob ob-blob--1" />
      <div className="ob-blob ob-blob--2" />
      <div className="ob-progress-wrap" role="progressbar" aria-label="Onboarding progress"
        aria-valuemin={0} aria-valuemax={STEPS.length} aria-valuenow={done ? STEPS.length : step + 1}>
        <div className="ob-progress-bar" style={{ width: `${((done ? STEPS.length : step + 1) / STEPS.length) * 100}%` }} />
      </div>

      <AnimatePresence mode="wait" initial={false}>
        <motion.div
          key={done ? 'done' : step}
          className="ob-card"
          initial={{ opacity: 0, y: 18 }}
          animate={{ opacity: 1, y: 0 }}
          exit={{ opacity: 0, y: -12 }}
          transition={{ duration: 0.15 }}
        >
          {done ? (
            <Finale name={properName(answers.name)} answers={answers} error={error} onContinue={finish} />
          ) : (
            <form onSubmit={next}>
              <p className="ob-step-count">{step + 1} / {STEPS.length}</p>
              <h1 className="ob-question" id="ob-question">{current.question}</h1>
              <p className="ob-subtitle">{current.subtitle}</p>

              {current.type === 'text' ? (
                <input className="ob-text-input" aria-labelledby="ob-question" placeholder="Your name…"
                  autoComplete="given-name" maxLength={80} value={value} onChange={(e) => set(e.target.value)} autoFocus />
              ) : current.type === 'multi' ? (
                <div className="ob-picker">
                  <ChoicePicker key={current.field} labelledBy="ob-question" options={current.options} value={value}
                    onChange={set} exclusive={current.exclusive} allowOther={current.allowOther} />
                </div>
              ) : (
                <div className="ob-options" role="group" aria-labelledby="ob-question">
                  {current.options.map((option) => (
                    <button type="button" key={option.value} aria-pressed={value === option.value}
                      className={`ob-option ${value === option.value ? 'ob-option--selected' : ''}`}
                      onClick={() => set(option.value)}>
                      <span className="ob-option-emoji" aria-hidden="true">{option.emoji}</span>
                      <span className="ob-option-label">{option.label}</span>
                    </button>
                  ))}
                </div>
              )}

              {error && <p className="field__error" role="alert">{error}</p>}
              <div className="ob-nav-row">
                {step > 0 && (
                  <button type="button" className="ob-back" onClick={() => !lockRef.current && move(-1)}>← Back</button>
                )}
                <button type="submit" className="ob-cta" disabled={!canAdvance || locked}>
                  {step === STEPS.length - 1 ? 'Save my profile' : 'Continue →'}
                </button>
              </div>
            </form>
          )}
        </motion.div>
      </AnimatePresence>
    </main>
  );
}
