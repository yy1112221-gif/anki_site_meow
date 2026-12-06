const CACHE = "focus-vocab-v241";
const SHELL = ["./", "./index.html", "./manifest.webmanifest", "./icon.svg", "./icon-192.png", "./icon-512.png"];
self.addEventListener("install", e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL)).then(() => self.skipWaiting())); });
self.addEventListener("activate", e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener("fetch", e => {
  const url = new URL(e.request.url);
  if (e.request.method !== "GET" || url.origin !== location.origin) return; // 사전·예문 API는 항상 네트워크
  if (url.searchParams.has("sx") || url.searchParams.has("st") || url.searchParams.has("su")) { e.respondWith(fetch(e.request).catch(() => caches.match("./index.html"))); return; } // 공유로 들어온 글(주소에 담김)은 캐시에 남기지 않음
  e.respondWith(fetch(e.request).then(r => { const copy = r.clone(); caches.open(CACHE).then(c => c.put(e.request, copy)); return r; }).catch(() => caches.match(e.request).then(r => r || caches.match("./index.html"))));
});
// 웹 푸시(12-05): mail-nudge가 보낸 학습 알림 → 알림 표시, 누르면 앱 열기
self.addEventListener("push", e => { let d = {}; try { d = e.data ? e.data.json() : {}; } catch (_) { d = { body: e.data && e.data.text() }; }
  e.waitUntil(self.registration.showNotification(d.title || "MEOWCA!", { body: d.body || "", icon: "icon-192.png", badge: "icon-192.png", tag: "meowca-nudge", data: { url: d.url || "./?src=push" } })); });
self.addEventListener("notificationclick", e => { e.notification.close(); const url = (e.notification.data && e.notification.data.url) || "./?src=push";
  e.waitUntil(self.clients.matchAll({ type: "window", includeUncontrolled: true }).then(cs => { for (const c of cs) { if ("focus" in c) { c.navigate(url).catch(() => {}); return c.focus(); } } return self.clients.openWindow(url); })); });
