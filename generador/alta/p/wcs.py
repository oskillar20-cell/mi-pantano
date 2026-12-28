import requests, time, re, numpy as np
W="https://servicios.idee.es/wcs-inspire/mdt"
S=requests.Session()
def asc(cid,x0,y0,x1,y1,extra="",intentos=3):
    u=f"{W}?SERVICE=WCS&VERSION=2.0.1&REQUEST=GetCoverage&COVERAGEID={cid}&FORMAT=application/asc&SUBSET=x({x0},{x1})&SUBSET=y({y0},{y1}){extra}"
    for k in range(intentos):
        try:
            r=S.get(u,timeout=300); b=r.content
            i=b.find(b'ncols')
            if i<0: raise RuntimeError(b[:300])
            j=b.find(b'\n--wcs',i)
            txt=b[i:j if j>i else None].decode('latin1')
            m=re.match(r'((?:\s*[A-Za-z_]+\s+[-0-9.eE+]+\s*\n)+)',txt)
            h={l.split()[0].lower():float(l.split()[1]) for l in m.group(1).strip().split('\n')}
            a=np.array(txt[m.end():].split(),dtype=np.float32).reshape(int(h['nrows']),int(h['ncols']))
            return a,h
        except Exception as e:
            if k==intentos-1: raise
            time.sleep(3*(k+1))
