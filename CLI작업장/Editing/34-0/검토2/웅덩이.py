"""닫힌 웅덩이(사방이 더 높은 마른 땅) 깊이: 처음/앞판/지금. 물은 물 높이로"""
from 세계2 import *
import heapq
A,M,V=three(); H,Z,X=V.shape; F=[]; HH=[]; WA=[]
for W in(A,M,V):
    g=top(W); wt=TT['fluid'][W]; wa=wt.any(0); wl=np.where(wa,H-1-wt[::-1].argmax(0),-1); h=np.maximum(g,wl); f=np.full((Z,X),9999); q=[]
    for z in range(Z):
        for x in((0,X-1) if 0<z<Z-1 else range(X)): f[z,x]=h[z,x]; q.append((int(h[z,x]),z,x))
    heapq.heapify(q); hl=h.tolist(); fl=f.tolist()
    while q:
        v,z,x=heapq.heappop(q)
        for a,c in((1,0),(-1,0),(0,1),(0,-1)):
            i,j=z+a,x+c
            if 0<=i<Z and 0<=j<X and fl[i][j]==9999: n=max(v,hl[i][j]); fl[i][j]=n; heapq.heappush(q,(n,i,j))
    F.append(np.array(fl)-h); HH.append(h); WA.append(wa)
cM=(A!=V).any(0)|(A!=M).any(0)
for t,k in(('앞판',1),('지금',2)):
    q=(F[k]>=2)&(F[0]<2)&ND.binary_dilation(cM); l,n=ND.label(F[k]>=1); R=[]
    for j in np.unique(l[q]):
        w=l==j; z,x=np.nonzero(w); R.append((int(F[k][w].max()),int(w.sum()),(int(x.min()+X0),int(z.min()+Z0)),(int(x.max()+X0),int(z.max()+Z0)),'바닥 y',int(HH[k][w].min()+Y0),'처음 땅',int(HH[0][w].min()+Y0),int(HH[0][w].max()+Y0)))
    print(t,'새 웅덩이(깊이 2↑)',len(R)); [print('  깊이',*a) for a in sorted(R,key=lambda a:(-a[0]*a[1]))[:10]]
dg=(HH[0]-HH[2]>=3)&(HH[2]+Y0<=-15); l,n=ND.label(dg); print('원래보다 3칸↑ 파이고 y-15 아래',[(int((l[s]==j).sum()),(s[1].start+X0,s[0].start+Z0),(s[1].stop-1+X0,s[0].stop-1+Z0),int(HH[2][s][l[s]==j].min()+Y0)) for j,s in enumerate(ND.find_objects(l),1) if (l[s]==j).sum()>=4])
# 솟은 1칸 돌
FP=np.array([[0,1,0],[1,0,1],[0,1,0]],bool); N=[names(W) for W in(A,M,V)]; ii,jj=np.mgrid[:Z,:X]
for t,k in(('처음',0),('앞판',1),('지금',2)):
    g=top((A,M,V)[k]); q=np.isin(N[k][g,ii,jj],RK)&(g-ND.maximum_filter(g,footprint=FP)>=1)&cM&(jj+X0>=1636)&(jj+X0<=1908)&(ii+Z0<=4534); print('북둑 네 옆보다 솟은 외톨이 돌',t,int(q.sum()),[(int(x+X0),int(g[z,x]+Y0),int(z+Z0)) for z,x in np.argwhere(q)][:8])
# 다리 밑 남은 2칸 흙벽
n=N[2]; E=E_(V); a=np.zeros_like(E); a[:,1:]|=E[:,:-1]; a[:,:-1]|=E[:,1:]; a[:,:,1:]|=E[:,:,:-1]; a[:,:,:-1]|=E[:,:,1:]; s=np.isin(n,SOIL)&a; w=s&(np.roll(s,1,0)|np.roll(s,-1,0)); w[:,:4858-Z0]=False; w[:,4886-Z0:]=False; w[:,:,1630-X0:]=False; l,k=ND.label(ND.binary_dilation(w,np.ones((3,3,3)))); print('다리 밑 2칸↑ 흙벽 남음',int(w.sum()),[(int((w[s]&(l[s]==j)).sum()),P(np.argwhere(w&(l==j))[[0,-1]])) for j,s in enumerate(ND.find_objects(l),1)])
E1=[('별채 서쪽 웅덩이',(1770,-4,4580),(1785,-18,4567),75),('별채 서쪽 흙벽',(1768,-2,4622),(1788,-8,4617),75)]; o=(1750,-34,4540); sl=np.s_[-34-Y0:45-Y0,4540-Z0:4650-Z0,1750-X0:1850-X0]; im=[eyes(W[sl].copy(),o,[(t+' '+k,*r) for t,*r in E1],'검토2_다시_웅덩이.png',size=(560,440),cols=1) for k,W in(('처음',A),('앞판',M),('지금',V))]; w_,h_=im[0].size; I=Image.new('RGB',(w_*3,h_)); [I.paste(i,(k*w_,0)) for k,i in enumerate(im)]; I.save(PV/'검토2_다시_웅덩이.png')
