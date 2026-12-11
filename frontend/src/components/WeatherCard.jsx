import React from 'react';
import { api } from '../api/client.js';
import { useAsync } from '../hooks/useAsync.js';
import Button from './ui/Button.jsx';
import Card from './ui/Card.jsx';
import { Skeleton } from './ui/Feedback.jsx';

const round = (value, suffix = '') => (value === null ? '—' : `${Math.round(value)}${suffix}`);

/** Loads on its own so a slow weather service never holds up the dashboard. */
export default function WeatherCard() {
  const { data, error, reload } = useAsync(() => api.get('/weather/today'), []);
  const title = data?.city && data.status === 'ok' ? data.city : undefined;

  return (
    <Card label="Skin weather" title={title}>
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
              <div><dt>UV max</dt><dd>{round(data.uv_index)}</dd></div>
              <div><dt>Humidity</dt><dd>{round(data.humidity, '%')}</dd></div>
              <div><dt>High</dt><dd>{round(data.temperature_c, '°C')}</dd></div>
              <div><dt>Air (US AQI)</dt><dd>{round(data.us_aqi)}</dd></div>
            </dl>
            <ul className="tips">{data.tips.map((tip) => <li key={tip}>{tip}</li>)}</ul>
            <p className="muted readings__source">Data: Open-Meteo.com</p>
          </>
        )}
      </div>
    </Card>
  );
}
