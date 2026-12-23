// Diagnóstico: la app apunta en el propio teléfono lo que le pasa (tirones, recargas, errores y memoria de dibujo) para poder verlo después.
// No guarda dónde estás, ni tus puntos, ni la clave del grupo: solo qué embalse y qué fondo había puesto.
(()=>{ "use strict";
  const K="mp_diag", t0=Date.now(), p0=performance.now(), EMB=(new URLSearchParams(location.search).get("e")||"inicio");
  const lee=(k,d)=>{ try{ const v=JSON.parse(localStorage.getItem(k)); return v==null?d:v; }catch(e){ return d; } }, pon=(k,v)=>{ try{ localStorage.setItem(k,JSON.stringify(v)); }catch(e){} };
  const S={t:t0,e:EMB,v:"",dur:0,tir:0,tir1:0,peor:0,ult:[],err:[],mem:0,memMax:0,fin:0};
  // sesiones anteriores: la última sin cerrar es una que se cortó (el teléfono la mató o se recargó sola)
  let H=lee(K,[]); if(!Array.isArray(H)) H=[]; H=H.filter(x=>x&&t0-x.t<7*864e5).slice(-11); H.push(S);
  // lienzos de dibujo creados (su memoria es lo que más pesa en un teléfono)
  const CV=new Set(), ce=document.createElement.bind(document);
  document.createElement=function(t,...a){ const e=ce(t,...a); try{ if(String(t).toLowerCase()==="canvas") CV.add(e); }catch(_){} return e; };
  const mem=()=>{ let s=0; const vistos=new Set(); for(const c of CV){ vistos.add(c); s+=c.width*c.height*4; } for(const c of document.querySelectorAll("canvas")) if(!vistos.has(c)) s+=c.width*c.height*4; s=Math.round(s/1048576); S.mem=s; if(s>S.memMax) S.memMax=s; for(const c of CV) if(!c.width&&!c.isConnected) CV.delete(c); return s; };
  const que=()=>{ try{ const a=window.__ta; if(!a||!a.estado) return EMB==="inicio"?"inicio":"cargando"; const k=a.vista&&a.D?(a.D.cell/a.vista.k):0; return "fondo "+a.estado.base+(k?", "+(k<10?k.toFixed(1):Math.round(k))+" m por punto":""); }catch(e){ return "?"; } };
  // tirones: huecos entre fotogramas con la página a la vista
  let u=performance.now(), visible=!document.hidden;
  const rf=()=>{ const n=performance.now(), d=n-u; u=n; if(visible&&d>250&&n-p0>4000){ S.tir++; if(d>1000) S.tir1++; if(d>S.peor) S.peor=Math.round(d); S.ult.push([Math.round((n-p0)/1000),Math.round(d),que()]); if(S.ult.length>20) S.ult.shift(); } requestAnimationFrame(rf); };
  requestAnimationFrame(rf);
  const apunta=m=>{ S.err.push([Math.round((performance.now()-p0)/1000),String(m).slice(0,160)]); if(S.err.length>15) S.err.shift(); };
  window.addEventListener("error",e=>{ if(e&&e.message) apunta(e.message+(e.lineno?" (línea "+e.lineno+")":"")); });
  window.addEventListener("unhandledrejection",e=>{ const r=e&&e.reason; apunta("promesa: "+(r&&r.message||r)); });
  const guarda=fin=>{ S.dur=Math.round((performance.now()-p0)/1000); S.v=window.APPV||S.v; mem(); if(fin) S.fin=1; pon(K,H); };
  document.addEventListener("visibilitychange",()=>{ visible=!document.hidden; u=performance.now(); guarda(!visible); if(visible) S.fin=0; });
  window.addEventListener("pagehide",()=>guarda(true)); setInterval(()=>guarda(false),15000); setTimeout(()=>guarda(false),3000);
  const hace=t=>{ const m=Math.round((Date.now()-t)/60000); return m<1?"ahora":m<60?"hace "+m+" min":m<1440?"hace "+Math.round(m/60)+" h":"hace "+Math.round(m/1440)+" d"; };
  const dur=s=>s<60?s+" s":Math.floor(s/60)+" min "+(s%60)+" s", seg=ms=>(ms/1000).toFixed(1).replace(".",",")+" s";
  async function informe(){ guarda(false); const L=[], n=navigator, ua=n.userAgent||"", m=ua.match(/\(([^)]*)\)/), cortadas=H.slice(0,-1).filter(x=>!x.fin), c10=H.filter(x=>t0-x.t<6e5).length, c60=H.filter(x=>t0-x.t<36e5).length;
    L.push("Hondo · diagnóstico · "+new Date().toLocaleString("es-ES"));
    L.push("Versión "+(window.APPV||"?")+" · "+(m?m[1]:ua.slice(0,60))+" · pantalla "+screen.width+"×"+screen.height+" a "+(window.devicePixelRatio||1)+"x"+(n.onLine===false?" · sin conexión":""));
    L.push(""); L.push("AHORA ("+EMB+", "+dur(S.dur)+" abierta)");
    L.push("Tirones de más de 0,25 s: "+S.tir+(S.tir?" ("+S.tir1+" de más de 1 s; el peor, "+seg(S.peor)+")":""));
    L.push("Memoria de dibujo: "+S.mem+" MB (máximo "+S.memMax+" MB)");
    L.push("La página se ha abierto "+c60+(c60===1?" vez":" veces")+" en la última hora, "+c10+" en los últimos 10 minutos"+(cortadas.length?". Sesiones que se cortaron sin cerrarlas tú: "+cortadas.length:""));
    if(S.ult.length){ L.push(""); L.push("ÚLTIMOS TIRONES (cuándo, cuánto, qué había)"); for(const x of S.ult.slice(-12)) L.push("  a los "+dur(x[0])+": "+seg(x[1])+" · "+x[2]); }
    if(S.err.length){ L.push(""); L.push("ERRORES"); for(const x of S.err) L.push("  a los "+dur(x[0])+": "+x[1]); }
    const ant=H.slice(0,-1).slice(-8); if(ant.length){ L.push(""); L.push("SESIONES ANTERIORES"); for(const x of ant.reverse()) L.push("  "+hace(x.t)+" · "+x.e+" · "+(x.v||"?")+" · "+dur(x.dur||0)+" · tirones "+(x.tir||0)+(x.tir1?" ("+x.tir1+" largos, peor "+seg(x.peor||0)+")":"")+" · dibujo "+(x.memMax||0)+" MB"+(x.err&&x.err.length?" · "+x.err.length+" errores":"")+(x.fin?"":" · SE CORTÓ")); }
    try{ if(n.storage&&n.storage.estimate){ const q=await n.storage.estimate(); L.push(""); L.push("Guardado en el teléfono: "+Math.round((q.usage||0)/1048576)+" MB de "+Math.round((q.quota||0)/1048576)+" MB"); } }catch(e){}
    try{ L.push("Trabajo sin conexión: "+(n.serviceWorker&&n.serviceWorker.controller?"activo":"no activo")); }catch(e){}
    return L.join("\n"); }
  function abre(){ let d=document.getElementById("diagHj"); if(d){ d.remove(); }
    d=ce("div"); d.id="diagHj"; d.setAttribute("role","dialog"); d.setAttribute("aria-label","Diagnóstico");
    d.style.cssText="position:fixed;inset:0;z-index:99999;background:#fff;color:#1c1b1a;display:flex;flex-direction:column;padding:max(14px,env(safe-area-inset-top)) 14px max(14px,env(safe-area-inset-bottom));font:14px/1.45 -apple-system,BlinkMacSystemFont,'Helvetica Neue',Arial,sans-serif";
    d.innerHTML='<div style="display:flex;gap:8px;align-items:center;margin-bottom:8px"><strong style="font-size:18px;flex:1">Diagnóstico</strong><button data-d="x" style="font:inherit;padding:9px 14px;border-radius:10px;border:1px solid #c9c4bd;background:#fff">Cerrar</button></div><p style="margin:0 0 8px;color:#5c5650">Lo que la app ha ido apuntando en este teléfono. No lleva tu posición, tus puntos ni la clave del grupo. Si algo va raro, copia el informe y pásamelo.</p><pre id="diagTx" style="flex:1;overflow:auto;margin:0;padding:10px;background:#f4f2ef;border-radius:10px;font:12px/1.5 ui-monospace,Menlo,monospace;white-space:pre-wrap;-webkit-user-select:text;user-select:text">Preparando…</pre><div style="display:flex;gap:8px;margin-top:10px"><button data-d="c" style="flex:1;font:600 15px/1 inherit;padding:13px;border-radius:12px;border:0;background:#8a2338;color:#fff">Copiar informe</button><button data-d="b" style="font:inherit;padding:13px 14px;border-radius:12px;border:1px solid #c9c4bd;background:#fff">Borrar lo apuntado</button></div><p id="diagOk" role="status" style="margin:8px 0 0;min-height:1.4em;color:#5c5650"></p>';
    ((document.documentElement.classList.contains("inicio")&&document.getElementById("inicio"))||document.body).appendChild(d); const tx=d.querySelector("#diagTx"), ok=d.querySelector("#diagOk"); informe().then(t=>{ tx.textContent=t; });
    d.addEventListener("click",async e=>{ const b=e.target.closest("button"); if(!b) return; const a=b.dataset.d;
      if(a==="x") d.remove();
      else if(a==="c"){ const t=tx.textContent; try{ await navigator.clipboard.writeText(t); ok.textContent="Informe copiado. Pégalo donde quieras."; }catch(err){ try{ const r=document.createRange(); r.selectNodeContents(tx); const s=getSelection(); s.removeAllRanges(); s.addRange(r); ok.textContent="No he podido copiarlo solo: el texto queda marcado, pulsa Copiar."; }catch(e2){ ok.textContent="No se ha podido copiar."; } } }
      else if(a==="b"){ H=[S]; S.tir=S.tir1=S.peor=0; S.ult=[]; S.err=[]; S.memMax=S.mem; pon(K,H); tx.textContent=await informe(); ok.textContent="Borrado. Empieza a contar desde ahora."; } }); }
  // botón: junto a la versión, dentro del embalse y en el pie de la pantalla de inicio
  const boton=()=>{ const b=ce("button"); b.type="button"; b.textContent="Diagnóstico"; b.className="lnk diag-b"; b.style.cssText="font:inherit;color:inherit;background:none;border:0;padding:6px 0;margin-left:10px;text-decoration:underline;cursor:pointer"; b.onclick=abre; return b; };
  const pone=()=>{ let n=0; const v=document.getElementById("oVer"); if(v&&!v.querySelector(".diag-b")){ v.appendChild(boton()); n++; } const p=document.querySelector(".ini-pie"); if(p&&!p.querySelector(".diag-b")){ const q=[...p.querySelectorAll("p")].find(x=>/Versi[oó]n/.test(x.textContent))||p; q.appendChild(boton()); n++; } return n; };
  let veces=0; const t=setInterval(()=>{ pone(); if(++veces>40) clearInterval(t); },500);
  window.__diag={informe,abre,S,mem};
})();
