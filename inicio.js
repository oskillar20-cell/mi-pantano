// Hondo: pantalla de inicio, descarga de los embalses al móvil y actualizaciones.
(()=>{
"use strict";
const EMBS=window.EMBS||[], APPV=window.APPV||"", hay=("caches" in window);
const lee=(k,d)=>{ try{ const v=JSON.parse(localStorage.getItem(k)); return v==null?d:v; }catch(e){ return d; } }, pon=(k,v)=>{ try{ localStorage.setItem(k,JSON.stringify(v)); }catch(e){} }, quita=k=>{ try{ localStorage.removeItem(k); }catch(e){} };
const abs=u=>new URL(u,location.href).href.split(/[?#]/)[0], espera=ms=>new Promise(r=>setTimeout(r,ms));
const nomC=id=>"mp-e-"+id, info=id=>lee("mp_dl_"+id,null);
const esc=t=>String(t).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const tam=mb=>mb>=1000?(mb/1000).toFixed(1).replace(".",",")+" GB":(mb<10?(Math.round(mb*10)/10+"").replace(".",","):Math.round(mb))+" MB";
// Foto de detalle que se pide al IGN: la misma dirección aquí y en el mapa, para que lo descargado valga
function urlTes(d,base,key){ const R=d&&d.tiles&&d.tiles[base]; if(!R||!R.wms) return null; const q=key.split("_"), T=R.T, x0=d.e0+(+q[0])*T, y1=d.n1-(+q[1])*T; return "https://www.ign.es/"+R.wms[0]+"?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetMap&LAYERS="+R.wms[1]+"&STYLES=&CRS=EPSG:25830&FORMAT=image/jpeg&BBOX="+x0+","+(y1-T)+","+(x0+T)+","+y1+"&WIDTH="+R.wms[2]+"&HEIGHT="+R.wms[2]; }
function fotosDe(d){ const L=[], T=d.tiles||{}, bs=Object.keys(T).filter(b=>T[b].wms&&T[b].off).sort((a,b)=>(a==="f2021"?0:1)-(b==="f2021"?0:1)); for(const b of bs) for(const k of T[b].tiles) L.push(urlTes(d,b,k)); return L; }

// ---------- descarga de un embalse: primero el mapa (archivos propios), luego las fotos de detalle del IGN
const marcha=new Map(); let pinta=()=>{}, luz=null;
const conLuz=async()=>{ try{ if(marcha.size&&!luz&&navigator.wakeLock) luz=await navigator.wakeLock.request("screen"); else if(!marcha.size&&luz){ luz.release(); luz=null; } }catch(e){ luz=null; } };
async function manifiesto(emb){ const r=await fetch(emb.base+"archivos.json?_="+Date.now(),{cache:"no-store"}); if(!r.ok) throw new Error("lista"); return r.json(); }
async function estadoDe(C,emb){ try{ const r=await C.match(abs(emb.base+"_estado.json")); if(r) return await r.json(); }catch(e){} return {}; }
async function bajar(emb){ const id=emb.id; if(marcha.has(id)||!hay) return; const J={fase:"lista",parar:false}; marcha.set(id,J); conLuz(); const di=o=>{ Object.assign(J,o); pinta(id); };
  try{ di({});
    try{ if(navigator.storage&&navigator.storage.persist) navigator.storage.persist().catch(()=>{}); }catch(e){}
    const man=await manifiesto(emb), C=await caches.open(nomC(id)), K0=abs(emb.base+"_estado.json"), est=await estadoDe(C,emb);
    const Hs=man.h||[], Ts=man.t||[], pend=[]; let hecho=0, total=0, fall=0, cont=0;
    man.archivos.forEach((p,i)=>{ const h=Hs[i]||man.v, t=Ts[i]||50000; total+=t; if(est[p]===h) hecho+=t; else pend.push([p,h,t]); });
    const guarda=()=>C.put(K0,new Response(JSON.stringify(est),{headers:{"content-type":"application/json"}})).catch(()=>{});
    di({fase:"mapa",hecho,total});
    const uno=async()=>{ while(pend.length&&!J.parar){ const [p,h,t]=pend.shift(); let ok=false;
        for(let k=0;k<4&&!ok&&!J.parar;k++){ try{ const r=await fetch(emb.base+p+"?_="+h,{cache:"no-store"}); if(!r.ok) throw 0; await C.put(abs(emb.base+p),r); ok=true; }catch(e){ if(e&&e.name==="QuotaExceededError"){ J.lleno=true; J.parar=true; } else await espera(600*(k+1)); } }
        if(ok){ est[p]=h; hecho+=t; } else if(!J.parar) fall++;
        if(++cont%25===0) await guarda(); di({hecho,total}); } };
    await Promise.all([uno(),uno(),uno(),uno(),uno(),uno()]); await guarda();
    if(J.lleno){ di({fase:"error",txt:"No queda sitio en el móvil para guardar este embalse. Quita alguno o libera espacio y vuelve a pulsar."}); return; }
    if(J.parar){ di({fase:"parado"}); return; }
    if(fall){ di({fase:"error",txt:"Han fallado "+fall+" archivos. Vuelve a pulsar con buena conexión: sigue por donde iba."}); return; }
    // fuera lo que ya no vale de versiones anteriores
    const vivos=new Set(man.archivos.concat(man.extra||[]).map(p=>abs(emb.base+p))); vivos.add(K0);
    for(const rq of await C.keys()){ const u=rq.url.split("?")[0]; if(rq.url.indexOf(location.origin)===0&&!vivos.has(u)) await C.delete(rq); }
    for(const p of Object.keys(est)) if(!vivos.has(abs(emb.base+p))) delete est[p]; await guarda();
    let d=null; try{ d=await (await C.match(abs(emb.base+"datos.json"))).json(); }catch(e){}
    // segunda tanda: el detalle más fino propio (relieve y foto de cerca) y las fotos de detalle del IGN
    const X=(man.extra||[]).map((p,i)=>[p,(man.he||[])[i]||man.v]), U=d?fotosDe(d):[], ft=X.length+U.length; let fn=0, ff=0;
    for(const q of X) if(est[q[0]]===q[1]) fn++; for(const u of U){ try{ if(await C.match(u,{ignoreVary:true})) fn++; }catch(e){} }
    const marca=()=>pon("mp_dl_"+id,{v:man.v,t:Date.now(),mb:Math.round(total/1e5)/10,fn,ft});
    marca(); di({fase:"fotos",fn,ft});
    const cola=X.filter(q=>est[q[0]]!==q[1]).concat(U); let cx=0;
    const dos=async()=>{ while(cola.length&&!J.parar){ const u=cola.shift(), propio=typeof u!=="string"; let ok=false;
        if(!propio){ try{ if(await C.match(u,{ignoreVary:true})) continue; }catch(e){} }
        for(let k=0;k<3&&!ok&&!J.parar;k++){ try{ const r=propio?await fetch(emb.base+u[0]+"?_="+u[1],{cache:"no-store"}):await fetch(u,{mode:"cors",cache:"no-store"}); if(!r.ok||!/image/.test(r.headers.get("content-type")||"")) throw 0; await C.put(propio?abs(emb.base+u[0]):u,r); ok=true; }catch(e){ if(e&&e.name==="QuotaExceededError"){ J.lleno=true; J.parar=true; } else await espera(900*(k+1)); } }
        if(ok){ fn++; if(propio){ est[u[0]]=u[1]; if(++cx%25===0) await guarda(); } } else ff++; if((fn+ff)%12===0) marca(); di({fn}); } };
    await Promise.all([dos(),dos(),dos(),dos(),dos()]); await guarda(); marca();
    di(J.lleno?{fase:"error",txt:"No queda sitio en el móvil para el detalle fino. El mapa ya está guardado y se puede abrir.",fn,ff,ft}:{fase:J.parar?"parado":(ff?"faltan":"fin"),fn,ff,ft});
  }catch(e){ J.exc=String(e&&e.message||e).slice(0,90); di({fase:"error",txt:"No se ha podido descargar. Comprueba la conexión y vuelve a pulsar."}); }
  finally{ marcha.delete(id); conLuz(); J.fin=Date.now(); ult.set(id,J); pinta(id);
    try{ if(window.MAS&&(J.fase==="error"||J.fase==="faltan")) MAS.nota("Descarga de "+emb.nombre,J.fase==="faltan"?"han faltado "+J.ff+" de "+J.ft+" archivos del detalle fino":(J.txt||"")+(J.exc?" ["+J.exc+"]":"")+(J.lleno?" [sin sitio]":"")+(navigator.onLine?"":" [sin red]")); }catch(e){} } }
const ult=new Map();   // cómo acabó la última descarga de cada embalse en esta sesión
async function borrar(id){ try{ await caches.delete(nomC(id)); }catch(e){} quita("mp_dl_"+id); ult.delete(id); pinta(); }
// lo que el móvil dice tener y ya no está (el sistema puede vaciar el almacén) se desmarca
async function repasa(){ if(!hay) return; for(const e of EMBS){ if(info(e.id)){ let ok=false; try{ ok=await caches.has(nomC(e.id)); }catch(x){ ok=true; } if(!ok) quita("mp_dl_"+e.id); } } }
// cuánto pesa una actualización: lo que cambia entre lo guardado y la lista nueva
async function peso(emb){ try{ const man=await manifiesto(emb), est=await estadoDe(await caches.open(nomC(emb.id)),emb); let b=0; man.archivos.forEach((p,i)=>{ if(est[p]!==((man.h||[])[i]||man.v)) b+=(man.t||[])[i]||0; }); (man.extra||[]).forEach((p,i)=>{ if(est[p]!==((man.he||[])[i]||man.v)) b+=(man.te||[])[i]||0; }); return b/1e6; }catch(e){ return null; } }

window.MP={ hay, info, urlTes, bajar, borrar, nomC };
if("serviceWorker" in navigator){ try{ navigator.serviceWorker.register("sw.js").catch(()=>{}); }catch(e){} }
if(!window.INICIO) return;

// ---------- pantalla de inicio
let cat=lee("mp_cat",null), filtro="", pesos={}, confirma=null, cuenca=lee("mp_cuenca","")||"";
const CU=window.CUENCAS||{}; if(cuenca&&!EMBS.some(e=>e.ch===cuenca)) cuenca="";
const norm=t=>String(t).toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g,"");
const raiz=document.createElement("main"); raiz.id="inicio"; raiz.className="ini";
raiz.innerHTML='<header class="ini-cab"><img src="icono-192.png" alt="" width="52" height="52"><div><h1>Hondo</h1><p>El fondo de tus embalses, al nivel de hoy</p></div></header>'
  +'<p class="ini-txt">'+(hay?"Elige un embalse. La primera vez hay que descargarlo; después se abre al momento y funciona sin cobertura.":"Elige un embalse. Este navegador no deja guardar mapas, así que se abrirán tirando de internet.")+'</p>'
  +'<label class="ini-bus"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.6-3.6"/></svg><input id="iniQ" type="search" placeholder="Embalse, provincia o cuenca" autocomplete="off" autocapitalize="off" spellcheck="false" aria-label="Buscar por embalse, provincia o cuenca"></label><div id="iniCu" class="ini-cu" role="group" aria-label="Filtrar por cuenca hidrográfica"></div>'
  +'<div id="iniAv" class="ini-av" hidden></div><button id="iniLic" class="ini-lic" hidden></button><div id="iniL"></div><div id="iniMas"></div>'
  +'<footer class="ini-pie"><p>Tus capturas y tus marcas se guardan aparte: no se pierden al quitar o actualizar un embalse.</p><p id="iniNiv"></p><p id="iniEsp"></p><p>Versión '+esc(APPV.replace(/^(\d\d)(\d\d)(\w?)$/,"$1‑$2 $3").trim())+'</p></footer>';
document.body.appendChild(raiz);
const L=raiz.querySelector("#iniL"), av=raiz.querySelector("#iniAv");
const nueva=id=>{ const i=info(id), c=cat&&cat.e&&cat.e[id]; return !!(i&&c&&c.v&&i.v!==c.v); };
function tarjeta(e){ const id=e.id, i=info(id), J=marcha.get(id), U=ult.get(id), c=cat&&cat.e&&cat.e[id], hayN=nueva(id);
  const pesoT=i?(i.mb||0)+((c&&c.fn)?c.fmb*Math.min(1,(i.fn||0)/c.fn):0):(c?c.mb+c.fmb:0), sub=esc(e.donde)+(pesoT?" · "+(i?"":"unos ")+tam(pesoT):"");
  const hy=c&&c.hoy, nivel=hy?'<p class="ini-h">'+String(hy.pct).replace(".",",")+' % · '+(hy.bajo<0.05?"lleno":"−"+String(hy.bajo).replace(".",",")+" m")+'</p>':"";
  let boton="", pie="";
  if(!hay) boton='<button class="ini-b pri" data-a="abrir">Abrir</button>';
  else if(J){ const mapa=J.fase==="lista"||J.fase==="mapa", p=mapa?(J.total?Math.floor(100*J.hecho/J.total):0):(J.ft?Math.floor(100*J.fn/J.ft):100);
    boton=mapa?'<button class="ini-b" data-a="parar">Cancelar</button>':'<button class="ini-b pri" data-a="abrir">Abrir</button>';
    pie='<div class="ini-bar" role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow="'+p+'"><i style="width:'+p+'%"></i></div><p class="ini-est">'+(J.fase==="lista"?"Preparando la descarga…":mapa?"Descargando el mapa: "+p+" % de "+tam(J.total/1e6):"Mapa listo, ya se puede abrir. Bajando el detalle fino: "+J.fn+" de "+J.ft+'. <button class="ini-l" data-a="parar">Parar</button>')+'</p>'; }
  else if(i){ boton='<button class="ini-b pri" data-a="abrir">Abrir</button>';
    if(hayN) pie='<p class="ini-est nov">Hay una versión nueva de este embalse'+(pesos[id]!=null?" ("+tam(Math.max(0.1,pesos[id]))+")":"")+'. <button class="ini-b min" data-a="bajar">Actualizar</button></p>';
    else if(U&&U.fase==="error") pie='<p class="ini-est mal">'+esc(U.txt)+' <button class="ini-b min" data-a="bajar">Reintentar</button></p>';
    else if(i.ft&&i.fn<i.ft) pie='<p class="ini-est">Falta parte del detalle fino ('+(i.ft-i.fn)+' de '+i.ft+'): se baja al verlo o ahora. <button class="ini-b min" data-a="bajar">Bajarlo</button></p>';
    pie+='<p class="ini-est fin">'+(confirma===id?'<button class="ini-l rojo" data-a="borrar">Toca otra vez para quitarlo de este móvil</button>':'<button class="ini-l" data-a="quitar">Quitar de este móvil</button>')+'</p>'; }
  else { boton='<button class="ini-b" data-a="bajar">Descargar</button>'; if(U&&U.fase==="error") pie='<p class="ini-est mal">'+esc(U.txt)+'</p>'; else if(U&&U.fase==="parado") pie='<p class="ini-est">Descarga parada. Al pulsar otra vez sigue por donde iba.</p>'; }
  return '<article class="ini-t'+(i?" si":"")+(window.PIDE===id?" pide":"")+'" data-id="'+id+'"><div class="ini-f"><img class="ini-m" src="mini/'+id+'.jpg" alt="" width="64" height="64" loading="lazy"><div class="ini-n"><h3>'+esc(e.nombre)+'</h3><p>'+sub+'</p>'+(window.cuencaHtml?'<p class="ini-c">'+cuencaHtml(e)+'</p>':"")+nivel+'</div>'+boton+'</div>'+pie+'</article>'; }
function lista(){ const q=norm(filtro.trim()), ve=EMBS.filter(e=>(!cuenca||e.ch===cuenca)&&(!q||norm(e.nombre+" "+e.donde+" "+(e.lugar||"")+(CU[e.ch]?" cuenca del "+CU[e.ch].n+" confederacion hidrografica":"")+" "+(e.nv||"")).indexOf(q)>=0)), a=ve.filter(e=>info(e.id)||marcha.has(e.id)).sort((x,y)=>((info(y.id)||{}).t||9e15)-((info(x.id)||{}).t||9e15)), b=ve.filter(e=>a.indexOf(e)<0).sort((x,y)=>x.nombre.localeCompare(y.nombre,"es"));
  const nn=EMBS.filter(e=>nueva(e.id)&&!marcha.has(e.id));
  let h=""; if(nn.length>1) h+='<p class="ini-todo">Hay novedades en '+nn.length+' embalses. <button class="ini-b min" data-a="todos">Actualizar todos</button></p>';
  if(a.length) h+='<h2>En este móvil</h2>'+a.map(tarjeta).join(""); if(b.length) h+='<h2>'+(hay?(a.length?"Para descargar":"Embalses"):"Embalses")+'</h2>'+b.map(tarjeta).join("");
  if(!ve.length) h='<p class="ini-nada">'+(q?"No hay ningún embalse con ese nombre"+(cuenca?" en la cuenca del "+CU[cuenca].n:"")+".":"Aún no hay embalses de esa cuenca.")+'</p>'; L.innerHTML=h;
  { const el=raiz.querySelector("#iniCu"), n={}; EMBS.forEach(e=>{ if(CU[e.ch]) n[e.ch]=(n[e.ch]||0)+1; }); const ks=Object.keys(n).sort((a,b)=>n[b]-n[a]||CU[a].n.localeCompare(CU[b].n,"es"));
    if(el) el.innerHTML=ks.length>1?'<button data-cu="" aria-pressed="'+(!cuenca)+'">Todas</button>'+ks.map(k=>'<button data-cu="'+k+'" aria-pressed="'+(cuenca===k)+'"><i style="background:'+CU[k].c+'"></i>'+CU[k].n+' <span>'+n[k]+'</span></button>').join(""):""; }
  { const fs=EMBS.map(e=>cat&&cat.e&&cat.e[e.id]&&cat.e[e.id].hoy&&cat.e[e.id].hoy.f).filter(Boolean).map(f=>f.slice(6,10)+f.slice(3,5)+f.slice(0,2)).sort(), d=f=>f.slice(6,8)+"/"+f.slice(4,6), el=raiz.querySelector("#iniNiv"); if(el) el.textContent=fs.length?"En turquesa, lo lleno que está cada embalse y los metros que le faltan para llenarse. Es el último dato oficial que tengo: "+(fs[0]===fs[fs.length-1]?"del "+d(fs[0]):"del "+d(fs[0])+" al "+d(fs[fs.length-1]))+".":""; } }
let tP=0; pinta=id=>{ if(id&&marcha.has(id)&&Date.now()-tP<140){ clearTimeout(pinta.t); pinta.t=setTimeout(()=>pinta(),160); return; } tP=Date.now(); const a=document.activeElement, enQ=a&&a.id==="iniQ"; lista(); if(!enQ&&a&&a.dataset&&a.dataset.a){ const t=a.closest&&a.closest("[data-id]"), n=t&&L.querySelector('[data-id="'+t.dataset.id+'"] [data-a="'+a.dataset.a+'"]'); if(n) try{ n.focus({preventScroll:true}); }catch(e){} } };
raiz.querySelector("#iniQ").addEventListener("input",e=>{ filtro=e.target.value; lista(); });
raiz.querySelector("#iniCu").addEventListener("click",ev=>{ const b=ev.target.closest("[data-cu]"); if(!b) return; cuenca=b.dataset.cu; try{ localStorage.setItem("mp_cuenca",JSON.stringify(cuenca)); }catch(e){} lista(); });
L.addEventListener("click",ev=>{ const b=ev.target.closest("[data-a]"); if(!b) return; const t=b.closest("[data-id]"), id=t&&t.dataset.id, e=EMBS.find(x=>x.id===id), a=b.dataset.a;
  if(a==="todos"){ EMBS.filter(x=>nueva(x.id)).forEach(x=>bajar(x)); return; }
  if(!e) return;
  if(a==="abrir"){ const J=marcha.get(id); if(J) J.parar=true; location.href="?e="+encodeURIComponent(id); }
  else if(a==="bajar"){ confirma=null; ult.delete(id); bajar(e); }
  else if(a==="parar"){ const J=marcha.get(id); if(J){ J.parar=true; pinta(); } }
  else if(a==="quitar"){ confirma=id; pinta(); setTimeout(()=>{ if(confirma===id){ confirma=null; pinta(); } },5000); }
  else if(a==="borrar"){ confirma=null; borrar(id); } });
const aviso=(t,cl)=>{ av.textContent=t; av.className="ini-av"+(cl?" "+cl:""); av.hidden=!t; };
// el cuaderno: licencias y permisos, papelera, niveles y el informe de fallos (lo pinta mas.js)
const FLE='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m9 5 7 7-7 7"/></svg>', filaC=(k,t,d,cl)=>'<button class="cu-f'+(cl?" "+cl:"")+'" data-s="'+k+'"><span><b>'+esc(t)+'</b><small>'+esc(d)+'</small></span>'+FLE+'</button>';
async function cuaderno(){ const M=window.MAS, el=raiz.querySelector("#iniMas"), bl=raiz.querySelector("#iniLic"); if(!M||!el) return;
  const A=M.licAvisos(); bl.hidden=!A.length; if(A.length){ bl.className="ini-lic"+(A.some(a=>a.c==="mal")?" mal":""); bl.innerHTML=A.map(a=>esc(a.b)).join("<br>"); }
  let r; try{ r=await M.resumen(); }catch(e){ return; }
  el.innerHTML='<h2>Cuaderno</h2><div class="ini-g">'+filaC("lic","Licencias y permisos",r.lic.t,r.lic.c)+filaC("pap","Papelera",r.pap.t)+filaC("niv","Niveles",r.niv.t)+filaC("inf","Avisar de un fallo","Copia un informe de la app y del móvil para mandarlo")+'</div>'; }
raiz.querySelector("#iniMas").addEventListener("click",e=>{ const b=e.target.closest("[data-s]"); if(b&&window.MAS) MAS.abrir(b.dataset.s,true); });
raiz.querySelector("#iniLic").addEventListener("click",()=>{ if(window.MAS) MAS.abrir("lic",true); });
["mp-lic","mp-papelera","mp-cuaderno"].forEach(n=>window.addEventListener(n,()=>cuaderno()));
async function espacio(){ try{ if(!(navigator.storage&&navigator.storage.estimate)) return; const s=await navigator.storage.estimate(), u=(s.usage||0)/1e6; raiz.querySelector("#iniEsp").textContent=u>1?"Mapas guardados en este móvil: "+tam(u)+".":""; }catch(e){} }
// ¿hay versión nueva de la app o de algún embalse?
async function novedades(){ let j=null; try{ const ct=new AbortController(), t=setTimeout(()=>ct.abort(),9000), r=await fetch("embalses.json?_="+Date.now(),{cache:"no-store",signal:ct.signal}); clearTimeout(t); if(r.ok) j=await r.json(); }catch(e){}
  if(!j||!j.e) return; cat=j; pon("mp_cat",j); pinta(); cuaderno();
  for(const e of EMBS) if(nueva(e.id)&&hay) peso(e).then(p=>{ if(p!=null){ pesos[e.id]=p; pinta(); } });
  // la app: se guarda la versión nueva y se recarga sola, una vez
  if(j.app&&j.app.v&&APPV&&j.app.v!==APPV){ let ya=null; try{ ya=sessionStorage.getItem("mp_rl"); }catch(e){} if(ya===j.app.v) return;
    try{ if(hay){ const rs=await Promise.all(j.app.archivos.map(p=>fetch(p+"?_="+j.app.v,{cache:"no-store"}))); if(rs.some(r=>!r.ok)) return; const c=await caches.open("mp-app"); await Promise.all(rs.map((r,i)=>c.put(abs(j.app.archivos[i]),r.clone()))); const k=j.app.archivos.indexOf("index.html"); if(k>=0) await c.put(abs("./"),rs[k].clone()); }
      try{ sessionStorage.setItem("mp_rl",j.app.v); }catch(e){}
      const recarga=()=>{ if(marcha.size){ setTimeout(recarga,1500); return; } location.reload(); }; aviso("Hay una versión nueva de la app. Se actualiza sola en un momento…"); setTimeout(recarga,900);
    }catch(e){} } }
(async()=>{ lista(); cuaderno(); await repasa(); lista(); espacio();
  if(window.PIDE){ const e=EMBS.find(x=>x.id===window.PIDE); if(e){ aviso("Para abrir "+e.nombre+" hay que descargarlo primero en este móvil."); const t=L.querySelector('[data-id="'+e.id+'"]'); if(t&&t.scrollIntoView) t.scrollIntoView({block:"center"}); } }
  novedades(); })();
window.addEventListener("pageshow",e=>{ if(e.persisted){ repasa().then(()=>pinta()); } });
})();
