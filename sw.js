/* K-Chef Kitchen service worker — offline shell + cooking reminders */
const VERSION = 'kchef-v3.3';
const CORE = ['./','./index.html','./manifest.webmanifest','./icon-192.png','./icon-512.png','./icon-maskable-512.png','./favicon.png'];
const ARM_CACHE = 'kchef-arm-v1';

self.addEventListener('install', (e) => {
  e.waitUntil(caches.open(VERSION).then(c => c.addAll(CORE)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', (e) => {
  e.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(k => k !== VERSION && k !== ARM_CACHE).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (e) => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== location.origin) return;
  if (req.mode === 'navigate') {
    e.respondWith(
      fetch(req).then(r => {
        const copy = r.clone();
        caches.open(VERSION).then(c => c.put('./index.html', copy));
        return r;
      }).catch(() => caches.match('./index.html'))
    );
    return;
  }
  e.respondWith(
    caches.match(req).then(hit => hit || fetch(req).then(r => {
      if (r.ok) { const copy = r.clone(); caches.open(VERSION).then(c => c.put(req, copy)); }
      return r;
    }).catch(() => hit))
  );
});

/* ---------- reminder arming ---------- */
async function readArm() {
  try { const c = await caches.open(ARM_CACHE); const r = await c.match('arm'); return r ? await r.json() : null; }
  catch (e) { return null; }
}
async function writeArm(d) {
  try { const c = await caches.open(ARM_CACHE); await c.put('arm', new Response(JSON.stringify(d), { headers: { 'content-type': 'application/json' } })); }
  catch (e) {}
}
async function fire(title, body) {
  try {
  return await self.registration.showNotification(title, {
    body, icon: './icon-192.png', badge: './icon-192.png', tag: 'kchef-cook', renotify: true,
    vibrate: [90, 60, 90], data: { url: './', ts: Date.now() }
  });
  } catch (e) { /* permission not granted in this context */ }
}
async function checkArm() {
  const a = await readArm();
  if (!a || !a.at) return;
  const now = Date.now();
  if (now >= a.at && now < a.at + 45 * 60 * 1000) {
    await fire(a.title, a.body);
    await writeArm(Object.assign({}, a, { at: a.at + 24 * 3600 * 1000 }));
  }
}

self.addEventListener('message', (e) => {
  const d = e.data || {};
  if (d.type === 'arm') e.waitUntil(writeArm(d.payload));
  if (d.type === 'notify') e.waitUntil(fire(d.title, d.body));
});

self.addEventListener('periodicsync', (e) => { if (e.tag === 'kchef-reminder') e.waitUntil(checkArm()); });
self.addEventListener('sync', (e) => { e.waitUntil(checkArm()); });

self.addEventListener('notificationclick', (e) => {
  e.notification.close();
  e.waitUntil(
    self.clients.matchAll({ type: 'window', includeUncontrolled: true }).then(list => {
      for (const c of list) {
        if (c.url.indexOf('k-chef-world') >= 0 || c.url.indexOf('index.html') >= 0) return c.focus();
      }
      return self.clients.openWindow('./');
    })
  );
});
