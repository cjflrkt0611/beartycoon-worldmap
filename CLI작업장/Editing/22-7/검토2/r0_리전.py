"""리전 전체 전/후 대조: 바뀐 청크, 범위 밖 변경, 블록 엔티티·바이옴·엔티티 외 항목."""
from 공통 import *
import hashlib, collections
MOD=[(B[k][0],B[k][1],B[k][2],B[k][3]) for k in B]
def strip(sec):
    return sec
for bk in ('22-7_바람벽_전','22-7_새벽벽_전'):
    out=collections.Counter(); ex=[]; bx=[1e9,-1e9]*3; tot=0
    for p in sorted((WS/'백업/15-1'/bk/'region').glob('*.mca')):
        a=p.read_bytes(); b=(NOW/p.name).read_bytes(); rx,rz=map(int,p.name.split('.')[1:3]); nc=0
        for i in range(1024):
            pa,pb=io.payload(a,i),io.payload(b,i)
            if pa==pb: continue
            if pa is None or pb is None: out['청크 유무 다름']+=1; continue
            ra,rb=io.parse(pa)[1],io.parse(pb)[1]; nc+=1
            for k in set(ra)|set(rb):
                if k=='sections': continue
                if repr(ra.get(k))!=repr(rb.get(k)): out['항목 '+k]+=1
            f=lambda r:{s['Y'][1]:repr(s.get('biomes')) for s in r['sections'][1][1]}
            if f(ra)!=f(rb): out['바이옴 다름']+=1
            va,vb=io.chunk_volume(ra),io.chunk_volume(rb); d=va!=vb; n=int(d.sum()); tot+=n
            if not n: continue
            y,z,x=np.nonzero(d); X=x+(rx*32+i%32)*16; Z=z+(rz*32+i//32)*16; bx=[min(bx[0],X.min()),max(bx[1],X.max()),min(bx[2],y.min()-64),max(bx[3],y.max()-64),min(bx[4],Z.min()),max(bx[5],Z.max())]
            inn=np.zeros(len(X),bool)
            for q in MOD: inn|=(X>=q[0])&(X<q[1])&(Z>=q[2])&(Z<q[3])
            if (~inn).any(): out['범위 밖 칸']+=int((~inn).sum()); ex.append((int(X[~inn][0]),int(y[~inn][0]-64),int(Z[~inn][0]),io.REG.keys[va[y,z,x][~inn][0]],io.REG.keys[vb[y,z,x][~inn][0]]))
        print(p.name,'바뀐 청크',nc,flush=True)
    print(bk,'다른 칸',tot,dict(out),'범위',[int(v) for v in bx],ex[:8],flush=True)
