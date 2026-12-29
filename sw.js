/* Solfège : copie hors connexion de l'appli (service worker).
   Avec Internet : la version en ligne est servie et la copie mise à jour.
   Sans Internet : la copie est servie. Le modèle vocal n'est pas copié ici :
   la bibliothèque de reconnaissance le garde elle-même dans le navigateur (IndexedDB). */
const VERSION = 'd8c4ee57b8-k2';
const CACHE = 'solfege-' + VERSION;
const CORE = ['./', 'index.html', 'entrainement.html', 'parcours.html', 'solfege.html', 'palais-mental-A4.pdf',
              'manifest.json', 'icons/icon-192.png', 'icons/icon-512.png', 'icons/icon-maskable-512.png',
              ...['en', 'es', 'de', 'it', 'pt', 'nl', 'pl', 'ro', 'ca'].map(l => 'lang/' + l + '.js')];
const VOSK_LIB = 'https://cdn.jsdelivr.net/npm/vosk-browser@0.0.8/dist/vosk.js';

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(async c => {
    await c.addAll(CORE.map(u => new Request(u, {cache:'reload'})));
    try{ await c.add(VOSK_LIB); }catch(err){}          // 6 Mo : si ça échoue, il sera copié au premier usage
  }).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(caches.keys()
    .then(keys => Promise.all(keys.filter(k => k.startsWith('solfege-') && k !== CACHE).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

// Réseau d'abord (4 s au plus), sinon la copie
async function networkFirst(req){
  const c = await caches.open(CACHE);
  try{
    const res = await Promise.race([
      fetch(req),
      new Promise((_, rej) => setTimeout(() => rej(new Error('lent')), 4000)),
    ]);
    if(res && res.ok) c.put(req, res.clone());
    return res;
  }catch(err){
    const hit = await c.match(req, {ignoreSearch:true}) || (req.mode === 'navigate' ? await c.match('index.html') : null);
    if(hit) return hit;
    throw err;
  }
}
// Bibliothèque versionnée : la copie d'abord
async function cacheFirst(req){
  const c = await caches.open(CACHE);
  const hit = await c.match(req.url);
  if(hit) return hit;
  const res = await fetch(req);
  if(res && (res.ok || res.type === 'opaque')) c.put(req.url, res.clone());
  return res;
}

self.addEventListener('fetch', e => {
  const req = e.request;
  if(req.method !== 'GET') return;
  const url = new URL(req.url);
  if(url.href === VOSK_LIB) return e.respondWith(cacheFirst(req));
  if(url.origin !== location.origin) return;
  if(url.pathname.endsWith('/model.tar.gz') || url.pathname.endsWith('.md')) return;   // modèle : géré par la bibliothèque
  e.respondWith(networkFirst(req));
});
