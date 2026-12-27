"""고목 0.8배(밑동 가운데 기준) + 드러난 땅 메움 → 고목안.npz (상자 700..1330, 2560..3180, Y-40..200). 정본 쓰기 0"""
from 짓기 import *; import time; t0=time.time(); K=.8; CX,CZ=1028,2864
d=np.load('지금_고목.npz'); k=ids(d['keys']); V=k[d['v']]; O=(640,-64,2520); m=np.load('고목덩이.npz'); f=lambda a:np.unpackbits(m[a])[:V.size].reshape(V.shape).astype(bool)
N=NM[V]; W_=f('w')&np.isin(N,['dark_oak_wood','dark_oak_log']); lab,n=ND.label(W_,np.ones((3,3,3))); c=np.bincount(lab.ravel()); c[0]=0; W_=lab==c.argmax(); C_=f('c'); LT=f('l'); T_=W_|C_|LT
hall=np.zeros(V.shape,bool); hall[-8+64:28+64,2850-O[2]:2905-O[2],1000-O[0]:1050-O[0]]=1
fit=hall&np.isin(N,['dark_oak_planks','stone_bricks','mossy_cobblestone','mossy_stone_bricks']); T_|=fit; print('나무',int(W_.sum()),'잎',int(C_.sum()),'빛',int(LT.sum()),'방 바닥',int(fit.sum()),round(time.time()-t0))
# 땅: 뿌리 밖 자연 땅 높이를 뿌리 밑으로 이음
nat=np.isin(N,['grass_block','dirt','stone','podzol','moss_block','rooted_dirt','coarse_dirt','andesite','mud','clay','gravel','mossy_cobblestone','cobblestone','tuff']); Y1=60+64; g=np.where(nat[:Y1].any(0),Y1-1-np.argmax(nat[:Y1][::-1],0),0).astype(float)
cov=ND.binary_dilation(W_[:26+64].any(0),iterations=3); idx=ND.distance_transform_edt(cov,return_distances=False,return_indices=True); h=np.where(cov,g[idx[0],idx[1]],g)
for _ in range(60): h=np.where(cov,ND.gaussian_filter(h,4),h)
gs=ND.gaussian_filter(h,2)
O2=(700,-40,2560); x1,z1,y1=1330,3180,200; Bv=V[O2[1]+64:y1+65,O2[2]-O[2]:z1+1-O[2],O2[0]-O[0]:x1+1-O[0]].copy(); full=V; 
Vn=V.copy(); AIR_=ids(['minecraft:air'])[0]; dirt,grass,moss,pod=ids(['minecraft:dirt','minecraft:grass_block[snowy=false]','minecraft:moss_block','minecraft:podzol[snowy=false]'])
Yi=np.arange(V.shape[0])[:,None,None]; hi=np.rint(h)[None]; und=Yi<=hi
Vn[T_]=np.where((np.broadcast_to(und,V.shape))[T_],dirt,AIR_)
# 나무에 매달렸던 덩굴 등
vine=np.isin(N,['vine','moss_carpet','hanging_roots','glow_lichen'])&ND.binary_dilation(T_,iterations=1); Vn[vine]=AIR_
# 옛 뿌리 자리: 땅은 고르게, 겉은 풀·이끼·회백토
r=np.random.default_rng(3); q=ND.gaussian_filter(r.random(h.shape),3); q=(q-q.mean())/q.std(); jj,ii=np.nonzero(cov); y=np.rint(h[jj,ii]).astype(int)
for a,b,c_ in zip(jj,ii,y):
    col=Vn[:26+64,a,b]; col[c_+1:26+64]=np.where(np.isin(NM[col[c_+1:26+64]],['dirt','stone','grass_block','podzol','rooted_dirt','moss_block','andesite','coarse_dirt','leaf_litter','bush','short_grass','fern','air']),AIR_,col[c_+1:26+64]); lo=col[c_-6:c_]; lo[lo==AIR_]=dirt; col[c_]=moss if q[a,b]>.9 else pod if q[a,b]<-.7 else grass
# 새 나무: 밑동 가운데에서 0.8배. 낮은 곳은 그 자리 땅 높이에 맞춰 뿌리를 앉힘
G0=gs[CZ-O[2],CX-O[0]]; src=np.zeros(V.shape,V.dtype); src[T_]=V[T_]; keep=np.zeros(V.shape,bool)
Z,X=np.mgrid[0:V.shape[1],0:V.shape[2]]; sx=np.rint((X+O[0]-CX)/K+CX-O[0]).astype(int); sz=np.rint((Z+O[2]-CZ)/K+CZ-O[2]).astype(int); ok=(sx>=0)&(sx<V.shape[2])&(sz>=0)&(sz<V.shape[1]); sx=sx.clip(0,V.shape[2]-1); sz=sz.clip(0,V.shape[1]-1)
R_=np.hypot(X+O[0]-CX,Z+O[2]-CZ); far=np.clip((R_-24)/16,0,1)
gn=G0*(1-far)+gs*far; go=G0*(1-far)+gs[sz,sx]*far; HL=(R_<24)&(np.abs(X+O[0]-1022)<22)
nw=0
for y in range(20,V.shape[0]):
    w=np.clip((y-64-14)/20,0,1); a=gn*(1-w)+G0*w; b=go*(1-w)+G0*w; sy=np.rint(b+(y-a)/K).astype(int); o_=ok&(sy>=0)&(sy<V.shape[0]); sy=sy.clip(0,V.shape[0]-1); t=T_[sy,sz,sx]&o_
    Vn[y][t]=V[sy,sz,sx][t]; nw+=int(t.sum()); keep[y]=t
# 속 방: 0.8배 자리에서 빈 칸이던 곳은 비움
a0=(N=='air'); rm,_=ND.label(a0[-8+64:30+64,2851-O[2]:2884-O[2],1000-O[0]:1046-O[0]]); lb=rm[-2+8,2865-2851,1022-1000]; room=np.zeros(V.shape,bool); room[-8+64:30+64,2851-O[2]:2884-O[2],1000-O[0]:1046-O[0]]=rm==lb; print('옛 방',int(room.sum()))
nr=0
for y in range(40,110):
    sy=int(np.rint(G0+(y-G0)/K))
    if 0<=sy<V.shape[0]: t=room[sy][sz,sx]&ok; Vn[y][t]=AIR_; nr+=int(t.sum())
print('새 나무',nw,'새 방',nr,'바뀐 칸',int((Vn!=V).sum()),round(time.time()-t0)); tp=np.argwhere(keep); print('새 범위 x',tp[:,2].min()+640,tp[:,2].max()+640,'z',tp[:,1].min()+2520,tp[:,1].max()+2520,'y',tp[:,0].min()-64,tp[:,0].max()-64)
b_=Bd(Vn[O2[1]+64:y1+65,O2[2]-O[2]:z1+1-O[2],O2[0]-O[0]:x1+1-O[0]],O2); save('고목안.npz',b_); np.savez_compressed('_고목안_보조.npz',g=(gs-64).astype(np.float32),keep=np.packbits(keep),sh=V.shape,G0=G0-64)
