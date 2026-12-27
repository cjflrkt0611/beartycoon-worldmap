import sys; from pathlib import Path; H=Path(__file__).resolve().parent; sys.path.insert(0,str(H.parents[1]/'26-0')); from 공통 import *
import hashlib,collections
CX,CZ=4968,3493; b=(CX-170,CX+171,CZ-170,CZ+171,-64,200)
f=[Path(L.AR)/n for n in('r.9.6.mca','r.9.7.mca')]; print(L.AR,[hashlib.md5(p.read_bytes()).hexdigest() for p in f])
V=C.load_box(Path(L.AR),*b); C._raws.clear()
BK=WS/'백업/15-1/27-0_지하삭제_전/region'
O=C.load_box(BK,*b)
O[:, 3584-(CZ-170):]=V[:,3584-(CZ-170):]   # 백업엔 r.9.6뿐
np.savez_compressed(H/'_정본.npz',v=V,o=O,keys=np.array(io.REG.keys)); print(len(io.REG.keys))
D=V!=O; print('바뀐 칸',D.sum()); y,z,x=np.nonzero(D); print('범위 x',x.min()-170,x.max()-170,'y',y.min()-64,y.max()-64,'z',z.min()-170,z.max()-170)
# 리전 전체 청크 비교 (피라미드 상자 밖)
r1=(Path(L.AR)/'r.9.6.mca').read_bytes(); r0=(BK/'r.9.6.mca').read_bytes(); out=[]
for i in range(1024):
    p1,p0=io.payload(r1,i),io.payload(r0,i)
    if p1!=p0: out.append((9*32+i%32,6*32+i//32))
a=np.array(out); print('다른 청크',len(a),'x',a[:,0].min()*16-CX,a[:,0].max()*16+15-CX,'z',a[:,1].min()*16-CZ,a[:,1].max()*16+15-CZ)
