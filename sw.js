// पहली बार के बाद खेल फ़ोन में सेव रहता है. नई फ़ाइल डालो तो V का नंबर बदल देना
const V = 'jhilmil-13';
self.addEventListener('install', e => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(k => Promise.all(k.filter(n => n !== V).map(n => caches.delete(n)))).then(() => self.clients.claim())));
self.addEventListener('fetch', e => { const u = new URL(e.request.url); if (e.request.method !== 'GET' || u.origin !== location.origin) return; const big = /(assets|lok|jaan)\d+\.js$|\.mp3$|(log3d|mocap)\/.*$/.test(u.pathname);
  e.respondWith(caches.open(V).then(async c => { const h = await c.match(e.request); if (big && h) return h; try { const r = await fetch(e.request); if (r.ok) c.put(e.request, r.clone()); return r; } catch (x) { if (h) return h; throw x; } })); });
