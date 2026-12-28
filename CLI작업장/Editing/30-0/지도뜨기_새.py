"""29-0 정본(읽기만) 네 곳 열 지도: 지면·겉·높이·나무·사람 손·물·바이옴. 지도뜨기.py <곳> → 지도_<곳>.npz"""
import sys; sys.path.insert(0,'../26-0'); from 공통 import *; from concurrent.futures import ProcessPoolExecutor; import time
AREA={'설원':(4,11,0,3),'섬':(5,8,8,10),'늪':(2,4,7,9)}
def one(a):
    rx,rz=a; raw=(Path('새리전')/f'r.{rx}.{rz}.mca' if (Path('새리전')/f'r.{rx}.{rz}.mca').exists() else Path(L.AR)/f'r.{rx}.{rz}.mca').read_bytes(); K=('hg','hs','hf','tree','art','cov','bio'); o={k:np.zeros((512,512),np.int16) for k in K}; top=np.zeros((512,512),np.int32); sf=top.copy(); fl=top.copy()
    for i in range(1024):
        p=io.payload(raw,i)
        if p is None: continue
        root=io.parse(p)[1]; v=io.chunk_volume(root); m=C.colmaps(v); s=np.s_[(i//32)*16:(i//32)*16+16,(i%32)*16:(i%32)*16+16]
        for k in K[:-1]: o[k][s]=m[k]
        hg=m['hg'].astype(int); top[s]=np.take_along_axis(v,hg[None],0)[0]; sf[s]=np.take_along_axis(v,m['hs'].astype(int)[None],0)[0]
        b=np.array(io.chunk_biomes(root)).reshape(96,4,4)
        o['bio'][s]=np.take_along_axis(b.repeat(4,0).repeat(4,1).repeat(4,2),np.minimum(hg+1,383)[None],0)[0]
    nm=np.array(io.REG.names); u=np.unique(np.r_[top.ravel(),sf.ravel()]); bn=io.BIO.names
    return a,o,top,sf,{int(q):io.REG.names[q] for q in u},list(bn) if bn else None
if __name__=='__main__':
    n=sys.argv[1]; t=time.time(); a,b,c,d=AREA[n]; W=(b-a+1)*512; H=(d-c+1)*512; O={}; T=np.zeros((H,W),np.int32); S=T.copy(); G={}
    B={}
    with ProcessPoolExecutor(int(sys.argv[2])) as ex:
        for (rx,rz),o,top,sf,u,bn in ex.map(one,[(x,z) for x in range(a,b+1) for z in range(c,d+1)]):
            s=np.s_[(rz-c)*512:(rz-c)*512+512,(rx-a)*512:(rx-a)*512+512]
            for k in o:
                if k=='bio':
                    lu=np.array([B.setdefault(q,len(B)) for q in bn]); o[k]=lu[o[k]]
                O.setdefault(k,np.zeros((H,W),np.int16))[s]=o[k]
            for A,q in((T,top),(S,sf)):
                uu,inv=np.unique(q,return_inverse=True); A[s]=np.array([G.setdefault(u[int(z)],len(G)) for z in uu])[inv].reshape(512,512)
    np.savez_compressed(f'지도_{n}새.npz',top=T,sf=S,names=np.array(list(G)),bn=np.array(list(B)),o=np.array([a*512,c*512]),**O); print(n,T.shape,round(time.time()-t))
