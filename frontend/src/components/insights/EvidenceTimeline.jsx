import React from 'react';
import { formatDay } from '../../utils/dates.js';

function describe({ date, exposed, flare }) {
  const used = exposed === null ? 'not logged' : exposed ? 'exposed' : 'not exposed';
  const skin = flare === null ? 'skin not logged' : flare ? 'flare' : 'no flare';
  return `${formatDay(date)}: ${used}, ${skin}`;
}

/** One cell per day: a dot for exposure, a little pomegranate for a flare. */
export default function EvidenceTimeline({ days, subject }) {
  const exposed = days.filter((d) => d.exposed).length;
  const flares = days.filter((d) => d.flare).length;
  return (
    <figure className="timeline">
      <div className="timeline__days" role="img"
        aria-label={`Last ${days.length} days: ${exposed} with ${subject}, ${flares} flare days.`}>
        {days.map((day) => (
          <span key={day.date} className="timeline__day" title={describe(day)}>
            <i className={day.flare ? 'timeline__flare' : 'timeline__noflare'} />
            <b className={day.exposed === null ? 'timeline__unknown' : day.exposed ? 'timeline__on' : 'timeline__off'} />
          </span>
        ))}
      </div>
      <figcaption>
        <span><b className="timeline__on" /> exposed</span>
        <span><i className="timeline__flare" /> flare day</span>
        <span><b className="timeline__unknown" /> not logged</span>
      </figcaption>
    </figure>
  );
}
