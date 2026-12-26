"""바뀐 상자 안 엔티티·블록 엔티티·데이터팩 좌표 찾기"""
import re, zipfile; from 공통 import *
A=Path(L.AR); W=A.parent; print('세계 폴더 구조', [p.name for p in W.iterdir()][:20], A)
V0=snap('쌍둥이'); V=load('두산오름')[0]; d=(V!=V0); col=d.any(0); T=C.tables()
E=[p for p in (A.parent/'entities', W.parent/'entities') if p.exists()]; print(E)
def walk(v): return v[1]
for e in E[:1]:
    for rz in (6,7,8):
        f=e/f'r.3.{rz}.mca'
        if not f.exists(): print(f.name,'없음'); continue
        raw=f.read_bytes(); n=0
        for i in range(1024):
            try: q=io.payload(raw,i)
            except Exception: q=None
            if not q: continue
            r=io.parse(q)[1]
            for g in (r['Entities'][1][1] if 'Entities' in r else []):
                x,y,z=[float(k[1]) if isinstance(k,tuple) else (float(k) if not isinstance(k,bytes) else __import__('struct').unpack('>d',k)[0]) for k in g['Pos'][1][1]]; X,Z=int(x)-1440,int(z)-3440
                if 0<=X<640 and 0<=Z<736 and ndi.maximum_filter(col[max(0,Z-1):Z+2,max(0,X-1):X+2],3).any(): n+=1; print(f.name,g['id'][1],round(x),round(y),round(z)) if n<30 else None
        print(f.name,'바뀐 자리 엔티티',n)
for rz in (6,7):
    raw=(A/f'r.3.{rz}.mca').read_bytes()
    for i in range(1024):
        q=io.payload(raw,i)
        if not q: continue
        r=io.parse(q)[1]
        for g in (r['block_entities'][1][1] if 'block_entities' in r else []):
            x,y,z=io.gint(g,'x'),io.gint(g,'y'),io.gint(g,'z')
            if 1440<=x<2080 and 3440<=z<4176 and -40<=y<210 and d[y+40,z-3440,x-1440]: print('블록 엔티티',g['id'][1],x,y,z)
