from 발 import *; import scipy.sparse.csgraph as CG
b=(4322,4503,2772,2953,-32,70); O=(b[0],b[4],b[2]); V=ld('후',*b); Q=ctab()[V]; G,idx,P,h=graph(Q); a=nid(idx,O,(4412,-10,2862),6)
R=P[:,[2,0,1]]+O
def path(s,t):
    D,pr=CG.dijkstra(G,indices=s,unweighted=True,return_predecessors=True); L_=[t]
    while L_[-1]!=s: L_.append(int(pr[L_[-1]]))
    return D,L_[::-1]
D,pr=CG.dijkstra(G,indices=a,unweighted=True,return_predecessors=True)
out=np.nonzero((R[:,0]<4404)&(np.abs(R[:,2]-2870)<14)&(R[:,1]<=-4)&np.isfinite(D))[0]; t=int(out[np.argmin(D[out])]); _,L_=path(a,t)
print('웅덩이→서쪽 바깥 최단 걸음',int(D[t]),'도착',R[t].tolist(),'지나는 가장 높은 발',float(h[L_].max()+O[1])); print([tuple(int(v) for v in R[i]) for i in L_[::3]])
_,L2=path(t,a); print('바깥→웅덩이',len(L2)-1,'가장 큰 떨어짐',float(max(h[i]-h[j] for i,j in zip(L2,L2[1:]))),[tuple(int(v) for v in R[i]) for i in L2])
print('웅덩이 바닥(길 막고 오가는 29칸)과 천장: '); 
for x,z in((4412,2864),(4413,2862),(4416,2857)): print((x,z),[str(names()[V[y-b[4],z-b[2],x-b[0]]]) for y in range(-12,4)])
