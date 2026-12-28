import sys; sys.path.insert(0,'검토A'); from 공 import *; import collections
b=(1300,1490,2670,2820,-30,64); V=rdw(*b); O=(b[0],b[4],b[2]); N=put(V,O,['합_숲동선']); n=names(N); nv=names(V); ch=V!=N
s=np.s_[-8-O[1]:40-O[1],2720-O[2]:2756-O[2],1316-O[0]:1336-O[0]]; m=ch[s]&TT['air'][N[s]]; g=np.argwhere(m); print('절벽에서 깎은 칸',len(g),'x',g[:,2].min()+1316,g[:,2].max()+1316,'y',g[:,0].min()-8,g[:,0].max()-8,'z',g[:,1].min()+2720,g[:,1].max()+2720)
for y in (22,14,6,0): print(y,[''.join('.' if n[y-O[1],z-O[2],x-O[0]]=='air' else '~' if n[y-O[1],z-O[2],x-O[0]]=='water' else '#' for x in range(1320,1340)) for z in range(2726,2750)])
gap=(TT['air'][N])&ch; gap[:,:,:1320-O[0]]=0; gap[:,:,1327-O[0]:]=0; gap[:,:2728-O[2]]=0; gap[:,2748-O[2]:]=0; print('x≤1326 에서 비운 칸',int(gap.sum()))
# 막힌 문·다리: 남·북 건너기 지점
from 길재기 import route
C=np.where(names(N)=='cave_air',AIR,N)
W,_=walk(C,([y for y in range(1,60) if C[y,2776-O[2],1410-O[0]]==AIR and C[y-1,2776-O[2],1410-O[0]]!=AIR and y+O[1]>-12][0],2776-O[2],1410-O[0])); R=W>=0
C0=np.where(names(V)=='cave_air',AIR,V); W0,_=walk(C0,([y for y in range(1,60) if C0[y,2776-O[2],1410-O[0]]==AIR and C0[y-1,2776-O[2],1410-O[0]]!=AIR and y+O[1]>-12][0],2776-O[2],1410-O[0])); R0=W0>=0
reg=np.zeros(R.shape,bool); reg[:, 2690-O[2]:2800-O[2],1335-O[0]:1470-O[0]]=1
lost=R0&~ND.binary_dilation(R,np.ones((5,3,3)))&reg; print('전에는 걸었는데 이제 못 가는 칸',int(lost.sum()))
l,k=ND.label(lost,np.ones((3,3,3))); z=ND.sum(lost,l,range(1,k+1))
for i in np.argsort(-z)[:8]: q=np.argwhere(l==i+1); print('   ',int(z[i]),'x',q[:,2].min()+O[0],q[:,2].max()+O[0],'y',q[:,0].min()+O[1],q[:,0].max()+O[1],'z',q[:,1].min()+O[2],q[:,1].max()+O[2])
# 강 건너는 곳(다리): 강 물낯 위 걷는 칸
w=n=='water'; col=(w[:(-8-O[1])+1]).any(0); cr=[]
for x in range(1334,1434):
    zz=[z for z in range(2728,2754) if col[z-O[2],x-O[0]]]
    if zz:
        ok=all(R[:, z-O[2],x-O[0]][:25].any() for z in zz); cr.append((x,ok,zz[0],zz[-1]))
print('다리 x',[c[0] for c in cr if c[1]])
for p in [(1353,-9,2758),(1355,-8,2751),(1386,-7,2740),(1400,-5,2729),(1409,-4,2726),(1408,-6,2749),(1419,-5,2744),(1444,-7,2776),(1403,2,2744),(1424,3,2749)]:
    y,zq,x=p[1]-O[1],p[2]-O[2],p[0]-O[0]; print('문',p,'닿음 후',bool(R[y-1:y+2,zq-1:zq+2,x-1:x+2].any()),'전',bool(R0[y-1:y+2,zq-1:zq+2,x-1:x+2].any()))
