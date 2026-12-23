"""백업↔정본 모든 청크 대조: 블록 차이 = 목록?, 블록 엔티티·엔티티·기타 태그 차이."""
import sys, json, hashlib, collections
from pathlib import Path
WS=Path(__file__).resolve().parents[3]; sys.path.insert(0,str(WS/'Source'))
import numpy as np, b31_io as io, b94_lib as L
BK=WS/'백업/15-1/23-1_로비단장_전/region'; K=io.REG.keys
lst={(d['x'],d['y'],d['z']):(d['전'],d['후']) for d in json.load(open(WS/'Editing/23-1/단장_목록.json',encoding='utf8'))}
print('목록',len(lst)); got={}; tags=collections.Counter(); be=[]
norm=lambda s:s if '[' not in s else s.split('[')[0]+'['+','.join(sorted(s.split('[')[1][:-1].split(',')))+']'
for f in sorted(BK.glob('*.mca')):
    a=f.read_bytes(); b=(L.AR/f.name).read_bytes(); rx,rz=map(int,f.name.split('.')[1:3]); nc=0
    for i in range(1024):
        p,q=io.payload(a,i),io.payload(b,i)
        if p==q: continue
        nc+=1
        if p is None or q is None: print('청크 유무 다름',f.name,i); continue
        ra,rb=io.parse(p)[1],io.parse(q)[1]
        for k in set(ra)|set(rb):
            if ra.get(k)!=rb.get(k): tags[k]+=1
        def bes(r): return {(io.gint(e,'x'),io.gint(e,'y'),io.gint(e,'z')):e['id'][1] for e in r['block_entities'][1][1]} if 'block_entities' in r else {}
        ea,eb=bes(ra),bes(rb)
        for c in set(ea)^set(eb): be.append((c,ea.get(c),eb.get(c)))
        va,vb=io.chunk_volume(ra),io.chunk_volume(rb)
        for y,z,x in np.argwhere(va!=vb): got[(rx*512+i%32*16+int(x),int(y)-64,rz*512+i//32*16+int(z))]=(K[va[y,z,x]],K[vb[y,z,x]])
    print(f.name,'다른 청크',nc)
print('실제 차이',len(got),'목록에 없음',[ (c,got[c]) for c in got if c not in lst][:20],'목록인데 안 바뀜',[(c,lst[c]) for c in lst if c not in got][:20])
print('전/후 이름 불일치',[(c,got[c],lst[c]) for c in got if c in lst and tuple(map(norm,got[c]))!=tuple(map(norm,lst[c]))][:20])
print('태그',tags); print('BE',be)
o=[]
for f in sorted(L.AR.glob('*.mca')):
    if (BK/f.name).exists(): continue
    if f.stat().st_mtime>min((L.AR/g.name).stat().st_mtime for g in BK.glob('*.mca')): o.append(f.name)
print('백업에 없는데 더 늦게 바뀐 리전',o)
cnt=collections.Counter(); 
for a,b in got.values(): cnt[(a.split('[')[0][10:],b.split('[')[0][10:])]+=1
for k,v in cnt.most_common(): print(v,k) if v>40 else None
