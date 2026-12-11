import React, { useState } from 'react';
import { api } from '../api/client.js';
import { useAuth } from '../context/AuthContext.jsx';
import { notificationsSupported, permission, subscribePush, unsubscribeBrowser } from '../utils/notifications.js';
import Card from './ui/Card.jsx';
import { useToast } from './ui/Toast.jsx';

/* Permission is only ever requested from this switch, never on page load. */
export default function ReminderSettings() {
  const { user, updateProfile } = useAuth();
  const notify = useToast();
  const [busy, setBusy] = useState(false);
  const [allowed, setAllowed] = useState(permission);
  const on = user.reminders_enabled && allowed === 'granted';

  async function turnOn() {
    const answer = await Notification.requestPermission();
    setAllowed(answer);
    if (answer !== 'granted') return;
    await updateProfile({ reminders_enabled: true });
    const closedToo = await subscribePush().catch(() => false);
    notify(closedToo ? 'Reminders on 🔔' : 'Reminders on while Punica is open 🔔');
  }

  async function turnOff() {
    await updateProfile({ reminders_enabled: false });
    const endpoint = await unsubscribeBrowser().catch(() => null);
    if (endpoint) await api.post('/push/unsubscribe', { endpoint });
    notify('Reminders off');
  }

  async function toggle() {
    setBusy(true);
    try {
      await (on ? turnOff() : turnOn());
    } catch (error) {
      notify(error.message, 'error');
    } finally {
      setBusy(false);
    }
  }

  return (
    <Card label="Reminders">
      <div className="stack">
        <label className="switch">
          <span>Remind me before products expire 🔔</span>
          <input type="checkbox" role="switch" checked={on} onChange={toggle}
            disabled={busy || !notificationsSupported() || allowed === 'denied'} />
        </label>
        <p className="muted">
          At most one notice per product at 30 days, 7 days and expiry. The bell at the top lists them either way.
        </p>
        {!notificationsSupported() && <p className="muted">This browser can't show notifications.</p>}
        {allowed === 'denied' && (
          <p className="conflict">
            Notifications are blocked for this site. Allow them in your browser's site settings, then come back.
          </p>
        )}
      </div>
    </Card>
  );
}
