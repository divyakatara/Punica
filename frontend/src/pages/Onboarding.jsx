import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useApp } from '../context/AppContext.jsx';
import './Onboarding.css';

const STEPS = [
  {
    id: 'name',
    question: "What's your name?",
    subtitle: "Let's make this personal 🌸",
    type: 'text',
    placeholder: 'Your name...',
    field: 'name',
  },
  {
    id: 'skin_type',
    question: 'What is your skin type?',
    subtitle: 'This helps us suggest the right routine',
    type: 'choice',
    field: 'skinType',
    options: [
      { value: 'oily',        label: 'Oily',        emoji: '💧' },
      { value: 'dry',         label: 'Dry',          emoji: '🌵' },
      { value: 'combination', label: 'Combination',  emoji: '☯️' },
      { value: 'normal',      label: 'Normal',       emoji: '✨' },
      { value: 'sensitive',   label: 'Sensitive',    emoji: '🌿' },
    ],
  },
  {
    id: 'concerns',
    question: 'What are your skin concerns?',
    subtitle: 'Pick all that apply',
    type: 'multi',
    field: 'concerns',
    options: [
      { value: 'acne',         label: 'Acne',         emoji: '🔴' },
      { value: 'dryness',      label: 'Dryness',      emoji: '💨' },
      { value: 'pigmentation', label: 'Pigmentation', emoji: '🌓' },
      { value: 'aging',        label: 'Aging',        emoji: '⏳' },
      { value: 'dullness',     label: 'Dullness',     emoji: '🌥️' },
      { value: 'pores',        label: 'Large Pores',  emoji: '🔬' },
    ],
  },
  {
    id: 'routine_time',
    question: 'How much time can you spend daily?',
    subtitle: 'Consistency beats complexity',
    type: 'choice',
    field: 'routineTime',
    options: [
      { value: '5min',  label: '5 minutes',   emoji: '⚡' },
      { value: '10min', label: '10 minutes',  emoji: '🕐' },
      { value: '20min', label: '20 minutes',  emoji: '🕑' },
      { value: '30min', label: '30+ minutes', emoji: '🌿' },
    ],
  },
];

export default function Onboarding() {
  const navigate = useNavigate();
  const { completeOnboarding } = useApp();

  const [step, setStep]       = useState(0);
  const [answers, setAnswers] = useState({ name: '', skinType: '', concerns: [], routineTime: '' });
  const [textVal, setTextVal] = useState('');
  const [exiting, setExiting] = useState(false);

  const current = STEPS[step];
  const isLast  = step === STEPS.length - 1;

  function getValue() {
    if (current.type === 'text') return textVal;
    return answers[current.field];
  }

  function canAdvance() {
    const v = getValue();
    if (current.type === 'text')  return v.trim().length > 0;
    if (current.type === 'multi') return v.length > 0;
    return v !== '';
  }

  function handleChoice(val) {
    if (current.type === 'multi') {
      const prev = answers[current.field];
      const next = prev.includes(val) ? prev.filter(v => v !== val) : [...prev, val];
      setAnswers(a => ({ ...a, [current.field]: next }));
    } else {
      setAnswers(a => ({ ...a, [current.field]: val }));
    }
  }

  function flushText() {
    return current.type === 'text'
      ? { ...answers, [current.field]: textVal }
      : answers;
  }

  function goNext() {
    if (!canAdvance()) return;
    const updated = flushText();
    if (isLast) {
      completeOnboarding(updated);
      setExiting(true);
      setTimeout(() => navigate('/dashboard'), 500);
    } else {
      setExiting(true);
      setTimeout(() => {
        setAnswers(updated);
        setTextVal('');
        setStep(s => s + 1);
        setExiting(false);
      }, 300);
    }
  }

  function goBack() {
    if (step === 0) return;
    setExiting(true);
    setTimeout(() => {
      setStep(s => s - 1);
      setExiting(false);
    }, 300);
  }

  function handleKey(e) {
    if (e.key === 'Enter') goNext();
  }

  return (
    <div className="ob-shell">
      <div className="ob-blob ob-blob--1" />
      <div className="ob-blob ob-blob--2" />

      <div className="ob-progress-wrap">
        <div className="ob-progress-bar" style={{ width: `${((step + 1) / STEPS.length) * 100}%` }} />
      </div>

      <div className={`ob-card ${exiting ? 'ob-card--exit' : 'ob-card--enter'}`}>
        <p className="ob-step-count">{step + 1} / {STEPS.length}</p>
        <h1 className="ob-question">{current.question}</h1>
        <p className="ob-subtitle">{current.subtitle}</p>

        {current.type === 'text' && (
          <input
            className="ob-text-input"
            type="text"
            placeholder={current.placeholder}
            value={textVal}
            onChange={e => setTextVal(e.target.value)}
            onKeyDown={handleKey}
            autoFocus
          />
        )}

        {current.type === 'choice' && (
          <div className="ob-options">
            {current.options.map(opt => (
              <button
                key={opt.value}
                className={`ob-option ${answers[current.field] === opt.value ? 'ob-option--selected' : ''}`}
                onClick={() => handleChoice(opt.value)}
              >
                <span className="ob-option-emoji">{opt.emoji}</span>
                <span className="ob-option-label">{opt.label}</span>
              </button>
            ))}
          </div>
        )}

        {current.type === 'multi' && (
          <div className="ob-options ob-options--grid">
            {current.options.map(opt => (
              <button
                key={opt.value}
                className={`ob-option ${answers[current.field].includes(opt.value) ? 'ob-option--selected' : ''}`}
                onClick={() => handleChoice(opt.value)}
              >
                <span className="ob-option-emoji">{opt.emoji}</span>
                <span className="ob-option-label">{opt.label}</span>
              </button>
            ))}
          </div>
        )}

        <div className="ob-nav-row">
          {step > 0 && (
            <button className="ob-back" onClick={goBack}>← Back</button>
          )}
          <button
            className={`ob-cta ${canAdvance() ? '' : 'ob-cta--disabled'}`}
            onClick={goNext}
            disabled={!canAdvance()}
          >
            {isLast ? 'Start My Journey 🌺' : 'Continue →'}
          </button>
        </div>
      </div>

      <div className="ob-watermark">🌺</div>
    </div>
  );
}
