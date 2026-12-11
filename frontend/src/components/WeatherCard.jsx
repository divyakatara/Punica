import React from 'react';
import { api } from '../api/client.js';
import { useAsync } from '../hooks/useAsync.js';
import Button from './ui/Button.jsx';
import Card from './ui/Card.jsx';
import { Skeleton } from './ui/Feedback.jsx';

const round = (value, suffix = '') => (value === null ? '—' : `${Math.round(value)}${suffix}`);

// Upper bound of each band, its colour and its name. UV: WHO. Air: US EPA AQI.
const UV = {
  max: 12,
  bands: [[2, '#6BA368', 'Low'], [5, '#E8C547', 'Moderate'], [7, '#EF8F3C', 'High'], [10, '#D64545', 'Very high'],
    [Infinity, '#8B5FBF', 'Extreme']],
};
const AQI = {
  max: 300,
  bands: [[50, '#6BA368', 'Good'], [100, '#E8C547', 'Moderate'], [150, '#EF8F3C', 'Poor for sensitive skin'],
    [200, '#D64545', 'Unhealthy'], [Infinity, '#8B5FBF', 'Very unhealthy']],
};

/** The bar shows every band; the dot shows where today sits. The word carries it without colour. */
function Scale({ value, scale }) {
  if (value === null) return null;
  const rounded = Math.round(value);
  const [, , name] = scale.bands.find(([upTo]) => rounded <= upTo);
  let from = 0;
  const stops = scale.bands.map(([upTo, colour]) => {
    const to = Math.min(upTo, scale.max);
    const stop = `${colour} ${(from / scale.max) * 100}% ${(to / scale.max) * 100}%`;
    from = to;
    return stop;
  });
  return (
    <dd className="scale">
      <span className="scale__bar" style={{ background: `linear-gradient(90deg, ${stops.join(', ')})` }} aria-hidden="true">
        <span className="scale__dot" style={{ left: `${Math.min(rounded / scale.max, 1) * 100}%` }} />
      </span>
      <small>{name}</small>
    </dd>
  );
}

function Reading({ icon, label, value, scale, raw }) {
  return (
    <div>
      <dt><span aria-hidden="true">{icon}</span> {label}</dt>
      <dd>{value}</dd>
      {scale && <Scale value={raw} scale={scale} />}
    </div>
  );
}

/** Loads on its own so a slow weather service never holds up the dashboard. */
export default function WeatherCard(props) {
  const { data, error, reload } = useAsync(() => api.get('/weather/today'), []);
  const title = data?.city && data.status === 'ok' ? data.city : undefined;

  return (
    <Card label="Skin weather" title={title} {...props}>
      <div className="stack">
        {!data && !error && <Skeleton lines={3} label="Loading weather" />}
        {(error || data?.status === 'unavailable') && (
          <>
            <p className="muted">The weather service isn't answering right now.</p>
            <Button variant="ghost" size="small" onClick={reload}>Try again</Button>
          </>
        )}
        {data?.status === 'no_location' && (
          <>
            <p className="muted">Add your city for UV, humidity and air quality, with a tip or two.</p>
            <Button variant="secondary" to="/settings">Add my city</Button>
          </>
        )}
        {data?.status === 'ok' && (
          <>
            <dl className="readings">
              <Reading icon="☀️" label="UV max" value={round(data.uv_index)} raw={data.uv_index} scale={UV} />
              <Reading icon="💧" label="Humidity" value={round(data.humidity, '%')} />
              <Reading icon="🌡️" label="High" value={round(data.temperature_c, '°C')} />
              <Reading icon="🌫️" label="Air (US AQI)" value={round(data.us_aqi)} raw={data.us_aqi} scale={AQI} />
            </dl>
            <ul className="tips">{data.tips.map((tip) => <li key={tip}>{tip}</li>)}</ul>
            <p className="muted readings__source">Data: Open-Meteo.com</p>
          </>
        )}
      </div>
    </Card>
  );
}
