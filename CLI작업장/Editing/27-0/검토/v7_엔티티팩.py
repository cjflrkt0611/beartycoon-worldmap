from 공 import *
import re,gzip
W_=Path(L.AR).parents[3]; print(W_, [p.name for p in (W_/'datapacks').iterdir()])
for k in(6,7):
    p=Path(L.AR).parent/'entities'/f'r.9.{k}.mca'; raw=p.read_bytes()
    for i in range(1024):
        pl=io.payload(raw,i)
        if pl is None: continue
        r=io.parse(pl)[1]; et=r.get('Entities') if hasattr(r,'get') else r['Entities']
        for g in (et[1][1] if et else []):
            pos=g['Pos'][1][1] if 'Pos' in g else None; import struct
            P=[struct.unpack('>d',q)[0] if isinstance(q,bytes) else q for q in pos]; x,y,z=P[0]-4968,P[1],P[2]-3493
            if max(abs(x),abs(z))<=100: print('엔티티',g['id'][1],[round(q,1) for q in(x,y,z)],'그 칸',N[I(int(np.floor(x)),int(np.floor(y)),int(np.floor(z)))])
lv=gzip.decompress((W_/'level.dat').read_bytes()); i=lv.find(b'DataPacks'); print(lv[i:i+700].decode('latin1').replace('\0','')[:600] if i>0 else 'level.dat에 DataPacks 없음')
n=0; hits=Counter(); ex=[]
for f in (W_/'datapacks').rglob('*'):
    if f.suffix not in('.mcfunction','.json') or 'bt_pyramid' in f.parts: continue
    t=f.read_text(encoding='utf-8',errors='ignore')
    if '피라미드' in t: hits[str(f.relative_to(W_/'datapacks'))]+=t.count('피라미드')
    for m in re.finditer(r'(?<![\d.])(48[89]\d|49\d\d|50[0-5]\d)(?:\.\d+)? (-?\d+)(?:\.\d+)? (3[45]\d\d)(?![\d])',t):
        x,y,z=map(int,m.groups())
        if abs(x-4968)<=98 and abs(z-3493)<=98: ex.append((str(f.relative_to(W_/'datapacks')),(x-4968,y,z-3493),str(N[I(x-4968,y,z-3493)]) if -64<=y<200 else '?'))
print('피라미드 말',hits.most_common(12)); print('좌표',len(ex),ex[:25])
