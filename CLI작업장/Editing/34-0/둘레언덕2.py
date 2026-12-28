"""학원 둘레 늪가 언덕: 같은 폭 계단 비탈 → 굽고 폭이 다른 풀 비탈 + 바위 드러난 가파른 곳. 인자 북둑|서언덕|동물가 → 합_둘레_<k>.npz"""
from 공전 import *; t0=time.time(); K_=sys.argv[1]
BX={'북둑':(1636,1908,4424,4548,-32,80),'서언덕':(1664,1776,4578,4722,-32,70),'동물가':(1816,1926,4492,4640,-32,70)}
b=BX[K_]; A=rdw(*b); O=(b[0],b[4],b[2]); X0,Y0,Z0=O; B=Bd(A,O); V=B.V; PRE=['합2_별채.npz']+(['합2_둘레_북둑.npz'] if K_=='동물가' else []); put(V,O,PRE); S0=V.copy(); H,Z,X=V.shape; T=TT; I=B.id; ii,jj=np.mgrid[:Z,:X]; Y=np.arange(H)[:,None,None]; sd_=dict(북둑=1,서언덕=2,동물가=3)[K_]
def nz(s,seed,shape=(Z,X)): a=ND.gaussian_filter(np.random.default_rng(seed*10+sd_).normal(0,1,shape).astype(np.float32),s); return a/a.std()
D=lambda m:ND.distance_transform_edt(~m) if m.any() else np.full(m.shape,99.)
SOIL=['dirt','grass_block','coarse_dirt','rooted_dirt','podzol','mud','moss_block','clay','muddy_mangrove_roots']; RK=['stone','andesite','tuff','cobblestone','mossy_cobblestone','gravel','diorite','deepslate','coal_ore','iron_ore','copper_ore','granite']
n=names(V); air=(T['air']|T['plant'])[V]; tree=T['tree'][V]; wat=T['fluid'][V]; s=~(air|tree); s[-1]=False; g=H-1-s[::-1].argmax(0); top=n[g,ii,jj]; nat=np.isin(n,SOIL+RK); art=~(air|tree|wat|nat); foot=(art&(Y>=g-4)).any(0); wet=wat[g,ii,jj]|(wat&(Y>=g-1)).any(0)
c=np.concatenate([np.load(f)['c'] for f in PRE+['합_학원바위.npz','합_고침학원.npz']]); q=(c[:,0]>=b[0])&(c[:,0]<b[1])&(c[:,2]>=b[2])&(c[:,2]<b[3]); done=np.zeros((Z,X),bool); done[c[q,2]-Z0,c[q,0]-X0]=True
lg=ends(V,WOOD)&tree; tk=np.zeros((Z,X),bool)
for z,x in np.argwhere(lg.any(0)): tk[z,x]=abs(int(np.argmax(lg[:,z,x]))-1-g[z,x])<=3
LK=np.load('_잠금.npz'); a0,b0=Z0-4420,X0-1630; ry,rx=np.clip(ii+a0,0,LK['inn'].shape[0]-1),np.clip(jj+b0,0,LK['inn'].shape[1]-1); ok_=(ii+a0>=0)&(jj+b0>=0); inn=LK['inn'][ry,rx]&ok_; st0=LK['st'][ry,rx]&ok_; ru=LK['ru'][ry,rx]; tk|=LK['tk'][ry,rx]&ok_; foot|=inn; land=np.isin(top,SOIL+RK)&~wet&~foot&~done&~st0&(ru>27)&~ND.binary_dilation(tk,np.ones((3,3)),iterations=2)
edge=np.zeros((Z,X),bool); edge[0]=edge[-1]=True; edge[:,0]=edge[:,-1]=True
lock=np.clip((D(foot)-1.5)/4,0,1)*np.clip((D(tk)-1.5)/3,0,1)*np.clip((D(wet)-.8)/3.5,0,1)*np.clip((D(done)-.9)/2.5,0,1)*np.clip((D(edge)-3)/9,0,1)*np.clip((D(st0)-2)/4,0,1)*np.clip((ru-27)/9,0,1)*land
w=ND.gaussian_filter(land.astype(float),2.6); gs=ND.gaussian_filter(np.where(land,g,0).astype(float),2.6)/np.maximum(w,1e-3); w4=ND.gaussian_filter(land.astype(float),4.5); g4=ND.gaussian_filter(np.where(land,g,0).astype(float),4.5)/np.maximum(w4,1e-3)
gy,gx=np.gradient(np.where(land,g4,g)); sl=ND.gaussian_filter(np.hypot(gx,gy)*land,2.5)/np.maximum(ND.gaussian_filter(land.astype(float),2.5),1e-3); slope=np.clip((sl-.10)/.22,0,1)
# 완만한 곳: 골과 등성이를 섞어 등고선이 굽고 폭이 달라지게 / 가파른 곳: 턱진 바위
gw0=ND.map_coordinates(np.where(land,gs,g).astype(float),[ii+nz(3.4,86)*2.2,jj+nz(3.4,87)*2.2],order=1,mode='nearest'); soft=gs+(gw0-gs)*slope+slope*(nz(9,1)*1.7+nz(4,2)*1.0+nz(1.6,3)*.33)
st=(5.4+nz(9,4)*1.5).clip(3.4,8.5); off=nz(10,5)*5+nz(3,6)*1.3; rib=(.8-np.abs(nz(4,7)))*3.0+np.maximum(nz(3,75)-.4,0)*1.8; wz,wx=nz(3.2,76)*3.6+nz(1.5,77)*1.1,nz(3.2,78)*3.6+nz(1.5,79)*1.1; gw=ND.map_coordinates(np.where(land,gs,g).astype(float),[ii+wz,jj+wx],order=1,mode='nearest'); u=(gw+rib+off)/st; fr=u-np.floor(u); hard=st*(np.floor(u)+np.where(fr<.70,fr*.08,.056+.944*((fr-.70)/.30)))-off
rockw=np.clip((sl+nz(6,8)*.10-.44)/.16,0,1); rockw=ND.gaussian_filter(rockw,1.2); mid=np.clip((sl+nz(7,9)*.07-.20)/.14,0,1); s3=(2.7+nz(8,71)*.7).clip(1.9,4.2); of3=nz(8,72)*3+nz(2.6,73)*.8; u3=(soft+of3)/s3; f3=u3-np.floor(u3); led=s3*(np.floor(u3)+np.where(f3<.66,f3*.10,.066+.934*((f3-.66)/.34)))-of3; soft=soft*(1-mid)+led*mid; nh=g+((soft*(1-rockw)+hard*rockw)-g)*lock; nh=np.clip(np.rint(nh),g-np.where(rockw>.5,6,4),g+np.where(rockw>.5,6,4)).astype(int); nh=np.where(land&(lock>0),nh,g)
for _ in range(2):   # 외톨이 칸 정리
    mx=ND.maximum_filter(nh,footprint=[[0,1,0],[1,0,1],[0,1,0]]); mn=ND.minimum_filter(nh,footprint=[[0,1,0],[1,0,1],[0,1,0]]); fx=land&(lock>0); nh=np.where(fx&(nh>mx),mx,np.where(fx&(nh<mn),mn,nh))
lowt=np.zeros((Z,X)); wl=np.where(wat.any(0),H-1-wat[::-1].argmax(0),0); wl=int(np.median(wl[wl>0])) if (wl>0).any() else 0; nh=np.where(land,np.maximum(nh,np.where(g>wl,wl+1,g)),nh)      # 물 높이 아래로 파지 않음
r1=nz((4,2.6,2.6),21,(H,Z,X)); r2=nz((2.2,2.2,2.2),22,(H,Z,X)); rk=np.full((H,Z,X),I('stone')); rk[r1>.8]=I('andesite'); rk[r1<-1.1]=I('tuff'); rk[r2>1.6]=I('cobblestone'); rk[r2<-1.35]=I('mossy_cobblestone')
up,dn=nh>g,nh<g; ch=up|dn; F=(Y>g)&(Y<=nh)&up[None]&(air|(T['plant'])[V]); V[F]=I('dirt'); cut=(Y>nh)&(Y<=g)&dn[None]&nat; V[cut]=AIR; pl=(Y>nh)&ch[None]&T['plant'][S0]&~art; V[pl]=AIR
# --- 윗면 재질: 물가는 진흙·풀 섞임, 비탈은 풀, 가파른 데는 바위
dmg=np.isin(top,['mud','muddy_mangrove_roots']); mudw=ND.gaussian_filter((dmg&land).astype(float),3)/np.maximum(ND.gaussian_filter(land.astype(float),3),1e-3); mud=(mudw+nz(4.5,31)*.14-np.clip((nh-wl-3)/9.,0,.45)>.42); act=land&(slope>.12)&(D(foot)>1.5)&(D(edge)>2+nz(3,61)*.9+2)|(land&ch)
drop=nh-ND.minimum_filter(nh,3); rs=act&((rockw+nz(2.4,32)*.12>.55)|(drop>=3)); out_=act&~rs&(nz(3.0,33)>1.75)&(slope>.4); rs|=out_; eb=nz(2.0,34)+.7*nz(6,35); rs|=act&~mud&(((drop>=2)&(eb>-.25)))
zt=nh; i_,j_=np.nonzero(act); tt=np.where(rs[i_,j_],rk[zt[i_,j_],i_,j_],np.where(mud[i_,j_],I('mud'),I('grass_block'))); V[zt[i_,j_],i_,j_]=tt
n2=names(V); under=act[None]&(Y<nh)&(Y>=nh-3)&np.isin(n2,['grass_block','mud','coarse_dirt','moss_block','podzol']); V[under]=I('dirt')
# 두 칸 넘게 드러난 옆면은 바위
E=(T['air']|T['plant'])[V]; sd=np.zeros(E.shape,bool); sd[:,1:]|=E[:,:-1]; sd[:,:-1]|=E[:,1:]; sd[:,:,1:]|=E[:,:,:-1]; sd[:,:,:-1]|=E[:,:,1:]; n2=names(V); near=ND.binary_dilation(act,iterations=1)&~foot&~done&(drop>=2); dd=np.isin(n2,['dirt','coarse_dirt','rooted_dirt','mud','muddy_mangrove_roots'])&sd&near[None]&(Y<nh)&nat; V[dd]=rk[dd]
tall=near&(drop>=3)&act&~mud; q=np.argwhere(tall); V[nh[q[:,0],q[:,1]],q[:,0],q[:,1]]=rk[nh[q[:,0],q[:,1]],q[:,0],q[:,1]]
# 이끼·풀·덤불
nn=names(V[nh,ii,jj]); fl=(ND.maximum_filter(nh,3)-ND.minimum_filter(nh,3)<=1); ms=act&np.isin(nn,['stone','andesite','tuff','cobblestone','mossy_cobblestone'])&fl&(nz(2.4,41)>.8); V[nh[ms],ii[ms],jj[ms]]=I('moss_block'); nn=names(V[nh,ii,jj]); rn=np.random.default_rng(50+sd_); ab=V[(nh+1).clip(0,H-1),ii,jj]; veg=nz(3,42)+.6*nz(9,43); cnt=collections.Counter()
for z,x in np.argwhere(act&(ab==AIR)&np.isin(nn,['grass_block','moss_block'])):
    p=np.clip(.30+veg[z,x]*.17,.04,.75)
    if rn.random()<p: r=rn.random(); k_='short_grass' if r<.62 else 'fern' if r<.88 else 'bush' if r<.96 else 'moss_carpet'; V[nh[z,x]+1,z,x]=I(k_); cnt[k_]+=1
# 풀 걷기(밑이 바위·진흙인 것)·뜬 것
PL=['short_grass','fern','bush','tall_grass','large_fern','dandelion','poppy','azure_bluet','blue_orchid','oxeye_daisy','cornflower','firefly_bush','allium']; n2=names(V); be=np.zeros_like(n2); be[1:]=n2[:-1]; bad=np.isin(n2,PL)&~np.isin(be,['dirt','grass_block','coarse_dirt','rooted_dirt','podzol','mud','moss_block','muddy_mangrove_roots','clay']+PL)&ND.binary_dilation(act,iterations=1)[None]; V[bad]=AIR; V[:]=orphan(V,S0)
kp=(art|tree|wat)&(V!=S0); V[kp]=S0[kp]
fo=lambda W:(lambda s_:(lambda l:s_&~np.isin(l,np.unique(np.concatenate([l[0].ravel(),l[:,0].ravel(),l[:,-1].ravel(),l[:,:,0].ravel(),l[:,:,-1].ravel()]))))(ND.label(s_,np.ones((3,3,3)))[0]))(~(T['air']|T['plant']|T['fluid'])[W]); 
for _ in range(4):
    nf=fo(V)&~fo(S0)
    if not nf.any(): break
    V[nf&~art&~tree]=AIR; k2=ND.binary_dilation(nf&(art|tree),np.ones((3,3,3)))&(V!=S0)&~(T['air']|T['plant'])[S0]; V[k2]=S0[k2]
nf=fo(V)&~fo(S0)
if nf.any(): co=ND.binary_dilation(nf.any(0),np.ones((3,3)),iterations=2); V[:,co]=S0[:,co]; print('되돌린 열',int(co.sum()),[(str(names(V[tuple(q)][None])[0]),int(q[2]+X0),int(q[0]+Y0),int(q[1]+Z0)) for q in np.argwhere(nf)[:3]])
V[:]=orphan(V,S0); s_=~(air|tree); g_=~((T['air']|T['plant'])[V]|T['tree'][V]); g_[-1]=False; nh=H-1-g_[::-1].argmax(0)
def meas(W,h):
    r=[]; a=act&~foot
    hx=np.abs(h-np.roll(h,1,0))+np.abs(h-np.roll(h,1,1)); E_=(T['air']|T['plant'])[W]; n_=names(W); s_=np.zeros(E_.shape,bool); s_[:,1:]|=E_[:,:-1]; s_[:,:-1]|=E_[:,1:]; s_[:,:,1:]|=E_[:,:,:-1]; s_[:,:,:-1]|=E_[:,:,1:]; d_=np.isin(n_,['dirt','coarse_dirt','rooted_dirt'])&s_&near[None]
    run=0   # 곧은 단: 같은 방향으로 8칸 넘게 이어지는 턱 비율
    for ax in(0,1): e=(h!=np.roll(h,1,ax))&a; L=ND.uniform_filter1d(e.astype(float),9,axis=1-ax); run+=int((L>.99).sum())
    return '드러난 흙 옆면',int(d_.sum()),'곧은 턱(9칸↑)',run
print(K_,'손댄 열',int(act.sum()),'높이 바뀜',int(ch.sum()),'전',meas(S0,g),'후',meas(V,nh),dict(cnt)); print('  건물·나무·물 바뀜',int(((art|tree|wat)&(V!=S0)).sum()),'새로 뜬',int((fo(V)&~fo(S0)).sum()),'물 옆 새 빈칸',int((V==AIR)[ND.binary_dilation(wat,iterations=1)&~air].sum()),round(time.time()-t0)); d0=(V!=S0); 
W0=S0.copy(); lst(f'합2_둘레_{K_}',W0,V,O)
