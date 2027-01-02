// Hondo: cuaderno (licencias y permisos, papelera, niveles, informe de fallos) y recorrido guiado.
// Vale igual en la pantalla de inicio que dentro de un embalse.
(()=>{
"use strict";
const EMBS=window.EMBS||[];
const lee=(k,d)=>{ try{ const v=JSON.parse(localStorage.getItem(k)); return v==null?d:v; }catch(e){ return d; } }, pon=(k,v)=>{ try{ localStorage.setItem(k,JSON.stringify(v)); }catch(e){} };
const esc=t=>String(t==null?"":t).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const num=(v,d)=>Number(v).toLocaleString("es-ES",{minimumFractionDigits:d||0,maximumFractionDigits:d||0,useGrouping:true});
const DIA=864e5, hoy0=()=>{ const d=new Date(); d.setHours(12,0,0,0); return d; };
const fLarga=f=>new Date(String(f).slice(0,10)+"T12:00:00").toLocaleDateString("es-ES",{day:"numeric",month:"long",year:"numeric"});
const fCorta=t=>new Date(t).toLocaleDateString("es-ES",{day:"numeric",month:"short"});
const plural=(n,u,us)=>n+" "+(n===1?u:(us||u+"s")), uid=()=>Date.now().toString(36)+Math.random().toString(36).slice(2,6);
const emit=n=>{ try{ window.dispatchEvent(new CustomEvent(n)); }catch(e){} };

// ---------- licencias y permisos (se guardan en este móvil)
const ZP={clm:"Castilla‑La Mancha",ext:"Extremadura",and:"Andalucía",val:"Comunitat Valenciana",mad:"Madrid",cyl:"Castilla y León",ara:"Aragón",mur:"Murcia",cat:"Cataluña",can:"Cantabria",gal:"Galicia",nav:"Navarra"};
const ZN={tajo:"Tajo",guadiana:"Guadiana",guadalquivir:"Guadalquivir",jucar:"Júcar",ebro:"Ebro",duero:"Duero",segura:"Segura",minosil:"Miño‑Sil"};
const TL={pesca:"Licencia de pesca",nav:"Permiso de navegación",otro:"Otro papel"};
const lics=()=>lee("mp_lic",[]).filter(l=>l&&l.id&&/^\d{4}-\d\d-\d\d$/.test(l.f||""));
const diasA=f=>Math.round((new Date(f+"T12:00:00")-hoy0())/DIA);
const lista2=a=>a.length<2?a.join(""):a.slice(0,-1).join(", ")+" y "+a[a.length-1];
const nomLic=l=>l.n||(l.t==="pesca"?"Licencia de pesca"+((l.z||[]).length?" de "+lista2(l.z.map(k=>ZP[k]||k)):""):l.t==="nav"?"Navegación"+((l.z||[]).length?" en el "+lista2(l.z.map(k=>ZN[k]||k)):""):"Papel");
function estLic(l){ const d=diasA(l.f); return d<0?{c:"mal",d,t:"Caducó el "+fLarga(l.f)}:d===0?{c:"mal",d,t:"Caduca hoy"}:d<=30?{c:"ojo",d,t:"Caduca en "+plural(d,"día")+" (el "+fLarga(l.f)+")"}:{c:"bien",d,t:"En regla hasta el "+fLarga(l.f)}; }
// lo que caduca pronto o ya ha caducado, para avisar al abrir
function licAvisos(){ return lics().map(l=>({l,e:estLic(l)})).filter(x=>x.e.c!=="bien").sort((a,b)=>a.e.d-b.e.d).map(x=>({c:x.e.c,t:nomLic(x.l)+": "+x.e.t.charAt(0).toLowerCase()+x.e.t.slice(1)+".",b:nomLic(x.l)+": "+(x.e.d<0?"ha caducado":x.e.d===0?"caduca hoy":"caduca en "+plural(x.e.d,"día"))+"."})); }
// qué papeles hacen falta en un embalse y cómo los tienes
function licDe(e){ const L=lics(), out=[], mejor=(t,k)=>L.filter(l=>l.t===t&&(l.z||[]).indexOf(k)>=0).sort((a,b)=>b.f.localeCompare(a.f))[0]; if(!e) return out;
  for(const k of (e.ca||[])){ const c=mejor("pesca",k); out.push({t:"pesca",k,nom:"Licencia de pesca de "+(ZP[k]||k),nota:(e.caN&&e.caN[k])||"",est:c?estLic(c):null}); }
  if(e.ch&&e.nav!==false){ const c=mejor("nav",e.ch); out.push({t:"nav",k:e.ch,nom:"Navegación: Confederación del "+(ZN[e.ch]||e.ch),nota:"",est:c?estLic(c):null}); }
  return out; }

// ---------- registro de fallos: los errores los apunta un trocito de index.html en mp_err; aquí se añaden notas (descargas que fallan, etc.)
function nota(tipo,txt){ try{ const L=lee("mp_err",[]); L.push({t:Date.now(),m:(tipo+": "+txt).slice(0,220),f:"",v:window.APPV||""}); while(L.length>14) L.shift(); pon("mp_err",L); }catch(e){} }
async function informe(){ const L=[], add=(k,v)=>L.push(k+": "+v), nav=navigator;
  const ver=String(window.APPV||"?").replace(/^(\d\d)(\d\d)(\w?)$/,"$1‑$2 $3").trim();
  add("Hondo","versión "+ver); add("Fecha",new Date().toLocaleString("es-ES"));
  add("Navegador",nav.userAgent);
  let inst=false; try{ inst=!!(nav.standalone||matchMedia("(display-mode: standalone)").matches); }catch(e){}
  add("Abierta como app instalada",inst?"sí":"no");
  add("Pantalla",innerWidth+"×"+innerHeight+" a "+(window.devicePixelRatio||1)+"x"+(nav.hardwareConcurrency?" · "+nav.hardwareConcurrency+" núcleos":"")+(nav.deviceMemory?" · "+nav.deviceMemory+" GB":""));
  add("Conexión",(nav.onLine?"con red":"sin red")+(nav.connection&&nav.connection.effectiveType?" ("+nav.connection.effectiveType+")":""));
  try{ if("serviceWorker" in nav){ const rs=await nav.serviceWorker.getRegistrations(); add("Servicio sin cobertura",(nav.serviceWorker.controller?"activo":rs.length?"registrado, aún sin activar en esta página":"sin registrar")+(rs.some(r=>r.waiting)?" · hay una versión en espera":"")+(rs.some(r=>r.installing)?" · instalando una versión":"")); } else add("Servicio sin cobertura","este navegador no lo tiene"); }catch(e){ add("Servicio sin cobertura","no se puede leer"); }
  try{ if("caches" in window){ const ks=await caches.keys(), o=[]; for(const k of ks) o.push(k+" "+(await (await caches.open(k)).keys()).length); add("Almacenes",o.join(" · ")||"ninguno"); } else add("Almacenes","este navegador no deja guardar mapas"); }catch(e){ add("Almacenes","no se pueden leer"); }
  try{ if(nav.storage&&nav.storage.estimate){ const s=await nav.storage.estimate(); let fijo=null; try{ fijo=await nav.storage.persisted(); }catch(e){} add("Espacio","usados "+num((s.usage||0)/1e6)+" MB de "+num((s.quota||0)/1e6)+" MB"+(fijo==null?"":fijo?" · protegido":" · sin proteger (el sistema puede vaciarlo)")); } }catch(e){}
  const dl=EMBS.map(e=>{ const i=lee("mp_dl_"+e.id,null), c=(lee("mp_cat",null)||{e:{}}).e[e.id]; return i?e.nombre+" ("+fCorta(i.t)+", detalle "+(i.fn||0)+"/"+(i.ft||0)+(c&&c.v&&c.v!==i.v?", hay versión nueva":"")+")":null; }).filter(Boolean);
  add("Embalses descargados",dl.length?dl.join("; "):"ninguno");
  if(!window.INICIO&&window.EMBA){ add("Embalse abierto",window.EMBA.nombre);
    // cuánto tarda en pintarse el mapa: se pinta tres veces y se obliga a terminar copiándolo a un lienzo de un punto (sin leer del lienzo grande, que lo volvería lento)
    try{ const T=window.__ta; if(T&&T.dibujar&&T.cv){ const o=document.createElement("canvas"); o.width=o.height=1; const x=o.getContext("2d",{willReadFrequently:true}); let s=0;
        for(let i=0;i<3;i++){ const t0=performance.now(); T.dibujar(); x.drawImage(T.cv,0,0,1,1); x.getImageData(0,0,1,1); s+=performance.now()-t0; }
        add("Pintar el mapa",num(s/3)+" ms de media · lienzo "+T.cv.width+"×"+T.cv.height); } }catch(e){ add("Pintar el mapa","no se ha podido medir"); } }
  try{ if(window.__local) add("Puntos guardados",String(window.__local.todos().length)); }catch(e){}
  try{ const G=window.__grupo; if(G){ const e=G.estado(); add("Grupo",G.clave()?"sí"+(G.pendientes()?" · "+G.pendientes()+" por subir":"")+(e.err?" · último fallo: "+e.err:e.t?" · sincronizado a las "+new Date(e.t).toLocaleTimeString("es-ES",{hour:"2-digit",minute:"2-digit"}):""):"no"); } }catch(e){}
  try{ if(window.__papelera) add("Papelera",String(await window.__papelera.cuenta())); }catch(e){}
  const E=lee("mp_err",[]); add("Fallos apuntados",E.length?"":"ninguno"); for(const x of E.slice().reverse()) L.push("  "+new Date(x.t).toLocaleString("es-ES",{day:"numeric",month:"numeric",hour:"2-digit",minute:"2-digit"})+" · "+x.m+(x.f?" ("+x.f+")":"")+(x.v&&x.v!==window.APPV?" [versión "+x.v+"]":""));
  L.push("No lleva tu posición, tus puntos ni la clave del grupo.");
  return L.join("\n"); }
async function copia(txt){ try{ await navigator.clipboard.writeText(txt); return true; }catch(e){}
  try{ const a=document.createElement("textarea"); a.value=txt; a.setAttribute("readonly",""); a.style.cssText="position:fixed;left:-999px;top:0"; document.body.appendChild(a); a.select(); a.setSelectionRange(0,txt.length); const ok=document.execCommand("copy"); a.remove(); return ok; }catch(e){ return false; } }

// ---------- la hoja del cuaderno
let raiz=null, pag="menu", foco0=null, borra=null, edita=null, alta=null;
const titulo={menu:"Cuaderno",lic:"Licencias y permisos",pap:"Papelera",niv:"Niveles",inf:"Avisar de un fallo"}; if(window.EXTRA) Object.assign(titulo,EXTRA.tit);
// las páginas de extra.js: [clave, nombre, qué es]
const EXF=[["tem","Mi temporada","Peces, salidas, pieza mayor y objetivo del año, con imagen para compartir"],["tod","Embalses de España","El nivel de los 375 del boletín; sigue los tuyos"],["com","Lista de la compra","Lo que se te acaba, para la tienda"],["nud","Nudos paso a paso","Diez nudos, con cuándo usar cada uno"],["bat","Batería del motor","Cuántas horas y kilómetros te da"],["cop","Copia de todo","Puntos, fotos, salidas, listas y ajustes en un archivo"]];
function monta(){ if(raiz) return raiz; raiz=document.createElement("div"); raiz.id="cuad"; raiz.className="cu"; raiz.hidden=true; raiz.setAttribute("role","dialog"); raiz.setAttribute("aria-modal","true"); raiz.setAttribute("aria-labelledby","cuT");
  raiz.innerHTML='<div class="cu-c"><header class="cu-cab"><button class="cu-ic" data-m="atras" aria-label="Volver al cuaderno" hidden><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m15 5-7 7 7 7"/></svg></button><h2 id="cuT" tabindex="-1">Cuaderno</h2><button class="cu-ic" data-m="cerrar" aria-label="Cerrar"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m6 6 12 12M18 6 6 18"/></svg></button></header><div class="cu-b" id="cuB"></div></div>';
  document.body.appendChild(raiz);
  raiz.addEventListener("click",pulsa); raiz.addEventListener("change",cambia);
  raiz.addEventListener("keydown",e=>{ if(e.key==="Escape"){ e.stopPropagation(); if(pag!=="menu"&&!raiz.dataset.directo) ir("menu"); else cerrar(); } });
  window.addEventListener("mp-papelera",()=>{ if(!raiz.hidden&&(pag==="pap"||pag==="menu")) pinta(); });
  return raiz; }
function abrir(p,directo){ monta(); foco0=document.activeElement; raiz.dataset.directo=directo?"1":""; raiz.hidden=false; document.documentElement.classList.add("cu-on"); ir(p||"menu"); }
function cerrar(){ if(!raiz) return; raiz.hidden=true; document.documentElement.classList.remove("cu-on"); borra=edita=alta=null; emit("mp-cuaderno"); try{ foco0&&foco0.focus&&foco0.focus({preventScroll:true}); }catch(e){} }
function ir(p){ pag=titulo[p]?p:"menu"; borra=edita=null; if(pag!=="lic") alta=null; pinta(); const b=raiz.querySelector("#cuB"); b.scrollTop=0; raiz.querySelector("[data-m=atras]").hidden=pag==="menu"||!!raiz.dataset.directo; const t=raiz.querySelector("#cuT"); t.textContent=titulo[pag]; try{ t.focus({preventScroll:true}); }catch(e){} }
const fila=(s,t,d,cl)=>'<button class="cu-f'+(cl?" "+cl:"")+'" data-ir="'+s+'"><span><b>'+t+'</b><small>'+d+'</small></span><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m9 5 7 7-7 7"/></svg></button>';
async function resumen(){ const A=licAvisos(), L=lics(); let n=0; try{ if(window.__papelera) n=await window.__papelera.cuenta(); }catch(e){}
  const cat=lee("mp_cat",null), fs=cat&&cat.e?Object.values(cat.e).map(c=>c&&c.hoy&&c.hoy.f).filter(Boolean).map(f=>f.slice(6,10)+f.slice(3,5)+f.slice(0,2)).sort():[], d=f=>f.slice(6,8)+"/"+f.slice(4,6);
  return { lic:A.length?{c:A[0].c,t:A.length===1?A[0].t:plural(A.length,"papel","papeles")+" que caducan o han caducado"}:{c:"",t:L.length?plural(L.length,"apuntada")+", todo en regla":"Apunta cuándo caducan y la app te avisa un mes antes"},
    pap:{c:"",t:n?plural(n,"punto borrado","puntos borrados")+". Se guardan "+((window.__papelera||{}).dias||30)+" días":"Vacía. Lo que borres se queda aquí 30 días"},
    niv:{c:"",t:fs.length?"Cómo están tus embalses. Último dato: "+(fs[0]===fs[fs.length-1]?"del "+d(fs[0]):"del "+d(fs[0])+" al "+d(fs[fs.length-1])):"Cómo están tus embalses"} }; }
async function pinta(){ const b=raiz.querySelector("#cuB"), p=pag;
  if(p==="menu"){ const r=await resumen(); if(pag!==p) return;
    b.innerHTML='<div class="cu-g">'+fila("lic","Licencias y permisos",esc(r.lic.t),r.lic.c)+fila("pap","Papelera",esc(r.pap.t))+fila("niv","Niveles",esc(r.niv.t))+'</div>'+(window.EXTRA?'<div class="cu-g">'+EXF.map(f=>fila(f[0],f[1],f[2])).join("")+'</div>':"")
      +'<div class="cu-g">'+(window.INICIO||!window.__recorrido?"":'<button class="cu-f" data-m="recorrido"><span><b>Recorrido guiado</b><small>Lo principal del mapa, paso a paso</small></span><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m9 5 7 7-7 7"/></svg></button>')+fila("inf","Avisar de un fallo","Copia un informe de la app y del móvil para mandarlo")+'</div>'
      +'<p class="cu-n">Todo esto se guarda solo en este móvil.</p>'; }
  else if(p==="lic") b.innerHTML=pagLic();
  else if(p==="pap"){ const h=await pagPap(); if(pag!==p) return; b.innerHTML=h; }
  else if(p==="niv") b.innerHTML=pagNiv();
  else if(window.EXTRA&&EXTRA.pag[p]) b.innerHTML=EXTRA.pag[p]();
  else if(p==="inf"){ b.innerHTML='<p class="cu-p">Si algo no va bien, copia este informe y mándalo por WhatsApp a quien lleva la app. Dice qué versión tienes, qué móvil es, qué hay descargado y los últimos fallos.</p><pre class="cu-pre" id="cuInf">Preparando el informe…</pre><p class="cu-bt"><button class="cu-b1" data-m="copiar" disabled>Copiar el informe</button>'+(navigator.share?' <button class="cu-b2" data-m="compartir" disabled>Compartir</button>':"")+'</p><p class="cu-n" id="cuInfE" role="status"></p>';
    const t=await informe(); if(pag!==p) return; const pre=raiz.querySelector("#cuInf"); if(pre){ pre.textContent=t; raiz.querySelectorAll("[data-m=copiar],[data-m=compartir]").forEach(x=>x.disabled=false); } } }

function pagLic(){ const L=lics().sort((a,b)=>a.f.localeCompare(b.f)), en=EMBS.filter(e=>!window.INICIO&&window.EMBA&&e.id===window.EMBA.id)[0];
  let h="";
  if(en){ const P=licDe(en); if(P.length) h+='<div class="cu-t"><h3>Para pescar en '+esc(en.nombre)+'</h3><ul class="cu-l">'+P.map(x=>'<li class="'+(x.est?x.est.c:"nada")+'"><b>'+esc(x.nom)+'</b><span>'+(x.est?esc(x.est.t):"Sin apuntar")+(x.nota?" · "+esc(x.nota):"")+'</span></li>').join("")+'</ul>'+(en.nav===false?'<p class="cu-n">En este embalse no se puede navegar: solo orilla.</p>':"")+'</div>'; }
  h+='<div class="cu-t"><h3>Tus papeles</h3>'+(L.length?'<ul class="cu-l">'+L.map(l=>{ const e=estLic(l);
      return '<li class="'+e.c+'"><b>'+esc(nomLic(l))+'</b><span>'+esc(e.t)+(l.nota?" · "+esc(l.nota):"")+'</span>'
        +(edita===l.id?'<span class="cu-ed"><label>Nueva fecha de caducidad <input type="date" id="cuF2" value="'+esc(l.f)+'"></label><button class="cu-b1" data-m="renueva" data-id="'+l.id+'">Guardar</button> <button class="cu-b2" data-m="noedita">Cancelar</button></span>'
          :'<span class="cu-ac"><button class="cu-e" data-m="edita" data-id="'+l.id+'">Cambiar la fecha</button><button class="cu-e'+(borra===l.id?" rojo":"")+'" data-m="quita" data-id="'+l.id+'">'+(borra===l.id?"Toca otra vez para quitarla":"Quitar")+'</button></span>')+'</li>'; }).join("")+'</ul>'
    :'<p class="cu-p">Aún no hay ninguno. Apunta tus licencias de pesca, los permisos de navegación o el seguro de la barca con su fecha de caducidad: la app avisa cuando falte un mes.</p>')+'</div>';
  const a=alta||(alta={t:"pesca",z:[],n:"",f:"",nota:""}), Z=a.t==="pesca"?ZP:a.t==="nav"?ZN:null;
  h+='<div class="cu-t"><h3>Apuntar uno nuevo</h3><div class="cu-seg" role="group" aria-label="Qué es">'+Object.keys(TL).map(k=>'<button data-tipo="'+k+'" aria-pressed="'+(a.t===k)+'">'+TL[k]+'</button>').join("")+'</div>'
    +(Z?'<p class="cu-et">'+(a.t==="pesca"?"Dónde vale (una o varias comunidades)":"De qué confederación")+'</p><div class="cu-ch">'+Object.keys(Z).map(k=>'<button data-z="'+k+'" aria-pressed="'+(a.z.indexOf(k)>=0)+'">'+Z[k]+'</button>').join("")+'</div>':"")
    +'<label class="cu-cam"><span>'+(a.t==="otro"?"Qué es":"Nombre (opcional)")+'</span><input id="cuN" maxlength="50" value="'+esc(a.n)+'" placeholder="'+(a.t==="otro"?"Seguro de la barca":a.t==="nav"?"Declaración responsable del pato":"Licencia interautonómica")+'"></label>'
    +'<label class="cu-cam"><span>Caduca el</span><input id="cuF" type="date" value="'+esc(a.f)+'"></label>'
    +'<p class="cu-bt"><button class="cu-b1" data-m="alta">Guardar</button></p><p class="cu-n" id="cuLicE" role="status"></p></div>'
    +'<p class="cu-n">La app no comprueba nada con la administración: solo te recuerda la fecha que tú pongas. Qué licencia hace falta en cada embalse sale de sus normas.</p>';
  return h; }

const TIPO={captura:"Captura",piedra:"Piedra o estructura",peligro:"Peligro para el barco",acceso:"Acceso o rampa",madera:"Madera o árbol",ruinas:"Ruinas o muro",cauce:"Cauce o reguero",caida:"Caída o escalón",hierba:"Hierba o vegetación",poza:"Poza",boya:"Boya o baliza",actividad:"Peces a la vista",otro:"Sitio guardado"};
function titPunto(d){ if(!d) return "Punto"; if(d.tipo==="captura") return (d.especie||"Captura")+(typeof d.peso==="number"&&d.peso>0?" de "+(d.pesoEst===d.peso?"unos ":"")+num(d.peso,2).replace(/,?0+$/,"")+" kg":""); return ((TIPO[d.tipo]||"Sitio guardado")+(d.nota?": "+d.nota:"")).slice(0,70); }
async function pagPap(){ const P=window.__papelera; if(!P) return '<p class="cu-p">Este navegador no deja guardar la papelera.</p>'; const L=await P.lista(), dias=P.dias||30;
  if(!L.length) return '<p class="cu-p">La papelera está vacía.</p><p class="cu-n">Cuando borres una captura o un punto, se queda aquí '+dias+' días por si fue sin querer. También lo que borre otra persona del grupo.</p>';
  return '<p class="cu-p">Lo borrado se guarda '+dias+' días. Al recuperarlo vuelve a su sitio en el mapa y, si estás en un grupo, también a los demás.</p><ul class="cu-l">'+L.map(x=>{ const d=x.d||{}, e=EMBS.find(q=>q.id===(d.emb||"torre-abraham")), hace=Math.max(0,Math.floor((Date.now()-x.t)/DIA)), quedan=Math.max(0,dias-hace);
    return '<li><b>'+esc(titPunto(d))+'</b><span>'+esc(e?e.nombre:"Embalse")+(d.fecha?" · "+esc(String(d.fecha).split("-").reverse().join("/")):"")+(d.fotoData||d.foto?" · con foto":"")+'</span><span>'+(x.por==="grupo"?"Lo borró alguien del grupo ":"Borrado ")+(hace===0?"hoy":hace===1?"ayer":"hace "+hace+" días")+" · "+(quedan<=1?"se quita mañana":"quedan "+quedan+" días")+'</span><span class="cu-ac"><button class="cu-e fuerte" data-m="recupera" data-id="'+esc(x.id)+'">Recuperar</button><button class="cu-e'+(borra===x.id?" rojo":"")+'" data-m="fuera" data-id="'+esc(x.id)+'">'+(borra===x.id?"Toca otra vez para borrarlo del todo":"Borrar del todo")+'</button></span></li>'; }).join("")+'</ul>'
    +'<p class="cu-bt"><button class="cu-b2'+(borra==="*"?" rojo":"")+'" data-m="vacia">'+(borra==="*"?"Toca otra vez para vaciarla":"Vaciar la papelera")+'</button></p><p class="cu-n" id="cuPapE" role="status"></p>'; }

// niveles: lo que trae el catálogo (embalses.json), que se renueva con cada versión
function refNiv(S,dias){ if(!S||S.length<2) return null; const u=S[S.length-1], lim=new Date(u[0]).getTime()-dias*DIA; let r=null; for(const p of S){ if(new Date(p[0]).getTime()<=lim+2*DIA) r=p; else break; } return r&&r!==u?{u,p:r}:null; }
const pc=(v,d)=>num(v,d==null?1:d)+"\u00a0%";
function pagNiv(){ const cat=lee("mp_cat",null), m=new Date().getMonth(), MES=["enero","febrero","marzo","abril","mayo","junio","julio","agosto","septiembre","octubre","noviembre","diciembre"][m];
  const F=EMBS.map(e=>({e,c:cat&&cat.e&&cat.e[e.id]})).filter(x=>x.c&&x.c.hoy).sort((a,b)=>b.c.hoy.pct-a.c.hoy.pct);
  if(!F.length) return '<p class="cu-p">Aún no tengo los niveles. Abre la app con cobertura una vez y vuelve aquí.</p>';
  let banda=false; const h=F.map(x=>{ const c=x.c, hy=c.hoy, S=c.niv||[], s7=refNiv(S,7), s365=refNiv(S,365), hayB=c.p10&&c.p90&&c.med; if(hayB) banda=true;
    let sp=""; if(S.length>3){ const W=300,H=34, a=Math.min.apply(null,S.map(p=>p[1])), z=Math.max.apply(null,S.map(p=>p[1])), r=Math.max(4,z-a), mid=(a+z)/2, t0=new Date(S[0][0]).getTime(), t1=new Date(S[S.length-1][0]).getTime()||t0+1, fe=f=>new Date(f+"T12:00:00").toLocaleDateString("es-ES",{day:"numeric",month:"short",year:"numeric"});
      sp='<svg class="cu-sp" viewBox="0 0 '+W+' '+H+'" preserveAspectRatio="none" role="img" aria-label="Evolución desde el '+fe(S[0][0])+': de '+num(S[0][1],1)+' % a '+num(S[S.length-1][1],1)+' %"><polyline points="'+S.map(p=>(((new Date(p[0]).getTime()-t0)/(t1-t0||1))*W).toFixed(1)+","+(H/2-((p[1]-mid)/r)*(H-6)).toFixed(1)).join(" ")+'"/></svg><p class="cu-ex"><span>'+fe(S[0][0])+" · "+pc(S[0][1])+'</span><span>'+fe(S[S.length-1][0])+" · "+pc(S[S.length-1][1])+'</span></p>'; }
    const dp=s7?hy.pct-s7.p[1]:null, ten=dp==null?"":(Math.abs(dp)<0.05?"Sin cambios":(dp>0?"Sube ":"Baja ")+num(Math.abs(dp),1)+(Math.abs(dp)>=0.95&&Math.abs(dp)<1.05?" punto":" puntos"))+" desde el "+fCorta(s7.p[0]+"T12:00:00");
    return '<div class="cu-t niv"><div class="cu-nc"><h3>'+esc(x.e.nombre)+'</h3><b>'+pc(hy.pct)+'</b></div>'+(window.cuencaHtml&&cuencaHtml(x.e,true)?'<p class="cu-cu">'+cuencaHtml(x.e,true)+'</p>':"")
      +'<div class="cu-ba" aria-hidden="true"><i style="width:'+Math.max(0,Math.min(100,hy.pct))+'%"></i>'+(hayB?'<u style="left:'+c.p10[m]+'%;width:'+Math.max(0,c.p90[m]-c.p10[m])+'%"></u><s style="left:calc('+c.med[m]+'% - 1px)"></s>':"")+'</div>'
      +'<p>'+(c.cap&&hy.hm3!=null?num(hy.hm3)+" de "+num(c.cap)+"\u00a0hm³ · ":"")+(hy.bajo<0.05?"lleno":num(hy.bajo,1)+" m bajo lleno")+(hayB?" · lo normal en "+MES+" es el "+pc(c.med[m],0):"")+'</p>'
      +(ten||s365?'<p>'+[ten,s365?"hace un año, "+pc(s365.p[1]):""].filter(Boolean).join(" · ")+'</p>':"")+sp
      +'<p class="cu-n">Dato del '+esc(String(hy.f).replace(/-/g,"/"))+'</p></div>'; }).join("");
  return h+'<p class="cu-n">'+(banda?"En cada barra, la franja gris es lo habitual en "+MES+" (entre los años secos y los llenos) y la raya, lo normal. ":"")+'La curva es el último año. Son los datos semanales del boletín hidrológico: no cambian solos, se renuevan cuando sale una versión nueva de la app.</p>'; }

function cambia(ev){ const t=ev.target; if(window.EXTRA&&t.dataset&&t.dataset.ex) EXTRA.cambia(t,raiz); if(!alta) return; if(t.id==="cuN") alta.n=t.value.trim(); else if(t.id==="cuF") alta.f=t.value; }
async function pulsa(ev){ if(ev.target===raiz){ cerrar(); return; } const b=ev.target.closest("button"); if(!b) return; const m=b.dataset.m, id=b.dataset.id; if(b.dataset.ex){ if(window.EXTRA) EXTRA.clic(b,raiz,pinta); return; }
  if(b.dataset.ir){ ir(b.dataset.ir); return; }
  if(b.dataset.tipo&&alta){ cambia({target:raiz.querySelector("#cuN")||{}}); cambia({target:raiz.querySelector("#cuF")||{}}); if(alta.t!==b.dataset.tipo){ alta.t=b.dataset.tipo; alta.z=[]; } pinta(); return; }
  if(b.dataset.z&&alta){ const k=b.dataset.z, i=alta.z.indexOf(k); if(alta.t==="nav") alta.z=i>=0?[]:[k]; else if(i>=0) alta.z.splice(i,1); else alta.z.push(k); raiz.querySelectorAll("[data-z]").forEach(x=>x.setAttribute("aria-pressed",alta.z.indexOf(x.dataset.z)>=0)); return; }
  if(m==="cerrar") cerrar(); else if(m==="atras") ir("menu");
  else if(m==="recorrido"){ cerrar(); if(window.__recorrido) setTimeout(window.__recorrido,120); }
  else if(m==="alta"){ const n=(raiz.querySelector("#cuN").value||"").trim(), f=raiz.querySelector("#cuF").value, e=raiz.querySelector("#cuLicE"); alta.n=n; alta.f=f;
    if(!/^\d{4}-\d\d-\d\d$/.test(f)){ e.textContent="Pon la fecha en la que caduca."; return; }
    if(alta.t==="otro"&&!n){ e.textContent="Ponle un nombre para saber qué es."; return; }
    if(alta.t!=="otro"&&!alta.z.length){ e.textContent=alta.t==="pesca"?"Marca en qué comunidad vale.":"Marca de qué confederación es."; return; }
    const L=lee("mp_lic",[]); L.push({id:uid(),t:alta.t,z:alta.z.slice(),n,f}); pon("mp_lic",L); alta=null; emit("mp-lic"); pinta(); }
  else if(m==="edita"){ edita=id; borra=null; pinta(); } else if(m==="noedita"){ edita=null; pinta(); }
  else if(m==="renueva"){ const f=raiz.querySelector("#cuF2").value; if(!/^\d{4}-\d\d-\d\d$/.test(f)) return; const L=lee("mp_lic",[]), l=L.find(q=>q.id===id); if(l){ l.f=f; pon("mp_lic",L); } edita=null; emit("mp-lic"); pinta(); }
  else if(m==="quita"){ if(borra!==id){ borra=id; edita=null; pinta(); return; } pon("mp_lic",lee("mp_lic",[]).filter(q=>q.id!==id)); borra=null; emit("mp-lic"); pinta(); }
  else if(m==="recupera"){ b.disabled=true; let ok=false; try{ ok=await window.__papelera.recuperar(id); }catch(e){} borra=null; await pinta(); const e=raiz.querySelector("#cuPapE"); if(e) e.textContent=ok?"Recuperado: ya está otra vez en su sitio.":"No se ha podido recuperar."; else if(ok&&pag==="pap"){ const p=raiz.querySelector(".cu-p"); if(p) p.textContent="Recuperado: ya está otra vez en su sitio. La papelera está vacía."; } }
  else if(m==="fuera"){ if(borra!==id){ borra=id; pinta(); return; } borra=null; try{ await window.__papelera.quitar(id); }catch(e){} pinta(); }
  else if(m==="vacia"){ if(borra!=="*"){ borra="*"; pinta(); return; } borra=null; try{ await window.__papelera.vaciar(); }catch(e){} pinta(); }
  else if(m==="copiar"||m==="compartir"){ const t=(raiz.querySelector("#cuInf")||{}).textContent||"", e=raiz.querySelector("#cuInfE");
    if(m==="compartir"){ try{ await navigator.share({title:"Informe de Hondo",text:t}); }catch(x){} return; }
    e.textContent=(await copia(t))?"Copiado. Pégalo en WhatsApp o donde quieras.":"No he podido copiarlo: mantén pulsado el texto y elige Copiar."; } }

// ---------- recorrido guiado: resalta un mando y lo explica; sirve para cualquier lista de pasos
let rec=null;
function recorrido(pasos,fin){ if(rec) rec.cerrar(); const R=document.createElement("div"); R.id="rec"; R.className="rec"; R.setAttribute("role","dialog"); R.setAttribute("aria-modal","true"); R.setAttribute("aria-label","Recorrido guiado");
  R.innerHTML='<div class="rec-f" aria-hidden="true"></div><div class="rec-g" tabindex="-1"><p class="rec-n"></p><h3></h3><p class="rec-p"></p><div class="rec-bt"><button class="rec-s" data-r="saltar">Saltar</button><span></span><button class="rec-a" data-r="atras">Atrás</button><button class="rec-b" data-r="sig">Siguiente</button></div></div>';
  document.body.appendChild(R); document.documentElement.classList.add("rec-on");
  const F=R.querySelector(".rec-f"), G=R.querySelector(".rec-g"); let i=-1, vivo=true, dir=1;
  const el=p=>{ let e=typeof p.el==="function"?p.el():typeof p.el==="string"?document.querySelector(p.el):p.el; if(e&&e.getBoundingClientRect){ const r=e.getBoundingClientRect(); if(r.width>2&&r.height>2&&r.bottom>0&&r.top<innerHeight&&r.right>0&&r.left<innerWidth) return r; } return null; };
  const coloca=()=>{ if(!vivo) return; const p=pasos[i], W=innerWidth, H=innerHeight; let r=p.caja?p.caja():(p.el?el(p):null);
    if(r){ const m=p.margen==null?6:p.margen, x=Math.max(4,r.left-m), y=Math.max(4,r.top-m), w=Math.min(W-4,r.right+m)-x, h=Math.min(H-4,r.bottom+m)-y; F.style.cssText="left:"+x+"px;top:"+y+"px;width:"+w+"px;height:"+h+"px;border-radius:"+(p.redondo?"50%":Math.min(18,h/2)+"px"); r={left:x,top:y,right:x+w,bottom:y+h}; }
    else F.style.cssText="left:50%;top:50%;width:0;height:0;border-width:0";
    G.style.left=G.style.top=""; G.style.maxWidth=Math.min(340,W-24)+"px"; const g=G.getBoundingClientRect(); let gx,gy;
    if(r){ const abajo=H-r.bottom, arriba=r.top; gy=abajo>=g.height+18||abajo>=arriba?Math.min(H-g.height-10,r.bottom+12):Math.max(10,r.top-g.height-12); gx=Math.max(12,Math.min(W-g.width-12,(r.left+r.right)/2-g.width/2)); }
    else { gx=(W-g.width)/2; gy=(H-g.height)/2; }
    G.style.left=Math.round(gx)+"px"; G.style.top=Math.round(Math.max(10,gy))+"px"; };
  const ve=n=>{ if(!vivo) return; if(n>=pasos.length){ cerrar(true); return; } if(n<0) n=0; i=n; const p=pasos[i];
    try{ p.antes&&p.antes(); }catch(e){}
    if(p.el&&!p.caja&&!el(p)){ if(dir<0&&i===0){ dir=1; } ve(i+dir); return; }   // ese mando no está en pantalla: se pasa al siguiente
    G.querySelector(".rec-n").textContent=(i+1)+" de "+pasos.length; G.querySelector("h3").textContent=p.t; G.querySelector(".rec-p").textContent=p.p;
    G.querySelector("[data-r=atras]").hidden=i===0; G.querySelector("[data-r=sig]").textContent=i===pasos.length-1?"Listo":"Siguiente"; G.querySelector("[data-r=saltar]").hidden=i===pasos.length-1;
    coloca(); requestAnimationFrame(coloca); try{ G.focus({preventScroll:true}); }catch(e){} };
  const cerrar=acabado=>{ if(!vivo) return; vivo=false; R.remove(); document.documentElement.classList.remove("rec-on"); window.removeEventListener("resize",coloca); window.removeEventListener("keydown",tecla,true); rec=null; try{ fin&&fin(!!acabado); }catch(e){} };
  const tecla=e=>{ if(e.key==="Escape"){ e.preventDefault(); e.stopPropagation(); cerrar(false); } else if(e.key==="ArrowRight"||e.key==="Enter"){ e.preventDefault(); dir=1; ve(i+1); } else if(e.key==="ArrowLeft"){ e.preventDefault(); dir=-1; ve(i-1); } };
  R.addEventListener("click",e=>{ const b=e.target.closest("[data-r]"); if(!b){ e.stopPropagation(); return; } const a=b.dataset.r; if(a==="saltar") cerrar(false); else if(a==="atras"){ dir=-1; ve(i-1); } else { dir=1; ve(i+1); } });
  ["pointerdown","touchstart","wheel"].forEach(n=>R.addEventListener(n,e=>{ if(!e.target.closest(".rec-g")) e.stopPropagation(); },{passive:true}));
  window.addEventListener("resize",coloca); window.addEventListener("keydown",tecla,true);
  rec={cerrar:()=>cerrar(false)}; ve(0); return rec; }

window.MAS={ EXF, abrir, cerrar, licAvisos, licDe, lics, resumen, nota, informe, recorrido, ZP, ZN };
})();
