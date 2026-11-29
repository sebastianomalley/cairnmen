// Lets phones install Cairn as an app. Nothing is cached: pages always load fresh,
// so changes to the site show up the next time the app is opened.
self.addEventListener("install", () => self.skipWaiting());
self.addEventListener("activate", e => e.waitUntil(self.clients.claim()));
self.addEventListener("fetch", e => {
  if (e.request.mode === "navigate") e.respondWith(fetch(e.request, { cache: "no-cache" }).catch(() => fetch(e.request)));
});
