"""학원 둘레: 바위 위 풀 → 걷거나 이끼 받침, 45도 고른 비탈 → 굵은 턱, 남은 흙 옆면 → 바위, 묻힌 밑동 → 되돌림. (바깥 비탈 목록 위에 얹어 계산) → 합_고침학원.npz"""
from 공 import *; t0=time.time()
b=(1622,1930,4630,4966,-30,150); A=rdw(*b); O=(b[0],b[4],b[2]); X0,Y0,Z0=O; B=Bd(A,O); V=B.V; put(V,O,['고침학원서','고침학원북']); BASE=V.copy(); H,Z,X=V.shape; T=TT; ii,jj=np.mgrid[:Z,:X]; xx,zz=jj+X0,ii+Z0; Y=np.arange(H)[:,None,None]; I=B.id
def nz(s,seed,shape=(Z,X)): a=ND.gaussian_filter(np.random.default_rng(seed).normal(0,1,shape).astype(np.float32),s); return a/a.std()
SOIL=['dirt','grass_block','coarse_dirt','rooted_dirt','podzol','packed_mud','mud','granite','dripstone_block']; RK=['stone','andesite','tuff','cobblestone','mossy_cobblestone','moss_block']; OK=['dirt','grass_block','coarse_dirt','rooted_dirt','podzol','mud','moss_block','muddy_mangrove_roots','farmland','clay']
def lists():
    M=np.zeros((Z,X),bool); C=np.zeros((H,Z,X),bool)
    for f in('학원바위','고침학원서','고침학원북'): c=np.load(f'합_{f}.npz')['c']-np.array(O); k=((c>=0)&(c<[X,H,Z])).all(1); M[c[k,2],c[k,0]]=True; C[c[k,1],c[k,2],c[k,0]]=True
    return M,C
M,C=lists(); n=names(V); air=(T['air']|T['plant'])[V]; tree=T['tree'][V]; s=~(air|tree); s[-1]=False; g=H-1-s[::-1].argmax(0); top=n[g,ii,jj]
nat=np.isin(n,SOIL+RK+['diorite','gravel','deepslate','calcite','coal_ore','iron_ore','copper_ore']); art=~(air|tree|nat|T['fluid'][V]); foot=art.sum(0)>=3
way=np.zeros((Z,X),bool); w_=np.load('../33-0/_학원길.npy'); k=(w_[:,0]>=X0)&(w_[:,0]<b[1])&(w_[:,1]>=Z0)&(w_[:,1]<b[3]); way[w_[k,1]-Z0,w_[k,0]-X0]=True
wet=T['fluid'][V].any(0); lg=np.char.endswith(n,'_log')&tree; trunk=np.zeros((Z,X),bool)
for z,x in np.argwhere(lg.any(0)): trunk[z,x]=abs(int(np.argmax(lg[:,z,x]))-1-g[z,x])<=3
# --- 1) 고른 45도 비탈 → 굵은 턱(높이 3~6), 위아래로 2~3칸만 움직임
rock=np.isin(top,RK)&M; gg=ND.gaussian_filter(np.where(rock,g,0).astype(float),1.2)/np.maximum(ND.gaussian_filter(rock.astype(float),1.2),1e-3); gy,gx=np.gradient(g.astype(float)); sl=np.hypot(gx,gy); stairs=(np.abs(gx)<=1.01)&(np.abs(gy)<=1.01)&(sl>.4); reg=ND.uniform_filter((stairs&rock).astype(float),9)
D=lambda m:ND.distance_transform_edt(~m); lock=(D(way)>2.5)&(D(foot)>2.5)&(D(trunk)>2.6)&(D(wet)>3); lock[:4]=lock[-4:]=False; lock[:,:4]=lock[:,-4:]=False
sel=rock&lock&(reg>.45+nz(6,1)*.10); sel=ND.binary_opening(sel,np.ones((3,3))); st=(4.6+nz(9,2)*1.1).clip(3.2,6.5); off=nz(8,3)*4+nz(2.6,4)*.9; u=(g+off)/st; fr=u-np.floor(u); prof=np.where(fr<.68,0,(fr-.68)/.32); nh=np.rint(st*(np.floor(u)+prof)-off+1.2).astype(int); nh=np.where(sel,np.clip(nh,g-3,g+3),g)
r1=nz((5,2.6,2.6),21,(H,Z,X)); r2=nz((2.4,2.2,2.2),22,(H,Z,X)); big=nz((3,9,9),23,(H,Z,X)); rk=np.full((H,Z,X),I('stone')); rk[r1+.8*big>1.15]=I('andesite'); rk[r1+.5*big<-1.2]=I('tuff'); rk[r2>1.6]=I('cobblestone'); rk[(Y+Y0<20)&(r2<-1.5)]=I('mossy_cobblestone')
up,dn=nh>g,nh<g; F=(Y>g)&(Y<=nh)&up[None]&~art&~tree; V[F]=rk[F]; cut=(Y>nh)&(Y<=g)&dn[None]&nat; V[cut]=AIR; near=(up|dn)[None]&(Y>nh)&T['plant'][V]&~art; V[near]=AIR; ex=(up|dn)[None]&(Y<=nh)&(Y>nh-5)&np.isin(names(V),SOIL); V[ex]=rk[ex]
print('고른 비탈 비율',round(float(((reg>.6)&rock).sum()/rock.sum()),3),'턱 만든 열',int((up|dn).sum()),round(time.time()-t0))
# --- 2) 넓은 재질 무늬: 비탈의 돌 한 덩어리를 안산암·응회암 큰 띠로 나눔
E=(T['air']|T['plant'])[V]; ed=ND.binary_dilation(E,iterations=1)&~E; mm=ed&(C|(M[None]&(Y>g-6)))&np.isin(names(V),['stone','andesite','tuff']); band=nz((2.2,11,11),31,(H,Z,X))+.35*r1; V[mm&(band>.95)]=I('andesite'); V[mm&(band<-1.05)]=I('tuff')
# --- 3) 남은 흙 옆면(1단 포함) → 바위: 바꾼 자리 둘레 6칸
soil=np.isin(names(V),SOIL); sd=np.zeros_like(E); sd[:,1:]|=E[:,:-1]; sd[:,:-1]|=E[:,1:]; sd[:,:,1:]|=E[:,:,:-1]; sd[:,:,:-1]|=E[:,:,1:]; ne=(D(M)<=1.5)&(D(way)>1.5); hull=D(foot)<46; c3=soil&sd&(ne&hull)[None]&(Y<=g+3)&(Y>g-12); V[c3]=rk[c3]
# --- 4) 바위 위 풀: 무리 진 곳만 이끼로 받치고 나머지는 걷음
nn=names(V); PL=['short_grass','fern','bush','tall_grass','large_fern','dandelion','poppy','azure_bluet','oxeye_daisy','cornflower','allium','lily_of_the_valley','firefly_bush','sweet_berry_bush','blue_orchid','pink_petals','wildflowers','spruce_sapling','oak_sapling','clover']; p=np.isin(nn,PL); bel=np.zeros_like(nn); bel[1:]=nn[:-1]; bad=p&~np.isin(bel,OK+PL)&M[None]; print('바위 위 풀',int(bad.sum()))
V2=V; s2=~((T['air']|T['plant'])[V]|T['tree'][V]); s2[-1]=False; g2=H-1-s2[::-1].argmax(0); drop=g2-ND.minimum_filter(g2,3); cl=nz(2.8,41)+.7*nz(8,42); q=np.argwhere(bad); mo=0; rm=0
for y,z,x in q:
    if cl[z,x]>.55 and drop[z,x]<=2 and nn[y-1,z,x] in RK and y-1==g2[z,x]: V[y-1,z,x]=I('moss_block'); mo+=1
    else:
        V[y,z,x]=AIR; rm+=1
        if y+1<H and nn[y+1,z,x] in PL: V[y+1,z,x]=AIR
# 턱 안쪽 이끼·풀 무리(밋밋함 덜기): 평평한 곳만
flat=(ND.maximum_filter(g2,3)-ND.minimum_filter(g2,3)<=1); tn=names(V[g2,ii,jj]); gr=M&flat&np.isin(tn,RK)&(cl>.95)&(D(way)>1.5)&(D(foot)>1.5); V[g2[gr],ii[gr],jj[gr]]=I('moss_block'); rn=np.random.default_rng(8); ab=V[(g2+1).clip(0,H-1),ii,jj]
for z,x in np.argwhere(gr&(ab==AIR)):
    r=rn.random()
    if r<.42: V[g2[z,x]+1,z,x]=I('fern' if r<.13 else 'bush' if r<.18 else 'short_grass')
    elif r<.55: V[g2[z,x]+1,z,x]=I('moss_carpet')
print('이끼로 받침',mo,'걷음',rm,'새 이끼 턱',int(gr.sum()))
# --- 5) 묻힌 밑동 두 그루
d=np.load('합_학원바위.npz',allow_pickle=True); K=np.asarray(ids(d['keys'])); c=d['c']-np.array(O)
for tx,tz in((1781,4938),(1768,4799)):
    k=(np.abs(c[:,0]+X0-tx)<=1)&(np.abs(c[:,2]+Z0-tz)<=1)&np.isin(d['b'],[i for i,s_ in enumerate(d['keys']) if s_.split('[')[0].split(':')[-1] in('air','short_grass','fern','cave_air')]); cc=c[k]; V[cc[:,1],cc[:,2],cc[:,0]]=AIR
    s3=~((T['air']|T['plant'])[V]|T['tree'][V])
    for z in range(tz-1-Z0,tz+2-Z0):
        for x in range(tx-1-X0,tx+2-X0): y=int(H-1-s3[::-1,z,x].argmax()); V[y,z,x]=I('podzol') if names(V[y:y+1,z,x])[0] in SOIL+RK else V[y,z,x]
V[:]=orphan(V,A); s26=~(T['air']|T['plant']|T['fluid'])[V]; lb,m=ND.label(s26,np.ones((3,3,3))); sz=np.bincount(lb.ravel()); sz[0]=0; fx=s26&(lb!=sz.argmax())&(V!=A)&~art; V[fx]=AIR
nn=names(V); p=np.isin(nn,PL); bel[1:]=nn[:-1]; bad=p&~np.isin(bel,OK+PL)&M[None]; V[bad]=AIR
# 외톨이 돌(다섯 면 빔)
E=(T['air']|T['plant'])[V]; cnt=np.zeros(E.shape,np.int8); cnt[1:]+=E[:-1]; cnt[:-1]+=E[1:]; cnt[:,1:]+=E[:,:-1]; cnt[:,:-1]+=E[:,1:]; cnt[:,:,1:]+=E[:,:,:-1]; cnt[:,:,:-1]+=E[:,:,1:]; lone=(cnt>=5)&np.isin(nn,RK[:-1])&M[None]&(C|(V!=A)); l2=np.zeros_like(lone); l2[1:]=lone[:-1]; V[l2&T['plant'][V]]=AIR; V[lone]=AIR
W_=A; art0=~((T['air']|T['plant']|T['tree']|T['fluid'])[A]|np.isin(names(A),SOIL+RK+['diorite','gravel','deepslate','calcite'])); 
kp=(art0&~np.char.endswith(names(A),'_ore'))|T['tree'][A]; w_=kp&(V!=A); print('되돌린 건물·나무',collections.Counter(names(A)[w_].tolist())); V[w_]=A[w_]
nn=names(V); p=np.isin(nn,PL); bel[1:]=nn[:-1]; art0&=~np.char.endswith(names(A),'_ore'); print('남은 바위 위 풀',int((p&~np.isin(bel,OK+PL)&M[None]).sum()),'외톨이 돌 지움',int(lone.sum()),'건물 바뀜',int((art0&(V!=A)).sum()),'물 바뀜',int((T['fluid'][A]&(V!=A)).sum()),'나무 바뀜',int((T['tree'][A]&(V!=A)).sum()),'물 옆 새 빈칸',int(((T['air']|T['plant'])[V]&~(T['air']|T['plant'])[A]&ND.binary_dilation(T['fluid'][V],iterations=1)).sum()),round(time.time()-t0)); s26=~(T['air']|T['plant']|T['fluid'])[V]; lb,m=ND.label(s26,np.ones((3,3,3))); sz=np.bincount(lb.ravel()); sz[0]=0; a26=~(T['air']|T['plant']|T['fluid'])[A]; la,_=ND.label(a26,np.ones((3,3,3))); sa=np.bincount(la.ravel()); sa[0]=0; nf=s26&(lb!=sz.argmax())&~(a26&(la!=sa.argmax())); print('새로 뜬 칸',int(nf.sum()),[(names(V[tuple(q_)][None])[0],int(q_[2]+X0),int(q_[0]+Y0),int(q_[1]+Z0)) for q_ in np.argwhere(nf)][:6]); sp=ND.binary_dilation(nf&art0,np.ones((3,3,3)))&~(T['air']|T['plant'])[A]&(V!=A); V[sp]=A[sp]; V[nf&~art0&~T['tree'][A]&~sp]=AIR; s26=~(T['air']|T['plant']|T['fluid'])[V]; lb,m=ND.label(s26,np.ones((3,3,3))); sz=np.bincount(lb.ravel()); sz[0]=0; print('되살린 받침',int(sp.sum()),'다시 잰 새로 뜬 칸',int((s26&(lb!=sz.argmax())&~(a26&(la!=sa.argmax()))).sum())); lst('합_고침학원',A,V,O)
