import React, { useEffect, useRef } from 'react';
import { addDays, formatDay, toISODate } from '../utils/dates.js';

/** The last two weeks, newest on the right. `marked` days get a dot. */
export default function DateStrip({ value, onChange, marked = new Set(), days = 14 }) {
  const today = toISODate();
  const strip = useRef(null);
  useEffect(() => {
    strip.current.scrollLeft = strip.current.scrollWidth;
  }, []);

  return (
    <div className="date-strip" ref={strip} role="group" aria-label="Choose a day">
      {Array.from({ length: days }, (_, i) => addDays(today, i - days + 1)).map((day) => (
        <button key={day} type="button" onClick={() => onChange(day)} aria-current={day === value ? 'date' : undefined}
          aria-label={`${formatDay(day)}${marked.has(day) ? ', logged' : ''}`}>
          <small>{day === today ? 'Today' : formatDay(day, { weekday: 'short' })}</small>
          <strong>{Number(day.slice(8))}</strong>
          <span className={marked.has(day) ? 'dot' : ''} />
        </button>
      ))}
    </div>
  );
}
