import sys; sys.path.insert(0,'../26-0'); from 공통 import *; import json
Q=[(1838,-4,4456),(3853,29,1059),(4380,2,1118),(4522,31,1521)]; B=WS/'백업'
for q in Q:
    x,y,z=q; n=f'r.{x>>9}.{z>>9}.mca'; fs=[L.AR/n if isinstance(L.AR,Path) else Path(L.AR)/n]+sorted((p for p in (B/'15-1').rglob(n)),key=lambda p:p.stat().st_mtime)
    for f in fs[:1]+fs[-1:0:-1][:7]:
        raw=f.read_bytes(); i=(z>>4&31)*32+(x>>4&31); p=io.payload(raw,i); 
        if p is None: continue
        R=io.parse(p)[1]; g=[e for e in (R['block_entities'][1][1] if 'block_entities' in R else []) if tuple(io.gint(e,c) for c in 'xyz')==q]; print(q,f.parent.name,'엔티티',len(g),list(g[0]) if g else '')
