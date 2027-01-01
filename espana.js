// Hondo: España entera en foto de satélite, continua. Es el fondo de alrededor de cada embalse y el mapa de la pantalla de inicio.
// Las imágenes son las teselas públicas del IGN (PNOA máxima actualidad y mapa topográfico) en ETRS89 UTM 30, el mismo sistema que los mapas de la app.
// espana.jpg va con la app: es el mismo mosaico a 611 m por píxel, para que se vea España aunque no haya cobertura.
(()=>{
"use strict";
const EMBS=window.EMBS||[], lee=(k,d)=>{ try{ const v=JSON.parse(localStorage.getItem(k)); return v==null?d:v; }catch(e){ return d; } };
const esc=t=>String(t).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const MOVIL=(navigator.maxTouchPoints||0)>0&&Math.min(window.innerWidth,window.innerHeight)<700;

// ---- de latitud y longitud a metros UTM 30 (ETRS89, serie de Krüger)
const [utm,geo]=(()=>{ const a=6378137, f=1/298.257222101, n=f/(2-f), A=a/(1+n)*(1+n*n/4+n**4/64), k0=0.9996, r=Math.PI/180, L0=-3*r, e=Math.sqrt(f*(2-f));
  const al=[n/2-2*n*n/3+5*n**3/16, 13*n*n/48-3*n**3/5, 61*n**3/240], be=[n/2-2*n*n/3+37*n**3/96, n*n/48+n**3/15, 17*n**3/480], de=[2*n-2*n*n/3-2*n**3, 7*n*n/3-8*n**3/5, 56*n**3/15];
  const ida=(lat,lon)=>{ const p=lat*r, l=lon*r-L0, s=Math.sin(p), t=Math.sinh(Math.atanh(s)-e*Math.atanh(e*s)), x=Math.atan2(t,Math.cos(l)), y=Math.atanh(Math.sin(l)/Math.sqrt(1+t*t)); let X=y, N=x;
    for(let j=1;j<4;j++){ X+=al[j-1]*Math.cos(2*j*x)*Math.sinh(2*j*y); N+=al[j-1]*Math.sin(2*j*x)*Math.cosh(2*j*y); } return [500000+k0*A*X, k0*A*N]; };
  const vuelta=(E,N)=>{ const x=N/(k0*A), y=(E-500000)/(k0*A); let X=x, Y=y; for(let j=1;j<4;j++){ X-=be[j-1]*Math.sin(2*j*x)*Math.cosh(2*j*y); Y-=be[j-1]*Math.cos(2*j*x)*Math.sinh(2*j*y); }
    const c=Math.asin(Math.sin(X)/Math.cosh(Y)); let p=c; for(let j=1;j<4;j++) p+=de[j-1]*Math.sin(2*j*c); return [p/r,(L0+Math.atan2(Math.sinh(Y),Math.cos(X)))/r]; };
  return [ida,vuelta]; })();
const PT={}; EMBS.forEach(e=>{ PT[e.id]=utm(e.lat,e.lon); });

// ---- teselas
const X0=-1968157.095, Y0=2818578.342, R0=78271.51696402048, FIL=[1,1,1,2,4,8,15,29,57,114,228,456,911,1821,3641,7283,14565,29129,58257,116513];
const CAPAS={sat:["pnoa-ma","OI.OrthoimageCoverage",19],mapa:["mapa-raster","MTN",17],h56:["pnoa-historico","AMS_1956-1957",18]};
const MAR="#1f1a26", TOPE=MOVIL?140:260, T=new Map(); let uso=0, cola=[], enCurso=0, avisa=()=>{}, tAv=0;
const LIM=[-160000,3900000,1200000,4920000];     // lo que cubre espana.jpg: oeste, sur, este y norte
let base=null, baseOk=false; function pideBase(){ if(base) return; base=new Image(); base.onload=()=>{ baseOk=true; toca(); }; base.onerror=()=>{ base=null; }; base.src="espana.jpg"; }
const oyentes=new Set(); const toca=()=>{ if(!tAv) tAv=requestAnimationFrame(()=>{ tAv=0; oyentes.forEach(f=>{ try{ f(); }catch(e){} }); }); };
const url=(c,L,x,y)=>c==="h56"?wms(c,L,x,y):"https://www.ign.es/wmts/"+CAPAS[c][0]+"?SERVICE=WMTS&REQUEST=GetTile&VERSION=1.0.0&LAYER="+CAPAS[c][1]+"&STYLE=default&FORMAT=image/jpeg&TILEMATRIXSET=EPSG:25830&TILEMATRIX="+L+"&TILEROW="+y+"&TILECOL="+x;
function wms(c,L,x,y){ const px=L>8&&L<12?512:256, t=256*R0/2**L, a=X0+x*t, b=Y0+(FIL[L]-y)*t; return "https://www.ign.es/wms/"+CAPAS[c][0]+"?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetMap&LAYERS="+CAPAS[c][1]+"&STYLES=&CRS=EPSG:25830&FORMAT=image/jpeg&BBOX="+[a,b-t,a+t,b].map(q=>q.toFixed(3)).join()+"&WIDTH="+px+"&HEIGHT="+px; }   // el vuelo americano de 1956 no tiene teselas: se piden recortes a la misma cuadrícula (al doble de píxeles a media distancia, donde el servidor da una copia borrosa)
function sirve(){ while(enCurso<8&&cola.length){ const q=cola.shift(), id=q[0]; let t=T.get(id); if(t&&(t.ok||t.va||(t.mal&&Date.now()-t.mal<12000))) continue; if(navigator.onLine===false&&t&&t.mal) continue;
    t=t||{}; t.va=true; t.mal=0; t.uso=++uso; T.set(id,t); enCurso++; const im=t.img=new Image(); im.crossOrigin="anonymous";
    im.onload=()=>{ enCurso--; t.va=false; t.ok=true; toca(); sirve(); }; im.onerror=()=>{ enCurso--; t.va=false; t.mal=Date.now(); t.img=null; sirve(); }; im.src=url(q[1],q[2],q[3],q[4]); }
  if(T.size>TOPE){ const v=[...T].filter(q=>!q[1].va).sort((a,b)=>a[1].uso-b[1].uso); for(let i=0;i<v.length&&T.size>TOPE*0.85;i++) T.delete(v[i][0]); } }
window.addEventListener("online",()=>{ T.forEach((t,k)=>{ if(t.mal) T.delete(k); }); toca(); });
// Pinta el fondo. v={e,n,m}: metros UTM de la esquina de arriba a la izquierda y metros por píxel del lienzo. tapa=[x0,y0,x1,y1]: trozo del lienzo que otro dibujo va a tapar entero (ahí no se piden imágenes). Devuelve los trozos del lienzo que ya tienen foto.
function pinta(ctx,w,h,v,capa,tapa){ pideBase(); capa=CAPAS[capa]?capa:"sat"; const P=(E,N)=>[(E-v.e)/v.m,(v.n-N)/v.m]; ctx.save(); ctx.imageSmoothingEnabled=true; ctx.imageSmoothingQuality="high"; ctx.fillStyle=MAR; ctx.fillRect(0,0,w,h);
  if(baseOk&&capa!=="h56"){ const a=P(LIM[0],LIM[3]), b=P(LIM[2],LIM[1]), rx=base.width/(b[0]-a[0]), ry=base.height/(b[1]-a[1]), sx=Math.max(0,-a[0]*rx), sy=Math.max(0,-a[1]*ry), ex=Math.min(base.width,(w-a[0])*rx), ey=Math.min(base.height,(h-a[1])*ry);
    if(ex-sx>0.01&&ey-sy>0.01) ctx.drawImage(base,sx,sy,ex-sx,ey-sy,a[0]+sx/rx,a[1]+sy/ry,(ex-sx)/rx,(ey-sy)/ry); }   // solo el trozo que se ve: estirar la imagen entera a tamaños enormes falla en algunos móviles
  const L=Math.max(4,Math.min(CAPAS[capa][2],Math.ceil(Math.log2(R0/v.m)-(MOVIL?0.75:0.5)))), r=R0/2**L, t=256*r, top=Y0+FIL[L]*t, q=t/v.m, c0=Math.floor((v.e-X0)/t), c1=Math.floor((v.e+w*v.m-X0)/t), f0=Math.floor((top-v.n)/t), f1=Math.floor((top-v.n+h*v.m)/t), pide=[], hechos=[], lejos=new Map();
  for(let f=Math.max(0,f0);f<=Math.min(FIL[L]-1,f1);f++) for(let c=Math.max(0,c0);c<=c1;c++){ const [x,y]=P(X0+c*t,top-f*t), xa=Math.round(x), ya=Math.round(y), xb=Math.round(x+q), yb=Math.round(y+q); if(tapa&&xa>=tapa[0]&&ya>=tapa[1]&&xb<=tapa[2]&&yb<=tapa[3]) continue;
      const id=capa+L+"/"+f+"/"+c, u=T.get(id); if(u&&u.ok){ u.uso=++uso; ctx.drawImage(u.img,xa,ya,xb-xa,yb-ya); hechos.push([xa,ya,xb-xa,yb-ya]); continue; }
      pide.push([id,capa,L,c,f,Math.hypot((xa+xb)/2-w/2,(ya+yb)/2-h/2)]);
      // mientras llega, el trozo que le toca de una tesela más lejana que ya esté (las filas se cuentan desde arriba: cada nivel puede empezar a distinta altura)
      for(let l=L-1;l>=Math.max(4,L-6);l--){ const R=R0/2**l, tt=256*R, tp=Y0+FIL[l]*tt, ex=X0+(c+0.5)*t, ny=top-(f+0.5)*t, cc=Math.floor((ex-X0)/tt), ff=Math.floor((tp-ny)/tt), p=T.get(capa+l+"/"+ff+"/"+cc); if(!p||!p.ok) continue;
        p.uso=++uso; const lado=t/R, sx=(X0+c*t-(X0+cc*tt))/R, sy=(tp-ff*tt-(top-f*t))/R; const z=p.img.width/256; ctx.drawImage(p.img,Math.max(0,sx)*z,Math.max(0,sy)*z,Math.min(lado,256)*z,Math.min(lado,256)*z,xa,ya,xb-xa,yb-ya); hechos.push([xa,ya,xb-xa,yb-ya]); break; }
      const l=L-3; if(l>=5){ const tt=t*8, tp=Y0+FIL[l]*tt, cc=Math.floor((X0+(c+0.5)*t-X0)/tt), ff=Math.floor((tp-top+(f+0.5)*t)/tt), i=capa+l+"/"+ff+"/"+cc, g=T.get(i); if(!(g&&g.ok)&&!lejos.has(i)) lejos.set(i,[i,capa,l,cc,ff,-1]); } }   // primero una más lejana, que tapa ocho de golpe
  pide.push(...lejos.values()); pide.sort((a,b)=>a[5]-b[5]); cola=pide; sirve(); ctx.restore(); return hechos; }

// ---- embalses: punto, nombre y lo llenos que están
function datosDe(id){ const C=lee("mp_cat",null), c=C&&C.e&&C.e[id]; if(!c) return null; const N=lee("mp_nivel",null), q=N&&N.e&&N.e[id]; let pct=c.hoy?c.hoy.pct:null;
  if(q&&q.hm3>=0&&c.cap>0&&c.hoy&&q.hm3<=c.cap*1.15&&!(q.s==="bol"&&c.cap<100)){ const f=String(c.hoy.f||""), iso=f.slice(6)+"-"+f.slice(3,5)+"-"+f.slice(0,2); if(q.f>iso) pct=Math.min(100,Math.round(q.hm3/c.cap*1000)/10); }
  return {pct,cap:c.cap||0,mb:(c.mb||0)+(c.fmb||0)}; }
// quien entra directo a un embalse aún no tiene el catálogo: se pide una vez
if(!lee("mp_cat",null)) setTimeout(()=>{ if(lee("mp_cat",null)||navigator.onLine===false) return; fetch("embalses.json?_="+Date.now(),{cache:"no-store"}).then(r=>r.ok?r.json():null).then(j=>{ if(j&&j.e){ try{ localStorage.setItem("mp_cat",JSON.stringify(j)); }catch(e){} DT=null; toca(); } }).catch(()=>{}); },2500);
let DT=null, tDT=0; function datos(){ if(DT&&Date.now()-tDT<20000) return DT; DT={}; tDT=Date.now(); const C=lee("mp_cat",null), N=lee("mp_nivel",null); EMBS.forEach(e=>{ const c=C&&C.e&&C.e[e.id]; DT[e.id]={cap:c&&c.cap||0,pct:null,dl:!!(window.MP&&MP.info(e.id))}; }); if(C) EMBS.forEach(e=>{ const d=datosDe(e.id); if(d) DT[e.id].pct=d.pct; }); return DT; }
let puntos=[];
// op: {ids: solo estos, sin: id que no se pinta, sel: id elegido, tapa: caja [x0,y0,x1,y1] donde solo va el punto}
function marcas(ctx,w,h,f,v,op){ op=op||{}; puntos=[]; const D=datos(), V=[]; for(const e of EMBS){ if(e.id===op.sin||(op.ids&&!op.ids.has(e.id))) continue; const p=PT[e.id], x=(p[0]-v.e)/v.m, y=(v.n-p[1])/v.m; if(x<-60*f||y<-20*f||x>w+60*f||y>h+20*f) continue; V.push({e,x,y,d:D[e.id],s:e.id===op.sel}); }
  V.sort((a,b)=>(b.s-a.s)||(b.d.cap-a.d.cap)); const km=v.m*f, r=(km>1300?3.1:km>700?4:km>300?5.2:6.2)*f, ya=[]; ctx.save(); ctx.lineJoin="round"; ctx.textBaseline="middle"; ctx.textAlign="left"; ctx.setLineDash([]);
  const cabe=b=>{ for(const q of ya) if(b[0]<q[2]&&b[2]>q[0]&&b[1]<q[3]&&b[3]>q[1]) return false; return true; };
  for(const m of V) ya.push([m.x-r,m.y-r,m.x+r,m.y+r]);
  for(const m of V){ const R=m.s?r*1.45:r; puntos.push({x:m.x,y:m.y,id:m.e.id}); ctx.beginPath(); ctx.arc(m.x,m.y,R,0,6.2832); ctx.fillStyle=m.s?"#7d2435":m.d.dl?"#0f8f86":"#2b7fd0"; ctx.fill(); ctx.lineWidth=(km>1300?1.1:2)*f; ctx.strokeStyle="#fff"; ctx.stroke(); }
  const cerca=km<420; for(const m of V){ const t=m.e.nombre, t2=cerca&&m.d.pct!=null?String(Math.round(m.d.pct))+" %":""; ctx.font="700 "+(m.s?14:12.5)*f+"px -apple-system,BlinkMacSystemFont,\"SF Pro Text\",\"Helvetica Neue\",Arial,sans-serif"; const a=ctx.measureText(t).width, b=t2?ctx.measureText(" "+t2).width:0, al=8*f, x1=m.x+r+5*f, x2=m.x-r-5*f-a-b;
    let bx=null; for(const X of [x1,x2]){ const c=[X-3*f,m.y-al,X+a+b+3*f,m.y+al]; if(c[0]>2*f&&c[2]<w-2*f&&cabe(c)||m.s&&X===x1){ bx=c; break; } } if(!bx) continue; ya.push(bx); const X=bx[0]+3*f; ctx.lineWidth=3.6*f; ctx.strokeStyle="rgba(14,22,28,.82)"; ctx.strokeText(t,X,m.y); ctx.fillStyle="#fff"; ctx.fillText(t,X,m.y); if(t2){ ctx.strokeText(" "+t2,X+a,m.y); ctx.fillStyle="#8fe6dc"; ctx.fillText(" "+t2,X+a,m.y); }
    puntos.push({x0:bx[0],y0:bx[1],x1:bx[2],y1:bx[3],id:m.e.id}); }
  ctx.restore(); }
function que(x,y,f){ let b=null, d=26*f; for(const p of puntos) if(p.x!=null){ const q=Math.hypot(p.x-x,p.y-y); if(q<d){ d=q; b=p.id; } } if(b) return b; for(const p of puntos) if(p.x0!=null&&x>=p.x0-4*f&&x<=p.x1+4*f&&y>=p.y0-6*f&&y<=p.y1+6*f) return p.id; return null; }
function escala(ctx,w,h,f,m,x,y){ const P=[50,100,200,500,1000,2000,5000,10000,20000,50000,100000,200000]; let s=P[0]; for(const p of P) if(p<=110*f*m) s=p; const L=s/m; ctx.save(); ctx.fillStyle="#fff"; ctx.strokeStyle="rgba(14,22,28,.85)"; ctx.lineWidth=2*f; ctx.strokeRect(x,y,L,4*f); ctx.fillRect(x,y,L,4*f); ctx.font="600 "+12*f+"px -apple-system,BlinkMacSystemFont,Arial,sans-serif"; ctx.textBaseline="bottom"; ctx.lineJoin="round"; ctx.lineWidth=3.5*f; const t=(s>=1000?s/1000+" km":s+" m")+" · N ↑"; ctx.strokeText(t,x,y-4*f); ctx.fillText(t,x,y-4*f); ctx.restore(); }

// ---- ficha de un embalse tocado en el mapa: abrirlo, o descargarlo para usarlo sin cobertura
let fi=null, fiId=null, fiCierra=null; const tam=mb=>mb>=1000?(mb/1000).toFixed(1).replace(".",",")+" GB":Math.round(mb)+" MB";
function fichaHtml(id){ const e=EMBS.find(x=>x.id===id), d=datosDe(id), i=window.MP&&MP.info(id), J=window.MP&&MP.marcha&&MP.marcha(id), red=navigator.onLine!==false, hay=window.MP&&MP.hay; let p="";
  if(J){ const mapa=J.fase==="lista"||J.fase==="mapa", q=mapa?(J.total?Math.floor(100*J.hecho/J.total):0):(J.ft?Math.floor(100*J.fn/J.ft):100); p='<div class="ini-bar"><i style="width:'+q+'%"></i></div><p class="esp-p">'+(mapa?"Descargando el mapa: "+q+" %":"Mapa guardado. Bajando el detalle fino: "+q+" %")+'</p>'; }
  else if(i) p='<p class="esp-p">Guardado en este móvil: se abre sin cobertura.</p>'; else if(!red) p='<p class="esp-p">No está descargado y ahora no hay conexión.</p>';
  return '<div class="esp-c"><img src="mini/'+id+'.jpg" alt="" width="56" height="56"><div><h3>'+esc(e.nombre)+'</h3><p>'+esc(e.donde)+(d&&d.pct!=null?' · <b>'+String(d.pct).replace(".",",")+' %</b>':"")+'</p></div><button class="esp-x" data-es="x" aria-label="Cerrar">×</button></div>'+p
    +'<div class="esp-b">'+(i||red?'<button class="ini-b pri" data-es="abrir">Abrir</button>':"")+(!i&&!J&&red&&hay?'<button class="ini-b" data-es="bajar">Descargar'+(d&&d.mb?" · "+tam(d.mb):"")+'</button>':"")+(J?'<button class="ini-b" data-es="parar">Parar</button>':"")+'</div>'+(!i&&!J&&red&&hay?'<p class="esp-p">Con conexión no hace falta descargarlo. Descárgalo si vas a donde no hay cobertura.</p>':""); }
function ficha(id,donde,alCerrar){ cierraFicha(); fiId=id; fiCierra=alCerrar||null; fi=document.createElement("div"); fi.className="esp-f"; fi.setAttribute("role","dialog"); fi.setAttribute("aria-label",(EMBS.find(x=>x.id===id)||{}).nombre||""); fi.innerHTML=fichaHtml(id); (donde||document.body).appendChild(fi);
  fi.addEventListener("click",ev=>{ const b=ev.target.closest("[data-es]"); if(!b) return; const a=b.dataset.es, e=EMBS.find(x=>x.id===fiId); if(a==="x") cierraFicha(); else if(a==="abrir") location.href=location.pathname+"?e="+encodeURIComponent(fiId); else if(a==="bajar"){ MP.bajar(e); refresca(); } else if(a==="parar"){ const J=MP.marcha(fiId); if(J) J.parar=true; } }); }
function refresca(){ DT=null; if(fi&&fiId) fi.innerHTML=fichaHtml(fiId); }
function cierraFicha(){ if(!fi) return; fi.remove(); fi=null; fiId=null; const f=fiCierra; fiCierra=null; if(f) f(); }
let tR=0; window.addEventListener("mp-baja",e=>{ if(!fi||!e.detail||e.detail.id!==fiId) return; clearTimeout(tR); tR=setTimeout(refresca,120); });
["online","offline"].forEach(n=>window.addEventListener(n,()=>refresca()));

// ---- visor de la pantalla de inicio: España entera, se mueve y se acerca con los dedos
function visor(cont,op){ op=op||{}; cont.innerHTML='<canvas aria-label="Mapa de España con los embalses. Toca uno para abrirlo."></canvas><div class="esp-z"><button data-z="+" aria-label="Acercar">+</button><button data-z="-" aria-label="Alejar">−</button><button data-z="t" aria-label="Ver España entera" class="esp-t">Todo</button><button data-z="g" aria-label="Ir a donde estoy"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="6"/><path d="M12 2v4m0 12v4M2 12h4m12 0h4"/></svg></button></div><div class="esp-s" role="group" aria-label="Fondo"><button data-c="sat" aria-pressed="true">Satélite</button><button data-c="h56" aria-pressed="false">1956</button><button data-c="mapa" aria-pressed="false">Mapa</button></div><p class="esp-o" hidden></p><p class="esp-i">Imágenes: © IGN España</p>';
  const cv=cont.querySelector("canvas"), ctx=cv.getContext("2d"), f=Math.min(window.devicePixelRatio||1,2); let capa="sat", ids=null, sel=null, yo=null, pend=false, v=lee("mp_espv",null), lin=null;
  if(!v||!isFinite(v.x+v.y+v.m)) v=null;
  const pide=()=>{ if(!pend){ pend=true; requestAnimationFrame(dib); } }; oyentes.add(pide);
  const ajusta=()=>{ const r=cont.getBoundingClientRect(); if(r.width<20) return false; const w=Math.round(r.width*f), h=Math.round(r.height*f); if(cv.width!==w||cv.height!==h){ cv.width=w; cv.height=h; } return true; };
  const mMax=()=>Math.max(1150000/cv.width,980000/cv.height)*1.06, tope=()=>{ v.m=Math.max(0.35,Math.min(mMax(),v.m)); v.x=Math.max(-20000,Math.min(1130000,v.x)); v.y=Math.max(3960000,Math.min(4870000,v.y)); };
  const todo=()=>{ v={x:505000,y:4440000,m:mMax()}; };
  let tG=0; function dib(){ pend=false; if(!cont.offsetParent||!ajusta()) return; if(!v) todo(); tope(); clearTimeout(tG); tG=setTimeout(()=>{ try{ localStorage.setItem("mp_espv",JSON.stringify(v)); }catch(e){} },400);
    const w=cv.width, h=cv.height, q={e:v.x-w/2*v.m,n:v.y+h/2*v.m,m:v.m}; pinta(ctx,w,h,q,capa); if(op.lineas){ if(!lin){ const l=op.lineas(); if(l&&l.length) lin=l.map(p=>p.map(a=>utm(a[0],a[1]))); } if(lin){ ctx.lineJoin="round"; for(const [an,co] of [[5,"rgba(255,255,255,.75)"],[2.6,"#1f8fff"]]){ ctx.beginPath(); for(const p of lin) p.forEach((a,i)=>{ const x=(a[0]-q.e)/q.m, y=(q.n-a[1])/q.m; i?ctx.lineTo(x,y):ctx.moveTo(x,y); }); ctx.lineWidth=an*f*(v.m*f>500?0.6:1); ctx.strokeStyle=co; ctx.stroke(); } } }
    marcas(ctx,w,h,f,q,{ids,sel}); if(yo){ const x=(yo[0]-q.e)/q.m, y=(q.n-yo[1])/q.m; ctx.beginPath(); ctx.arc(x,y,7*f,0,6.2832); ctx.fillStyle="#0a66ff"; ctx.fill(); ctx.lineWidth=3*f; ctx.strokeStyle="#fff"; ctx.stroke(); }
    escala(ctx,w,h,f,v.m,12*f,h-26*f); const o=cont.querySelector(".esp-o"); o.hidden=navigator.onLine!==false; if(!o.hidden) o.textContent="Sin conexión: al acercarte se verá borroso"; }
  const zoom=(px,py,q)=>{ const w=cv.width, h=cv.height, E=v.x+(px-w/2)*v.m, N=v.y-(py-h/2)*v.m, m=Math.max(0.35,Math.min(mMax(),v.m/q)); v.x=E-(px-w/2)*m; v.y=N+(py-h/2)*m; v.m=m; pide(); };
  const ve=(E,N,m)=>{ v={x:E,y:N,m:m||v.m}; pide(); }, D=new Map(); let ini=null; const XY=e=>{ const b=cv.getBoundingClientRect(); return [(e.clientX-b.left)*f,(e.clientY-b.top)*f]; };
  cv.addEventListener("pointerdown",e=>{ try{ cv.setPointerCapture(e.pointerId); }catch(x){} D.set(e.pointerId,XY(e)); ini=D.size===1?{t:performance.now(),d:0}:null; });
  cv.addEventListener("pointermove",e=>{ const p=D.get(e.pointerId); if(!p||!v) return; const q=XY(e); if(D.size===1){ v.x-=(q[0]-p[0])*v.m; v.y+=(q[1]-p[1])*v.m; if(ini) ini.d+=Math.abs(q[0]-p[0])+Math.abs(q[1]-p[1]); D.set(e.pointerId,q); pide(); }
    else if(D.size===2){ const o=[...D].find(a=>a[0]!==e.pointerId)[1], d0=Math.hypot(p[0]-o[0],p[1]-o[1])||1, d1=Math.hypot(q[0]-o[0],q[1]-o[1])||1; v.x-=(q[0]-p[0])/2*v.m; v.y+=(q[1]-p[1])/2*v.m; D.set(e.pointerId,q); zoom((q[0]+o[0])/2,(q[1]+o[1])/2,d1/d0); } });
  const fin=e=>{ const q=XY(e), uno=D.size===1; D.delete(e.pointerId); if(uno&&ini&&ini.d<12*f&&performance.now()-ini.t<500&&e.type==="pointerup"){ const id=que(q[0],q[1],f); if(id) elige(id); else if(sel) cierraFicha(); } ini=null; };
  cv.addEventListener("pointerup",fin); cv.addEventListener("pointercancel",fin); cv.addEventListener("wheel",e=>{ e.preventDefault(); const q=XY(e); zoom(q[0],q[1],Math.exp(-e.deltaY*(e.ctrlKey?0.012:0.0022))); },{passive:false}); cv.addEventListener("dblclick",e=>{ const q=XY(e); zoom(q[0],q[1],2); });
  function elige(id,ir){ sel=id; ficha(id,cont,()=>{ sel=null; pide(); }); if(ir){ const p=PT[id]; ve(p[0],p[1],Math.min(v?v.m:1e9,30000/cv.width)); } pide(); }
  cont.querySelector(".esp-z").addEventListener("click",e=>{ const b=e.target.closest("[data-z]"); if(!b||!v) return; const a=b.dataset.z; if(a==="+"||a==="-") zoom(cv.width/2,cv.height/2,a==="+"?1.8:1/1.8); else if(a==="t"){ todo(); pide(); } else if(navigator.geolocation){ b.disabled=true; const o=cont.querySelector(".esp-o"); navigator.geolocation.getCurrentPosition(g=>{ b.disabled=false; yo=utm(g.coords.latitude,g.coords.longitude); ve(yo[0],yo[1],Math.min(v.m,70000/cv.width)); },()=>{ b.disabled=false; o.textContent="No he podido saber tu posición"; o.hidden=false; },{enableHighAccuracy:false,timeout:12000,maximumAge:60000}); } });
  cont.querySelector(".esp-s").addEventListener("click",e=>{ const b=e.target.closest("[data-c]"); if(!b) return; capa=b.dataset.c; cont.querySelectorAll(".esp-s button").forEach(x=>x.setAttribute("aria-pressed",x===b)); pide(); });
  new ResizeObserver(pide).observe(cont); pide();
  return {pide,elige,filtra:l=>{ ids=l?new Set(l):null; if(ids&&sel&&!ids.has(sel)) cierraFicha(); pide(); },encaja:l=>{ if(!l||!l.length||!ajusta()) return; let a=1e9,b=-1e9,c=1e9,d=-1e9; l.forEach(i=>{ const p=PT[i]; a=Math.min(a,p[0]); b=Math.max(b,p[0]); c=Math.min(c,p[1]); d=Math.max(d,p[1]); }); ve((a+b)/2,(c+d)/2,Math.max((b-a+30000)/cv.width,(d-c+30000)/cv.height)*1.15); },vista:()=>v}; }
window.ESP={utm,geo,PT,pinta,marcas,que,escala,ficha,cierraFicha,visor,oye:f=>oyentes.add(f),LIM,T};
})();
