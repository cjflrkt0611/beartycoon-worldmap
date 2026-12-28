from 도구 import *
x0,x1,z0,z1=955,1030,1060,1165; V=rdw(x0,x1,z0,z1,40,125); O=(x0,40,z0); a=(TT['air']|TT['plant'])[V]; art=np.array([bool(CC.C.ART(q)) for q in io.REG.names]+[False])[V]; n=names(V)
f=np.full(a.shape[1:],-1)
for z in range(a.shape[1]):
    for x in range(a.shape[2]):
        c=a[:,z,x]; k=np.flatnonzero(c[1:-1]&c[2:]&~c[:-2])
        if len(k): f[z,x]=k[0]+1+40
A='.0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJ'
ro=art.any(0)
for z in range(0,105,2): print(z+z0,''.join((A[min(max(f[z,x]-54,0),40)] if f[z,x]>0 else ' ') if not ro[z,x] else '#' for x in range(75)))
np.savez_compressed('_굴서.npz',v=V,keys=np.array(io.REG.keys))
eyes(V,O,[('대장간굴 서쪽 벽',(1002,70,1112),(968,66,1104),80),('대장간굴 남서',(995,69,1108),(985,64,1135),80),('대장간굴 북서',(1000,69,1105),(978,66,1078),80),('위에서',(1010,95,1130),(975,62,1100),80)],'_굴서눈.png',CC_=0) if 0 else None
import 그림도구; 그림도구.CAVE=True
eyes(V,O,[('대장간굴 서쪽 벽',(1002,70,1112),(968,66,1104),80),('대장간굴 남서',(995,69,1108),(985,64,1135),80),('대장간굴 북서',(1000,69,1105),(978,66,1078),80),('위에서',(1010,95,1130),(975,62,1100),80)],'_굴서눈.png')
