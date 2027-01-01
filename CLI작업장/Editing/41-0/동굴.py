"""41-0 분수 ↔ 길드회관 언덕 밑 ↔ 호수 물길 동굴. 메모리에서만 짜고 합_물길동굴.npz 로 남김(정본은 읽기만)"""
from 공 import *
from scipy.spatial import cKDTree
from scipy.interpolate import PchipInterpolator
B=(3040,3420,3080,3340,40,175); O=(B[0],B[4],B[2]); V=rdw(*B); N=V.copy(); H,Z,X=V.shape; W=89-O[1]   # W=수면 칸
g0=hmap(V,O)-O[1]; nm=names(V); st=collections.Counter()
def S(n,**p):
    c=[k for k in [io.REG.get(n,**p)]]; return c[0]
zz,xx=np.mgrid[0:Z,0:X]; zz=zz+O[2]; xx=xx+O[0]
def n2(s,seed): a=ND.gaussian_filter(np.random.default_rng(seed).standard_normal((Z,X)),s); return a/a.std()
def n3(s,seed): a=ND.gaussian_filter(np.random.default_rng(seed).standard_normal((H,Z,X)).astype(np.float32),s); return a/a.std()
#        x    z    물 반폭  천장높이(0=하늘 트임)
P=np.array([(3141,3219,2.2,0),(3150,3219,2.4,0),(3158,3218,2.6,0),(3168,3216,7.6,0),(3176,3212,4.8,9),(3183,3208,3.6,8),(3191,3201,3.4,7),(3199,3194,4.0,8),(3208,3189,4.6,9),(3219,3187,6.5,11),(3229,3186,7.5,12),(3240,3188,6.0,10),(3250,3191,3.8,8),(3258,3189,3.4,7),(3266,3185,4.0,8),(3274,3184,4.8,8),(3283,3188,6.5,0),(3293,3188,7.4,0),(3303,3184.6,4.8,0),(3311,3180,3.8,0),(3319,3176,4.2,0)],float)
q=np.r_[0,np.cumsum(np.hypot(*np.diff(P[:,:2],axis=0).T))]; s_=np.arange(0,q[-1],.25); C=PchipInterpolator(q,P)(s_); L_=q[-1]
mo,mi=3174.,3276.                                   # 서쪽·동쪽 굴 어귀 x
t=np.gradient(C[:,:2],axis=0); t/=np.hypot(*t.T)[:,None]
d,i=cKDTree(C[:,:2]).query(np.c_[xx.ravel(),zz.ravel()]); d=d.reshape(Z,X); i=i.reshape(Z,X)
dx=xx-C[i,0]; dz=zz-C[i,1]; side=dx*t[i,1]-dz*t[i,0]              # >0 = 북쪽
cx=C[i,0]; hw=C[i,2]; ca=np.maximum(C[i,3],7); plaza=cx<3160
rough=np.where(plaza,0,np.clip((cx-3160)/6,0,1)*1.0); sd=d-hw-rough*(.9*n2(3.2,1)+.35*n2(1.3,2))      # <=0 물
sd=sd+np.where((side<0)&(C[i,0]>3208)&(C[i,0]<3250),1.5*np.sin((xx-3208)/3.1)*np.clip((xx-3208)/6,0,1)*np.clip((3250-xx)/6,0,1)*(1+.4*n2(4,22)),0)
water=(sd<=0)&(xx>=3142); water|=(xx==3141)&(np.abs(zz-3219)<=1); tun=(cx>=mo)&(cx<=mi); openw=water&~tun
nside=side>0; lw=np.where(nside,3.4+.6*n2(4,3),.5+1.0*n2(4,4)); lw=np.where(nside,np.maximum(lw,2.6),np.clip(lw,0,2.6)); lw=np.where(plaza,1.2,lw)
pl=np.array([(3151.5,3214.5),(3157,3214.3),(3161.3,3213.6),(3162.8,3211.6),(3163.6,3208.8),(3166,3206.5)]); ps=np.concatenate([np.linspace(a,b,24) for a,b in zip(pl,pl[1:])]); PT=(cKDTree(ps).query(np.c_[xx.ravel(),zz.ravel()])[0].reshape(Z,X)<=1.75); water&=~PT   # 광장 → 서쪽 못 물가 길
bank=(sd>0)&(sd<=lw)&(d<30)&(xx>=3142)&~water
KP=(np.hypot(xx-3312,zz-3172)<=3.6)|(np.hypot(xx-3310,zz-3168)<=3); water&=~KP; bank&=~KP   # 40-1 여덟째 곰돌이(우비곰) 자리
# --- 지킬 것
w=np.load('_우물굴.npy'); keepw=ND.binary_dilation(w,np.ones((3,3,3)),iterations=4)
art=np.array([bool(re_) for re_ in [0]*0]) if 0 else None
# --- 1) 굴 공기(타원 단면 + 3차원 거칠기)
cen=np.where(nside,1,-1)*d-1.4; half=hw+2.6; u=np.abs(cen)/half; y=np.arange(H)[:,None,None]-W-.5; R=n3(2.2,5)*.11+n3(5,6)*.07
cave=(u[None]+R)**2+(np.maximum(y,0)/ca[None])**2<1; cave&=(y>0)&tun[None]
cave|=(tun&(water|bank))[None]&(y>0)&(y<4)            # 물가 길 머리 위 3칸은 늘 빔
cave[:,~tun]=False
# --- 2) 어귀 밖 트인 자리 깎기: 새 땅 높이 G
Do=ND.distance_transform_edt(~((water|bank)&~tun)); west=cx<3200
sl=np.where(west,1.35,.62)*(1+.18*n2(5,7)); G=W+np.maximum(0,sl*Do+.07*Do**2-.4+.7*n2(2.5,8)*(Do>1.5))
dp=np.where(west,cx-mo,mi-cx); roof=W+ca+3.2+1.7*np.maximum(dp,0)+.8*n2(2,9); tz=tun&(u<1.7); G=np.where(tz,np.maximum(G,roof),G)
G=np.where(plaza&(xx<3160),999,G); G=np.round(np.minimum(G,g0)).astype(int); near=(Do<20)&(cx>3160); cave&=(yi_:=np.arange(H)[:,None,None])<=np.maximum(G-4,W+3)[None]
art_=~(TT['air']|TT['plant']|TT['tree']|TT['fluid'])[V]; NATN=['stone','andesite','diorite','granite','tuff','dirt','grass_block','coarse_dirt','gravel','moss_block','rooted_dirt','cobblestone','mossy_cobblestone','podzol','clay','sand','deepslate','calcite','dripstone_block']+['coal_ore','iron_ore','copper_ore','gold_ore','redstone_ore','lapis_ore','emerald_ore','diamond_ore']
nat=np.isin(nm,NATN); col=lambda m:m.any(0)
built=art_&~nat; bcol=ND.binary_dilation(built.any(0)&~plaza,np.ones((3,3)),iterations=1)   # 지은 것 둘레 1칸은 깎지 않음
yi_0=np.arange(H)[:,None,None]; P1=(xx>=3150)&(xx<=3162)&(zz>=3206)&(zz<=3216)&~water&~bcol; bt=(built&(yi_0>W)&(yi_0<W+30)).any(0)&(xx<3166)&(zz<3216); P1=P1&~ND.binary_dilation(bt,np.ones((3,3))); P1|=PT&~bt; G=np.where(P1,np.minimum(g0,W+np.clip(np.round((3213.6-zz)*.8+.5*n2(1.8,23)),0,20)),G).astype(int); G=np.where(PT&~bt,np.minimum(G,W),G); cut=(near|P1)&(G<g0)&~bcol&~KP; yi=np.arange(H)[:,None,None]
digA=cut[None]&(yi>G[None])&(yi<=g0[None]+40)         # 깎아 낼 칸(위의 풀 포함)
print('깎는 열',int(cut.sum()),'지은 것에 막힌 열',int((near&(G<g0)&bcol).sum()))
# --- 3) 물 바닥
dep=np.clip(np.round(1.6+.55*(-sd)+.3*n2(3,10)),2,5); dep=np.where(plaza,2,dep); dep=np.where(xx>=3312,np.clip(dep,2,3),dep).astype(int)
pond=(TT['water'][V]).any(0)&(V.shape[0]>0)&TT['water'][V[W]]
wat=(water&~pond)[None]&(yi<=W)&(yi>W-dep[None])
air=(cave|digA|((water&~tun)[None]&(yi>W)&(yi<=g0[None]+40)))&~wat
if plaza.any(): air[:, :, :]&=~((plaza&~water&~P1)[None])
bad=(air|wat)&keepw; qb=np.argwhere(bad); print('우물 동굴 4칸 안에 닿는 칸',int(bad.sum()),(qb.min(0)+[O[1],O[2],O[0]],qb.max(0)+[O[1],O[2],O[0]]) if len(qb) else '','깎기',int((digA&keepw).sum()),'굴',int((cave&keepw).sum()),'물',int((wat&keepw).sum()))
assert bad.sum()==0
hx=ND.label((near&(G<g0)&bcol))[0]; print('막힌 곳',[(int(np.bincount(hx.ravel())[i_+1]),sl_[1].start+O[0],sl_[1].stop+O[0],sl_[0].start+O[2],sl_[0].stop+O[2]) for i_,sl_ in enumerate(ND.find_objects(hx))][:14])
hit=(air|wat)&built&~plaza[None]; print('지은 것과 겹침(광장 밖)',int(hit.sum()),collections.Counter(nm[hit].tolist()).most_common(6))
tr=(air|wat)&TT['tree'][V]; print('나무와 겹침',int(tr.sum()),sorted({(int(a)+O[0],int(b)+O[2]) for _,b,a in np.argwhere(tr)})[:8])
N[air&~TT['air'][V]]=AIR; N[wat]=S('water',level='0')
# --- 4) 거죽 재질
solid=lambda A:~(TT['air']|TT['plant']|TT['fluid']|TT['tree'])[A]
ch=air|wat; shell=ND.binary_dilation(ch,np.ones((3,3,3)))&~ch&solid(V)&(nat|(plaza[None]&(yi<=W)))
m=n3(3.5,11); rock=np.full(V.shape,S('stone'),np.int32); rock[m>1.0]=S('andesite'); rock[m<-1.15]=S('tuff')
Gn=np.where(cut,G,g0); inside=ND.binary_dilation(cave|(wat&tun[None]),np.ones((3,3,3)))
dirtish=np.isin(nm,['dirt','grass_block','coarse_dirt','gravel','sand','rooted_dirt','clay']); q=shell&inside&dirtish&(yi<Gn[None]-1); N[q]=rock[q]
wetb=ND.binary_dilation(wat,ND.generate_binary_structure(3,1))&~ch&solid(V)&(yi<W)&~plaza[None]; N[wetb]=S('gravel')
under=np.zeros_like(wetb); under[:-1]=wetb[1:]; q=under&~solid(N)&~ch; N[q]=S('stone')
SB,MSB,CSB=S('stone_bricks'),S('mossy_stone_bricks'),S('cobblestone')
# 광장 수로 벽·바닥·턱
pc=water&plaza; edge=ND.binary_dilation(pc,np.ones((3,3)))&~water&(xx>=3142)&(xx<3161)&~TT['water'][V[W]]
bm=n2(1.6,12)[None]; br=np.where(bm>1.0,MSB,SB); br=np.broadcast_to(br,V.shape)
q=(edge[None]&(yi<=W)&(yi>=W-2))|(pc[None]&(yi==W-2)); N[q]=br[q]; N[edge[None]&(yi>W)&(yi<=W+4)&~TT['air'][V]&(TT['plant']|TT['tree'])[V]]=AIR
# 물가 길: 굴 안 돌·이끼 낀 자갈, 밖은 잔디
fl=(bank&~plaza); k=n2(2.6,13)
for z_,x_ in np.argwhere(fl&(tun|cut|(g0==W))):
    if not ch[W+1,z_,x_] and tun[z_,x_]: continue
    if bcol[z_,x_]: continue
    if not solid(V[W:W+1,z_,x_])[0]: N[W,z_,x_]=S('stone')
    N[W,z_,x_]=(S('moss_block') if k[z_,x_]>.75 else S('mossy_cobblestone') if k[z_,x_]<-1.1 else S('stone')) if tun[z_,x_] else S('grass_block',snowy='false')
    for a in (1,2): N[W-a,z_,x_]=S('stone') if tun[z_,x_] else S('dirt')
# 깎인 땅 거죽: 완만하면 잔디+흙 3, 가파르면 바위
gy,gx=np.gradient(ND.gaussian_filter(Gn.astype(float),.8)); sp=np.hypot(gx,gy); steep=(sp+.16*n2(2,14))>1.0
for z_,x_ in np.argwhere(cut&~((water|bank)&~tun)):
    h=G[z_,x_]; 
    if not solid(N[h:h+1,z_,x_])[0]: continue
    if steep[z_,x_]:
        for a in range(3):
            if solid(N[h-a:h-a+1,z_,x_])[0]: N[h-a,z_,x_]=rock[h-a,z_,x_]
    else:
        N[h,z_,x_]=S('grass_block',snowy='false')
        for a in (1,2,3):
            if solid(N[h-a:h-a+1,z_,x_])[0]: N[h-a,z_,x_]=S('dirt')
bur=TT['plant'][V]&~ch&(yi<Gn[None])&ND.binary_dilation(ch,np.ones((3,3,3)),iterations=2)&nat.any(0)[None]; up=np.roll(dirtish,-1,0); N[bur]=np.where(up,S('dirt'),rock)[bur]; print('묻힌 꽃 메움',int(bur.sum()))
st['깎은 칸']=int((air&solid(V)).sum()); st['물 칸']=int(wat.sum()); st['물 표면']=int(wat[W].sum())
np.savez('_판.npz',water=water,bank=bank,tun=tun,sd=sd,side=side,cut=cut,G=Gn,cave=cave,plaza=plaza,pond=pond,cx=cx); np.save('_N0.npy',N); print(dict(st),'길이',round(L_))
import pickle; pickle.dump((io.REG.keys),open('_N0_이름.pkl','wb'))
if __name__=='__main__':
    topmap(N[:,95:175,90:290],(3130,40,3175),'설계_위.png',7,20); topmap(V[:,95:175,90:290],(3130,40,3175),'지금_위.png',7,20)
    cutv=N[:W+3,80:175,90:290].copy(); topmap(cutv,(3130,40,3160),'설계_속.png',7,20)
