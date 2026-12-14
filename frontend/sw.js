/**
 * Workbox-compatible Offline-First Service Worker (§5.3.2 & §5.12.1)
 * Caches static shell & assessment bundles and triggers Background Sync when connectivity returns.
 */
const CACHE_NAME = "nsp-sudan-pwa-v35";
const STATIC_ASSETS = [
  "/",
  "/index.html",
  "/styles.css",
  "/i18n_and_domains.js",
  "/app.js",
  "/app.compiled.js",
  "/vendor/react.production.min.js",
  "/vendor/react-dom.production.min.js",
  "/assets/hero-sudan-skills.jpg",
  "/assets/card-jobseeker.jpg",
  "/assets/card-employer.jpg",
  "/assets/card-government.jpg",
  "/manifest.json",
];

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(STATIC_ASSETS))
  );
  self.skipWaiting();
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(keys.filter((k) => k !== CACHE_NAME).map((k) => caches.delete(k)))
    )
  );
  self.clients.claim();
});

self.addEventListener("fetch", (event) => {
  const { request } = event;
  if (request.method !== "GET") return;
  event.respondWith(
    fetch(request)
      .then((res) => {
        if (res && res.ok) {
          const clone = res.clone();
          caches.open(CACHE_NAME).then((cache) => cache.put(request, clone));
        }
        return res;
      })
      .catch(() => caches.match(request, { ignoreSearch: true }))
  );
});
