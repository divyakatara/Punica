import React, { useState } from 'react';
import { api } from '../../api/client.js';
import Button from '../ui/Button.jsx';
import Input from '../ui/Input.jsx';

export const isBarcode = (value) => /^\d{8,14}$/.test(value);

export default function BarcodeField({ value, onChange, onPick }) {
  const [state, setState] = useState({ busy: false, result: null, error: '' });

  async function lookUp() {
    setState({ busy: true, result: null, error: '' });
    try {
      setState({ busy: false, result: await api.get(`/products/barcode/${value}`), error: '' });
    } catch (error) {
      setState({ busy: false, result: null, error: error.message });
    }
  }

  const { busy, result, error } = state;
  return (
    <div className="stack">
      <div className="row barcode-row">
        <Input label="Barcode number (optional)" inputMode="numeric" maxLength={14} value={value}
          hint="The 8 to 14 digits under the bars."
          error={value && value.length >= 8 && !isBarcode(value) ? 'Digits only.' : undefined}
          onChange={(e) => { onChange(e.target.value.replace(/\s/g, '')); setState({ busy: false, result: null, error: '' }); }} />
        <Button variant="secondary" size="small" loading={busy} disabled={!isBarcode(value)} onClick={lookUp}>
          Look up
        </Button>
      </div>
      <div aria-live="polite">
        {error && <p className="field__error">{error}</p>}
        {result?.status === 'found' && (
          <p className="conflict">
            Found: <strong>{[result.product.brand, result.product.name].filter(Boolean).join(' ')}</strong>{' '}
            <button type="button" className="link-button" onClick={() => onPick(result.product)}>Use this one</button>
          </p>
        )}
        {result?.status === 'not_found' && (
          <p className="muted">New barcode. We'll save it with this product so the next lookup finds it.</p>
        )}
        {result?.status === 'unavailable' && (
          <p className="muted">The barcode database isn't responding. Fill in the details and we'll keep the number.</p>
        )}
      </div>
    </div>
  );
}
