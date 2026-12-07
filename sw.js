const SHELL_CACHE = 'forma-shell-v112';
const PRIVATE_CACHE = 'forma-private-exercises-v1';

self.addEventListener('install', event => {
  event.waitUntil(caches.open(SHELL_CACHE)
    .then(cache => cache.addAll(['./', './manifest.webmanifest?v=4', './icon.svg', './icon-192.png', './icon-512.png']))
    .then(() => self.skipWaiting()));
});

self.addEventListener('activate', event => {
  event.waitUntil(caches.keys()
    .then(keys => Promise.all(keys.filter(key => key.startsWith('forma-shell-') && key !== SHELL_CACHE).map(key => caches.delete(key))))
    .then(() => self.clients.claim()));
});

self.addEventListener('fetch', event => {
  const request = event.request;
  const url = new URL(request.url);
  if (request.method !== 'GET' || url.origin !== self.location.origin) return;
  if (url.pathname.startsWith('/api/catalog/image/')) {
    event.respondWith(fetch(request).then(async response => {
      if (response.status < 500) return response;
      const cache = await caches.open(PRIVATE_CACHE);
      return (await cache.match(request)) || response;
    }).catch(async () => {
      const cache = await caches.open(PRIVATE_CACHE);
      return (await cache.match(request)) || new Response('Offline image unavailable', { status: 503 });
    }));
    return;
  }
  if (url.pathname.startsWith('/api/') || url.pathname === '/health') return;
  if (request.mode === 'navigate') {
    event.respondWith(navigate(request));
    return;
  }
  event.respondWith(fetch(request).catch(async () => (await caches.match(request)) || Response.error()));
});

async function navigate(request) {
  const cache = await caches.open(SHELL_CACHE).catch(() => null);
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 4500);
  try {
    const response = await fetch(request, { cache: 'no-store', signal: controller.signal });
    if (response.status >= 500) return (await cache?.match('./')) || response;
    const url = new URL(request.url);
    if (response.ok && url.pathname === new URL(self.registration.scope).pathname) {
      try {
        await cache?.put('./', response.clone());
      } catch (_) {
        // The current navigation can finish without a new cache entry.
      }
    }
    return response;
  } catch (_) {
    return (await cache?.match('./')) || Response.error();
  } finally {
    clearTimeout(timeout);
  }
}
