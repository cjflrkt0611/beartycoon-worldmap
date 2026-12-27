"""29-2 황혼의 숲 세 상자를 정본에서 떠 둠(읽기만)"""
import sys; sys.path[:0]=['../29-0','../28-0','../26-0']
import 위지도 as U; import numpy as np, collections; from 공통 import C,L,Path,io
def lab(b,n): x0,x1,z0,z1,y0,y1=b; V=C.load_box(Path(L.AR),*b); u,i=np.unique(V,return_inverse=True); np.savez_compressed(f'지금_{n}.npz',v=i.reshape(V.shape).astype(np.uint16),keys=np.array([io.REG.keys[q] for q in u]),o=np.array((x0,y0,z0))); return V
def cnt(V): c=np.bincount(V.ravel()); return collections.Counter({io.REG.names[i]:int(c[i]) for i in np.nonzero(c)[0]})
V=lab((2640,2960,1340,1700,-64,90),'호수'); print(V.shape); print(cnt(V).most_common(60))
h=U.load('황혼'); hg=h['hg'].astype(int)-64; o=h['o']
for z in range(1350,1700,14): print(z,' '.join(f'{hg[z-o[1],x-o[0]]:4d}' for x in range(2640,2960,14)))
NM=np.array(io.REG.names)
for n in('crying_obsidian','obsidian','magma_block','amethyst_block','blackstone','sea_lantern','glowstone','ancient_debris','raw_iron_block','basalt'):
    k=np.argwhere(NM[V]==n)
    if len(k): print(n,len(k),k.min(0)+[-64,1340,2640],k.max(0)+[-64,1340,2640])
w=np.argwhere(NM[V]=='water'); print('물 y',w[:,0].min()-64,w[:,0].max()-64); del w
for n,b in(('서끝',(1970,2190,870,2020,-40,130)),('남끝',(2050,3520,1880,2060,-40,130))):
    W=lab(b,n); c=cnt(W); print(n,W.shape,{k:v for k,v in c.most_common(70)})
