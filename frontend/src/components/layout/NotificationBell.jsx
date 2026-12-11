import React, { useCallback, useEffect, useRef, useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { api } from '../../api/client.js';
import { useAuth } from '../../context/AuthContext.jsx';
import { permission, showDueReminders, subscribePush } from '../../utils/notifications.js';
import { SeedShape } from '../brand/Seed.jsx';
import Icon from './Icon.jsx';

const CHECK_EVERY_MS = 60 * 60 * 1000;

export default function NotificationBell() {
  const { user } = useAuth();
  const { pathname } = useLocation();
  const [data, setData] = useState({ items: [], unread: 0 });
  const [open, setOpen] = useState(false);
  const [fresh, setFresh] = useState(new Set()); // unread when the panel was opened
  const root = useRef(null);
  const button = useRef(null);

  const load = useCallback(async () => {
    try {
      const next = await api.get('/reminders');
      setData(next);
      return next;
    } catch {
      return null; // the bell stays as it was; pages report their own errors
    }
  }, []);

  useEffect(() => { load(); setOpen(false); }, [load, pathname]);

  // While the app is open: keep the badge current and show anything newly due.
  useEffect(() => {
    if (!user.reminders_enabled || permission() !== 'granted') return undefined;
    subscribePush().catch(() => {});
    const check = () => { if (document.visibilityState === 'visible') { showDueReminders().catch(() => {}); load(); } };
    check();
    const timer = setInterval(check, CHECK_EVERY_MS);
    document.addEventListener('visibilitychange', check);
    return () => { clearInterval(timer); document.removeEventListener('visibilitychange', check); };
  }, [user.reminders_enabled, load]);

  useEffect(() => {
    if (!open) return undefined;
    const onKey = (e) => { if (e.key === 'Escape') { setOpen(false); button.current?.focus(); } };
    const onPointer = (e) => { if (!root.current?.contains(e.target)) setOpen(false); };
    document.addEventListener('keydown', onKey);
    document.addEventListener('pointerdown', onPointer);
    return () => { document.removeEventListener('keydown', onKey); document.removeEventListener('pointerdown', onPointer); };
  }, [open]);

  async function toggle() {
    if (open) return setOpen(false);
    setOpen(true);
    const latest = (await load()) ?? data;
    const unread = latest.items.filter((i) => !i.read).map((i) => i.key);
    setFresh(new Set(unread));
    if (!unread.length) return undefined;
    try {
      await api.post('/reminders/read', { keys: unread });
      setData((d) => ({ unread: 0, items: d.items.map((i) => ({ ...i, read: true })) }));
    } catch {
      // Left unread; they will be marked next time.
    }
    return undefined;
  }

  const { items, unread } = data;
  return (
    <div className="bell" ref={root}>
      <button ref={button} type="button" className="nav-icon-link bell__button" onClick={toggle}
        aria-expanded={open} aria-label={unread ? `Reminders, ${unread} unread` : 'Reminders'} title="Reminders">
        <Icon name="bell" />
        {unread > 0 && (
          <svg className="bell__badge" viewBox="-12 -14 24 28" aria-hidden="true">
            <g transform="scale(1.2)"><SeedShape /></g>
            <text y="7" textAnchor="middle">{unread > 9 ? '9+' : unread}</text>
          </svg>
        )}
      </button>
      {open && (
        <div className="bell__panel" role="region" aria-label="Reminders">
          <h2>Reminders</h2>
          {items.length === 0 && <p className="muted">All fresh. Nothing needs you right now 🌱</p>}
          <ul>
            {items.map((item) => (
              <li key={item.key} className={fresh.has(item.key) ? 'bell__item bell__item--new' : 'bell__item'}>
                <Link to="/shelf" onClick={() => setOpen(false)}>{item.message}</Link>
              </li>
            ))}
          </ul>
          {!user.reminders_enabled && (
            <p className="muted"><Link className="link-button" to="/settings">Turn on notifications</Link></p>
          )}
        </div>
      )}
    </div>
  );
}
