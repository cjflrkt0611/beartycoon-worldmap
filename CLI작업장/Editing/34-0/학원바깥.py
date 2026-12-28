"""34-0 마술학원 받침: 드러난 흙·비탈 잔디를 바위로, 잔디 비탈을 턱진 바위 언덕으로. 건물 블록 0. → 합_학원바위.npz"""
from 공 import *; t0=time.time()
K_=sys.argv[1]; b={'서':(1622,1712,4790,4936,-30,60),'북':(1770,1912,4630,4706,-30,60),'별채':(1738,1916,4516,4660,-30,110)}[K_]; A=rdw(*b); O=(b[0],b[4],b[2]); B=Bd(A,O); V=B.V; X0,Y0,Z0=O; H,Z,X=V.shape; n=names(A); T=TT; ii,jj=np.mgrid[:Z,:X]
SOIL=['dirt','grass_block','coarse_dirt','rooted_dirt','podzol','packed_mud','mud','granite','dripstone_block','brown_terracotta','clay']
ROCK=['stone','andesite','diorite','tuff','deepslate','cobblestone','mossy_cobblestone','moss_block','smooth_basalt','calcite','gravel','coal_ore','iron_ore','copper_ore','cobbled_deepslate']
air=(T['air']|T['plant'])[A]; tree=T['tree'][A]; wat=T['fluid'][A]; soil=np.isin(n,SOIL); nat=soil|np.isin(n,ROCK); art=~(air|tree|wat|nat)
def nz(s,seed,shape=(Z,X)): a=ND.gaussian_filter(np.random.default_rng(seed).normal(0,1,shape),s); return a/a.std()
Y=np.arange(H)[:,None,None]
# ---- 열린 땅
gs=~(air|tree); g=np.where(gs.any(0),H-1-gs[::-1].argmax(0),0); topn=n[g,ii,jj]; d3=np.load('../33-0/합_학원땅_가.npz',allow_pickle=True); c=d3['c']; mk=np.zeros((Z,X),bool); q=(c[:,0]>=b[0])&(c[:,0]<b[1])&(c[:,2]>=b[2])&(c[:,2]<b[3]); mk[c[q,2]-Z0,c[q,0]-X0]=True
opn=nat[g,ii,jj]&(np.isin(topn,SOIL+['moss_block'])|mk)&~wat[g,ii,jj]; foot=art.sum(0)>=3; fd=ND.distance_transform_edt(~foot); hull=np.clip((46+nz(9,3)*5-fd)/12,0,1)
gf=np.where(opn,g,np.nan); w1=ND.uniform_filter(opn.astype(float),7); gm=ND.uniform_filter(np.where(opn,g,0).astype(float),7)/np.maximum(w1,1e-6); gm=np.where(opn,gm,g)
relief=ND.maximum_filter(np.where(opn,g,-99),9)-(-ND.maximum_filter(np.where(opn,-g,-999),9)); steep=np.clip((relief/8.-.38)/.34,0,1); steep=ND.gaussian_filter(steep*opn,1.5)/np.maximum(ND.gaussian_filter(opn.astype(float),1.5),1e-3); S=(steep*hull).clip(0,1)
# ---- 길·건물 발치·나무·물은 높이 고정
way=np.zeros((Z,X),bool); w_=np.load('../33-0/_학원길.npy'); w_=w_[(w_[:,0]>=X0)&(w_[:,0]<b[1])&(w_[:,1]>=Z0)&(w_[:,1]<b[3])]; way[w_[:,1]-Z0,w_[:,0]-X0]=True
q0=np.concatenate([np.load(f'합_{f}.npz')['c'] for f in(['학원바위']+(['고침학원'] if K_=='별채' else []))]); q0=q0[(q0[:,0]>=X0)&(q0[:,0]<b[1])&(q0[:,2]>=Z0)&(q0[:,2]<b[3])]; dn0=np.zeros((Z,X),bool); dn0[q0[:,2]-Z0,q0[:,0]-X0]=True; dn0=ND.binary_dilation(dn0,iterations=1)
if K_=='별채': xx_,zz_=jj+X0,ii+Z0; md=(topn=='mud')&(xx_>1822)&(zz_<4572); md=ND.binary_dilation(ND.binary_closing(md,iterations=3),iterations=2); dn0|=md; dn0|=(zz_<4534)
if 1: inn=np.zeros((Z,X),bool); inn[3:-3,3:-3]=True; dw=ND.distance_transform_edt(~way); tr=tree[:].any(0)&False; trunk=np.zeros((Z,X),bool); lg=np.char.endswith(n,'_log')&tree if tree.any() else np.zeros_like(tree)
for z,x in np.argwhere(lg.any(0)):
    y=int(np.argmax(lg[:,z,x])); trunk[z,x]=abs(y-1-g[z,x])<=2
dt=ND.distance_transform_edt(~trunk); wd=ND.distance_transform_edt(~wat.any(0)); lock=np.clip((dw-1.6)/3,0,1)*np.clip((fd-1.2)/3.5,0,1)*np.clip((dt-1.6)/2.5,0,1)*np.clip((wd-2)/4,0,1)*np.clip((ND.distance_transform_edt(opn)-1)/3,0,1); lock*=~dn0; lock[:8]=lock[-8:]=0; lock[:,:8]=lock[:,-8:]=0
# ---- 턱진 바위 언덕
rib=.8-np.abs(nz(6,11)); h=gm+rib*3.4+nz(2.4,12)*1.1+nz(12,13)*3.2; stp=(9+nz(14,14)*1.8).clip(6,13); off=nz(10,15)*7+nz(4,16)*1.6; u=(h+off)/stp; fr=u-np.floor(u); prof=np.where(fr<.58,fr*.12,.07+.93*(((fr-.58)/.42).clip(0,1))**.75); ht=stp*(np.floor(u)+prof)-off+1.0
nh=g+(ht-g)*S*lock; nh=np.where(opn,np.rint(nh),g).astype(int); nh=np.clip(nh,g-9,g+8)
for _ in range(2): nh=np.where(opn&(S*lock>0),ND.median_filter(nh,3)*(rng:=np.random.default_rng(5).random((Z,X))<.35)+nh*~rng,nh)
r1=nz((5,2.6,2.6),21,(H,Z,X)); r2=nz((2.4,2.2,2.2),22,(H,Z,X)); I=lambda k:B.id(k); rk=np.full((H,Z,X),I('stone')); rk[r1>.75]=I('andesite'); rk[r1<-1.0]=I('tuff'); rk[(r2>1.65)]=I('cobblestone'); low=(Y+Y0<14)&(r2<-1.55); rk[low]=I('mossy_cobblestone')
nh=np.clip(nh,g-9,g+8); up=nh>g; dn=nh<g; Yb=(Y>g)&(Y<=nh)&up[None]; V[Yb&(air|soil|(T['plant'])[A])]=rk[Yb&(air|soil|(T['plant'])[A])]; cut=(Y>nh)&(Y<=g)&dn[None]&nat; V[cut]=AIR; pl=T['plant'][A]&(Y>nh)&(up|dn)[None]&~art; V[pl&~Yb]=AIR
print('높이 바뀐 열',int((up|dn).sum()),'올림 최대',int((nh-g).max()),'낮춤 최대',int((g-nh).max()),round(time.time()-t0))
# ---- 재질: 드러난 흙은 바위, 잔디는 평평한 턱 안쪽만
n2=names(V); E=(TT['air']|TT['plant'])[V]; soil2=np.isin(n2,SOIL); sd=np.zeros(E.shape,np.int8)
sd[:,1:]+=E[:,:-1]; sd[:,:-1]+=E[:,1:]; sd[:,:,1:]+=E[:,:,:-1]; sd[:,:,:-1]+=E[:,:,1:]; upx=np.zeros_like(E); upx[:-1]=E[1:]; dnx=np.zeros_like(E); dnx[1:]=E[:-1]
natf=ND.uniform_filter((nat|(V!=A)).astype(np.float32),5)/np.maximum(ND.uniform_filter((~(E|TT['fluid'][V]|TT['tree'][V])).astype(np.float32),5),1e-3)   # 둘레가 자연 돌·흙인 정도(건물 바닥 흙 제외)
h3=((hull>0)&~dn0&inn)[None]; core=h3&(natf>.55); G=(n2=='grass_block'); D=soil2&~G
c1=D&core&((sd>0)|dnx)                                                       # 옆·아래로 드러난 흙
g2=np.where((~E&~TT['tree'][V]).any(0),0,0); belowside=np.zeros_like(E); belowside[1:]=(sd[:-1]>0)&~E[:-1]
stepd=ND.uniform_filter((G&(sd>0)).sum(0).astype(np.float32),5); 
c2=G&core&(sd>0)&(belowside|dnx)                                             # 두 칸 넘는 턱 위 잔디
c3=G&core&(sd>0)&((stepd>.30+nz(3,31)*.07)|(S>.5))[None]                      # 촘촘한 계단 잔디
c4=G&core&upx&(S+nz(3.2,32)*.16>.62)[None]&~(c2|c3); fl=ND.distance_transform_edt(~((c2|c3).any(0))); c4&=(fl<2.2+nz(4,33)*.8)[None]          # 턱 가장자리 둘레
al=c1|c2|c3|c4; V[al]=rk[al]
E=(TT['air']|TT['plant'])[V]; upx[:-1]=E[1:]; n2=names(V); c5=np.isin(n2,[s for s in SOIL if s not in('grass_block','podzol','mud')])&core&upx&((V!=A)|(S>.25)[None]); V[c5]=rk[c5]     # 윗면에 드러난 흙
# 평평한 턱 안쪽에만 풀
top=~(TT['air']|TT['plant']|TT['tree'])[V]; gt=H-1-top[::-1].argmax(0); flat=(ND.maximum_filter(gt,3)==ND.minimum_filter(gt,3)); drop=gt-ND.minimum_filter(gt,5); gn=nz(3.4,41)+nz(9,42)*.6; gr=opn&~dn0&inn&(S>.25)&flat&(drop<=2)&(gn>-.15)&(gt==nh)
RK=np.isin(names(V[gt,ii,jj]),['stone','andesite','tuff','cobblestone','mossy_cobblestone','grass_block']); gr&=RK; V[gt[gr],ii[gr],jj[gr]]=I('grass_block'); ms=opn&~dn0&inn&(S>.25)&~gr&RK&(nz(2.6,43)>1.35)&(drop<=3); V[gt[ms],ii[ms],jj[ms]]=I('moss_block')
rn=np.random.default_rng(44); cnt=collections.Counter()
for z_,x_ in np.argwhere((gr|ms)&(V[np.minimum(gt+1,H-1),ii,jj]==AIR)):
    r=rn.random(); y_=gt[z_,x_]+1
    if r<(.42 if gr[z_,x_] else .12): k_='fern' if r<.16 else 'bush' if r<.19 else 'short_grass'; V[y_,z_,x_]=I(k_); cnt[k_]+=1
print('풀 얹은 턱',int(gr.sum()),'이끼',int(ms.sum()),dict(cnt))
# 흙이 얇게 덮인 잔디 아래 옆면까지 바위
ch=V!=A; V[:]=orphan(V,A)
s26=~(TT['air']|TT['plant']|TT['fluid'])[V]; lb,m=ND.label(s26,np.ones((3,3,3))); sz=np.bincount(lb.ravel()); sz[0]=0; fx=s26&(lb!=sz.argmax())&(V!=A); V[fx]=AIR
if __name__=='__main__':
    n3=names(V); E=(TT['air']|TT['plant'])[V]; sd=np.zeros(E.shape,bool); sd[:,1:]|=E[:,:-1]; sd[:,:-1]|=E[:,1:]; sd[:,:,1:]|=E[:,:,:-1]; sd[:,:,:-1]|=E[:,:,1:]
    for t,W,N in(('전',A,n),('후',V,n3)): 
        E0=(TT['air']|TT['plant'])[W]; s0=np.zeros(E0.shape,bool); s0[:,1:]|=E0[:,:-1]; s0[:,:-1]|=E0[:,1:]; s0[:,:,1:]|=E0[:,:,:-1]; s0[:,:,:-1]|=E0[:,:,1:]; print(t,'옆 드러난 흙(잔디 빼고)',int((np.isin(N,SOIL)&(N!='grass_block')&s0&(hull>0)[None]).sum()),'옆 드러난 잔디',int(((N=='grass_block')&s0&(hull>0)[None]).sum()))
    print('바뀐 칸',int((V!=A).sum()),'건물 바뀜',int((art&(V!=A)).sum()),'물 바뀜',int((wat&(V!=A)).sum()),'나무 바뀜',int((tree&(V!=A)).sum()),'뜬 칸 지움',int(fx.sum()),round(time.time()-t0)); V[:,dn0]=A[:,dn0]; lst('합_고침학원'+K_,A,V,O)
    E_={'서':[('서쪽 비탈',(1636,12,4826),(1690,-12,4856),80),('서쪽 다리 밑',(1650,14,4925),(1672,-12,4870),80)],'별채':[('사용자 자리',(1822.9,22.8,4508),(1822,8,4540),75),('북동',(1905,18,4545),(1845,2,4590),75)],'북':[('북쪽 다리 끝',(1905,24,4640),(1850,-6,4676),75),('북쪽 위',(1782,34,4640),(1830,-6,4670),75)]}[K_]
    eyes(A,O,[(a+' 전',*r) for a,*r in E_],f'_고침학원{K_}_전.png'); eyes(V,O,[(a+' 후',*r) for a,*r in E_],f'_고침학원{K_}_후.png')
