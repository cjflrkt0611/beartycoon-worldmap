"""재검토 지적 마무리: 되살아난 흙벽, 웅덩이, 곧은 턱, 북쪽 경계, 남은 갈색 → 합_별채고침2.npz (지금 세계 위에)"""
from 공전 import *; import heapq; t0=time.time()
b=(1630,1935,4420,4812,-35,75); N0=rdnow(*b); O=(b[0],b[4],b[2]); X0,Y0,Z0=O; P1=put(N0.copy(),O,['별채고침'],'b'); A=put(P1.copy(),O,W5[::-1],'b'); V=N0.copy(); H,Z,X=V.shape; ii,jj=np.mgrid[:Z,:X]; xx,zz=jj+X0,ii+Z0; T=TT; Y=np.arange(H)[:,None,None]
I=Bd(A[:4,:4,:4].copy(),O).id; [I(k) for k in('stone','andesite','tuff','cobblestone','mossy_cobblestone','grass_block','mud','moss_block','dirt','short_grass','fern','bush')]
LK=np.load('_잠금.npz'); inn,st,tk,ru=[LK[k].copy() for k in('inn','st','tk','ru')]
def nz(s,seed): a=ND.gaussian_filter(np.random.default_rng(seed+1300).normal(0,1,(Z,X)).astype(np.float32),s); return a/a.std()
def air(W): return (T['air']|T['plant'])[W]
def gr(W): s=~(air(W)|T['tree'][W]); s[-1]=False; return H-1-s[::-1].argmax(0)
topof=lambda W,g:np.take_along_axis(W,g[None],0)[0]
q1,q2,q3=nz(2.6,1),nz(2.2,2),nz(1.6,3); rk2=np.where(q1>.8,I('andesite'),np.where(q1<-1.1,I('tuff'),np.where(q2>1.6,I('cobblestone'),np.where(q3<-1.6,I('mossy_cobblestone'),I('stone')))))
art=~(air(A)|T['tree'][A]|T['fluid'][A]|isn(A,NATL)); foot=art.any(0); wat=T['fluid'][A]; wet=wat.any(0)
R=lambda x0,x1,z0,z1:(xx>=x0)&(xx<=x1)&(zz>=z0)&(zz<=z1)
# 1) 되살아난 흙벽: 앞판(바위)으로, 나무 둘레 2칸만 처음 흙
t2=ND.binary_dilation(tk,np.ones((3,3)),iterations=1); w1=R(1780,1794,4606,4629)&~foot&~ND.binary_dilation(foot,np.ones((3,3)))&~t2; V[:,w1]=P1[:,w1]; inn&=~w1; print('흙벽 자리 되돌린 열',int(w1.sum()))
i,j=4428-Z0,1704-X0; V[4-Y0,i,j]=A[4-Y0,i,j]
keep=inn|ND.binary_dilation(st,np.ones((3,3)),iterations=2)|t2|(ru<27)
# 2) 곧은 턱 깨기: 한 방향으로 7칸 넘게 같은 높이인 바위 턱 → 덩이째 어긋나게
g=gr(V); g0=gr(A); bank=(R(1764,1812,4500,4524)|R(1820,1856,4470,4494)|R(1645,1700,4455,4480)|R(1700,1764,4480,4530)|R(1856,1900,4448,4496))&~keep&~foot&~ND.binary_dilation(foot|wet,np.ones((3,3)),iterations=2)&isn(topof(V,g),RK+['moss_block','grass_block'])&(g0!=g)
def strt(g):
    s=np.zeros((Z,X),bool)
    for ax in(0,1):
        for d in(1,-1):
            e=(g-np.roll(g,d,ax)>=1); k=np.zeros_like(e); 
            same=e&(g==np.roll(g,1,1-ax))&np.roll(e,1,1-ax); run=ND.uniform_filter1d(same.astype(float),9,axis=1-ax)>.8; s|=ND.maximum_filter1d(run.astype(np.uint8),9,axis=1-ax).astype(bool)&e
    return s
print('곧은 턱(9칸↑) 처음 판',int((strt(g)&bank).sum()),end=' ')
for k in range(4):
    z_=ND.binary_dilation(strt(g)&bank,np.ones((3,3)),iterations=2)&bank; m=np.rint(nz(1.5,30+k)*1.25+nz(2.8,40+k)*1.0).clip(-2,2).astype(int); wz,wx=nz(2.0,50+k)*2.4,nz(2.0,60+k)*2.4
    nh=np.where(z_,np.rint(ND.map_coordinates(g.astype(float),[ii+wz,jj+wx],order=1,mode='nearest')).astype(int)+m,g); mx,mn=ND.maximum_filter(nh,footprint=FP),ND.minimum_filter(nh,footprint=FP); nh=np.where(z_&(nh>mx),mx,np.where(z_&(nh<mn),mn,nh)); nh=np.clip(nh,g-3,g+3)
    F=(Y>g)&(Y<=nh)&air(V); V[F]=np.broadcast_to(rk2,V.shape)[F]; C=(Y>nh)&(Y<=g)&isn(V,NATL); V[C]=AIR; pl=(Y==nh+1)&T['plant'][V]&(nh!=g); V[pl]=AIR; g=gr(V); print('→',int((strt(g)&bank).sum()),end=' ')
print()
# 3) 웅덩이: 물 없이 빠져나갈 수 없는 새 꺼짐을 넘침 높이까지
def spill(g):
    S=np.full((Z,X),9999); h=[]; 
    for i in range(Z):
        for j in((0,X-1) if 0<i<Z-1 else range(X)): S[i,j]=g[i,j]; h.append((int(g[i,j]),i,j))
    for i,j in np.argwhere(wet): S[i,j]=g[i,j]; h.append((int(g[i,j]),int(i),int(j)))
    heapq.heapify(h)
    while h:
        v,i,j=heapq.heappop(h)
        if v>S[i,j]: continue
        for a,c in((i+1,j),(i-1,j),(i,j+1),(i,j-1)):
            if 0<=a<Z and 0<=c<X:
                n=max(v,int(g[a,c]))
                if n<S[a,c]: S[a,c]=n; heapq.heappush(h,(n,a,c))
    return S
S0=spill(g0)-g0; Sg=spill(g); dep=Sg-g; q=(dep>=1)&(dep>S0)&~foot&~inn&~wet&((g!=g0)); l,n=ND.label(q); pit=np.zeros_like(q)
for i,s in enumerate(ND.find_objects(l),1):
    w=l[s]==i; dm=int(dep[s][w].max())
    if dm>=2 or w.sum()<=2: pit[s]|=w; 
    if dm>=3: print('  웅덩이 x',s[1].start+X0,s[1].stop+X0-1,'z',s[0].start+Z0,s[0].stop+Z0-1,'깊이',dm,'열',int(w.sum()))
l,n=ND.label(pit); sz=np.bincount(l.ravel()); big=(sz[l]>=14)&pit; F=(Y>g)&(Y<=Sg)&pit[None]&~T['tree'][V]; V[F]=np.broadcast_to(rk2,V.shape)[F]; G_=I('grass_block'); s3=big; V[Sg[s3],ii[s3],jj[s3]]=G_; V[Sg[s3]-1,ii[s3],jj[s3]]=I('dirt'); up=Sg+1; m=pit&T['plant'][V[up.clip(0,H-1),ii,jj]]&~big; V[up[m],ii[m],jj[m]]=AIR; print('메운 열',int(pit.sum()),'그중 풀밭',int(big.sum())); g=gr(V)
# 4) 북쪽 경계 이끼 옅게, 이끼 띠 둘은 잔디로 끊기
top=topof(V,g); f=np.clip((zz-4424+nz(4,70)*6)/34,0,1); mo=isn(top,['moss_block'])&~isn(topof(A,g0),['moss_block'])&~keep; cut=mo&((nz(3.2,71)+nz(1.4,72)*.4)>(-1.4+4.2*f)); V[g[cut],ii[cut],jj[cut]]=G_; print('북쪽 이끼 걷음',int(cut.sum()))
for r in(R(1846,1861,4663,4674),R(1812,1827,4495,4506)): c=mo&r&(nz(1.8,73)>.1); V[g[c],ii[c],jj[c]]=G_
# 5) 남은 갈색: 두 칸 넘는 흙벽은 바위, 한 칸 턱은 풀로 가림
def sides(W): E_=air(W); s=np.zeros(E_.shape,bool); s[:,1:]|=E_[:,:-1]; s[:,:-1]|=E_[:,1:]; s[:,:,1:]|=E_[:,:,:-1]; s[:,:,:-1]|=E_[:,:,1:]; return s
mv=ND.binary_dilation((V!=A).any(0),np.ones((3,3)))&~keep&~foot
for _ in range(2):
    top=topof(V,g); drop=g-ND.minimum_filter(g,footprint=FP); a=mv&(drop>=2)&isn(top,['grass_block','dirt','coarse_dirt'])&~wet; d7=ND.uniform_filter(isn(top,RK).astype(float),5); V[g[a],ii[a],jj[a]]=np.where((nz(2.0,80)>.2)[a]|(d7<.12)[a],I('moss_block'),rk2[a])
    dd=isn(V,['dirt','coarse_dirt','rooted_dirt'])&sides(V)&(Y<g)&mv[None]; V[dd]=np.broadcast_to(rk2,V.shape)[dd]
top=topof(V,g); gl=(drop>=1)&isn(top,['grass_block','dirt','coarse_dirt']); w=np.zeros((Z,X),bool)
for ax,d in((0,1),(0,-1),(1,1),(1,-1)): w|=np.roll(gl,d,ax)&(np.roll(g,d,ax)-g==1)
ab=V[(g+1).clip(0,H-1),ii,jj]; u=np.random.default_rng(91).random((2,Z,X)); f=w&mv&(ab==AIR)&isn(top,['grass_block','moss_block','dirt'])&~wet&(u[0]<.93); V[g[f]+1,ii[f],jj[f]]=np.where(u[1]<.5,I('short_grass'),np.where(u[1]<.85,I('fern'),I('bush')))[f]; print('풀 더함',int(f.sum()))
zz_=R(1774,1802,4598,4634)&~ND.binary_dilation(tk,FP); q=isn(V,['dirt','coarse_dirt','rooted_dirt','grass_block'])&sides(V)&zz_[None]&(Y<g+1)&(Y>=g-12); q&=~(isn(V,['grass_block'])&(drop<2)[None]); V[q]=np.broadcast_to(rk2,V.shape)[q]; print('별채 서쪽 집 옆 갈색 → 바위',int(q.sum()))
# 6) 정리
PL=['short_grass','fern','bush','tall_grass','large_fern','dandelion','poppy','azure_bluet','blue_orchid','oxeye_daisy','cornflower','allium','firefly_bush']
for _ in range(2): pv=isn(V,PL); be=np.zeros_like(pv); be[1:]=isn(V,SOIL+['farmland']+PL)[:-1]; ch=(V!=N0); bad=pv&~be&(ch|np.r_[np.zeros((1,Z,X),bool),ch[:-1]]); V[bad]=AIR
V[:]=orphan(V,N0); kp=(art|T['tree'][A]|wat)&(V!=A); V[kp]=A[kp]
def flo(W): s=~(T['air']|T['plant']|T['fluid'])[W]; l,_=ND.label(s); e=np.unique(np.concatenate([l[0].ravel(),l[:,0].ravel(),l[:,-1].ravel(),l[:,:,0].ravel(),l[:,:,-1].ravel()])); return s&~np.isin(l,e)
for _ in range(3):
    nf=flo(V)&~flo(A)
    if not nf.any(): break
    V[nf&~art&~T['tree'][A]]=AIR; k2=ND.binary_dilation(nf&(art|T['tree'][A]),np.ones((3,3,3)))&(V!=A)&~air(A); V[k2]=A[k2]
def brown(W,o): q=isn(W,['grass_block','dirt','coarse_dirt','rooted_dirt'])&~foot; a=T['air'][W]; return sum(int((q&np.roll(a,d,ax))[:,o].sum()) for ax,d in((1,1),(1,-1),(2,1),(2,-1)))
o=~inn; print('건물·나무·물 되돌림',int(kp.sum()),'새로 뜬 칸',int((flo(V)&~flo(A)).sum()),'보이는 갈색 옆면(담 바깥) 처음/재검토판/이번',brown(A,o),brown(N0,o),brown(V,o)); g=gr(V); D2=spill(g)-g; print('남은 새 꺼짐 2칸↑',int(((D2>=2)&(D2>S0)&~foot&~inn&~wet&(g!=g0)).sum())); lst('합_별채고침2',N0,V,O); print(round(time.time()-t0))
