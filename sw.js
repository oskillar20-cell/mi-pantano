// Hondo. La app y los embalses descargados salen del móvil; lo que no está guardado se pide a la red.
const V="0201l", APP="mp-app", IGN="mp-ign", SC=self.registration.scope;
const SHELL=["","index.html","app.css","local.js","extra.js","mas.js","espana.js","espana.jpg","inicio.js","rios.json","diag.js","manifest.webmanifest","icono-180.png","icono-192.png","icono-512.png","v/three.min.js","v/OrbitControls.js","v/archivo.woff2","icono.svg","estr.json","hist.json"].concat(["torre-abraham","cijara","jandula","benageber","azutan","torcon","garcia-sola","orellana","valdecanas","buendia","contreras","guadalmena","el-castro","encinarejo","la-fernandina","navallana","portina","finisterre","rosarito","penarroya","cancho-fresno","gasset","vicario","sierra-brava","gargaligas","alcollarin","ruecas","guajaraz","cazalegas","picadas","castrejon","san-juan","burguillo","navalcan","cubilar","vega-jabalon","zujar","la-colada","vallehermoso","la-cabezuela","burdalo","cornalvo","boqueron","proserpina","los-molinos","alange","tentudia","el-atance","la-tajera","el-vado","almoguera","bolarque","alcorlo","belena","palmaces","villalba","villar-del-rey","horno-tejero","valuengo","brovales","los-canchales","valmayor","el-atazar","guijo-granadilla","valdeobispo","borbollon","guadiloba","salor","gabriel-y-galan","banos","rivera-de-gata","santillana","entrepenas","el-pardo","jerte-plasencia","la-acena","pinilla","navacerrada","riosequillo","puentes-viejas","el-villar","la-jarosa","navamuno","molino-de-chincha","portaje","canelles","camarasa","arenoso","guadalmellato","guadalen","rumblar","yeguas","giribaile","puente-nuevo","sierra-boyera","montoro","la-fresneda","martin-gonzalo","la-serena","ricobayo","almendra","mequinenza","alcantara","alarcon","iznajar","guadalcacin","ebro","negratin","las-portas","tranco-de-beas","santa-teresa","cenajo","mediano","yesa"].map(k=>"mini/"+k+".jpg"));
// Al instalarse una versión nueva se bajan de golpe los archivos de la app; si falla alguno, se queda la versión anterior.
self.addEventListener("install",e=>{ self.skipWaiting(); e.waitUntil((async()=>{
  const rs=await Promise.all(SHELL.map(p=>fetch(SC+p+"?_="+V,{cache:"no-store"}))); if(rs.some(r=>!r.ok)) throw new Error("red");
  const c=await caches.open(APP); await Promise.all(rs.map((r,i)=>c.put(SC+SHELL[i],r))); })()); });
self.addEventListener("activate",e=>e.waitUntil((async()=>{ try{ await caches.delete("ta-archivos"); }catch(x){} await self.clients.claim(); })()));
// Embalses con los datos en otro repositorio: se sirven de lo descargado igual que los de casa.
const DATOS=["https://oscar2324233.github.io/hondo-datos-1/"].concat(/^(127\.0\.0\.1|localhost)$/.test(self.location.hostname)?["http://127.0.0.1:8766/","http://localhost:8766/"]:[]);
async function datos(r,u,pre){ const k=u.origin+u.pathname, rel=k.slice(pre.length), m=rel.match(/^e\/([a-z0-9-]+)\//)||rel.match(/^alt\/([a-z0-9-]+)\.png$/); if(!m) return fetch(r); const emb="mp-e-"+m[1];
  try{ if(await caches.has(emb)){ const h=await (await caches.open(emb)).match(k); if(h) return h; } }catch(x){}
  const n=await fetch(r);
  if(n.status===200&&(n.type==="cors"||n.type==="basic")){ try{ if(await caches.has(emb)) (await caches.open(emb)).put(k,n.clone()); }catch(x){} }
  return n; }
let nIgn=0;
async function ign(r){ try{ const h=await caches.match(r.url,{ignoreVary:true}); if(h) return h; }catch(x){}
  const n=await fetch(r);
  if(n.ok&&n.type!=="opaque"&&/image/.test(n.headers.get("content-type")||"")){ try{ const c=await caches.open(IGN); c.put(r.url,n.clone());
      if(++nIgn%60===0){ const ks=await c.keys(); if(ks.length>1800) for(let i=0;i<300;i++) await c.delete(ks[i]); } }catch(x){} }
  return n; }
async function local(r,u){ const k=u.origin+u.pathname, rel=k.slice(SC.length), m=rel.match(/^e\/([a-z0-9-]+)\//)||rel.match(/^alt\/([a-z0-9-]+)\.png$/), emb=m?"mp-e-"+m[1]:(SHELL.indexOf(rel)>=0?null:"mp-e-torre-abraham");
  try{ if(!emb){ const h=await (await caches.open(APP)).match(k); if(h) return h; }
       else if(await caches.has(emb)){ const h=await (await caches.open(emb)).match(k); if(h) return h; } }catch(x){}
  try{ const n=await fetch(r);
    if(n.status===200&&n.type==="basic"){ try{ if(!emb) (await caches.open(APP)).put(k,n.clone()); else if(await caches.has(emb)) (await caches.open(emb)).put(k,n.clone()); }catch(x){} }
    return n;
  }catch(x){ if(r.mode==="navigate"){ const h=await (await caches.open(APP)).match(SC); if(h) return h; } throw x; } }
self.addEventListener("fetch",e=>{ const r=e.request; if(r.method!=="GET") return; let u; try{ u=new URL(r.url); }catch(x){ return; }
  if(u.hostname==="www.ign.es"){ if(r.cache==="no-store") return; e.respondWith(ign(r)); return; }   // las que baja la descarga se guardan con su embalse
  { const pre=DATOS.find(p=>u.href.indexOf(p)===0); if(pre){ if(u.searchParams.has("_")) return; e.respondWith(datos(r,u,pre)); return; } }
  if(u.origin!==location.origin||u.href.indexOf(SC)!==0||u.searchParams.has("_")) return;   // lo de fuera y las descargas van directas a la red
  e.respondWith(local(r,u)); });
