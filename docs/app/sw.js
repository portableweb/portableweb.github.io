// The PortableWeb browser web app was retired on 2026-12-11 (/app/ now leads to
// /viewers/). This last version of its service worker removes the old caches,
// unregisters itself and reloads open windows, so installed copies don't keep
// serving the old app.
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', event => {
  event.waitUntil((async () => {
    const keys = await caches.keys();
    await Promise.all(keys.filter(k => k.startsWith('portableweb-')).map(k => caches.delete(k)));
    await self.registration.unregister();
    const clients = await self.clients.matchAll({ type: 'window' });
    clients.forEach(c => c.navigate('/viewers/'));
  })());
});
