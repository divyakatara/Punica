import React, { useEffect, useRef } from 'react';
import { CROWN, FRUIT } from '../brand/Pomegranate.jsx';
import Seed from '../brand/Seed.jsx';

const LEAF = 'M0 0C10 -13 30 -15 44 -2 31 10 12 11 0 0Z';
const LEAVES = [[52, 52, -30], [88, 41, -112], [120, 52, 35], [150, 36, -55], [182, 40, 20], [66, 56, 70]];
// x%, y%, size, parallax depth, delay
const FLOATING = [[56, 12, 11, 14, 0], [66, 74, 8, 8, 1.3], [74, 22, 7, 20, 2.1], [97, 78, 10, 12, 0.7], [61, 48, 6, 6, 2.8]];

function Fruit({ x, y, scale }) {
  return (
    <g transform={`translate(${x} ${y}) scale(${scale}) translate(-50 -22)`}>
      <path d={FRUIT} fill="url(#hero-skin)" />
      <path d={CROWN} fill="#A62243" transform="rotate(180 50 58) translate(0 -3)" />
      <ellipse cx="32" cy="42" rx="12" ry="7" transform="rotate(-38 32 42)" fill="#fff" opacity="0.35" />
    </g>
  );
}

function Branch() {
  return (
    <svg className="hero__branch" viewBox="0 0 240 150" aria-hidden="true">
      <defs>
        <radialGradient id="hero-skin" cx="0.36" cy="0.34" r="0.78">
          <stop offset="0" stopColor="#F2607F" />
          <stop offset="0.55" stopColor="#C92C54" />
          <stop offset="1" stopColor="#8E1B39" />
        </radialGradient>
      </defs>
      <g fill="none" stroke="#8A6355" strokeLinecap="round">
        <path d="M244 22C196 34 160 56 112 50 84 46 62 52 36 66" strokeWidth="5" />
        <path d="M160 48C150 62 146 66 144 74M96 48C94 62 94 66 96 72M196 37C190 28 186 26 176 22" strokeWidth="2.6" />
      </g>
      {LEAVES.map(([x, y, turn], i) => (
        <path key={i} d={LEAF} transform={`translate(${x} ${y}) rotate(${turn})`}
          fill={i % 2 ? '#7FA97F' : '#5E8A5E'} opacity="0.85" />
      ))}
      <Fruit x={144} y={72} scale={0.7} />
      <Fruit x={96} y={70} scale={0.46} />
    </svg>
  );
}

/** Greeting with a pomegranate branch. On a desktop with a mouse the seeds drift against the pointer. */
export default function Hero({ eyebrow, title }) {
  const ref = useRef(null);

  useEffect(() => {
    const canDrift = window.matchMedia('(hover: hover) and (pointer: fine)').matches
      && !window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (!canDrift) return undefined;
    const move = (event) => {
      ref.current?.style.setProperty('--px', (event.clientX / window.innerWidth - 0.5).toFixed(3));
      ref.current?.style.setProperty('--py', (event.clientY / window.innerHeight - 0.5).toFixed(3));
    };
    window.addEventListener('mousemove', move, { passive: true });
    return () => window.removeEventListener('mousemove', move);
  }, []);

  return (
    <header className="hero" ref={ref}>
      <div className="hero__text">
        <p className="eyebrow">{eyebrow}</p>
        <h1>{title}</h1>
      </div>
      <Branch />
      {FLOATING.map(([x, y, size, depth, delay], i) => (
        <span key={i} className={x < 70 ? 'hero__drift hero__drift--wide' : 'hero__drift'} aria-hidden="true" style={{ left: `${x}%`, top: `${y}%`, '--depth': `${depth}px` }}>
          <span className="hero__float" style={{ animationDelay: `-${delay}s` }}><Seed size={size} /></span>
        </span>
      ))}
    </header>
  );
}
