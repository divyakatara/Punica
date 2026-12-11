import React, { useState } from 'react';
import { api } from '../../api/client.js';
import Button from '../ui/Button.jsx';
import Input from '../ui/Input.jsx';
import { useToast } from '../ui/Toast.jsx';

export function CommunityNote({ product }) {
  if (!product.community) return null;
  return <p className="community-note">Added by the Punica community — check against your label</p>;
}

/* Lets a user propose a better list. Suggestions are stored for review; nothing changes straight away. */
export function SuggestCorrection({ product }) {
  const notify = useToast();
  const [text, setText] = useState(null); // null while closed
  const [busy, setBusy] = useState(false);

  if (text === null) {
    return (
      <p className="muted">
        <button type="button" className="link-button"
          onClick={() => setText(product.ingredients.map((i) => i.display_name).join(', '))}>
          Ingredient list wrong? Suggest a correction
        </button>
      </p>
    );
  }

  async function send(event) {
    event.preventDefault();
    setBusy(true);
    try {
      await api.post(`/products/${product.id}/suggestions`, { ingredients_text: text });
      notify('Thank you. We saved your suggestion.');
      setText(null);
    } catch (error) {
      notify(error.message, 'error');
    } finally {
      setBusy(false);
    }
  }

  return (
    <form className="stack" onSubmit={send}>
      <Input label="What your label says" as="textarea" rows={4} maxLength={6000} value={text}
        onChange={(e) => setText(e.target.value)} />
      <div className="row">
        <Button type="submit" size="small" loading={busy} disabled={text.trim().length < 3}>Send suggestion</Button>
        <Button variant="ghost" size="small" onClick={() => setText(null)}>Cancel</Button>
      </div>
    </form>
  );
}
