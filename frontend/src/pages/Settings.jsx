import React, { useState } from 'react';
import CityPicker from '../components/CityPicker.jsx';
import PageHeader from '../components/layout/PageHeader.jsx';
import ReminderSettings from '../components/ReminderSettings.jsx';
import Button from '../components/ui/Button.jsx';
import Card from '../components/ui/Card.jsx';
import ChoicePicker from '../components/ui/ChoicePicker.jsx';
import Input from '../components/ui/Input.jsx';
import { useToast } from '../components/ui/Toast.jsx';
import { useAuth } from '../context/AuthContext.jsx';
import { ALLERGIES, CONCERNS, SKIN_TYPES } from '../data/options.js';
import { properName } from '../utils/text.js';

function Choices({ title, ...picker }) {
  return (
    <div className="stack">
      <h3 className="choices__title">{title}</h3>
      <ChoicePicker label={title} {...picker} />
    </div>
  );
}

export default function Settings() {
  const { user, updateProfile } = useAuth();
  const notify = useToast();
  const [form, setForm] = useState({
    name: user.name ?? '', skin_types: user.skin_types, concerns: user.concerns, allergies: user.allergies,
  });
  const [saving, setSaving] = useState(false);
  const set = (key) => (value) => setForm((f) => ({ ...f, [key]: value }));

  async function save(changes, message) {
    try {
      await updateProfile(changes);
      notify(message);
    } catch (error) {
      notify(error.message, 'error');
    }
  }

  async function submit(event) {
    event.preventDefault();
    if (!form.skin_types.length) return notify('Pick at least one skin type, or "Not sure".', 'error');
    setSaving(true);
    await save({ ...form, name: form.name.trim() ? properName(form.name) : null }, 'Profile saved ✓');
    setSaving(false);
  }

  return (
    <>
      <PageHeader eyebrow="Settings" title="Your profile">{user.email}</PageHeader>
      <div className="grid grid--2">
        <Card label="About your skin">
          <form className="stack" onSubmit={submit}>
            <Input label="Name" maxLength={80} value={form.name} onChange={(e) => set('name')(e.target.value)} />
            <Choices title="Skin type" options={SKIN_TYPES} value={form.skin_types} onChange={set('skin_types')}
              exclusive="not_sure" />
            <Choices title="Concerns" options={CONCERNS} value={form.concerns} onChange={set('concerns')} allowOther />
            <Choices title="Skin dislikes (flagged on products)" options={ALLERGIES} value={form.allergies}
              onChange={set('allergies')} exclusive="none" allowOther />
            <Button type="submit" loading={saving}>Save profile</Button>
          </form>
        </Card>

        <div className="stack">
          <ReminderSettings />
          <Card label="Skin weather" title={user.city || 'No city yet'}>
            <div className="stack">
              <p className="muted">
                Only the city you choose is used, to look up UV, humidity and air quality. Punica never asks for
                your device location.
              </p>
              <CityPicker onPick={(p) => save({ city: p.name, lat: p.lat, lon: p.lon }, `Weather set to ${p.name}`)} />
              {user.city && (
                <Button variant="ghost" size="small"
                  onClick={() => save({ city: null, lat: null, lon: null }, 'City removed')}>
                  Remove city
                </Button>
              )}
            </div>
          </Card>
        </div>
      </div>
    </>
  );
}
