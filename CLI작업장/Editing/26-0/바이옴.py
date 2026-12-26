from 공통 import *; import collections
o=collections.defaultdict(collections.Counter)
for rx in (3,):
  for rz in (6,7):
    raw=(Path(L.AR)/f'r.{rx}.{rz}.mca').read_bytes()
    for i in range(1024):
        cx,cz=rx*32+i%32,rz*32+i//32
        if not (97<=cx<128 and 222<=cz<253): continue
        r=io.parse(io.payload(raw,i))[1]
        for sc in r['sections'][1][1]:
            Y=sc['Y'][1]; Y=int.from_bytes(Y,'big',signed=True) if isinstance(Y,bytes) else (Y-256 if Y>127 else Y)
            if -2<=Y<=19: 
                for b in sc['biomes'][1]['palette'][1][1]: o['Y-32~95' if Y<6 else 'Y96~319'][b if isinstance(b,str) else (b.decode() if isinstance(b,bytes) else str(b))]+=1
for k,v in o.items(): print(k,v.most_common())
