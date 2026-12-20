// Guarda el estado y los puntos en el propio dispositivo (sin servidor).
(()=>{
const K=(window.KE||(k=>k))("ta_estado"); let data={}; try{ data=JSON.parse(localStorage.getItem(K)||"{}")||{}; }catch(e){}
const hot={ data, snapshot(f){ try{ localStorage.setItem(K,JSON.stringify(f())); }catch(e){} } };
let idb=null; const docs=new Map(), subs=[];
const abrir=new Promise((ok,no)=>{ let r; try{ r=indexedDB.open("pantanos",1); }catch(e){ no(e); return; }
  r.onupgradeneeded=()=>r.result.createObjectStore("puntos");
  r.onsuccess=()=>{ idb=r.result; const tx=idb.transaction("puntos"), c=tx.objectStore("puntos").openCursor();
    c.onsuccess=()=>{ const cur=c.result; if(cur){ docs.set(cur.key,cur.value); cur.continue(); } }; tx.oncomplete=()=>ok(); tx.onerror=()=>no(tx.error); };
  r.onerror=()=>no(r.error); });
const snap=()=>({docs:[...docs].map(([id,d])=>({id,exists:true,data:()=>d})),metadata:{fromCache:false,hasPendingWrites:false}});
const emit=()=>subs.forEach(f=>{ try{ f(snap()); }catch(e){} });
const op=fn=>new Promise((ok,no)=>{ const tx=idb.transaction("puntos","readwrite"); fn(tx.objectStore("puntos")); tx.oncomplete=()=>ok(); tx.onerror=()=>no(tx.error); tx.onabort=()=>no(tx.error); });
const limpio=m=>{ const d=Object.assign({},m); delete d.id; return d; };
const col={ onSnapshot(f,err){ subs.push(f); abrir.then(()=>f(snap()),e=>err&&err(e)); return ()=>{}; },
  add(d){ const id="p"+Date.now().toString(36)+Math.random().toString(36).slice(2,6); return abrir.then(()=>op(s=>s.put(d,id))).then(()=>{ docs.set(id,d); emit(); return {id}; }); },
  doc(id){ return { delete(){ return abrir.then(()=>op(s=>s.delete(id))).then(()=>{ docs.delete(id); emit(); }); } }; } };
const db={ collection:()=>col, doc:()=>({ get:()=>Promise.resolve({exists:false,data:()=>null}) }) };
window.claude={ hot, use:k=>Promise.resolve(k==="db"?db:null) };
window.__local={ todos:()=>[...docs].map(([id,d])=>Object.assign({id},d)),
  meter(lista){ return abrir.then(()=>op(s=>{ for(const m of lista) s.put(limpio(m),m.id); })).then(()=>{ for(const m of lista) docs.set(m.id,limpio(m)); emit(); }); } };
if(navigator.storage&&navigator.storage.persist) navigator.storage.persist().catch(()=>{});
})();
