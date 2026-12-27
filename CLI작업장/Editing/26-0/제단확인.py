"""쓰기 전: 정본이 시안 바탕과 같은지, 바뀔 자리 엔티티·블록 엔티티, 바이옴. 제단확인.py 전|후"""
import struct, collections; from 공통 import *
b=BOX['신전']; x0,x1,z0,z1,y0,y1=b; A=C.load_box(Path(L.AR),*b); V0=snap('신전'); V=load('제단4')[0]; d=V!=V0; print('정본-바탕 다른 칸',int((A!=V0).sum()),'정본-시안 다른 칸',int((A!=V).sum())); col=ndi.binary_dilation(d.any(0),iterations=2)
AR=Path(L.AR); E=AR.parent/'entities'; print('엔티티 폴더',E.exists())
fl=lambda k: float(k[1]) if isinstance(k,tuple) else (struct.unpack('>d',k)[0] if isinstance(k,bytes) else float(k)); st=lambda p: (p.decode() if isinstance(p,bytes) else str(p)).split(':')[-1]
G=ground(A,True)+y0; bio=collections.Counter()
for rx in (9,10):
    f=E/f'r.{rx}.3.mca'
    if f.exists():
        raw=f.read_bytes()
        for i in range(1024):
            q=io.payload(raw,i)
            if not q: continue
            for g in io.parse(q)[1]['Entities'][1][1]:
                x,y,z=[fl(k) for k in g['Pos'][1][1]]; X,Z=int(x)-x0,int(z)-z0
                if 0<=X<x1-x0 and 0<=Z<z1-z0 and col[Z,X]: print('엔티티',st(g['id'][1]),round(x),round(y),round(z))
    raw=(AR/f'r.{rx}.3.mca').read_bytes()
    for i in range(1024):
        X,Z=(rx*32+i%32)*16-x0,(96+i//32)*16-z0
        if not(0<=X<x1-x0 and 0<=Z<z1-z0) or not col[Z:Z+16,X:X+16].any(): continue
        r=io.parse(io.payload(raw,i))[1]
        for g in (r['block_entities'][1][1] if 'block_entities' in r else []):
            x,y,z=io.gint(g,'x'),io.gint(g,'y'),io.gint(g,'z')
            if y0<=y<y1 and d[y-y0,z-z0,x-x0]: print('블록 엔티티',st(g['id'][1]),x,y,z)
        for sc in r['sections'][1][1]:
            Y=int.from_bytes(sc['Y'][1],'big',signed=True) if isinstance(sc['Y'][1],bytes) else sc['Y'][1]
            if 11<=Y<=15: bio.update((Y,st(p)) for p in sc['biomes'][1]['palette'][1][1])
print('바이옴(층, 청크 수)',sorted(bio.items()))
