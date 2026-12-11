export const LAG_LABELS = {
  1: 'Shows up the next day',
  2: 'Shows up 2 days later',
  3: 'Shows up 3 days later',
  0: 'Shows up within 3 days',
};

export const CONFIDENCE = {
  high: { label: 'High confidence', tone: 'badge', note: 'A strong, consistent pattern in your logs.' },
  medium: { label: 'Medium confidence', tone: 'badge badge--gold', note: 'A fair pattern. More logging will sharpen it.' },
  low: { label: 'Low · a hunch', tone: 'badge badge--green', note: 'Could easily be chance. Worth watching, not acting on yet.' },
};

export const sentenceCase = (text) => text.charAt(0).toUpperCase() + text.slice(1);
