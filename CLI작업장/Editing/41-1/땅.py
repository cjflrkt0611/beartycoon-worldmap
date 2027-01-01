"""언덕 둘레 높이·지은 것 지도. _땅.npz (x 2400-4000, z 2500-3900)"""
import numpy as np
from scipy import ndimage as ND
x0,x1,z0,z1=2400,4000,2500,3900
q=np.load('../41-0/_물전체.npz'); g,w,d=[q[k][z0:z1,x0:x1] for k in 'gwd']
n=np.full((6144,6144),'',dtype='<U24')[:1,:1]; n=np.full((z1-z0,x1-x0),'',dtype='<U24')
for rx in range(4,8):
    for rz in range(4,8):
        a=np.load(f'../41-0/_물조각/{rx}_{rz}.npz')['n']; X,Z=rx*512,rz*512; xa,xb=max(X,x0),min(X+512,x1); za,zb=max(Z,z0),min(Z+512,z1)
        if xa<xb and za<zb: n[za-z0:zb-z0,xa-x0:xb-x0]=a[za-Z:zb-Z,xa-X:xb-X]
NAT={'stone','andesite','diorite','granite','tuff','deepslate','dirt','grass_block','coarse_dirt','gravel','moss_block','rooted_dirt','podzol','mud','clay','sand','calcite','snow','water',''}
u,i=np.unique(n,return_inverse=True); ok=np.array([a in NAT or a.endswith(('_ore','_leaves','_log','_wood')) for a in u]); built=~ok[i.reshape(n.shape)]
np.savez_compressed('_땅.npz',g=g,w=w,d=d,built=built,n=n); print('지은 재질',sorted([(int(((i.ravel()==k)).sum()),a) for k,a in enumerate(u) if not ok[k]],reverse=True)[:40])
G=ND.median_filter(g[::4,::4],9)
print('높이(50칸 간격)   x',list(range(2500,3950,50)))
for z in range(2650,3900,50): print(z,' '.join(f'{G[(z-z0)//4,(x-x0)//4]:3d}' for x in range(2500,3950,50)))
