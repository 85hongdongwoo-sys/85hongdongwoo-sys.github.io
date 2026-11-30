// Arttrip Studio app: network first; a small offline notice when there is no connection.
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', (e) => e.waitUntil(self.clients.claim()));
self.addEventListener('fetch', (e) => {
  if (e.request.mode !== 'navigate') return;
  e.respondWith(fetch(e.request).catch(() => new Response('<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Arttrip Studio</title><body style="font:16px system-ui;padding:40px;text-align:center;color:#1d1d1f;background:#fbfaf7"><h1 style="font-size:22px">Arttrip Studio</h1><p>No internet connection. Please try again.<br>인터넷 연결을 확인해 주세요.</p></body>', { headers: { 'content-type': 'text/html; charset=utf-8' } })));
});
