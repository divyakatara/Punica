/* Punica's service worker: shows reminders. It deliberately caches nothing. */
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', (event) => event.waitUntil(self.clients.claim()));

self.addEventListener('push', (event) => {
  let data = {};
  try {
    data = event.data.json();
  } catch {
    // A push without readable data still shows something, as browsers require.
  }
  event.waitUntil(self.registration.showNotification(data.title || 'Punica', {
    body: data.body || 'Something on your shelf needs a look.',
    tag: data.tag,
    icon: '/icons/icon-192.png',
    data: { url: data.url || '/shelf' },
  }));
});

self.addEventListener('notificationclick', (event) => {
  event.notification.close();
  const target = new URL(event.notification.data?.url || '/shelf', self.location.origin);
  if (target.origin !== self.location.origin) return;
  event.waitUntil((async () => {
    const [open] = await self.clients.matchAll({ type: 'window' });
    if (!open) return self.clients.openWindow(target.href);
    await open.focus();
    return open.navigate(target.href);
  })());
});
