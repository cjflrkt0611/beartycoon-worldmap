"""네 언덕 마감: 이끼는 넓은 덩어리, 턱 밑 풀, 구멍·바늘·외톨이 흙·담 틈 정리 → 합_별채고침.npz (지금 세계 → 새 모습)"""
from 공전 import *; t0=time.time()
b=(1630,1935,4420,4812,-35,75); N0=rdnow(*b); O=(b[0],b[4],b[2]); X0,Y0,Z0=O; A=put(N0.copy(),O,W5[::-1],'b'); V=put(A.copy(),O,['합2_별채.npz','합2_둘레_북둑.npz','합2_둘레_동물가.npz','합2_둘레_서언덕.npz']); H,Z,X=V.shape; ii,jj=np.mgrid[:Z,:X]; xx,zz=jj+X0,ii+Z0; T=TT; I=Bd(A[:4,:4,:4].copy(),O).id; [I(k) for k in ('stone','andesite','tuff','cobblestone','mossy_cobblestone','grass_block','mud','moss_block','dirt','short_grass','fern','bush')]
LK=np.load('_잠금.npz'); inn,st,tk,ru=[LK[k] for k in('inn','st','tk','ru')]; keep=inn|ND.binary_dilation(st,np.ones((3,3)),iterations=2)|ND.binary_dilation(tk,np.ones((3,3)),iterations=2)|(ru<27)
def nz(s,seed): a=ND.gaussian_filter(np.random.default_rng(seed+900).normal(0,1,(Z,X)).astype(np.float32),s); return a/a.std()
def gr(W): s=~((T['air']|T['plant'])[W]|T['tree'][W]); s[-1]=False; return H-1-s[::-1].argmax(0)
air=lambda W:(T['air']|T['plant'])[W]
art=~(air(A)|T['tree'][A]|T['fluid'][A]|isn(A,NATL)); foot=art.any(0); wat=T['fluid'][A]; wet=wat.any(0); q1,q2,q3=nz(2.6,1),nz(2.2,2),nz(1.6,3); rk2=np.where(q1>.8,I('andesite'),np.where(q1<-1.1,I('tuff'),np.where(q2>1.6,I('cobblestone'),np.where(q3<-1.6,I('mossy_cobblestone'),I('stone')))))
topof=lambda W,g:np.take_along_axis(W,g[None],0)[0]
# 1) 담·길에 닿은 돌을 파낸 칸 되돌림, 담 단 사이 틈 막기
na=ND.binary_dilation(art,np.ones((3,3,3))); q=na&air(V)&~air(A)&~T['tree'][A]&isn(A,NATL); V[q]=A[q]; print('담에 닿은 파인 칸 되돌림',int(q.sum()))
for x,y,z in((1814,1,4567),(1815,1,4567),(1815,1,4568),(1816,1,4568),(1816,1,4569),(1817,1,4569)):
    k=(y-Y0,z-Z0,x-X0); V[k]=I('stone') if T['air'][V[k]] else V[k]
# 2) 구멍 메우고 바늘 깎기(바뀐 열만)
g0=gr(A); g=gr(V); chg=ND.binary_dilation((V!=A).any(0),iterations=1)&~keep&~foot; np_=0
for _ in range(4):
    mn=ND.minimum_filter(g,footprint=FP); mx=ND.maximum_filter(g,footprint=FP); mt=topof(V,g); p=chg&(g<mn)&~wet&(g0!=g); nd=chg&(g>mx+1)&isn(mt,RK)&~wet; np_+=int(p.sum())
    for z,x in np.argwhere(p): V[g[z,x]+1:mn[z,x]+1,z,x]=rk2[z,x] if isn(mt[z:z+1,x:x+1],RK)[0,0] else I('dirt'); V[mn[z,x],z,x]=rk2[z,x] if isn(mt[z:z+1,x:x+1],RK)[0,0] else mt[z,x]
    for z,x in np.argwhere(nd): V[mx[z,x]+2:g[z,x]+1,z,x]=AIR
    g=gr(V)
print('구멍 메움',np_)
# 3) 이끼 넓은 덩어리 + 턱 밑 풀
top=topof(V,g); lo=ND.minimum_filter(g,footprint=FP); hi=ND.maximum_filter(g,footprint=FP); drop=g-lo; gb=isn(top,['grass_block']); road=ND.binary_dilation(foot|(~isn(top,NATL)&~wet),iterations=2)
lip=(drop>=1)&gb&~road&~keep; dens=ND.uniform_filter((drop>=1).astype(float),9); ed=np.minimum(np.minimum(ii-6,Z-7-ii),np.minimum(jj-10,X-5-jj)).astype(float); fade=np.clip((ed+nz(5,11)*5)/20,0,1); fade[Z-40:]=np.clip((np.minimum(jj-10,X-5-jj)+nz(5,11)*5)/20,0,1)[Z-40:]
Bn=nz(6.5,12)+.35*nz(2.4,13); mo=(Bn>.55-2.0*(dens-.2)+(1-fade)*4)&(dens>.14); mo=ND.uniform_filter(mo.astype(float),5)>.5; mo&=gb&~road&~keep; V[g[mo],ii[mo],jj[mo]]=I('moss_block')
top=topof(V,g); gl=(drop>=1)&isn(top,['grass_block','dirt','coarse_dirt'])&~keep; nb=np.zeros_like(gl); w1=np.zeros((Z,X),bool)
for ax,d in((0,1),(0,-1),(1,1),(1,-1)): w1|=np.roll(gl,d,ax)&(np.roll(g,d,ax)-g>=1)&(np.roll(g,d,ax)-g<=2)
ab=V[(g+1).clip(0,H-1),ii,jj]; rn=np.random.default_rng(77); u=rn.random((Z,X)); f=w1&(ab==AIR)&isn(top,['grass_block','moss_block','dirt','mud'])&~foot&~wet&(u<(.86+nz(3,14)*.06).clip(.6,.97)*np.clip(fade+.15,0,1)); r=rn.random((Z,X)); k=np.where(r<.46,I('short_grass'),np.where(r<.82,I('fern'),I('bush'))); V[g[f]+1,ii[f],jj[f]]=k[f]
print('이끼 덩어리',int(mo.sum()),'턱 밑 풀',int(f.sum()),'잔디 턱',int(lip.sum()))
# 4) 한 칸 턱 돌 테 → 원래 재질, 바위 속 외톨이 흙 → 바위, 드러난 흙벽 → 바위
def sides(W): E=air(W); s=np.zeros(E.shape,bool); s[:,1:]|=E[:,:-1]; s[:,:-1]|=E[:,1:]; s[:,:,1:]|=E[:,:,:-1]; s[:,:,:-1]|=E[:,:,1:]; return s
ot=topof(A,g0); mv=(V!=A).any(0)&~keep&~foot; nr=0
for _ in range(2):
    top=topof(V,g); rt=isn(top,RK); d5=ND.uniform_filter(rt.astype(float),5); q=rt&isn(ot,SOIL)&(drop<=1)&(d5<.5)&mv; V[g[q],ii[q],jj[q]]=np.where(isn(ot,['mud','muddy_mangrove_roots'])[q],I('mud'),I('grass_block')); nr+=int(q.sum())
top=topof(V,g); sr=isn(top,RK); so=isn(top,['grass_block','dirt','coarse_dirt','mud'])&~wet; l,n=ND.label(so); sz=np.bincount(l.ravel()); iso=so&(sz[l]<=5)&(ND.uniform_filter(sr.astype(float),7)>.55)&mv; V[g[iso],ii[iso],jj[iso]]=rk2[iso]
zone=np.zeros((Z,X),bool); zone[4608-Z0:4632-Z0,1866-X0:1896-X0]=True
S_=sides(V); dd=isn(V,['dirt','coarse_dirt','rooted_dirt','mud'])&S_; Y=np.arange(H)[:,None,None]; dd&=(Y<g)&(mv|zone|ND.binary_dilation((V!=A).any(0),iterations=1)&~keep&~foot)[None]; V[dd]=np.broadcast_to(rk2,V.shape)[dd]; z2=zone&(drop>=1)&isn(topof(V,g),['grass_block'])&~foot; V[g[z2],ii[z2],jj[z2]]=np.where((nz(2.2,20)>-.2)[z2],rk2[z2],I('moss_block')); print('돌 테 되돌림',nr,'외톨이 흙',int(iso.sum()),'흙벽',int(dd.sum()))
# 4-2) 바위 언덕에 드러난 갈색(모양은 그대로, 재질만): 담 바로 바깥·나무 밑동 둘레 포함
rim=inn&ND.binary_dilation(~inn,np.ones((3,3)),iterations=2,mask=~foot|~inn)&~foot; tkz=ND.binary_dilation(tk,np.ones((3,3)),iterations=2)&~tk&~foot; ok2=(mv|rim|tkz)&(ru>27)&~ND.binary_dilation(st,np.ones((3,3)),iterations=1)
nt=0
for _ in range(3):
    top=topof(V,g); d7=ND.uniform_filter(isn(top,RK+['stone_bricks']).astype(float),7); a=isn(top,['dirt','coarse_dirt','rooted_dirt'])&ok2&~wet&(d7>.25); c_=isn(top,['grass_block'])&(drop>=1)&ok2&~wet&(d7>.38); V[g[a],ii[a],jj[a]]=rk2[a]; V[g[c_],ii[c_],jj[c_]]=np.where((nz(2.4,21)>.35)[c_],I('moss_block'),rk2[c_]); nt+=int(a.sum()+c_.sum())
S_=sides(V); dd=isn(V,['dirt','coarse_dirt','rooted_dirt'])&S_&(Y<g)&ok2[None]; V[dd]=np.broadcast_to(rk2,V.shape)[dd]; print('바위 언덕의 갈색 → 바위·이끼',nt,int(dd.sum()))
# 5) 풀 정리·뜬 것
PL=['short_grass','fern','bush','tall_grass','large_fern','dandelion','poppy','azure_bluet','blue_orchid','oxeye_daisy','cornflower','allium','firefly_bush']; pv=isn(V,PL); be=np.zeros_like(pv); be[1:]=isn(V,SOIL+['farmland']+PL)[:-1]; bad=pv&~be&(V!=A)|pv&~be&np.r_[np.zeros((1,Z,X),bool),(V!=A)[:-1]]; V[bad]=AIR; V[:]=orphan(V,A)
kp=(art|T['tree'][A]|wat)&(V!=A); V[kp]=A[kp]; print('건물·나무·물 되돌림',int(kp.sum()))
def flo(W): s=~(T['air']|T['plant']|T['fluid'])[W]; l,_=ND.label(s); e=np.unique(np.concatenate([l[0].ravel(),l[:,0].ravel(),l[:,-1].ravel(),l[:,:,0].ravel(),l[:,:,-1].ravel()])); return s&~np.isin(l,e)
for _ in range(3):
    nf=flo(V)&~flo(A)
    if not nf.any(): break
    V[nf&~art&~T['tree'][A]]=AIR; k2=ND.binary_dilation(nf&(art|T['tree'][A]),np.ones((3,3,3)))&(V!=A)&~air(A); V[k2]=A[k2]
print('새로 뜬 칸(면으로 이어짐 기준)',int((flo(V)&~flo(A)).sum()),'잠금 칸 바뀜',int((V!=A)[:,inn|(ru<26)].sum())); 
def brown(W):
    q=isn(W,['grass_block','dirt','coarse_dirt','rooted_dirt']); a=T['air'][W]; return sum(int((q&np.roll(a,d,ax)).sum()) for ax,d in((1,1),(1,-1),(2,1),(2,-1)))
print('보이는 갈색 옆면 처음→어제 쓴 것→이번',brown(A),brown(N0),brown(V)); lst('합_별채고침',N0,V,O); print(round(time.time()-t0))
