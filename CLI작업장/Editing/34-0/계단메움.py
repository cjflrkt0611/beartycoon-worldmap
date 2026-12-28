"""가운데 고원 남쪽 가장자리를 비스듬히 파낸 옛 돌계단 홈을 고원 높이로 메움 → 합_옛계단.npz"""
from 공 import *
b=(4785,4925,1920,2035,60,190); A=rdw(*b); O=(b[0],b[4],b[2]); B=Bd(A,O); V=B.V; H,Z,X=V.shape; T=TT; ii,jj=np.mgrid[:Z,:X]; xx,zz=jj+O[0],ii+O[2]
n=names(A); fl=np.isin(n,['spruce_fence','lantern']); s=~(T['air']|T['plant']|T['tree'])[A]&~fl; wool=np.char.endswith(n.astype(str),'_wool'); s&=~wool; s[-1]=False; h=H-1-s[::-1].argmax(0)+O[1]
# 계단 줄: (4886,1958,158) → (4824,2004,150)
p0,p1=np.array([4890.,1955.]),np.array([4822.,2006.]); e=p1-p0; t=((xx-p0[0])*e[0]+(zz-p0[1])*e[1])/(e@e); d=np.abs((xx-p0[0])*e[1]-(zz-p0[1])*e[0])/np.hypot(*e)
band=(t>-.09)&(t<1.09)&(d<17); low=band&(h>=147)&(h<=160)
# 고원 높이: 홈 북쪽 안쪽 윗면에서 매끈하게 이어 옴
hi=(h>=161)&(h<=166)&True; w=ND.gaussian_filter(hi.astype(float),7); L=ND.gaussian_filter(np.where(hi,h,0).astype(float),7)/np.maximum(w,1e-6); L=np.where(w>1e-3,L,162)
lb,k=ND.label(low|((h>=161)&band&False),np.ones((3,3))); sz=np.bincount(lb.ravel()); sz[0]=0; keep=np.isin(lb,np.nonzero(sz>=40)[0]); print('홈 열',int(low.sum()),'덩이',sorted(sz[sz>=40].tolist(),reverse=True)[:6])
M=keep.copy(); void=(h<147); de=ND.distance_transform_edt(~void); rn=np.random.default_rng(34); nz=ND.gaussian_filter(rn.normal(0,1,(Z,X)),2.0); nz/=nz.std()
# 가장자리 2칸은 들쭉날쭉 낮춤(둘레 절벽과 같게)
drop=np.where(de<=1.5,np.clip(2.2+nz*2.4,0,8),np.where(de<=3,np.clip(.4+nz*1.1,0,3),0)); top=np.clip(np.round(L+nz*.25-drop),h,166).astype(int); top[~M]=h[~M]
r1=ND.gaussian_filter(rn.normal(0,1,(H,Z,X)).astype(np.float32),(3,4,4)); r1/=r1.std(); y=np.arange(H)[:,None,None]+O[1]
art=np.isin(n,['stone_brick_stairs','cobblestone','mossy_cobblestone','cobblestone_slab','coarse_dirt','grass_block','dirt','gravel'])|fl
zone=M[None]&(y<=top[None])&(y>=np.minimum(h,top)[None]-6)&(~s|art); rock=np.full(V.shape,B.id('stone')); rock[r1>1.0]=B.id('andesite'); rock[r1<-1.5]=B.id('tuff'); V[zone]=rock[zone]
V[M[None]&(y>top[None])&(y<=top[None]+3)&(fl|np.isin(n,['stone_brick_stairs','cobblestone_slab'])|T['plant'][A])]=AIR
g3=M&(de>1.5)
for dy,nm in((0,'grass_block'),(-1,'dirt'),(-2,'dirt')):
    q=np.argwhere(M if dy==0 else g3); V[top[q[:,0],q[:,1]]+dy-O[1],q[:,0],q[:,1]]=B.id(nm)
# 띠 안에 남은 계단·등(메운 열 밖)
rest=band[None]&(y>140)&np.isin(names(V),['stone_brick_stairs','cobblestone_slab']); print('남은 계단 조각',int(rest.sum())); rs=np.argwhere(rest)
for a,i,j in rs: V[a,i,j]=AIR if T['air'][V[min(a+1,H-1),i,j]] else B.id('stone')
# 둘레와 같은 풀
ab=A[(h-O[1]+1).clip(0,H-1),ii,jj]; ring=ND.binary_dilation(M,iterations=10)&~M&(h>=161); pl=T['plant'][ab]&(ab!=AIR); C=collections.Counter(names(ab)[ring&pl].tolist()); one=[(a,c) for a,c in C.items() if a in('short_grass','fern','bush','dandelion','azure_bluet','oxeye_daisy','cornflower','poppy')]; dn=float(pl[ring].mean()); print('둘레 풀 밀도',round(dn,2),one)
if one:
    Pp=np.array([c for _,c in one],float); Pp/=Pp.sum()
    for i,j in np.argwhere(M):
        a=top[i,j]+1-O[1]
        if V[a,i,j]==AIR and rn.random()<dn*(1+.5*nz[i,j]): V[a,i,j]=B.id(one[rn.choice(len(one),p=Pp)][0])
nn=names(V); s2=~(T['air']|T['plant'])[V]; lb,_=ND.label(s2,np.ones((3,3,3))); ed=np.unique(np.concatenate([lb[0].ravel(),lb[:,0].ravel(),lb[:,-1].ravel(),lb[:,:,0].ravel(),lb[:,:,-1].ravel()])); s1=~(T['air']|T['plant'])[A]; l1,_=ND.label(s1,np.ones((3,3,3))); e1=np.unique(np.concatenate([l1[0].ravel(),l1[:,0].ravel(),l1[:,-1].ravel(),l1[:,:,0].ravel(),l1[:,:,-1].ravel()]))
print('뜬 칸 전',int((s1&~np.isin(l1,e1)).sum()),'후',int((s2&~np.isin(lb,ed)).sum()),'물 바뀜',int((T['fluid'][A]&(V!=A)).sum()),'나무 바뀜',int((T['tree'][A]&(V!=A)).sum()),'깃줄 바뀜',int((wool&(V!=A)).sum()),'메운 열',int(M.sum()),'최고',int(top[M].max()))
lst('합_옛계단',A,V,O); W=A.copy() 
for nm_,VV in(('전',A),('후',V)): eyes(VV,O,[('위에서 '+nm_,(4850,235,2030),(4855,150,1975),60),('밖에서 '+nm_,(4825,165,2075),(4850,150,1975),60)],f'_옛계단_{nm_}.png')
