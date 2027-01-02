const V = new URL(self.location.href).searchParams.get('v') || '0';
const CACHE = 'tash-' + V;
const SHELL = ['./app.html', './manifest.webmanifest'];

self.addEventListener('install', function (e) {
  e.waitUntil(
    caches.open(CACHE).then(function (c) {
      return Promise.all(SHELL.map(function (u) {
        return fetch(u, { cache: 'reload' }).then(function (r) { if (r && r.ok) return c.put(u, r); }).catch(function () {});
      }));
    })
  );
});

self.addEventListener('activate', function (e) {
  e.waitUntil(
    caches.keys().then(function (ks) {
      return Promise.all(ks.filter(function (k) { return k.indexOf('tash-') === 0 && k !== CACHE; }).map(function (k) { return caches.delete(k); }));
    }).then(function () { return self.clients.claim(); })
  );
});

self.addEventListener('message', function (e) {
  const d = e.data || {};
  if (d.type === 'skip') { try { self.skipWaiting(); } catch (err) {} }
  if (d.type === 'precache' && Array.isArray(d.urls)) {
    e.waitUntil((async function () {
      const c = await caches.open(CACHE);
      for (let i = 0; i < d.urls.length; i++) {
        const u = d.urls[i];
        try {
          const hit = await c.match(u);
          if (!hit) {
            const r = await fetch(u);
            if (r && r.ok) await c.put(u, r);
          }
        } catch (err) {}
      }
    })());
  }
});

self.addEventListener('fetch', function (e) {
  const req = e.request;
  if (req.method !== 'GET') return;
  let url;
  try { url = new URL(req.url); } catch (err) { return; }
  if (url.origin !== self.location.origin) return;

  if (/\/audio\/[^/]+\.mp3$/.test(url.pathname)) {
    e.respondWith(caches.open(CACHE).then(function (c) {
      return c.match(req).then(function (hit) {
        if (hit) return hit;
        return fetch(req).then(function (res) { if (res && res.ok) c.put(req, res.clone()); return res; });
      });
    }));
    return;
  }

  if (req.mode === 'navigate' || /app\.html$/.test(url.pathname) || url.pathname === '/' || /\/$/.test(url.pathname)) {
    e.respondWith(
      fetch(req, { cache: 'no-store' }).then(function (res) {
        const cp = res.clone();
        caches.open(CACHE).then(function (c) { c.put(req, cp); });
        return res;
      }).catch(function () {
        return caches.match(req).then(function (r) { return r || caches.match('./app.html'); });
      })
    );
    return;
  }

  e.respondWith(caches.match(req).then(function (hit) {
    if (hit) return hit;
    return fetch(req).then(function (res) {
      if (res && res.ok) { const cp = res.clone(); caches.open(CACHE).then(function (c) { c.put(req, cp); }); }
      return res;
    });
  }));
});
