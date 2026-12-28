"""별채 마지막: 처음 A / 앞판 M(다리밑흙까지) / 지금 V"""
from 세계2 import *
import heapq
A,M,V=three(); N=[names(W) for W in(A,M,V)]; G=[top(W) for W in(A,M,V)]; H,Z,X=V.shape; ii,jj=np.mgrid[:Z,:X]; Y=np.arange(H)[:,None,None]; T=TT
bx=lambda x0,x1,z0,z1:(jj+X0>=x0)&(jj+X0<=x1)&(ii+Z0>=z0)&(ii+Z0<=z1); yl=bx(1796,1862,4552,4660)[None]&(Y+Y0>=2)&(Y+Y0<=8)
def side(W,n,a): q=np.zeros_like(a); q[:,1:]|=a[:,:-1]; q[:,:-1]|=a[:,1:]; q[:,:,1:]|=a[:,:,:-1]; q[:,:,:-1]|=a[:,:,1:]; return np.isin(n,SOIL)&q
S=[side(W,n,E_(W)) for W,n in zip((A,M,V),N)]; Q=[side(W,n,T['air'][W]) for W,n in zip((A,M,V),N)]; two=lambda s:s&(np.roll(s,1,0)|np.roll(s,-1,0))
for t,m in dict(북둑=bx(1636,1908,4424,4534),별채언덕=bx(1770,1899,4534,4639),동물가=bx(1836,1925,4492,4599),서언덕=bx(1664,1775,4578,4721),흙벽자리=bx(1783,1791,4610,4625),다리밑=bx(1598,1626,4858,4886)).items(): print(t,'흙 옆면',[int((s&m[None]&~yl).sum()) for s in S],'풀에 안 가린',[int((s&m[None]&~yl).sum()) for s in Q],'2칸↑',[int((two(s)&m[None]&~yl).sum()) for s in S])
w=two(S[2])&~yl&bx(1598,1931,4424,4886)[None]; l,_=ND.label(ND.binary_dilation(w,np.ones((3,3,3)))); print('남은 2칸↑ 흙벽',sorted([(int((w[s]&(l[s]==j)).sum()),P([[a.start+1 for a in s]])[0],P([[a.stop-2 for a in s]])[0]) for j,s in enumerate(ND.find_objects(l),1)],key=lambda a:-a[0])[:8])
def lines(g,m,n=12):
    o=0
    for ax in(0,1): e=(g!=np.roll(g,1,ax))&m; o+=int((ND.maximum_filter1d((ND.uniform_filter1d(e.astype(float),n,axis=1-ax)>.99).astype(np.uint8),n,axis=1-ax).astype(bool)&e).sum())
    return o
def st4(g,n=4):
    r=np.zeros((Z,X),bool)
    for ax in(0,1):
        d=np.diff(g,axis=ax,append=np.take(g,[-1],axis=ax))
        for sg in(1,-1): k=ND.uniform_filter1d((d==sg).astype(float),n,axis=ax)>.99; r|=ND.maximum_filter1d(k,n,axis=ax)
    return r
NB=bx(1636,1908,4424,4534)&np.isin(N[2][G[2],ii,jj],SOIL+RK+['mud','moss_block']); print('5 북둑 곧은 턱',[lines(g,NB) for g in G],'1x1 계단',[int((st4(g)&NB).sum()) for g in G],'가운데 (1771~1806,4508~4518)',[lines(g,NB&bx(1771,1806,4505,4520)) for g in G])
F=[];HH=[]
for W,g in zip((A,M,V),G):
    wt=T['fluid'][W]; h=np.maximum(g,np.where(wt.any(0),H-1-wt[::-1].argmax(0),-1)); hl=h.tolist(); fl=[[9999]*X for _ in range(Z)]; q=[]
    for z in range(Z):
        for x in((0,X-1) if 0<z<Z-1 else range(X)): fl[z][x]=hl[z][x]; q.append((hl[z][x],z,x))
    heapq.heapify(q)
    while q:
        v,z,x=heapq.heappop(q)
        for a,c in((1,0),(-1,0),(0,1),(0,-1)):
            i,j=z+a,x+c
            if 0<=i<Z and 0<=j<X and fl[i][j]==9999: k=max(v,hl[i][j]); fl[i][j]=k; heapq.heappush(q,(k,i,j))
    F.append(np.array(fl)-h); HH.append(h)
cM=ND.binary_dilation((A!=V).any(0)|(A!=M).any(0))
for t,k in(('앞판',1),('지금',2)):
    q=(F[k]>=2)&(F[0]<2)&cM; l,_=ND.label(F[k]>=1); R=[(int(F[k][l==j].max()),int((l==j).sum()),(int(np.nonzero(l==j)[1].min()+X0),int(np.nonzero(l==j)[0].min()+Z0)),(int(np.nonzero(l==j)[1].max()+X0),int(np.nonzero(l==j)[0].max()+Z0)),int(HH[k][l==j].min()+Y0)) for j in np.unique(l[q])]; print('새 웅덩이 깊이2↑',t,len(R),sorted(R,key=lambda a:-a[0]*a[1])[:6])
def stuck(h):
    ok=np.zeros((Z,X),bool); ok[[0,-1]]=True; ok[:,[0,-1]]=True
    while True:
        n=ok.copy()
        for ax,d in((0,1),(0,-1),(1,1),(1,-1)): n|=np.roll(ok,d,ax)&(np.roll(h,d,ax)-h<=1)
        if (n==ok).all(): return ~ok
        ok=n
q=stuck(HH[2])&~stuck(HH[0]); print('못 나오는 새 열',int(q.sum()),[(int(x+X0),int(G[2][z,x]+Y0+1),int(z+Z0)) for z,x in np.argwhere(q)][:12]); print('큰 웅덩이 자리 바닥 최저',int(G[2][bx(1777,1797,4559,4578)].min()+Y0))
na,nv=N[0],N[2]; EA,EV=E_(A),E_(V); ch=A!=V; art=~(EA|T['tree'][A]|T['fluid'][A]|np.isin(na,NAT)); W_=T['fluid'][V]; nb=np.zeros_like(W_); nb[:-1]|=W_[1:]; nb[:,1:]|=W_[:,:-1]; nb[:,:-1]|=W_[:,1:]; nb[:,:,1:]|=W_[:,:,:-1]; nb[:,:,:-1]|=W_[:,:,1:]
def fl_(W): s=~(T['air']|T['plant']|T['fluid'])[W]; l,k=ND.label(s); e=np.unique(np.concatenate([l[0].ravel(),l[:,0].ravel(),l[:,-1].ravel(),l[:,:,0].ravel(),l[:,:,-1].ravel()])); return s&~np.isin(l,e)
f=fl_(V)&~fl_(A); print('건물',int((art&ch).sum()),'나무',int((T['tree'][A]&ch).sum()),'물',int((T['fluid'][A]!=W_).sum()),'물 옆 새 빈칸',int((EV&~EA&nb).sum()),'새로 뜬(면)',int(f.sum()),P(np.argwhere(f)[:6]),'마당 돌바닥',int((ch&yl&np.isin(na,RK)&~EV&np.roll(EA,-1,0)).sum()),'선돌 1704',str(nv[4-Y0,28,104]))
ds=np.char.endswith(na,'_door')|np.char.endswith(na,'pane')|np.char.endswith(na,'glass')|(na=='iron_bars'); D=[]
for W in(A,V): E=E_(W); s=np.nonzero((~E[:-2]&E[1:-1]&E[2:])[:,4704-Z0,1840-X0])[0]+1; D.append(walk(W,(int(s[np.abs(s+Y0).argmin()]),4704-Z0,1840-X0))[0]>=0)
r=np.zeros_like(EA); r[1:]=art[:-1]; print('문·창 새로 막힘',int((ND.binary_dilation(ds,np.ones((3,3,3)))&EA&~EV).sum()),'건물 바닥 닿음',[int((d&r).sum()) for d in D])
