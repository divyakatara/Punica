import React, { useEffect, useRef, useState } from 'react';
import { api } from '../../api/client.js';
import Button from '../ui/Button.jsx';
import { Skeleton } from '../ui/Feedback.jsx';

const DEBOUNCE_MS = 250;
const IDLE = { loading: false, response: null, error: '', wide: false };

/* Typing searches Punica's own catalog. Open Beauty Facts is only asked on a real search,
   because their service does not allow search-as-you-type. */
export default function SearchTab({ onPick, onTypeInstead }) {
  const [query, setQuery] = useState('');
  const [state, setState] = useState(IDLE);
  const latest = useRef(0);
  const timer = useRef(null);

  async function search(term, wide) {
    const ticket = ++latest.current;
    setState((s) => ({ ...s, loading: wide, error: '', wide }));
    try {
      const response = await api.get(`/products/search?q=${encodeURIComponent(term)}${wide ? '' : '&local_only=true'}`);
      if (ticket === latest.current) setState({ loading: false, response, error: '', wide });
    } catch (error) {
      if (ticket === latest.current) setState({ loading: false, response: null, error: error.message, wide });
    }
  }

  useEffect(() => () => clearTimeout(timer.current), []);

  function type(event) {
    const { value } = event.target;
    setQuery(value);
    clearTimeout(timer.current);
    latest.current += 1; // anything still in flight is out of date
    const term = value.trim();
    if (term.length < 2) setState(IDLE);
    else timer.current = setTimeout(() => search(term, false), DEBOUNCE_MS);
  }

  function submit(event) {
    event.preventDefault();
    clearTimeout(timer.current);
    if (query.trim().length >= 2) search(query.trim(), true);
  }

  const { loading, response, error, wide } = state;
  return (
    <div className="stack">
      <form className="row" onSubmit={submit} role="search">
        <input className="text-input search-input" type="search" aria-label="Product or brand name"
          placeholder="Product or brand…" autoComplete="off" value={query} onChange={type} />
        <Button type="submit" size="small" loading={loading}>Search</Button>
      </form>
      <p className="muted">Matches from Punica show as you type. Press Search to look in Open Beauty Facts too.</p>
      {loading && <Skeleton lines={4} label="Searching" />}
      {error && <p className="field__error" role="alert">{error}</p>}
      {response?.message && <p className="conflict">{response.message}</p>}
      <p className="visually-hidden" aria-live="polite">{response ? `${response.results.length} results` : ''}</p>
      {response && !loading && response.results.length === 0 && (
        <p className="muted">
          {wide ? 'Nothing found. ' : 'No match in Punica yet. Press Search, or '}
          <button type="button" className="link-button" onClick={() => onTypeInstead({ name: query })}>type it in</button>
        </p>
      )}
      <ul className="results">
        {response?.results.map((product) => (
          <li key={product.id}>
            <span>
              <strong>{product.name}</strong>
              <small>{product.brand}</small>
              {!product.has_ingredients && <span className="badge badge--gold">Ingredients not added yet</span>}
              {product.community && (
                <small className="community-note">Added by the Punica community — check against your label</small>
              )}
              {product.source === 'openbeautyfacts' && <small>From Open Beauty Facts</small>}
            </span>
            <Button variant="secondary" size="small" onClick={() => onPick(product)}
              aria-label={`Choose ${product.brand ?? ''} ${product.name}`}>Choose</Button>
          </li>
        ))}
      </ul>
    </div>
  );
}
