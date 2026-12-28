"""오늘 바뀐 건물 안쪽: 외딴 층층집(5305~5316,3044~3055)과 절벽 집들에 땅에서 들어가지는지, 천막 안에 들어가지는지"""
from 발 import *
b=(5180,5341,2995,3135,-20,45); O=(b[0],b[4],b[2]); V=ld('후',*b); A=ld('전',*b); Q=ctab()[V]; G,idx,P,h=graph(Q); a=nid(idx,O,(5214,-10,3016),6); F=bfs(G,a)&bfs(G.T.tocsr(),a); R=P[:,[2,0,1]]+O
N=names(); wood=np.isin(N,['barrel','crafting_table','lectern','bookshelf','chest','loom','decorated_pot','smoker','furnace','cartography_table'])|np.array([('bed' in n and n!='bedrock') or n.endswith('_carpet') for n in N]); nw=wood[V]&~wood[A]; L_=np.argwhere(nw)
dist=ND.distance_transform_edt(~np.isin(np.arange(idx.size).reshape(idx.shape),np.nonzero((lambda z:z)(np.bincount(idx[idx>=0],minlength=1)))[0])) if False else None
M=np.zeros(idx.shape,bool); M[P[F,0],P[F,1],P[F,2]]=True; near=ND.binary_dilation(M,np.ones((5,5,5))); far=[p for p in L_ if not near[tuple(p)]]; print('새 가구',len(L_),'두 칸 안에 사람 못 가는 가구',len(far),[(tuple(int(v) for v in p[[2,0,1]]+O),str(N[V[tuple(p)]])) for p in far][:30])
q=(R[:,0]>=5304)&(R[:,0]<=5317)&(R[:,2]>=3043)&(R[:,2]<=3056)&(R[:,1]<8); print('외딴 집 상자 안 설 자리',int(q.sum()),'닿음',int((q&F).sum()),'높이별 닿음',collections.Counter(R[q&F][:,1].tolist()))
for y in(-10,-9): 
    print('y',y)
    for z in range(3042,3058): print(z,' '.join(str(N[V[y-O[1],z-O[2],x-O[0]]])[:6].ljust(6) for x in range(5303,5319)))
