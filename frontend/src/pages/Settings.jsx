import React, { useState } from 'react';
import CityPicker from '../components/CityPicker.jsx';
import PageHeader from '../components/layout/PageHeader.jsx';
import Button from '../components/ui/Button.jsx';
import Card from '../components/ui/Card.jsx';
import { ChipGroup } from '../components/ui/Chips.jsx';
import Input from '../components/ui/Input.jsx';
import { useToast } from '../components/ui/Toast.jsx';
import { useAuth } from '../context/AuthContext.jsx';
import { ALLERGIES, CONCERNS, SKIN_TYPES } from '../data/options.js';

export default function Settings() {
  const { user, updateProfile } = useAuth();
  const notify = useToast();
  const [form, setForm] = useState({
    name: user.name ?? '', skin_type: user.skin_type, concerns: user.concerns, allergies: user.allergies,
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
    setSaving(true);
    await save({ ...form, name: form.name.trim() || null }, 'Profile saved ✓');
    setSaving(false);
  }

  return (
    <>
      <PageHeader eyebrow="Settings" title="Your profile">{user.email}</PageHeader>
      <div className="grid grid--2">
        <Card label="About your skin">
          <form className="stack" onSubmit={submit}>
            <Input label="Name" maxLength={80} value={form.name} onChange={(e) => set('name')(e.target.value)} />
            <ChipGroup label="Skin type" options={SKIN_TYPES} value={form.skin_type} onChange={set('skin_type')} />
            <ChipGroup label="Concerns" options={CONCERNS} multiple value={form.concerns} onChange={set('concerns')} />
            <ChipGroup label="Flag these on products" options={ALLERGIES} multiple value={form.allergies}
              onChange={set('allergies')} />
            <Button type="submit" loading={saving}>Save profile</Button>
          </form>
        </Card>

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
    </>
  );
}
