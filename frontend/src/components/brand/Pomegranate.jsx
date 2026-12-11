import React, { useId } from 'react';

export const FRUIT = 'M50 21C75 21 91 37 91 58 91 80 73 95 50 95S9 80 9 58C9 37 25 21 50 21Z';
export const CROWN = 'M39 25C39 19 36 13 32 8c5 1 9 3 11 6 1-4 4-8 7-10 3 2 6 6 7 10 2-3 6-5 11-6-4 5-7 11-7 17-7-3-15-3-22 0Z';

/** The Punica mark: a round fruit with a small crown and a soft highlight. */
export default function Pomegranate({ size = 40, className = '', title }) {
  const id = useId();
  return (
    <svg className={className} width={size} height={size} viewBox="0 0 100 100"
      role={title ? 'img' : undefined} aria-label={title} aria-hidden={title ? undefined : true}>
      <defs>
        <radialGradient id={`${id}-skin`} cx="0.36" cy="0.34" r="0.78">
          <stop offset="0" stopColor="#F2607F" />
          <stop offset="0.55" stopColor="#C92C54" />
          <stop offset="1" stopColor="#8E1B39" />
        </radialGradient>
      </defs>
      <path className="pom__crown" d={CROWN} fill="#A62243" />
      <path d={FRUIT} fill={`url(#${id}-skin)`} />
      <ellipse cx="32" cy="42" rx="12" ry="7" transform="rotate(-38 32 42)" fill="#fff" opacity="0.38" />
      <circle cx="25" cy="55" r="2.6" fill="#fff" opacity="0.3" />
    </svg>
  );
}
