import React, { useId } from 'react';

/** Range input that shows "Not logged" until the user sets it. */
export default function Slider({ label, value, onChange, min = 0, max = 3, step = 1, format = String }) {
  const id = useId();
  const isSet = value !== null && value !== undefined;
  return (
    <div className="slider">
      <div className="slider__head">
        <label htmlFor={id}>{label}</label>
        <span>
          {isSet ? format(value) : 'Not logged'}
          {isSet && (
            <button type="button" className="link-button" onClick={() => onChange(null)} aria-label={`Clear ${label}`}>
              clear
            </button>
          )}
        </span>
      </div>
      <input
        id={id}
        type="range"
        min={min}
        max={max}
        step={step}
        value={isSet ? value : min}
        className={isSet ? '' : 'slider--unset'}
        aria-valuetext={isSet ? format(value) : 'Not logged'}
        onChange={(e) => onChange(Number(e.target.value))}
        onClick={(e) => !isSet && onChange(Number(e.currentTarget.value))}
      />
    </div>
  );
}
