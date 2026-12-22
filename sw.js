// Sirve la app desde lo descargado cuando no hay cobertura.
const C="ta-archivos";
self.addEventListener("install",()=>self.skipWaiting());
self.addEventListener("activate",e=>e.waitUntil(self.clients.claim()));
const conPrisa=(r,ms)=>new Promise((ok,no)=>{ const t=setTimeout(()=>no(new Error("lento")),ms); fetch(r).then(x=>{ clearTimeout(t); ok(x); },x=>{ clearTimeout(t); no(x); }); });
self.addEventListener("fetch",e=>{ const r=e.request; if(r.method!=="GET") return; const u=new URL(r.url); if(u.hostname==="www.ign.es"){ e.respondWith((async()=>{ const c=await caches.open(C), h=await c.match(r.url); if(h) return h; const n=await fetch(r); if(n.ok&&n.type!=="opaque"){ try{ const k=await c.keys(); if(k.length<6000) c.put(r.url,n.clone()); }catch(x){} } return n; })()); return; } if(u.origin!==location.origin) return;
  const p=u.pathname, vivo=!u.searchParams.has("v")&&(r.mode==="navigate"||p.endsWith("/")||/\.(html|js|css|json|webmanifest)$/.test(p));
  e.respondWith((async()=>{ const c=await caches.open(C);
    if(vivo){ const h=await c.match(r,{ignoreSearch:true}); try{ const n=await conPrisa(r,h?3500:20000); if(n.ok) c.put(r,n.clone()); return n; }catch(x){ return h||(r.mode==="navigate"&&(await c.match("index.html")))||Response.error(); } }
    const h=await c.match(r); if(h) return h; try{ const n=await fetch(r); if(n.ok) c.put(r,n.clone()); return n; }catch(x){ const v=await c.match(r,{ignoreSearch:true}); if(v) return v; throw x; } })()); });
