"""정본 새로 읽기 → 설계·백업과 비교, 리전 전체 청크 비교"""
import sys; from pathlib import Path; H=Path(__file__).resolve().parent; sys.path.insert(0,str(H.parents[1]/'26-0')); from 공통 import *
import hashlib,json; from collections import Counter
E2=H.parent; BK=WS/'백업/15-1/27-0_겉모습_전/region'; AR=Path(L.AR); print(AR)
b=(4968-250,4968+251,3493-250,3493+251,-64,160); V=C.load_box(AR,*b); C._raws.clear()
u,i=np.unique(V,return_inverse=True); np.savez_compressed(H/'_정본.npz',v=i.reshape(V.shape).astype(np.uint16),keys=np.array([io.REG.keys[k] for k in u]))
NM=np.array(io.REG.names+['?'])
def nl(p): d=np.load(p); return ids(d['keys'])[d['v']]
N=nl(E2/'겉_새.npz'); O=nl(E2/'겉_지금.npz'); NM=np.array(io.REG.names+['?'])
D=V!=N; print('정본≠설계',D.sum(),[(tuple(map(int,(p[2]-250,p[0]-64,p[1]-250))),io.REG.keys[V[tuple(p)]],io.REG.keys[N[tuple(p)]]) for p in np.argwhere(D)[:20]])
D=V!=O; y,z,x=np.nonzero(D); print('정본≠전',D.sum(),'x',x.min()-250,x.max()-250,'z',z.min()-250,z.max()-250,'y',y.min()-64,y.max()-64)
# 리전 전체
for n in('r.9.6.mca','r.9.7.mca','r.10.6.mca'):
    r1=(AR/n).read_bytes(); r0=(BK/n).read_bytes(); X,Z=map(int,n.split('.')[1:3]); blk=[];bad=[];oth=Counter(); ts=0
    for k in range(1024):
        p1,p0=io.payload(r1,k),io.payload(r0,k)
        if p1==p0: continue
        if p1 is None or p0 is None: bad.append((k,'없음')); continue
        a,c=io.parse(p1)[1],io.parse(p0)[1]; cx,cz=X*32+k%32,Z*32+k//32
        va,vc=io.chunk_volume(a),io.chunk_volume(c); d=va!=vc
        if d.any():
            q=np.argwhere(d); blk.append((cx,cz)); wx=q[:,2]+cx*16-4968; wz=q[:,1]+cz*16-3493; wy=q[:,0]-64; oth['상자밖']+=int(((abs(wx)>161)|(abs(wz)>161)|(wy<-18)|(wy>140)).sum())
        for key in set(a)|set(c):
            if key in('sections',): 
                continue
            if a.get(key)!=c.get(key): oth['키:'+key]+=1
        # 바이옴
        try:
            if (io.chunk_biomes(a)!=io.chunk_biomes(c)).any(): oth['바이옴']+=1
        except Exception as e: oth['바이옴오류 '+str(e)[:40]]+=1
    print(n,'달라진 청크',len(blk),bad[:5],dict(oth))
