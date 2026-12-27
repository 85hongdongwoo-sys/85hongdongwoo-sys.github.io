/* 홍라이프 도구 앱 설치용 서비스 워커 — 캐시하지 않고 항상 네트워크로 (오프라인 기능 없음, 조명판 한 페이지만 예외) */
self.addEventListener('install', function () { self.skipWaiting(); });
self.addEventListener('activate', function (e) { e.waitUntil(self.clients.claim()); });
/* 예외: 휴대폰 조명판(/design/screen-light.html)만 인터넷 없이도 켜지게 — 받을 때마다 저장해 두고, 연결이 없으면 저장본을 보여 줌 (2026-12-27) */
var LIGHT = '/design/screen-light.html', LC = 'hl-light-v1';
function isLight(req) {
  try {
    var u = new URL(req.url);
    if (u.origin !== self.location.origin || req.method !== 'GET') return false;
    if (req.mode === 'navigate') return u.pathname === LIGHT;
    return (req.referrer || '').indexOf(LIGHT) >= 0 && /^(style|script|font|image|manifest)$/.test(req.destination);
  } catch (x) { return false; }
}
self.addEventListener('fetch', function (e) {
  if (isLight(e.request)) {
    var key = e.request.mode === 'navigate' ? new Request(LIGHT) : e.request;
    e.respondWith(fetch(e.request).then(function (r) {
      if (r && r.ok) { var c = r.clone(); caches.open(LC).then(function (ca) { ca.put(key, c); }); }
      return r;
    }).catch(function () { return caches.open(LC).then(function (ca) { return ca.match(key, { ignoreSearch: true }); }).then(function (m) { return m || Response.error(); }); }));
    return;
  }
  if (e.request.mode !== 'navigate') return;
  e.respondWith(fetch(e.request).catch(function () {
    return new Response('<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>홍라이프 도구</title><body style="font-family:system-ui;padding:40px 20px;text-align:center;color:#191F28"><h1 style="font-size:20px">인터넷 연결이 없어요</h1><p style="color:#4E5968">연결되면 다시 열어 주세요.</p><button onclick="location.reload()" style="font:inherit;padding:12px 20px;border:0;border-radius:12px;background:#14286A;color:#fff">다시 시도</button></body>', { headers: { 'Content-Type': 'text/html; charset=utf-8' } });
  }));
});
