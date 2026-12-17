// Prep Çocuğu: internetsiz çalışma. Sayfa ve içerik listesi önce ağdan, kelime verisi ve görseller önbellekten. Videolar önbelleğe alınmaz.
const C='pc-v10';
const CORE=['./','index.html','icerik.json','gramer.json','manifest.webmanifest','img/ikon-192.png','img/sahne.jpg','img/takip.jpg','data/k1.json','data/k2.json','data/k3.json','data/k4.json','data/k5.json','data/k4zor.json'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(C).then(c=>c.addAll(CORE)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==C).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{
  const u=new URL(e.request.url);
  if(e.request.method!=='GET'||u.origin!==location.origin||u.pathname.endsWith('.mp4'))return;
  const fresh=e.request.mode==='navigate'||/\/$|index\.html$|icerik\.json$|gramer\.json$|data\/k\w+\.json$/.test(u.pathname);
  if(fresh){e.respondWith(fetch(e.request).then(r=>{const cp=r.clone();caches.open(C).then(c=>c.put(e.request,cp));return r}).catch(()=>caches.match(e.request,{ignoreSearch:true})));return}
  e.respondWith(caches.match(e.request).then(m=>m||fetch(e.request).then(r=>{if(r.ok){const cp=r.clone();caches.open(C).then(c=>c.put(e.request,cp))}return r})));
});
