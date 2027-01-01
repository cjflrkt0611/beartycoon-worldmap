"""드르렁들판의 자연 웅덩이 땅(물이 고이는 곳) 찾기: 넓이·깊이·지은 것 거리·낚시 거리 효과"""
import numpy as np,heapq
from scipy import ndimage as ND
q=np.load('_전체.npz'); X0,X1,Z0,Z1=2150,3150,1950,2760; g=ND.median_filter(q['g'][Z0:Z1,X0:X1].astype(float),7)[::4,::4]; n=q['n'][Z0:Z1,X0:X1]; nm=q['names']; b=np.isin(nm,['cobblestone','mossy_cobblestone','stone_bricks','bone_block','oak_planks','spruce_planks','dirt_path','spruce_slab','polished_andesite'])[n]|np.char.find(nm.astype(str),'copper')[n]>=0
b=np.isin(nm,['cobblestone','mossy_cobblestone','stone_bricks','bone_block','oak_planks','spruce_planks','dirt_path','spruce_slab'])[n]|(np.char.find(nm.astype(str),'copper')>=0)[n]; db=ND.distance_transform_edt(~(ND.uniform_filter(b.astype(float),9)>.04))[::4,::4]
Z=np.load('../41-0/_방안.npz'); F=np.load('../41-1/_평면.npz'); fs=Z['fs']|Z['cave']; r=np.zeros((6000,6000),bool); r[2500:3900,2400:4000]=F['wat']&(F['dep']>=2); fs=fs|(r[::4,::4]); D=ND.distance_transform_edt(~fs)*4; D=D[Z0//4:Z1//4+1,X0//4:X1//4+1][:g.shape[0],:g.shape[1]]
H,W=g.shape; f=np.full_like(g,1e9); h=[]; 
for i in range(H):
    for j in range(W):
        if i in(0,H-1) or j in(0,W-1): f[i,j]=g[i,j]; h.append((g[i,j],i,j))
heapq.heapify(h)
while h:
    v,i,j=heapq.heappop(h)
    for a,c in((0,1),(1,0),(0,-1),(-1,0)):
        k,l=i+a,j+c
        if 0<=k<H and 0<=l<W and f[k,l]==1e9: f[k,l]=max(v,g[k,l]); heapq.heappush(h,(f[k,l],k,l))
l,k=ND.label(f-g>=1); R=[]
for a in range(1,k+1):
    m=l==a; A=int(m.sum())*16
    if A<1500: continue
    z,x=np.nonzero(m); c=int(x.mean()*4+X0),int(z.mean()*4+Z0); R.append((round(float(D[m].mean())),c,A,'수면',float(f[m][0]),'깊이',float((f-g)[m].max()),'지은 것',int(db[m].min()),'범위',int(x.min()*4+X0),int(x.max()*4+X0),int(z.min()*4+Z0),int(z.max()*4+Z0)))
for r in sorted(R,reverse=True)[:22]: print(r)
