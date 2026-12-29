"""Abre un embalse en la app en local (servidores en 8765 y 8766) y saca capturas de cada cosa para mirarlas.
Uso: python3 p/ver_app.py <id> [paso,paso...]   Pasos: los de PASOS. Capturas en /tmp/ver/<id>_<paso>.png"""
import sys, os, re, urllib.request, requests
from playwright.sync_api import sync_playwright
U = 'http://127.0.0.1:8765/'
ide = sys.argv[1]
VW, VH = (int(x) for x in (sys.argv[2] if len(sys.argv) > 2 else '390x844').split('x'))
quiero = sys.argv[3:]      # pasos por nombre, o "z:fx,fy,k" para acercarse a un punto del mapa (en celdas), o "js:código"
S = requests.Session(); S.headers['User-Agent'] = 'hondo-alta/1'
PASOS = [
 ('inicio', None), ('lleno', 'ponPct(100)'), ('p50', 'ponPct(50)'), ('p13', 'ponPct(13)'), ('p7', 'ponPct(7)'),
 ('hoy', '$("bHoy").click()'),
 ('cauces', '$("bCauces").click()'), ('curvas', '$("bCurvas").click()'), ('acc', '$("bAcc").click()'), ('marcas', '$("bMarcas").click()'),
 ('zepa', '$("bZepa").click()'), ('veg', '$("bVeg").click()'), ('formas', '$("bFormas").click()'), ('estr', '$("bEstr").click()'),
 ('sol', '$("bSol").click()'), ('temp', '$("bTemp").click()'),
]
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', args=['--no-sandbox'])
    cx = b.new_context(viewport={'width': VW, 'height': VH}, device_scale_factor=1, timezone_id='Europe/Madrid', locale='es-ES', service_workers='block')
    pg = cx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    cons = []; pg.on('console', lambda m: cons.append(m.text) if m.type == 'error' else None)
    html = open('/home/user/mi-pantano/index.html', encoding='utf8').read(); i = html.rindex('})();'); html = html[:i] + ';window.__ev=c=>eval(c);\n' + html[i:]
    real = pg.evaluate
    def ev(c): return real('c=>{const r=__ev(c);return typeof r==="function"?r():r}', '(' + c + ')')
    def rt(r):
        u = r.request.url
        if u.split('?')[0] == U: return r.fulfill(body=html, content_type='text/html; charset=utf-8')
        m = re.match(r'http://127\.0\.0\.1:8765/((?:e|alt)/[^?]*)', u)
        if m and not os.path.exists('/home/user/mi-pantano/' + m[1]) and os.path.exists('/home/user/hondo-datos-1/' + m[1]): return r.fulfill(path='/home/user/hondo-datos-1/' + m[1])
        if u.startswith('http://127.0.0.1'): return r.continue_()
        if u.startswith('https://oscar2324233.github.io/hondo-datos-1/'):
            f = '/home/user/hondo-datos-1/' + u.split('hondo-datos-1/')[1].split('?')[0]
            return r.fulfill(path=f, headers={'access-control-allow-origin': '*'}) if os.path.exists(f) else r.fulfill(status=404)
        if re.match(r'https://(www\.ign\.es|servicios\.idee\.es)/', u):
            try:
                q = S.get(u, timeout=40); return r.fulfill(status=q.status_code, body=q.content, headers={'access-control-allow-origin': '*', 'content-type': q.headers.get('content-type', 'image/jpeg')})
            except Exception: return r.fulfill(status=504)
        r.abort()
    pg.route('**/*', rt)
    pg.goto(U + '?e=' + ide + '&sd=1')
    for _ in range(80):
        pg.wait_for_timeout(250)
        if real('()=>{try{return !!(__ev("zq")&&__ev("D&&D.humps"))}catch(e){return false}}'): break
    pg.wait_for_timeout(2500)
    try: pg.get_by_text('Saltar', exact=True).click(timeout=3000)
    except Exception: pass
    pg.wait_for_timeout(600)
    print('abre', ev('[window.APPV,EMBA.id,D.nombre,W,H,D.cell,estado.pct,D.hoy]'))
    P = dict(PASOS); lista = PASOS if not quiero else []
    for k, q in enumerate(quiero):
        if q.startswith('z:'):
            fx, fy, kk = q[2:].split(','); lista.append((f'{k:02d}z', f'vista.k={kk}*DPR; vista.tx=cv.width/2-{fx}*vista.k; vista.ty=cv.height/2-{fy}*vista.k; pedir()'))
        elif q.startswith('js:'): lista.append((f'{k:02d}js', q[3:]))
        elif q.startswith('val:'): lista.append((f'{k:02d}val', 'VAL' + q[4:]))
        else: lista.append((f'{k:02d}{q}', P[q]))
    for nom, cod in lista:
        n = len(errs)
        try:
            if cod and cod.startswith('VAL'): print('   =', str(ev(cod[3:]))[:3000])
            elif cod: ev('()=>{' + cod + '}')
        except Exception as e: print('MAL', nom, str(e)[:200])
        pg.wait_for_timeout(1800)
        av = ''
        try: av = real('()=>{const a=document.querySelector("#aviso,.aviso,[role=status]");return a?a.textContent.slice(0,120):""}')
        except Exception: pass
        pg.screenshot(path=f'/tmp/ver/{ide}_{nom}.png')
        print(('OK ' if len(errs) == n else 'MAL'), nom, '|', av, '|', errs[n:n + 2])
    print('errores de página:', len(errs), errs[:3]); print('errores de consola:', len(cons), [c[:140] for c in cons[:6]])
    b.close()
