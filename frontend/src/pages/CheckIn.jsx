import React, { useState } from 'react';
import { api } from '../api/client.js';
import DateStrip from '../components/DateStrip.jsx';
import FaceMap from '../components/FaceMap.jsx';
import PageHeader from '../components/layout/PageHeader.jsx';
import SeedConfetti from '../components/SeedConfetti.jsx';
import Button from '../components/ui/Button.jsx';
import Card from '../components/ui/Card.jsx';
import { ChipGroup } from '../components/ui/Chips.jsx';
import { ErrorState, Skeleton } from '../components/ui/Feedback.jsx';
import Input from '../components/ui/Input.jsx';
import Slider from '../components/ui/Slider.jsx';
import { useToast } from '../components/ui/Toast.jsx';
import {
  CYCLE_PHASES, DIGESTION, ENVIRONMENT, FOOD_TAGS, LEVELS, MEALS, MOODS, SKIN_FACES,
} from '../data/options.js';
import { useAsync } from '../hooks/useAsync.js';
import { addDays, formatDay, toISODate } from '../utils/dates.js';

const EMPTY_FOOD = { breakfast: '', lunch: '', dinner: '', snacks: '', tags: [] };
const YES_NO = [{ value: 'yes', label: 'Yes' }, { value: 'no', label: 'No' }];
const SCALE = [1, 2, 3, 4, 5].map((n) => ({ value: n, label: String(n) }));
const toYesNo = (flag) => (flag === null || flag === undefined ? null : flag ? 'yes' : 'no');
const fromYesNo = (answer) => (answer === null ? null : answer === 'yes');

function toForm(log) {
  return {
    skin_score: log?.skin_score ?? null,
    irritation: log?.irritation ?? null,
    dryness: log?.dryness ?? null,
    oiliness: log?.oiliness ?? null,
    // Null until recorded. A count without a map (older data) is left untouched.
    breakouts: log && log.breakout_count !== null && (log.breakouts.length || log.breakout_count === 0)
      ? log.breakouts : null,
    mood: log?.mood ?? null,
    stress: log?.stress ?? null,
    sleep_hours: log?.sleep_hours ?? null,
    water_glasses: log?.water_glasses ?? null,
    exercise: toYesNo(log?.exercise),
    alcohol: toYesNo(log?.alcohol),
    cycle_phase: log?.cycle_phase ?? null,
    digestion: log?.digestion ?? null,
    food: { ...EMPTY_FOOD, ...log?.food },
    environment: log?.environment ?? null,
    notes: log?.notes ?? '',
  };
}

function toPayload(form, log, date) {
  const { breakouts, food, ...rest } = form;
  const hasFood = food.tags.length > 0 || MEALS.some((m) => food[m.value].trim());
  return {
    ...rest,
    local_date: date,
    breakout_count: breakouts === null ? log?.breakout_count ?? null : null,
    exercise: fromYesNo(form.exercise),
    alcohol: fromYesNo(form.alcohol),
    food: hasFood ? food : null,
    environment: form.environment ?? [], // an empty checklist means "none of these"
    notes: form.notes.trim() || null,
  };
}

function Droplets({ value, onChange }) {
  const count = value ?? 0;
  return (
    <div className="droplets" role="group" aria-label="Glasses of water">
      {Array.from({ length: 10 }, (_, i) => i + 1).map((n) => (
        <button key={n} type="button" className={n <= count ? 'full' : ''} aria-pressed={n === value}
          aria-label={`${n} glass${n > 1 ? 'es' : ''}`} onClick={() => onChange(n === value ? null : n)}>
          <svg viewBox="0 0 24 30" aria-hidden="true"><path d="M12 2C9 9 3 14 3 20a9 8.5 0 0 0 18 0c0-6-6-11-9-18Z" /></svg>
        </button>
      ))}
    </div>
  );
}

function CheckInForm({ date, log, onSaved }) {
  const [form, setForm] = useState(() => toForm(log));
  const [saving, setSaving] = useState(false);
  const [burst, setBurst] = useState(0);
  const notify = useToast();
  const set = (field) => (value) => setForm((f) => ({ ...f, [field]: value }));
  const setFood = (key, value) => setForm((f) => ({ ...f, food: { ...f.food, [key]: value } }));

  async function save(event) {
    event.preventDefault();
    setSaving(true);
    try {
      let saved = await api.put('/logs', toPayload(form, log, date));
      if (form.breakouts !== null) {
        saved = await api.put(`/logs/${date}/breakouts`, { breakouts: form.breakouts });
      }
      setBurst((n) => n + 1);
      notify('Check-in saved. One more seed 🌱');
      onSaved(saved);
    } catch (error) {
      notify(error.message, 'error');
    } finally {
      setSaving(false);
    }
  }

  return (
    <form className="stack" onSubmit={save}>
      <div className="grid grid--2">
        <div className="stack">
          <Card label="Your skin" title="How does it feel?">
            <div className="stack">
              <div className="faces" role="group" aria-label="Skin score">
                {SKIN_FACES.map((face) => (
                  <button key={face.value} type="button" aria-pressed={form.skin_score === face.value}
                    onClick={() => set('skin_score')(form.skin_score === face.value ? null : face.value)}>
                    <span aria-hidden="true">{face.emoji}</span>
                    <span>{face.label}</span>
                  </button>
                ))}
              </div>
              {[['irritation', 'Irritation'], ['dryness', 'Dryness'], ['oiliness', 'Oiliness']].map(([key, label]) => (
                <Slider key={key} label={label} value={form[key]} onChange={set(key)} format={(v) => LEVELS[v]} />
              ))}
            </div>
          </Card>

          <Card label="Breakout map" title="Where did they show up?">
            <p className="muted">Tap an area to cycle mild → moderate → severe.</p>
            <FaceMap value={form.breakouts} onChange={set('breakouts')} />
          </Card>
        </div>

        <div className="stack">
          <Card label="You" title="Mind and body">
            <div className="stack">
              <strong>Mood</strong>
              <ChipGroup label="Mood" options={MOODS} value={form.mood} onChange={set('mood')} multiple />
              <strong>Stress (1 calm – 5 frazzled)</strong>
              <ChipGroup label="Stress" options={SCALE} value={form.stress} onChange={set('stress')} />
              <Slider label="Sleep" value={form.sleep_hours} onChange={set('sleep_hours')} min={0} max={12} step={0.5}
                format={(v) => `${v} h`} />
              <strong>Water</strong>
              <Droplets value={form.water_glasses} onChange={set('water_glasses')} />
              <div className="row">
                <strong>Exercise</strong>
                <ChipGroup label="Exercise" options={YES_NO} value={form.exercise} onChange={set('exercise')} />
              </div>
              <div className="row">
                <strong>Alcohol</strong>
                <ChipGroup label="Alcohol" options={YES_NO} value={form.alcohol} onChange={set('alcohol')} />
              </div>
              <strong>Cycle</strong>
              <ChipGroup label="Cycle phase" options={CYCLE_PHASES} value={form.cycle_phase} onChange={set('cycle_phase')} />
            </div>
          </Card>

          <Card label="Food" title="What did you eat?">
            <div className="stack">
              {MEALS.map((meal) => (
                <Input key={meal.value} label={meal.label} value={form.food[meal.value]} maxLength={300}
                  onChange={(e) => setFood(meal.value, e.target.value)} />
              ))}
              <ChipGroup label="Food tags" options={FOOD_TAGS} value={form.food.tags} multiple
                onChange={(tags) => setFood('tags', tags ?? [])} />
              <strong>Digestion</strong>
              <ChipGroup label="Digestion" options={DIGESTION} value={form.digestion} onChange={set('digestion')} multiple />
            </div>
          </Card>

          <Card label="Around you" title="Anything unusual?">
            <div className="stack">
              <ChipGroup label="Environment" options={ENVIRONMENT} value={form.environment} onChange={set('environment')} multiple />
              <Input label="Notes" as="textarea" value={form.notes} maxLength={2000}
                onChange={(e) => set('notes')(e.target.value)} />
            </div>
          </Card>
        </div>
      </div>

      <div className="save-bar">
        <Button type="submit" block loading={saving}>
          {log?.checked_in_at ? 'Update' : 'Save'} check-in for {formatDay(date, { day: 'numeric', month: 'short' })}
        </Button>
      </div>
      {burst > 0 && <SeedConfetti key={burst} />}
    </form>
  );
}

export default function CheckIn() {
  const today = toISODate();
  const [date, setDate] = useState(today);
  const { data: logs, error, loading, reload, setData } = useAsync(
    () => api.get(`/logs?start=${addDays(today, -13)}&end=${today}`), [today]);

  const marked = new Set(logs?.filter((l) => l.checked_in_at).map((l) => l.local_date));
  const replace = (saved) => setData([...logs.filter((l) => l.local_date !== saved.local_date), saved]);

  return (
    <>
      <PageHeader eyebrow="Daily check-in" title={date === today ? 'How was today?' : formatDay(date)}>
        Fill in what you like — anything you skip is saved as “not logged”.
      </PageHeader>
      <DateStrip value={date} onChange={setDate} marked={marked} />
      {error && <ErrorState error={error} onRetry={reload} />}
      {loading && !logs && <Skeleton lines={6} />}
      {logs && <CheckInForm key={date} date={date} log={logs.find((l) => l.local_date === date)} onSaved={replace} />}
    </>
  );
}
