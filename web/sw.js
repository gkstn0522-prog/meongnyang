// 게임 화면은 항상 최신 버전을 먼저 받아오고, 인터넷이 없을 때만 저장해 둔 버전으로 실행합니다.
// 인식 모델과 엔진(lib/, models/)은 크기가 커서 한 번 받으면 저장해 두고 다시 받지 않습니다.
const CACHE = 'meongnyang-__BUILD_ID__';
const ASSETS = 'meongnyang-assets-v1';

self.addEventListener('install', () => { self.skipWaiting(); });

self.addEventListener('activate', (e) => {
  e.waitUntil((async () => {
    const keys = await caches.keys();
    await Promise.all(keys.filter((k) => k !== CACHE && k !== ASSETS).map((k) => caches.delete(k)));
    await self.clients.claim();
  })());
});

self.addEventListener('fetch', (e) => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (/\/(lib|models)\//.test(url.pathname)) {
    e.respondWith((async () => {
      const hit = await caches.match(req, { ignoreSearch: true });
      if (hit) return hit;
      const res = await fetch(req);
      if (res && res.ok) (await caches.open(ASSETS)).put(req, res.clone());
      return res;
    })());
    return;
  }
  // 캐릭터 그림: 저장해 둔 것을 바로 보여 주고, 뒤에서 새 그림이 있는지 확인합니다
  if (/\/art\//.test(url.pathname)) {
    e.respondWith((async () => {
      const cache = await caches.open(ASSETS);
      const hit = await cache.match(req, { ignoreSearch: true });
      const net = fetch(req).then((res) => { if (res && res.ok) cache.put(req, res.clone()); return res; }).catch(() => hit);
      return hit || net;
    })());
    return;
  }
  e.respondWith((async () => {
    try {
      const fresh = await fetch(req, { cache: 'no-store' });
      if (fresh && fresh.ok) (await caches.open(CACHE)).put(req, fresh.clone());
      return fresh;
    } catch (err) {
      const hit = await caches.match(req, { ignoreSearch: true });
      if (hit) return hit;
      throw err;
    }
  })());
});
