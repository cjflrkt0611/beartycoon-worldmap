import sys; sys.path.insert(0,'../26-0'); from 공통 import *; import collections
w,rx,rz=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); X,Z=rx*512,rz*512; n=f'r.{rx}.{rz}.mca'
if w=='전':
    for t in('녹슨','물방울','베른','꽃바람'):
        b=WS/f'백업/15-1/30-3_섬_{t}_전'; b=b/'region' if (b/'region').exists() else b
        if (b/n).exists(): break
    else: sys.exit()
    V=C.load_box(b,X,X+512,Z,Z+512,-64,120); np.savez_compressed(f'_밖_{rx}_{rz}.npz',v=V.astype(np.int32),k=np.array(io.REG.keys))
else:
    f=Path(f'_밖_{rx}_{rz}.npz')
    if not f.exists(): sys.exit()
    D=np.load(f); V=C.load_box(Path(L.AR),X,X+512,Z,Z+512,-64,120); K={}; u=lambda ks:np.array([K.setdefault(k,len(K)) for k in ks]); a=u(D['k'].tolist())[D['v']]; b=u(list(io.REG.keys))[V]; d=a!=b; t0=int(d.sum())
    for t in('녹슨','물방울','베른','꽃바람'):
        c=np.load(f'합_{t}.npz')['c']; q=(c[:,0]>>9==rx)&(c[:,2]>>9==rz); c=c[q]; d[c[:,1]+64,c[:,2]&511,c[:,0]&511]=0
    o=np.argwhere(d); N=list(K); print(n,'바뀐',t0,'목록 밖',len(o),[(int(x)+X,int(y)-64,int(z)+Z,N[a[y,z,x]],N[b[y,z,x]]) for y,z,x in o[:5]]); f.unlink()
