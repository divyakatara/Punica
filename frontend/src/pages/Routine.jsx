import React, { useState } from 'react';
import { api } from '../api/client.js';
import SeedCount from '../components/brand/SeedCount.jsx';
import ConflictList from '../components/ConflictList.jsx';
import DateStrip from '../components/DateStrip.jsx';
import PageHeader from '../components/layout/PageHeader.jsx';
import Button from '../components/ui/Button.jsx';
import Card from '../components/ui/Card.jsx';
import { EmptyState, ErrorState, Skeleton } from '../components/ui/Feedback.jsx';
import { useToast } from '../components/ui/Toast.jsx';
import { CATEGORIES, labelFor } from '../data/options.js';
import { useAsync } from '../hooks/useAsync.js';
import { formatDay, toISODate } from '../utils/dates.js';
import { stepsForSlot } from '../utils/routine.js';

const SLOTS = [{ key: 'am', label: 'Morning', icon: '☀️' }, { key: 'pm', label: 'Evening', icon: '🌙' }];

function SlotCard({ slot, steps, used, disabled, onToggle }) {
  const done = steps.filter((s) => used.includes(s.product.id)).length;
  return (
    <Card label={`${slot.icon} ${slot.label}`} title={`${done} of ${steps.length} used`}>
      {steps.length > 0 && <SeedCount value={done} total={steps.length} size={14} />}
      <p className="muted">Listed thinnest to thickest — apply from the top down.</p>
      <div className="stack">
        {steps.map(({ product, is_patch_test: patch }) => (
          <button key={product.id} type="button" className="step" disabled={disabled}
            aria-pressed={used.includes(product.id)} onClick={() => onToggle(slot.key, product.id)}>
            <span className="step__tick" aria-hidden="true">{used.includes(product.id) ? '✓' : ''}</span>
            <span>
              <strong>{product.name}</strong>
              <small>
                {[labelFor(CATEGORIES, product.category), product.brand, patch && 'patch test'].filter(Boolean).join(' · ')}
              </small>
            </span>
          </button>
        ))}
      </div>
    </Card>
  );
}

export default function Routine() {
  const [date, setDate] = useState(toISODate);
  const [saving, setSaving] = useState(false);
  const notify = useToast();
  const shelf = useAsync(() => api.get('/shelf'), []);
  const shelfWarnings = useAsync(() => api.get('/routine/conflicts/shelf'), []);
  const routine = useAsync(() => api.get(`/routine/${date}`), [date]);

  const current = routine.data?.local_date === date ? routine.data : null;

  async function toggle(slot, productId) {
    const used = current[slot];
    const next = used.includes(productId) ? used.filter((id) => id !== productId) : [...used, productId];
    const body = { am: current.am, pm: current.pm, [slot]: next };
    routine.setData({ ...current, ...body });
    setSaving(true);
    try {
      routine.setData(await api.put(`/routine/${date}`, body));
    } catch (error) {
      notify(error.message, 'error');
      routine.reload();
    } finally {
      setSaving(false);
    }
  }

  const error = shelf.error || routine.error;
  const active = shelf.data?.filter((entry) => entry.status === 'active') ?? [];

  return (
    <>
      <PageHeader eyebrow="Routine" title={date === toISODate() ? "Today's ritual" : formatDay(date)}>
        Tap each product as you use it.
      </PageHeader>
      <DateStrip value={date} onChange={setDate} />
      {error && <ErrorState error={error} onRetry={() => { shelf.reload(); routine.reload(); }} />}
      {!error && (!shelf.data || !current) && <Skeleton lines={5} />}
      {!error && shelf.data && current && (
        active.length === 0 ? (
          <Card>
            <EmptyState icon="🫙" title="Your shelf is empty">
              Add the products you use and they will appear here for morning and evening.
            </EmptyState>
            <p style={{ textAlign: 'center' }}><Button to="/shelf">Add products</Button></p>
          </Card>
        ) : (
          <>
            {current.conflicts.length > 0 && (
              <Card label="Gentle heads-up" aria-live="polite">
                <ConflictList conflicts={current.conflicts} />
              </Card>
            )}
            <div className="grid grid--2">
              {SLOTS.map((slot) => (
                <SlotCard key={slot.key} slot={slot} steps={stepsForSlot(shelf.data, slot.key)}
                  used={current[slot.key]} disabled={saving} onToggle={toggle} />
              ))}
            </div>
            {shelfWarnings.data?.length > 0 && (
              <details className="card">
                <summary><strong>Pairs on your shelf to keep apart ({shelfWarnings.data.length})</strong></summary>
                <ConflictList conflicts={shelfWarnings.data} />
              </details>
            )}
          </>
        )
      )}
    </>
  );
}
