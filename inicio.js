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
const marcha=new Map(); let pinta=()=>{}, luz=null; const cuenta=(id,J,fin)=>{ try{ window.dispatchEvent(new CustomEvent("mp-baja",{detail:{id,J,fin:!!fin}})); }catch(e){} };   // el mapa abierto y la ficha de España siguen así la descarga
const conLuz=async()=>{ try{ if(marcha.size&&!luz&&navigator.wakeLock) luz=await navigator.wakeLock.request("screen"); else if(!marcha.size&&luz){ luz.release(); luz=null; } }catch(e){ luz=null; } };
let ALT3=null; async function listaAlt(){ if(ALT3) return ALT3; try{ const r=await fetch("alt/lista.json?_="+Date.now(),{cache:"no-store"}); ALT3=r.ok?await r.json():{}; }catch(e){ ALT3={}; } return ALT3; }
async function manifiesto(emb){ const r=await fetch(emb.base+"archivos.json?_="+Date.now(),{cache:"no-store"}); if(!r.ok) throw new Error("lista"); return r.json(); }
async function estadoDe(C,emb){ try{ const r=await C.match(abs(emb.base+"_estado.json")); if(r) return await r.json(); }catch(e){} return {}; }
async function bajar(emb){ const id=emb.id; if(marcha.has(id)||!hay) return; const J={fase:"lista",parar:false}; marcha.set(id,J); conLuz(); const di=o=>{ Object.assign(J,o); pinta(id); cuenta(id,J); };
  try{ di({});
    try{ if(navigator.storage&&navigator.storage.persist) navigator.storage.persist().catch(()=>{}); }catch(e){}
    const man=await manifiesto(emb), C=await caches.open(nomC(id)), K0=abs(emb.base+"_estado.json"), est=await estadoDe(C,emb);
    try{ const A=(await listaAlt())[id]; if(A){ man.archivos.push((emb.base?"../../":"")+"alt/"+id+".png"); (man.h=man.h||[])[man.archivos.length-1]=A[0]; (man.t=man.t||[])[man.archivos.length-1]=A[1]; } }catch(e){}   // relieve fino para el 3D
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
    { const fuera=/^https?:/.test(emb.base)?abs(emb.base+"../../"):null; for(const rq of await C.keys()){ const u=rq.url.split("?")[0]; if((rq.url.indexOf(location.origin)===0||(fuera&&rq.url.indexOf(fuera)===0))&&!vivos.has(u)) await C.delete(rq); } }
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
  finally{ marcha.delete(id); conLuz(); J.fin=Date.now(); ult.set(id,J); pinta(id); cuenta(id,J,true);
    try{ if(window.MAS&&(J.fase==="error"||J.fase==="faltan")) MAS.nota("Descarga de "+emb.nombre,J.fase==="faltan"?"han faltado "+J.ff+" de "+J.ft+" archivos del detalle fino":(J.txt||"")+(J.exc?" ["+J.exc+"]":"")+(J.lleno?" [sin sitio]":"")+(navigator.onLine?"":" [sin red]")); }catch(e){} } }
const ult=new Map();   // cómo acabó la última descarga de cada embalse en esta sesión
async function borrar(id){ try{ await caches.delete(nomC(id)); }catch(e){} quita("mp_dl_"+id); ult.delete(id); pinta(); }
// lo que el móvil dice tener y ya no está (el sistema puede vaciar el almacén) se desmarca
async function repasa(){ if(!hay) return; for(const e of EMBS){ if(info(e.id)){ let ok=false; try{ ok=await caches.has(nomC(e.id)); }catch(x){ ok=true; } if(!ok) quita("mp_dl_"+e.id); } } }
// cuánto pesa una actualización: lo que cambia entre lo guardado y la lista nueva
async function peso(emb){ try{ const man=await manifiesto(emb), est=await estadoDe(await caches.open(nomC(emb.id)),emb); let b=0; man.archivos.forEach((p,i)=>{ if(est[p]!==((man.h||[])[i]||man.v)) b+=(man.t||[])[i]||0; }); (man.extra||[]).forEach((p,i)=>{ if(est[p]!==((man.he||[])[i]||man.v)) b+=(man.te||[])[i]||0; }); return b/1e6; }catch(e){ return null; } }

window.MP={ hay, info, urlTes, bajar, borrar, nomC, marcha:id=>marcha.get(id) };
if("serviceWorker" in navigator){ try{ navigator.serviceWorker.register("sw.js").catch(()=>{}); }catch(e){} }
if(!window.INICIO) return;

// ---------- pantalla de inicio
let cat=lee("mp_cat",null), filtro="", pesos={}, confirma=null, cuenca=lee("mp_cuenca","")||"";
const CU=window.CUENCAS||{}; if(cuenca&&!EMBS.some(e=>e.ch===cuenca)) cuenca="";
const norm=t=>String(t).toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g,"");
const raiz=document.createElement("main"); raiz.id="inicio"; raiz.className="ini";
raiz.innerHTML='<header class="ini-cab"><img src="icono-192.png" alt="" width="52" height="52"><div><h1>Hondo</h1><p>El fondo de tus embalses, al nivel de hoy</p></div></header>'
  +'<p class="ini-txt">'+(hay?"Con conexión se abre cualquiera sin descargarlo. Descarga solo los que vayas a usar donde no hay cobertura.":"Elige un embalse. Este navegador no deja guardar mapas, así que se abrirán tirando de internet.")+'</p>'
  +'<label class="ini-bus"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.6-3.6"/></svg><input id="iniQ" type="search" placeholder="Embalse, pueblo, provincia o cuenca" autocomplete="off" autocapitalize="off" spellcheck="false" aria-label="Buscar por embalse, provincia o cuenca"></label><div id="iniTp" class="ini-tp" role="group" aria-label="Ver la lista, el mapa o los ríos"></div><div id="iniCu" class="ini-cu" role="group" aria-label="Filtrar por cuenca hidrográfica"></div>'
  +'<div id="iniAv" class="ini-av" hidden></div><button id="iniLic" class="ini-lic" hidden></button><div id="iniE" class="esp" hidden></div><div id="iniL"></div><div id="iniR" hidden></div><div id="iniMas"></div>'
  +'<footer class="ini-pie"><p>Tus capturas y tus marcas se guardan aparte: no se pierden al quitar o actualizar un embalse.</p><p id="iniNiv"></p><p id="iniEsp"></p><p>Versión '+esc(APPV.replace(/^(\d\d)(\d\d)(\w?)$/,"$1‑$2 $3").trim())+'</p></footer>';
document.body.appendChild(raiz);
const L=raiz.querySelector("#iniL"), av=raiz.querySelector("#iniAv");
// ---- ríos: tramos que las confederaciones dan por navegables (rios.json), con el tramo dibujado, las normas y cómo llegar
const R=raiz.querySelector("#iniR"), Tp=raiz.querySelector("#iniTp"), intro=raiz.querySelector(".ini-txt"); let tipo=window.PIDE?"emb":lee("mp_tipo","emb"), RIOS=null, hoja=null;
const km=v=>v==null?"":(v>=100?String(Math.round(v)):String(Math.round(v*10)/10).replace(".",","))+" km", may=t=>t.charAt(0).toUpperCase()+t.slice(1), nomRio=t=>(/^Rivera/.test(t.rio)?"":"Río ")+t.rio;
const navTxt=t=>t.ch==="tajo"?(t.cupo?"Cupo de "+t.cupo+" embarcaciones a remo, sin motor, y solo de abril a septiembre.":"Solo sin motor: remo, vela, kayak o pato. Con motor, no."):("Se puede con "+t.nav+"."+(t.nota?" "+may(t.nota)+".":""));
const navCorto=t=>t.ch==="tajo"?(t.cupo?"solo a remo, con cupo y de abril a septiembre":"solo sin motor"):t.nav;
function linea(t){ if(t._P) return t._P; const l=t.l||[], P=[]; let a=0,b=0; for(let i=0;i<l.length;i+=2){ a+=l[i]; b+=l[i+1]; P.push([a/1e5,b/1e5]); } return t._P=P; }
function encaja(P,w,h,m){ let a0=90,a1=-90,o0=180,o1=-180; for(const p of P){ if(p[0]<a0)a0=p[0]; if(p[0]>a1)a1=p[0]; if(p[1]<o0)o0=p[1]; if(p[1]>o1)o1=p[1]; }
  const k=Math.cos((a0+a1)/2*Math.PI/180), W=Math.max((o1-o0)*k,1e-5), H=Math.max(a1-a0,1e-5), s=Math.min((w-2*m)/W,(h-2*m)/H), ox=(w-W*s)/2, oy=(h-H*s)/2, xy=p=>[ox+(p[1]-o0)*k*s,oy+(a1-p[0])*s];
  return {xy,s,d:"M"+P.map(p=>{ const q=xy(p); return q[0].toFixed(1)+" "+q[1].toFixed(1); }).join("L")}; }
function tarjetaRio(t){ const P=linea(t), ic='<svg class="ini-m rio-m" viewBox="0 0 56 56" aria-hidden="true"><path d="'+(P.length>1?encaja(P,56,56,9).d:"M9 23c6.3-6 12.7-6 19 0s12.7 6 19 0M9 35c6.3-6 12.7-6 19 0s12.7 6 19 0")+'"/></svg>';
  return '<article class="ini-t rio" data-rid="'+t.id+'"><div class="ini-f">'+ic+'<div class="ini-n"><h3>'+esc(t.t)+'</h3><p>'+esc([km(t.km),t.prov].filter(Boolean).join(" · "))+'</p><p class="ini-h">'+esc(may(navCorto(t)))+'</p></div><button class="ini-b" data-a="rio" aria-label="Ver '+esc(nomRio(t)+": "+t.t)+'">Ver</button></div></article>'; }
function listaRios(){ const q=norm(filtro.trim()), ve=RIOS.tramos.filter(t=>(!cuenca||t.ch===cuenca)&&(!q||norm("rio "+t.rio+" "+t.t+" "+t.prov+" "+t.de+" "+t.hasta+(CU[t.ch]?" cuenca del "+CU[t.ch].n:"")).indexOf(q)>=0));
  let h="", ant=null; for(const t of ve){ const g=t.ch+"|"+t.rio; if(g!==ant){ ant=g; h+='<h2>'+esc(nomRio(t))+(CU[t.ch]&&!cuenca?' <span>· cuenca del '+esc(CU[t.ch].n)+'</span>':'')+'</h2>'; } h+=tarjetaRio(t); }
  if(!ve.length) h='<p class="ini-nada">'+(q?"No hay ningún tramo de río con ese nombre"+(cuenca?" en la cuenca del "+CU[cuenca].n:"")+".":"Aún no hay tramos de río de esa cuenca.")+'</p>';
  R.innerHTML=h+'<p class="rio-av">'+esc(RIOS.aviso||"")+'</p>'; }
function pintaTp(){ const b=(k,n,c)=>'<button data-tp="'+k+'" aria-pressed="'+(tipo===k)+'">'+n+(c?' <span>'+c+'</span>':'')+'</button>'; Tp.innerHTML=b("emb","Embalses",EMBS.length)+(window.ESP?b("esp","Mapa"):"")+(RIOS?b("rio","Ríos",RIOS.tramos.length):""); }
// ---- España entera con todos los embalses (espana.js): los filtros de arriba valen también aquí
let VISOR=null; const cajaE=raiz.querySelector("#iniE"); function mapaE(ve){ const l=ve.length<EMBS.length?ve.map(e=>e.id):null; if(!VISOR){ cajaE.hidden=false; VISOR=ESP.visor(cajaE,{lineas:()=>RIOS&&RIOS.tramos.map(linea).filter(p=>p.length>1)}); } VISOR.filtra(l); const c=l?l.join():""; if(c!==mapaE.c){ if(l&&l.length&&mapaE.c!==undefined) VISOR.encaja(l); mapaE.c=c; } }
function cierraRio(){ if(hoja){ hoja.remove(); hoja=null; document.documentElement.classList.remove("rio-ab"); } }
function dSeg(y,a,b,k){ const ax=(a[1]-y[1])*k,ay=a[0]-y[0],bx=(b[1]-y[1])*k,by=b[0]-y[0],dx=bx-ax,dy=by-ay,l=dx*dx+dy*dy,t=l?Math.max(0,Math.min(1,-(ax*dx+ay*dy)/l)):0; return Math.hypot(ax+t*dx,ay+t*dy)*111.32; }
function dondeEstoy(t){ const el=hoja&&hoja.querySelector("#rioGps"); if(!el) return; if(!navigator.geolocation){ el.textContent="Este navegador no da la posición."; return; } el.textContent="Buscando tu posición…";
  navigator.geolocation.getCurrentPosition(g=>{ if(!hoja) return; const yo=[g.coords.latitude,g.coords.longitude], P=linea(t), k=Math.cos(yo[0]*Math.PI/180); let m=1e9; for(let i=1;i<P.length;i++){ const d=dSeg(yo,P[i-1],P[i],k); if(d<m) m=d; }
    el.textContent=m<0.1?"Estás en el tramo.":"Estás a "+km(m)+" del tramo, en línea recta."; const gy=hoja.querySelector("#rioYo"); if(gy){ const q=encaja(P,360,218,22).xy(yo), x=q[0].toFixed(1), y=q[1].toFixed(1); gy.innerHTML=(q[0]>=4&&q[0]<=356&&q[1]>=4&&q[1]<=214)?'<circle class="rio-yo2" cx="'+x+'" cy="'+y+'" r="12"/><circle class="rio-yo" cx="'+x+'" cy="'+y+'" r="5.5"/>':""; } },
    e=>{ if(hoja) el.textContent=e&&e.code===1?"No hay permiso para ver la posición.":"No he podido saber tu posición."; },{enableHighAccuracy:true,timeout:15000,maximumAge:30000}); }
function abreRio(id){ const t=RIOS&&RIOS.tramos.find(x=>x.id===id); if(!t) return; cierraRio(); const P=linea(t), cu=RIOS.cuencas[t.ch]||{}, nom=nomRio(t), ext=!!(t.a||t.b||t.ua||t.ub)||/nacimiento/.test(t.de)&&t.hasta!=="su desembocadura"; let dib="";
  if(P.length>1){ const w=360,h=250,E=encaja(P,w,h-32,22), a=E.xy(P[0]), b=E.xy(P[P.length-1]), kp=111.32/E.s, bar=[0.2,0.5,1,2,5,10,20,50].find(v=>v/kp>=46)||50, bw=(bar/kp).toFixed(1);
    dib='<figure class="rio-fig"><svg viewBox="0 0 '+w+' '+h+'" role="img" aria-label="Dibujo del tramo, con el norte arriba"><path class="rio-l" d="'+E.d+'"/>'+(ext?'<circle class="rio-a" cx="'+a[0].toFixed(1)+'" cy="'+a[1].toFixed(1)+'" r="6"/><circle class="rio-b" cx="'+b[0].toFixed(1)+'" cy="'+b[1].toFixed(1)+'" r="6.5"/>':'')
      +'<g class="rio-esc"><rect x="6" y="'+(h-38)+'" width="'+(+bw+18).toFixed(1)+'" height="32" rx="7"/><path d="M14 '+(h-13)+'v-5m0 5h'+bw+'m0 0v-5"/><text x="14" y="'+(h-23)+'">'+String(bar).replace(".",",")+' km</text></g><g class="rio-n"><path d="M'+(w-20)+' 33V13m-5.5 6.5 5.5-6.5 5.5 6.5"/><text x="'+(w-20)+'" y="46" text-anchor="middle">N</text></g><g id="rioYo"></g></svg>'
      +'<figcaption>'+(ext?'<span><i class="rio-a"></i>Inicio</span><span><i class="rio-b"></i>Final</span>':'')+'<span>Trazado del cauce: OpenStreetMap</span></figcaption></figure><p class="rio-gps"><button class="ini-b" data-gps="1">Ver dónde estoy</button><span id="rioGps" aria-live="polite"></span></p>'; }
  const co=(p,u)=>p?'<small>'+p[0].toFixed(5)+', '+p[1].toFixed(5)+(u?' · UTM 30: X '+u[0].toLocaleString("es-ES")+', Y '+u[1].toLocaleString("es-ES"):'')+'</small>':'', ir=(p,x)=>p?'<a class="ini-b" target="_blank" rel="noopener" href="https://www.google.com/maps/dir/?api=1&destination='+p[0]+','+p[1]+'">'+x+'</a>':'';
  const pes=(t.ca||[]).map(c=>{ const o=RIOS.pesca&&RIOS.pesca[c]; return o?'<li><b>'+esc(o.n)+'.</b> '+esc(o.f)+'. <a target="_blank" rel="noopener" href="'+esc(o.url)+'">Abrir la orden</a></li>':""; }).join("");
  hoja=document.createElement("div"); hoja.className="rio-hj"; hoja.setAttribute("role","dialog"); hoja.setAttribute("aria-modal","true"); hoja.setAttribute("aria-label",nom+": "+t.t);
  hoja.innerHTML='<div class="rio-in"><button class="rio-x" data-x="1"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m15 5-7 7 7 7"/></svg>Ríos</button><p class="rio-r"><span>'+esc(nom)+'</span>'+(window.cuencaHtml?cuencaHtml({ch:t.ch},true):'')+'</p><h2 class="rio-t">'+esc(t.t)+'</h2><p class="rio-s">'+esc([t.km!=null?km(t.km)+" de río":"",t.prov].filter(Boolean).join(" · "))+'</p>'+dib
    +'<section><h3>El tramo</h3>'+(t.hasta?'<p><b>Empieza:</b> '+esc(t.de)+'. '+co(t.a,t.ua)+'</p><p><b>Acaba:</b> '+esc(t.hasta)+'. '+co(t.b,t.ub)+'</p>':'<p>'+esc(t.de)+'.</p>')+(t.nota&&t.ch==="tajo"?'<p class="rio-nt">'+esc(may(t.nota))+'.</p>':'')+((t.a||t.b)?'<p class="rio-ir">'+ir(t.a,"Cómo llegar al inicio")+ir(t.b,"Cómo llegar al final")+'</p>':'')+'</section>'
    +'<section><h3>Navegar</h3><p class="rio-nv">'+esc(navTxt(t))+'</p><ul>'+(cu.p||[]).map(x=>'<li>'+esc(x)+'</li>').join("")+'</ul><p class="rio-f">'+esc(cu.f||"")+'. '+(cu.url?'<a target="_blank" rel="noopener" href="'+esc(cu.url)+'">Abrir la norma</a>':'')+'</p></section>'
    +'<section><h3>Pescar</h3><p>'+((t.ca||[]).length>1?"El tramo pasa por dos comunidades y en cada parte manda su orden de vedas:":"Manda la orden de vedas de su comunidad:")+'</p><ul>'+pes+'</ul><p class="rio-nt">Esta ficha todavía no cruza el tramo con los vedados, cotos, tramos sin muerte y aguas trucheras de la orden. Míralo en ella antes de ir.</p></section></div>';
  raiz.appendChild(hoja); document.documentElement.classList.add("rio-ab"); try{ history.pushState({rio:id},""); }catch(e){}
  hoja.addEventListener("click",ev=>{ if(ev.target.closest("[data-x]")){ let st=null; try{ st=history.state; }catch(e){} if(st&&st.rio) history.back(); else cierraRio(); } else if(ev.target.closest("[data-gps]")) dondeEstoy(t); });
  hoja.tabIndex=-1; try{ hoja.focus({preventScroll:true}); }catch(e){} }
window.addEventListener("popstate",()=>cierraRio());
Tp.addEventListener("click",ev=>{ const b=ev.target.closest("[data-tp]"); if(!b) return; tipo=b.dataset.tp; pon("mp_tipo",tipo); if(cuenca&&!(tipo==="rio"?RIOS.tramos:EMBS).some(e=>e.ch===cuenca)){ cuenca=""; pon("mp_cuenca",""); } lista(); });
R.addEventListener("click",ev=>{ const t=ev.target.closest("[data-rid]"); if(t&&ev.target.closest(".ini-f")) abreRio(t.dataset.rid); });
fetch("rios.json").then(r=>r.ok?r.json():null).then(j=>{ if(j&&j.tramos&&j.tramos.length){ RIOS=j; lista(); } }).catch(()=>{});

const nueva=id=>{ const i=info(id), c=cat&&cat.e&&cat.e[id]; return !!(i&&c&&c.v&&i.v!==c.v); };
function tarjeta(e){ const id=e.id, i=info(id), J=marcha.get(id), U=ult.get(id), c=cat&&cat.e&&cat.e[id], hayN=nueva(id);
  const pesoT=i?(i.mb||0)+((c&&c.fn)?c.fmb*Math.min(1,(i.fn||0)/c.fn):0):(c?c.mb+c.fmb:0), sub=esc(e.donde)+(pesoT?" · "+(i?"":"unos ")+tam(pesoT):"");
  const hy=c&&c.hoy, nivel=hy?'<p class="ini-h">'+String(hy.pct).replace(".",",")+' %'+(hy.bajo==null?"":" · ")+(hy.bajo==null?"":hy.bajo<0.05?"lleno":"−"+String(hy.bajo).replace(".",",")+" m")+'</p>':"";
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
  else { const red=navigator.onLine!==false; boton=red?'<button class="ini-b pri" data-a="abrir">Abrir</button>':'<span class="ini-sin">Sin conexión</span>'; if(red&&!(U&&(U.fase==="error"||U.fase==="parado"))) pie='<p class="ini-est fin"><button class="ini-l" data-a="bajar">Descargar para usarlo sin cobertura</button></p>'; if(U&&U.fase==="error") pie='<p class="ini-est mal">'+esc(U.txt)+(red?' <button class="ini-b min" data-a="bajar">Reintentar</button>':'')+'</p>'; else if(U&&U.fase==="parado") pie='<p class="ini-est">Descarga parada. <button class="ini-b min" data-a="bajar">Seguir</button></p>'; }
  return '<article class="ini-t'+(i?" si":"")+(window.PIDE===id?" pide":"")+'" data-id="'+id+'"><div class="ini-f"><img class="ini-m" src="mini/'+id+'.jpg" alt="" width="64" height="64" loading="lazy"><div class="ini-n"><h3>'+esc(e.nombre)+'</h3><p>'+sub+'</p>'+(window.cuencaHtml?'<p class="ini-c">'+cuencaHtml(e)+'</p>':"")+nivel+'</div>'+boton+'</div>'+pie+'</article>'; }
// si lo que buscas no es un embalse, puede ser un pueblo: se pregunta dónde está y salen los embalses más cercanos
const PUE={}; let pueT=null;
function cerca(t){ const k=norm(t), P=PUE[k], km=(a,b,c,d)=>{ const r=Math.PI/180, x=(d-b)*r*Math.cos((a+c)/2*r), y=(c-a)*r; return Math.hypot(x,y)*6371; };
  if(P===undefined){ clearTimeout(pueT); if(navigator.onLine===false) return ""; pueT=setTimeout(()=>{ fetch("https://geocoding-api.open-meteo.com/v1/search?count=5&language=es&countryCode=ES&name="+encodeURIComponent(t)).then(r=>r.json()).then(j=>{ PUE[k]=(j.results||[]).filter(x=>x.country_code==="ES")[0]||null; },()=>{}).then(()=>{ if(norm(filtro.trim())===k&&PUE[k]) lista(); }); },600); return ""; }
  if(!P) return ""; const V=EMBS.filter(e=>e.lat&&e.lon).map(e=>({e,d:km(P.latitude,P.longitude,e.lat,e.lon)})).sort((a,b)=>a.d-b.d).slice(0,6); return '<h2>Cerca de '+esc(P.name)+(P.admin2&&P.admin2!==P.name?" ("+esc(P.admin2)+")":"")+'</h2>'+V.map(v=>'<p class="ini-km">A '+Math.round(v.d)+' km en línea recta</p>'+tarjeta(v.e)).join(""); }
function lista(){ pintaTp(); const enR=!!(RIOS&&tipo==="rio"), enE=!!(window.ESP&&tipo==="esp"); L.hidden=enR||enE; R.hidden=!enR; cajaE.hidden=!enE; if(intro) intro.hidden=enR||enE; if(!enE&&window.ESP) ESP.cierraFicha(); { const iq=raiz.querySelector("#iniQ"); if(iq) iq.placeholder=enR?"Río, provincia o cuenca":"Embalse, pueblo, provincia o cuenca"; } if(enR) listaRios();
  const q=norm(filtro.trim()), ve=EMBS.filter(e=>(!cuenca||e.ch===cuenca)&&(!q||norm(e.nombre+" "+e.donde+" "+(e.lugar||"")+(CU[e.ch]?" cuenca del "+CU[e.ch].n+" confederacion hidrografica":"")+" "+(e.nv||"")).indexOf(q)>=0)), a=ve.filter(e=>info(e.id)||marcha.has(e.id)).sort((x,y)=>((info(y.id)||{}).t||9e15)-((info(x.id)||{}).t||9e15)), b=ve.filter(e=>a.indexOf(e)<0).sort((x,y)=>x.nombre.localeCompare(y.nombre,"es"));
  const nn=EMBS.filter(e=>nueva(e.id)&&!marcha.has(e.id));
  let h=""; if(nn.length>1) h+='<p class="ini-todo">Hay novedades en '+nn.length+' embalses. <button class="ini-b min" data-a="todos">Actualizar todos</button></p>';
  { const hb_=(lee("mp_barco",{})||{}).emb, H_=hb_?ve.filter(e=>e.id===hb_):[], a_=a.filter(e=>H_.indexOf(e)<0), rec=hay?lee("mp_rec",[]):[], c_=b.filter(e=>H_.indexOf(e)<0&&rec.indexOf(e.id)>=0).sort((x,y)=>rec.indexOf(x.id)-rec.indexOf(y.id)).slice(0,4), b_=b.filter(e=>H_.indexOf(e)<0&&c_.indexOf(e)<0);       // el embalse habitual de «Tu barco», el primero
    if(H_.length) h+='<h2>Tu embalse habitual</h2>'+H_.map(tarjeta).join(""); if(a_.length) h+='<h2>En este móvil</h2>'+a_.map(tarjeta).join(""); if(c_.length) h+='<h2>Abiertos hace poco</h2>'+c_.map(tarjeta).join(""); if(b_.length) h+='<h2>'+(a.length||c_.length?"Todos los demás":"Embalses")+'</h2>'+b_.map(tarjeta).join(""); }
  if(enE) mapaE(ve);
  if(!ve.length) h='<p class="ini-nada">'+(q?"No hay ningún embalse con ese nombre"+(cuenca?" en la cuenca del "+CU[cuenca].n:"")+".":"Aún no hay embalses de esa cuenca.")+'</p>'+(q.length>2&&!cuenca?cerca(filtro.trim()):""); L.innerHTML=h;
  { const el=raiz.querySelector("#iniCu"), n={}; (enR?RIOS.tramos:EMBS).forEach(e=>{ if(CU[e.ch]) n[e.ch]=(n[e.ch]||0)+1; }); const ks=Object.keys(n).sort((a,b)=>n[b]-n[a]||CU[a].n.localeCompare(CU[b].n,"es"));
    if(el) el.innerHTML=ks.length>1?'<button data-cu="" aria-pressed="'+(!cuenca)+'">Todas</button>'+ks.map(k=>'<button data-cu="'+k+'" aria-pressed="'+(cuenca===k)+'"><i style="background:'+CU[k].c+'"></i>'+CU[k].n+' <span>'+n[k]+'</span></button>').join(""):""; }
  { const fs=EMBS.map(e=>cat&&cat.e&&cat.e[e.id]&&cat.e[e.id].hoy&&cat.e[e.id].hoy.f).filter(Boolean).map(f=>f.slice(6,10)+f.slice(3,5)+f.slice(0,2)).sort(), d=f=>f.slice(6,8)+"/"+f.slice(4,6), el=raiz.querySelector("#iniNiv"); if(el) el.textContent=fs.length?"En turquesa, lo lleno que está cada embalse y los metros que le faltan para llenarse. Es el último dato que tengo de cada uno y se pone al día solo cuando sale uno oficial más nuevo: "+(fs[0]===fs[fs.length-1]?"del "+d(fs[0]):"del "+d(fs[0])+" al "+d(fs[fs.length-1]))+".":""; } }
// ---- NIVEL (N1) en la pantalla de inicio: las tarjetas toman el dato más nuevo de nivel.json con las mismas reglas que el mapa
  const NIV_URL=window.NIV_URL||"https://oscar2324233.github.io/hondo-datos-1/nivel.json", NIV_URL2=window.NIV_URL2||"https://raw.githubusercontent.com/Oscar2324233/hondo-datos-1/main/nivel.json", nivEnt=v=>typeof v==="number"&&Math.abs(v-Math.round(v))<0.0005;
  function nivCat(){ const N=lee("mp_nivel",null); if(!N||!N.e||!cat||!cat.e) return; for(const id in N.e){ const c=cat.e[id], q=N.e[id]; if(!c||!c.hoy||!(c.cap>0)||!q||!(q.hm3>=0)||!/^\d{4}-\d\d-\d\d$/.test(q.f||"")) continue;
      const h=c.hoy0||c.hoy, f=String(h.f||""), iso=/^\d\d-\d\d-\d{4}$/.test(f)?f.slice(6)+"-"+f.slice(3,5)+"-"+f.slice(0,2):""; if((iso&&q.f<=iso)||q.hm3>c.cap*1.15) continue; if(q.s==="bol"&&nivEnt(q.hm3)&&c.cap<100&&!nivEnt(h.hm3)) continue;
      const pct=Math.min(100,Math.round(q.hm3/c.cap*1000)/10); let bajo=null; if(Array.isArray(c.bj)&&c.bj.length===21){ const t=Math.max(0,Math.min(20,pct/5)), i=Math.min(19,Math.floor(t)); bajo=Math.round((c.bj[i]+(c.bj[i+1]-c.bj[i])*(t-i))*10)/10; } else if(Math.abs(pct-h.pct)<0.06) bajo=h.bajo;
      if(!c.hoy0) c.hoy0=c.hoy; c.hoy={pct,bajo,f:q.f.slice(8)+"-"+q.f.slice(5,7)+"-"+q.f.slice(0,4),hm3:q.hm3,auto:1}; } }
  function nivBaja(){ if(!navigator.onLine||(/^(127\.0\.0\.1|localhost)$/.test(location.hostname)&&!window.NIV_PRUEBA)) return; const hoy=new Date(), d=hoy.getFullYear()+"-"+String(hoy.getMonth()+1).padStart(2,"0")+"-"+String(hoy.getDate()).padStart(2,"0"), c=lee("mp_nivel",null); if(c&&c._d===d&&Date.now()-(c._t||0)<6*3600e3) return;
    const baja=u=>fetch(u+"?_="+Date.now(),{cache:"no-store"}).then(r=>r.ok?r.json():Promise.reject(new Error("sin fichero"))).then(N=>N&&N.e?N:Promise.reject(new Error("vacío")));
    baja(NIV_URL).catch(()=>baja(NIV_URL2)).then(N=>{ N._d=d; N._t=Date.now(); pon("mp_nivel",N); pinta(); }).catch(()=>{}); }
  setTimeout(nivBaja,1500);
  let tP=0; pinta=id=>{ if(id&&marcha.has(id)&&Date.now()-tP<140){ clearTimeout(pinta.t); pinta.t=setTimeout(()=>pinta(),160); return; } tP=Date.now(); const a=document.activeElement, enQ=a&&a.id==="iniQ"; try{ nivCat(); }catch(e){} lista(); if(!enQ&&a&&a.dataset&&a.dataset.a){ const t=a.closest&&a.closest("[data-id]"), n=t&&L.querySelector('[data-id="'+t.dataset.id+'"] [data-a="'+a.dataset.a+'"]'); if(n) try{ n.focus({preventScroll:true}); }catch(e){} } };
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
  el.innerHTML='<h2>Cuaderno</h2><div class="ini-g">'+filaC("lic","Licencias y permisos",r.lic.t,r.lic.c)+filaC("pap","Papelera",r.pap.t)+filaC("niv","Niveles",r.niv.t)+filaC("inf","Avisar de un fallo","Copia un informe de la app y del móvil para mandarlo")+'</div>'+(M.EXF?'<div class="ini-g" style="margin-top:12px">'+M.EXF.map(f=>filaC(f[0],f[1],f[2])).join("")+'</div>':""); }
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
  if(window.PIDE){ const e=EMBS.find(x=>x.id===window.PIDE); if(e){ aviso("Ahora no hay conexión y "+e.nombre+" no está descargado en este móvil. Con conexión se abre sin descargarlo."); const t=L.querySelector('[data-id="'+e.id+'"]'); if(t&&t.scrollIntoView) t.scrollIntoView({block:"center"}); } }
  novedades(); })();
["online","offline"].forEach(n=>window.addEventListener(n,()=>pinta()));
window.addEventListener("pageshow",e=>{ if(e.persisted){ repasa().then(()=>pinta()); } });
})();
