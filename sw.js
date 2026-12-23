/* Offline support: keeps the tagger itself on the phone, so it opens with no signal.
   When you upload a new version, change the number in CACHE below
   (e.g. -v1 to -v2) so phones pick up the update. */
const CACHE = 'svtagger-v14';
const SHELL = ['./', 'index.html', 'grid-map.html', 'libs/qrcode.min.js', 'libs/jsqr.min.js', 'manifest.webmanifest', 'icons/icon-192.png', 'icons/icon-512.png', 'icons/maskable-192.png', 'icons/maskable-512.png', 'icons/apple-touch-icon.png', 'icons/favicon-48.png'];
const KEEP = [CACHE, 'fonts', 'libs'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => !KEEP.includes(k)).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  // The voice pack is large and keeps its own copy on the phone.
  if (url.pathname.includes('/voice/')) return;
  if (url.origin === location.origin) {
    // App files: show the saved copy straight away, refresh it in the background.
    e.respondWith(caches.open(CACHE).then(async c => {
      const page = req.mode === 'navigate' && !url.pathname.endsWith('grid-map.html');
      const key = page ? 'index.html' : req;
      const hit = await c.match(key, { ignoreSearch: req.mode === 'navigate' });
      const net = fetch(req).then(r => { if (r.ok) c.put(key, r.clone()); return r; }).catch(() => hit);
      return hit || net;
    }));
  } else if (url.hostname === 'fonts.googleapis.com' || url.hostname === 'fonts.gstatic.com' || url.hostname === 'cdnjs.cloudflare.com') {
    // Fonts and the PDF maker: keep a copy after the first use.
    e.respondWith(caches.open(url.hostname === 'cdnjs.cloudflare.com' ? 'libs' : 'fonts').then(async c => {
      const hit = await c.match(req);
      if (hit) return hit;
      try { const r = await fetch(req); if (r.ok) c.put(req, r.clone()); return r; } catch (err) { return new Response('', { status: 504 }); }
    }));
  }
});
