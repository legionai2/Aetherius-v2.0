// JARVIS Service Worker - Offline Support & Caching
const CACHE_VERSION = 'jarvis-v1.3';
const CACHE_ASSETS = [
  '/',
  '/static/manifest.json',
  '/static/icon-192.svg',
  '/static/icon-512.svg',
  '/static/styles/offline-fallback.css'
];

// Install event - cache assets
self.addEventListener('install', (event) => {
  console.log('[Service Worker] Installing...');
  event.waitUntil(
    caches.open(CACHE_VERSION)
      .then((cache) => {
        console.log('[Service Worker] Caching core assets');
        return cache.addAll(CACHE_ASSETS).catch(err => {
          console.error('[Service Worker] Cache addAll failed:', err);
          return cache.add('/').then(() => cache.add('/static/manifest.json'));
        });
      })
      .then(() => self.skipWaiting())
  );
});

// Activate event - clean up old caches
self.addEventListener('activate', (event) => {
  console.log('[Service Worker] Activating...');
  event.waitUntil(
    caches.keys().then((cacheNames) => {
      return Promise.all(
        cacheNames.map((cacheName) => {
          if (cacheName !== CACHE_VERSION) {
            console.log('[Service Worker] Deleting old cache:', cacheName);
            return caches.delete(cacheName);
          }
        })
      );
    }).then(() => self.clients.claim())
  );
});

// Fetch event - serve from cache, fallback to network
self.addEventListener('fetch', (event) => {
  const { request } = event;
  
  // Skip non-GET requests and chrome-extension requests
  if (request.method !== 'GET' || request.url.includes('chrome-extension')) {
    return;
  }

  // Network-first strategy for API calls
  if (request.url.includes('/api/')) {
    event.respondWith(
      fetch(request)
        .then((response) => {
          // Clone and cache successful API responses
          if (response.status === 200) {
            const responseClone = response.clone();
            caches.open(CACHE_VERSION).then((cache) => {
              cache.put(request, responseClone);
            });
          }
          return response;
        })
        .catch(() => {
          // Fallback to cache if network fails
          return caches.match(request).then((cached) => {
            if (cached) {
              console.log('[Service Worker] Serving cached API response:', request.url);
              return cached;
            }
            // Return offline response for failed API calls
            return new Response(
              JSON.stringify({ 
                error: 'Offline', 
                message: 'You are currently offline. Some features may be limited.' 
              }),
              { 
                headers: { 'Content-Type': 'application/json' },
                status: 503
              }
            );
          });
        })
    );
    return;
  }

  // Cache-first strategy for static assets
  event.respondWith(
    caches.match(request)
      .then((cached) => {
        if (cached) {
          return cached;
        }
        
        // Fetch from network and cache
        return fetch(request).then((response) => {
          // Only cache successful GET responses from same origin
          if (response.status === 200 && request.url.startsWith(self.location.origin)) {
            const responseClone = response.clone();
            caches.open(CACHE_VERSION).then((cache) => {
              cache.put(request, responseClone);
            });
          }
          return response;
        });
      })
      .catch(() => {
        // Offline fallback - return cached root for HTML requests
        if (request.headers.get('accept')?.includes('text/html')) {
          return caches.match('/').then(cached => {
            if (cached) return cached;
            return new Response('Offline - Please check your connection', {
              status: 503,
              headers: { 'Content-Type': 'text/html' }
            });
          });
        }
        
        return new Response('Offline', {
          status: 503,
          statusText: 'Service Unavailable'
        });
      })
  );
});

// Background sync for offline actions (future enhancement)
self.addEventListener('sync', (event) => {
  if (event.tag === 'sync-tasks') {
    console.log('[Service Worker] Background sync triggered');
    // Future: sync offline tasks when back online
  }
});

// Push notifications support (future enhancement)
self.addEventListener('push', (event) => {
  if (event.data) {
    const data = event.data.json();
    console.log('[Service Worker] Push notification received:', data);
    
    // Check notification permission before showing
    if (Notification.permission === 'granted') {
      event.waitUntil(
        self.registration.showNotification(data.title || 'JARVIS', {
          body: data.message || 'You have a new notification',
          icon: '/static/icon-192.svg',
          badge: '/static/icon-192.svg',
          vibrate: [200, 100, 200],
          tag: 'jarvis-notification',
          requireInteraction: false
        }).catch(err => {
          console.error('[Service Worker] Notification error:', err);
        })
      );
    } else {
      console.log('[Service Worker] Notification permission not granted');
    }
  }
});

// Notification click handler
self.addEventListener('notificationclick', (event) => {
  console.log('[Service Worker] Notification clicked');
  event.notification.close();
  
  event.waitUntil(
    clients.openWindow('/')
  );
});
