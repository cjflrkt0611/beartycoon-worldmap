import sys,struct; sys.path.insert(0,'../26-0'); from 공통 import *; import collections,json
D=np.load('설계.npz'); m=D['m']; X0=3400
# 엔티티·블록 엔티티
AR=Path(L.AR); out=[]; be=[]
for rx in range(6,12):
    for rz in range(0,3):
        for kind,p in(('E',AR.parent/'entities'),('B',AR)):
            f=p/f'r.{rx}.{rz}.mca'
            if not f.exists() or f.stat().st_size<8192: continue
            raw=f.read_bytes()
            for i in range(1024):
                q=io.payload(raw,i)
                if q is None: continue
                r=io.parse(q)[1]
                if kind=='E':
                    for g in (r['Entities'][1][1] if 'Entities' in r else []):
                        x,y,z=[struct.unpack('>d',c)[0] for c in g['Pos'][1][1]]; xi,zi=int(np.floor(x))-X0,int(np.floor(z))
                        if 0<=xi<2500 and 0<=zi<1500 and m[zi,xi]: out.append((str(g['id'][1]),round(x,1),round(y,1),round(z,1),int(D['hg'][zi,xi]),int(D['nat'][zi,xi]),int(D['new'][zi,xi])))
                else:
                    for g in (r['block_entities'][1][1] if 'block_entities' in r else []):
                        x,y,z=[io.gint(g,k) for k in 'xyz']; xi,zi=x-X0,z
                        if 0<=xi<2500 and 0<=zi<1500 and m[zi,xi]: be.append((str(g['id'][1]),x,y,z,int(D['nat'][zi,xi]),int(D['new'][zi,xi])))
print('엔티티',len(out),collections.Counter(q[0] for q in out)); print([q for q in out if 'rabbit' not in q[0] and 'fox' not in q[0]][:20]); print('블록엔티티',len(be),collections.Counter(q[0] for q in be))
for q in be: print(q)
