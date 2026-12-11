/* Browser notifications. Push (app closed) when the server is set up for it, otherwise only while open. */
import { api } from '../api/client.js';

const PUSH_TIMEOUT_MS = 8000;

export const notificationsSupported = () => 'Notification' in window && 'serviceWorker' in navigator;
export const permission = () => (notificationsSupported() ? Notification.permission : 'unsupported');

async function worker() {
  await navigator.serviceWorker.register('/sw.js');
  return navigator.serviceWorker.ready;
}

function keyBytes(base64url) {
  const base64 = base64url.replace(/-/g, '+').replace(/_/g, '/').padEnd(Math.ceil(base64url.length / 4) * 4, '=');
  return Uint8Array.from(atob(base64), (c) => c.charCodeAt(0));
}

const withTimeout = (promise) => Promise.race([
  promise, new Promise((_, reject) => setTimeout(() => reject(new Error('timeout')), PUSH_TIMEOUT_MS)),
]);

/** Returns true if reminders can now arrive with the app closed. */
export async function subscribePush() {
  if (!('PushManager' in window)) return false;
  const { enabled, public_key: publicKey } = await api.get('/push/key');
  if (!enabled) return false;
  const registration = await worker();
  const subscription = await registration.pushManager.getSubscription()
    ?? await withTimeout(registration.pushManager.subscribe({
      userVisibleOnly: true, applicationServerKey: keyBytes(publicKey),
    }));
  const { endpoint, keys } = subscription.toJSON();
  await api.post('/push/subscriptions', { endpoint, keys });
  return true;
}

/** Stop push to this browser. Returns the old endpoint, if there was one. */
export async function unsubscribeBrowser() {
  if (!notificationsSupported()) return null;
  const registration = await navigator.serviceWorker.getRegistration();
  const subscription = await registration?.pushManager?.getSubscription();
  if (!subscription) return null;
  await subscription.unsubscribe();
  return subscription.endpoint;
}

/** Show any expiry notices not yet shown anywhere. The server hands each one out only once. */
export async function showDueReminders() {
  if (permission() !== 'granted') return;
  const registration = await worker();
  const due = await api.post('/reminders/claim');
  await Promise.all(due.map((reminder) => registration.showNotification('Punica', {
    body: reminder.message, tag: reminder.key, icon: '/icons/icon-192.png', data: { url: '/shelf' },
  })));
}
