const CACHE_NAME = "hazard-reports-v1";
const urlsToCache = [
    "/",  // Your main page
    "/static/images/LOGO.png",
    "/static/images/LOGO.png",
];

self.addEventListener("install", event => {
    event.waitUntil(
        caches.open(CACHE_NAME).then(cache => cache.addAll(urlsToCache))
    );
});

self.addEventListener("activate", event => {
    event.waitUntil(
        caches.keys().then(cacheNames =>
            Promise.all(
                cacheNames
                    .filter(name => name !== CACHE_NAME)
                    .map(name => caches.delete(name))
            )
        )
    );
});

self.addEventListener("fetch", event => {
    if (event.request.mode === 'navigate') {
        // Handle page navigation requests — try network first, fallback to cache
        event.respondWith(
            fetch(event.request).catch(() => caches.match('/'))
        );
        return;
    }

    // For other requests, respond with cached resource or fetch from network
    event.respondWith(
        caches.match(event.request).then(response => response || fetch(event.request))
    );
});
