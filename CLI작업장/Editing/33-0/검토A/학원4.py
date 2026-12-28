import sys; sys.path.insert(0,'검토A'); from 공 import *; from 길재기 import route
b=(1680,1920,4690,4950,-28,115); V=rdw(*b); O=(b[0],b[4],b[2]); N=put(V,O,['합_학원땅_가']); nv=names(V)
door=[(1726,21,4872),(1726,21,4874),(1809,38,4822),(1806,49,4755),(1746,54,4765),(1746,54,4769),(1804,60,4767),(1748,61,4788)]
art=TT['art']; RR={}; CC_={}
for lab,A in(('전',V),('후',N)):
    C=np.where(names(A)=='cave_air',AIR,A); _,S_=walk(C,(5,5,5)); g=np.argwhere(S_); s=(1840,0,4704); d=np.abs(g-np.array([s[1]-O[1],s[2]-O[2],s[0]-O[0]])).sum(1); a=tuple(int(v) for v in g[d.argmin()]); D,_=walk(C,a); R=D>=0; RR[lab]=R; CC_[lab]=C
    fl=np.zeros_like(R); fl[1:]=art[A[:-1]]; print(lab,'건물 바닥 위 걷는 칸',int((R&fl).sum()),'닿는 문',[q for q in door if R[q[1]-O[1]-1:q[1]-O[1]+2,q[2]-O[2]-1:q[2]-O[2]+2,q[0]-O[0]-1:q[0]-O[0]+2].any()])
fl=np.zeros_like(R); fl[1:]=art[V[:-1]]; L=RR['전']&fl&~ND.binary_dilation(RR['후'],np.ones((3,3,3))); print('못 가게 된 건물 바닥',int(L.sum())); l,k=ND.label(L,np.ones((3,3,3))); z=ND.sum(L,l,range(1,k+1)) if k else []
for i in np.argsort(-np.array(z))[:6]: q=np.argwhere(l==i+1); print('   ',int(z[i]),P(O,q.min(0)),P(O,q.max(0)))
C=CC_['후']; R=RR['후']; ok=[q for q in door if R[q[1]-O[1]-1:q[1]-O[1]+2,q[2]-O[2]-1:q[2]-O[2]+2,q[0]-O[0]-1:q[0]-O[0]+2].any()]
g=np.argwhere(R)
for t,s in [('북',(1840,0,4704)),('서',(1696,-3,4790)),('남',(1770,-7,4934))]:
    d=np.abs(g-np.array([s[1]-O[1],s[2]-O[2],s[0]-O[0]])).sum(1); a=P(O,g[d.argmin()])
    for q in ok[:1]:
        for lab in('전','후'):
            r=route(CC_[lab],O,a,q,verbose=False); print(t,lab,'→',q,'못 감' if r is None else ('길이',len(r[0]),'좁은 폭',min(r[1]),'뛰는 턱',len(r[2]),r[2][:10]))
