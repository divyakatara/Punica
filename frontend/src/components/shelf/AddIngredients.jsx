import React, { useState } from 'react';
import { api } from '../../api/client.js';
import Button from '../ui/Button.jsx';
import { Skeleton } from '../ui/Feedback.jsx';
import Input from '../ui/Input.jsx';

/* Fills in a product that has no ingredient list yet, by label photo or typing. */
export default function AddIngredients({ product, onSaved, children }) {
  const [text, setText] = useState('');
  const [scan, setScan] = useState(null);
  const [busy, setBusy] = useState('');
  const [error, setError] = useState('');

  async function run(kind, action) {
    setBusy(kind);
    setError('');
    try {
      await action();
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy('');
    }
  }

  function photo(event) {
    const [file] = event.target.files;
    event.target.value = '';
    if (!file) return;
    run('scan', async () => {
      const form = new FormData();
      form.append('image', file);
      const result = await api.post('/products/label-scan', form);
      setScan(result);
      setText(result.extracted_text);
    });
  }

  function save(event) {
    event.preventDefault();
    run('save', async () => onSaved(await api.post(`/products/${product.id}/ingredients`,
      { ingredients_text: text, source: scan ? 'label_scan' : 'manual' })));
  }

  return (
    <form className="stack" onSubmit={save}>
      <p className="conflict">
        Ingredients not added yet — scan the label or type them in (takes 30 seconds) to unlock checks for everyone.
      </p>
      <Input label="Scan the label (photo is not kept)" type="file" accept="image/jpeg,image/png,image/webp"
        onChange={photo} disabled={Boolean(busy)} />
      {busy === 'scan' && <Skeleton lines={3} label="Reading the label" />}
      {scan?.is_sample && (
        <p className="conflict conflict--high" role="alert">
          <strong>Sample text, not your label.</strong> No AI provider is set up, so replace it with what is printed on
          your product.
        </p>
      )}
      <Input label="Or type them in" as="textarea" rows={4} maxLength={6000} value={text}
        onChange={(e) => setText(e.target.value)} hint="As printed, separated by commas. Shared with everyone on Punica." />
      {error && <p className="field__error" role="alert">{error}</p>}
      <div className="row">
        <Button type="submit" loading={busy === 'save'} disabled={text.trim().length < 3}>Save ingredients</Button>
        {children}
      </div>
    </form>
  );
}
