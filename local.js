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
  add(d){ const id="p"+Date.now().toString(36)+Math.random().toString(36).slice(2,6); return abrir.then(()=>op(s=>s.put(d,id))).then(()=>{ docs.set(id,d); emit(); sucio(id); return {id}; }); },
  doc(id){ return { delete(sin){ return abrir.then(()=>sin?null:aPapelera(id,docs.get(id),"aqui")).then(()=>op(s=>s.delete(id))).then(()=>{ docs.delete(id); emit(); sucio(id); }); } }; } };
const db={ collection:()=>col, doc:()=>({ get:()=>Promise.resolve({exists:false,data:()=>null}) }) };
window.claude={ hot, use:k=>Promise.resolve(k==="db"?db:null) };
window.__local={ todos:()=>[...docs].map(([id,d])=>Object.assign({id},d)),
  meter(lista){ return abrir.then(()=>op(s=>{ for(const m of lista) s.put(limpio(m),m.id); })).then(()=>{ for(const m of lista){ docs.set(m.id,limpio(m)); sucio(m.id); } emit(); }); } };
// ---------- papelera: lo que se borra (aquí o desde el grupo) se guarda 30 días en otro almacén del móvil, por si fue sin querer
const PAP_DIAS=30; let pdb=null;
const pAbrir=new Promise(ok=>{ let r; try{ r=indexedDB.open("pantanos_papelera",1); }catch(e){ ok(false); return; }
  r.onupgradeneeded=()=>r.result.createObjectStore("p"); r.onsuccess=()=>{ pdb=r.result; ok(true); }; r.onerror=()=>ok(false); r.onblocked=()=>ok(false); });
const pOp=(modo,fn)=>pAbrir.then(si=>new Promise((ok,no)=>{ if(!si||!pdb){ ok(null); return; } let res=null, tx; try{ tx=pdb.transaction("p",modo); res=fn(tx.objectStore("p")); }catch(e){ no(e); return; } tx.oncomplete=()=>ok(res); tx.onerror=tx.onabort=()=>no(tx.error); }));
const pAviso=()=>{ try{ window.dispatchEvent(new CustomEvent("mp-papelera")); }catch(e){} };
function aPapelera(id,d,por){ if(!d) return Promise.resolve(); return pOp("readwrite",s=>{ s.put({d,t:Date.now(),por:por||"aqui"},id); }).then(pAviso).catch(()=>{}); }
window.__papelera={ dias:PAP_DIAS,
  lista(){ return pOp("readonly",s=>{ const L=[]; s.openCursor().onsuccess=e=>{ const c=e.target.result; if(c){ L.push(Object.assign({id:c.key},c.value)); c.continue(); } }; return L; }).then(L=>(L||[]).sort((a,b)=>b.t-a.t)).catch(()=>[]); },
  cuenta(){ return pOp("readonly",s=>{ const o={n:0}; s.count().onsuccess=e=>{ o.n=e.target.result; }; return o; }).then(o=>o?o.n:0).catch(()=>0); },
  recuperar(id){ return pOp("readonly",s=>{ const o={}; s.get(id).onsuccess=e=>{ o.v=e.target.result; }; return o; }).then(o=>{ if(!o||!o.v||!o.v.d) return false;
      return window.__local.meter([Object.assign({},o.v.d,{id})]).then(()=>pOp("readwrite",s=>{ s.delete(id); })).then(()=>{ pAviso(); return true; }); }); },
  quitar(id){ return pOp("readwrite",s=>{ s.delete(id); }).then(pAviso); },
  vaciar(){ return pOp("readwrite",s=>{ s.clear(); }).then(pAviso); } };
pOp("readwrite",s=>{ const lim=Date.now()-PAP_DIAS*864e5; s.openCursor().onsuccess=e=>{ const c=e.target.result; if(c){ if(!c.value||!(c.value.t>=lim)) c.delete(); c.continue(); } }; }).catch(()=>{});
// ---------- compartir con el grupo: los puntos y sus fotos se copian a una base de datos común (Firestore)
const FS="https://firestore.googleapis.com/v1/projects/mi-pantano-44591/databases/(default)/documents/grupos/";
const lee=(k,d)=>{ try{ const v=JSON.parse(localStorage.getItem(k)); return v==null?d:v; }catch(e){ return d; } }, pon=(k,v)=>{ try{ localStorage.setItem(k,JSON.stringify(v)); }catch(e){} };
let pend=lee("mp_pend",{}), visto=lee("mp_visto",{}), enMarcha=false, ult={t:0,err:null,sub:0,baj:0};
// el almacén compartido cambió de sitio: lo que este móvil ya había subido se vuelve a subir al nuevo
if(lee("mp_fs","")!=="mi-pantano-44591"){ visto={}; pon("mp_visto",visto); pon("mp_fs","mi-pantano-44591"); }
function sucio(id){ if(mudo) return; pend[id]=Date.now(); pon("mp_pend",pend); setTimeout(sincroniza,1500); }
let mudo=false;
const grupo=()=>{ const g=lee("mp_grupo",""); return typeof g==="string"&&g.length>=16?g:""; };
// firma de un punto: mismo embalse, tipo, fecha, hora y sitio = el mismo punto, aunque tenga otro identificador (por ejemplo, si se importó de un fichero y además está en el grupo)
const firma=d=>d?[(d.emb||"torre-abraham"),d.tipo||"",d.fecha||"",d.hora||"",Math.round(+d.x||0),Math.round(+d.y||0)].join("|"):"";
async function sincroniza(){ const g=grupo(); if(!g||enMarcha||!navigator.onLine) return ult; enMarcha=true; ult={t:Date.now(),err:null,sub:0,baj:0};
  try{ await abrir; const base=FS+encodeURIComponent(g)+"/puntos";
    // 1) qué hay en el grupo: solo fechas, borrados y firmas
    let tok="", rem=[]; do{ const r=await fetch(base+"?pageSize=300&mask.fieldPaths=t&mask.fieldPaths=b&mask.fieldPaths=s"+(tok?"&pageToken="+encodeURIComponent(tok):"")); if(!r.ok) throw new Error("lista "+r.status); const j=await r.json(); for(const x of j.documents||[]){ const f=x.fields||{}; rem.push({id:decodeURIComponent(x.name.split("/").pop()),t:+((f.t||{}).integerValue||0),b:!!(f.b||{}).booleanValue,s:(f.s||{}).stringValue||""}); } tok=j.nextPageToken||""; }while(tok);
    const enRem=new Map(rem.map(x=>[x.id,x]));
    // 2) repetidos: un punto de aquí que ya está en el grupo con otro identificador no se sube otra vez. Se queda el del grupo, con la especie, el peso, la nota y la temperatura que aquí se hubieran puesto a mano
    { const porFirma=new Map(); for(const x of rem) if(!x.b&&x.s) porFirma.set(x.s,x); const rep=[];
      for(const [id,d] of docs){ if(enRem.has(id)) continue; const x=porFirma.get(firma(d)); if(x&&x.id!==id&&!docs.has(x.id)&&!rep.some(q=>q[1]===x)) rep.push([id,x,d]); }
      for(const [id,x,d] of rep){ const r=await fetch(base+"/"+encodeURIComponent(x.id)); if(!r.ok) continue; let m; try{ m=JSON.parse((await r.json()).fields.j.stringValue); }catch(e){ continue; }
        let cambia=false; for(const k of ["especie","peso","nota","temp"]) if(d[k]!=null&&d[k]!==""&&d[k]!==m[k]){ m[k]=d[k]; cambia=true; }
        mudo=true; try{ await op(s=>{ s.delete(id); s.put(m,x.id); }); docs.delete(id); docs.set(x.id,m); }finally{ mudo=false; }
        delete pend[id]; visto[x.id]=x.t; if(cambia) pend[x.id]=Date.now(); ult.baj++; }
      if(rep.length){ pon("mp_pend",pend); pon("mp_visto",visto); emit(); } }
    // 3) subir lo cambiado aquí
    for(const id of Object.keys(pend)){ const d=docs.get(id), t=pend[id], cuerpo={fields:{t:{integerValue:String(t)},b:{booleanValue:!d},j:{stringValue:d?JSON.stringify(d):""},s:{stringValue:firma(d)}}};
      const r=await fetch(base+"/"+encodeURIComponent(id),{method:"PATCH",headers:{"Content-Type":"application/json"},body:JSON.stringify(cuerpo)}); if(!r.ok) throw new Error("subida "+r.status);
      if(pend[id]===t){ delete pend[id]; pon("mp_pend",pend); } visto[id]=t; ult.sub++; }
    // 4) bajar lo que han cambiado los demás
    const nuevos=[], borrar=[]; for(const x of rem){ if((visto[x.id]||0)>=x.t||pend[x.id]) continue; if(x.b){ if(docs.has(x.id)) borrar.push(x.id); visto[x.id]=x.t; continue; }
      const r=await fetch(base+"/"+encodeURIComponent(x.id)); if(!r.ok) continue; const j=await r.json(); try{ const d=JSON.parse(j.fields.j.stringValue); nuevos.push(Object.assign({id:x.id},d)); visto[x.id]=x.t; }catch(e){} }
    // 5) lo que había aquí antes de unirse al grupo se sube la primera vez
    let prim=0; for(const id of docs.keys()) if(!enRem.has(id)&&!visto[id]&&!pend[id]){ pend[id]=Date.now(); prim++; } if(prim) pon("mp_pend",pend);
    mudo=true; try{ if(nuevos.length){ await op(s=>{ for(const m of nuevos) s.put(limpio(m),m.id); }); for(const m of nuevos) docs.set(m.id,limpio(m)); } if(borrar.length){ for(const id of borrar) await aPapelera(id,docs.get(id),"grupo"); await op(s=>{ for(const id of borrar) s.delete(id); }); for(const id of borrar) docs.delete(id); } }finally{ mudo=false; }
    ult.baj+=nuevos.length+borrar.length; pon("mp_visto",visto); if(nuevos.length||borrar.length) emit(); if(prim) setTimeout(sincroniza,500);
  }catch(e){ ult.err=String(e&&e.message||e); } enMarcha=false; try{ window.dispatchEvent(new CustomEvent("mp-sinc",{detail:ult})); }catch(e){} return ult; }
window.__grupo={ clave:grupo, estado:()=>ult, pendientes:()=>Object.keys(pend).length, sincroniza,
  crear(){ const a=new Uint8Array(15); crypto.getRandomValues(a); const g=[...a].map(b=>"abcdefghjkmnpqrstuvwxyz23456789"[b%31]).join("").replace(/(.{5})(?=.)/g,"$1-"); pon("mp_grupo",g); visto={}; pon("mp_visto",visto); sincroniza(); return g; },
  unir(g){ g=String(g||"").trim(); if(g.length<16) return false; pon("mp_grupo",g); visto={}; pon("mp_visto",visto); sincroniza(); return true; },
  salir(){ pon("mp_grupo",""); pend={}; pon("mp_pend",pend); } };
try{ const q=new URLSearchParams(location.search).get("g"); if(q&&q.length>=16&&!grupo()) pon("mp_grupo",q); }catch(e){}
setTimeout(sincroniza,4000); setInterval(sincroniza,120000); window.addEventListener("online",()=>setTimeout(sincroniza,2000)); document.addEventListener("visibilitychange",()=>{ if(!document.hidden) sincroniza(); });
if(navigator.storage&&navigator.storage.persist) navigator.storage.persist().catch(()=>{});
})();
