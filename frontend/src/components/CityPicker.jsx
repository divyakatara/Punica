import React, { useState } from 'react';
import { api } from '../api/client.js';
import Button from './ui/Button.jsx';

/** Search for a city and hand back its name and coordinates. */
export default function CityPicker({ onPick }) {
  const [query, setQuery] = useState('');
  const [state, setState] = useState({ loading: false, places: null, error: '' });

  async function search(event) {
    event.preventDefault();
    if (query.trim().length < 2) return;
    setState({ loading: true, places: null, error: '' });
    try {
      const places = await api.get(`/weather/places?q=${encodeURIComponent(query.trim())}`);
      setState({ loading: false, places, error: '' });
    } catch (error) {
      setState({ loading: false, places: null, error: error.message });
    }
  }

  async function pick(place) {
    await onPick(place);
    setState({ loading: false, places: null, error: '' });
    setQuery('');
  }

  const { loading, places, error } = state;
  return (
    <div className="stack">
      <form className="row" onSubmit={search}>
        <input className="text-input city-input" aria-label="City name" placeholder="Search your city…"
          value={query} onChange={(e) => setQuery(e.target.value)} />
        <Button type="submit" size="small" loading={loading}>Search</Button>
      </form>
      {error && <p className="field__error" role="alert">{error}</p>}
      {places?.length === 0 && <p className="muted">No city found by that name.</p>}
      {places?.length > 0 && (
        <ul className="places">
          {places.map((place) => (
            <li key={`${place.lat},${place.lon}`}>
              <button type="button" onClick={() => pick(place)}>
                <strong>{place.name}</strong>
                <small>{[place.region, place.country].filter(Boolean).join(', ')}</small>
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
