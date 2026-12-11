import React, { useState } from 'react';
import { api } from '../../api/client.js';
import { PAO_MONTHS } from '../../data/options.js';
import { toISODate } from '../../utils/dates.js';
import { expiryLabel, patchTestLabel } from '../../utils/shelf.js';
import Button from '../ui/Button.jsx';
import { ChipGroup } from '../ui/Chips.jsx';
import Input from '../ui/Input.jsx';
import Modal from '../ui/Modal.jsx';
import { useToast } from '../ui/Toast.jsx';
import AddIngredients from './AddIngredients.jsx';
import IngredientList from './IngredientList.jsx';
import { CommunityNote, SuggestCorrection } from './ProductNotes.jsx';

const STATUSES = [
  { value: 'active', label: 'In use' }, { value: 'paused', label: 'Paused' }, { value: 'finished', label: 'Finished' },
];

export default function ProductSheet({ entry, onClose, onChange, onRemove }) {
  const notify = useToast();
  const [confirming, setConfirming] = useState(false);
  if (!entry) return null;
  const { product } = entry;
  const patch = patchTestLabel(entry);

  async function update(changes) {
    try {
      onChange(await api.patch(`/shelf/${entry.id}`, changes));
    } catch (error) {
      notify(error.message, 'error');
    }
  }

  async function remove() {
    try {
      await api.delete(`/shelf/${entry.id}`);
      notify('Removed from your shelf. Past logs are kept.');
      onRemove(entry.id);
    } catch (error) {
      notify(error.message, 'error');
    }
  }

  return (
    <Modal open title={product.name} onClose={onClose}>
      {product.brand && <p className="muted">{product.brand}</p>}

      <ChipGroup label="Status" options={STATUSES} value={entry.status}
        onChange={(status) => status && update({ status })} />

      <div className="grid grid--2">
        <Input label="Opened on" type="date" max={toISODate()} value={entry.opened_on ?? ''}
          onChange={(e) => update({ opened_on: e.target.value || null })} />
        <Input label="Good for (after opening)" as="select" value={entry.expiry_months ?? ''}
          onChange={(e) => update({ expiry_months: e.target.value ? Number(e.target.value) : null })}>
          <option value="">Not set</option>
          {PAO_MONTHS.map((m) => <option key={m} value={m}>{m} months</option>)}
        </Input>
      </div>
      <p className="muted">{expiryLabel(entry)}</p>

      <div className="row">
        {patch && <span className="badge badge--gold">{patch}</span>}
        <Button variant="secondary" size="small" onClick={() => update({ is_patch_test: !entry.is_patch_test })}>
          {entry.is_patch_test ? 'End patch test' : 'Start a 7-day patch test'}
        </Button>
      </div>
      {entry.is_patch_test && (
        <p className="muted">Dab a little on one small area (behind the ear or inner arm) daily and note any reaction.</p>
      )}

      <h3>Ingredients</h3>
      <CommunityNote product={product} />
      {product.has_ingredients ? (
        <>
          <IngredientList ingredients={product.ingredients} />
          <SuggestCorrection key={product.id} product={product} />
        </>
      ) : (
        <AddIngredients key={product.id} product={product} onSaved={(saved) => onChange({ ...entry, product: saved })} />
      )}

      {confirming ? (
        <div className="row">
          <span>Remove from shelf?</span>
          <Button size="small" onClick={remove}>Yes, remove</Button>
          <Button variant="ghost" size="small" onClick={() => setConfirming(false)}>Keep</Button>
        </div>
      ) : (
        <Button variant="ghost" size="small" onClick={() => setConfirming(true)}>Remove from shelf</Button>
      )}
    </Modal>
  );
}
