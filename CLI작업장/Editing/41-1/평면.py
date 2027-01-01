"""41-1 큰 강 + 못 둘: 평면(2차원) 설계. 새 땅 높이 G, 수면 WL, 바닥 깊이. _평면.npz. 정본은 읽지도 쓰지도 않음(_땅.npz 사용)"""
import numpy as np, json, collections
from scipy import ndimage as ND
from scipy.spatial import cKDTree
from scipy.interpolate import PchipInterpolator, splprep, splev
from PIL import Image,ImageDraw
X0,Z0=2400,2500; q=np.load('_땅2.npz'); g=q['g'].astype(int); n=q['n']; built=q['built'].copy(); wold=q['w']; H,W=g.shape; zz,xx=np.mgrid[0:H,0:W]; zz=zz+Z0; xx=xx+X0
FENCE=np.char.endswith(n,'_fence'); ROCK=np.isin(n,['cobblestone','mossy_cobblestone','smooth_basalt','dripstone_block']); farm=(xx>3226)&(xx<3470)&(zz>2760)&(zz<3000)
tree=FENCE&(ND.uniform_filter(built.astype(np.float32),15)<.12); built&=~tree; built&=~(ROCK&(zz>3530)&(zz<3610)&(xx<2900))
# 땅에 섞인 자연 재질 조각(이끼 조약돌·흙길 몇 칸)은 지은 것으로 보지 않음. 큰 것 가까이는 그대로(독립 검토 3번)
_l,_k=ND.label(ND.binary_dilation(built,np.ones((3,3)),iterations=1),np.ones((3,3))); _l=np.where(built,_l,0); _n=np.bincount(_l.ravel(),minlength=_k+1); _o=np.bincount(_l[built&~np.isin(n,['dirt_path','mossy_cobblestone','cobblestone','smooth_basalt','dripstone_block'])],minlength=_k+1); _s=(_n<=16)&(_o==0); _s[0]=False
small=_s[_l]&(ND.distance_transform_edt(~(built&~_s[_l]))>7); print('자연 조각으로 본 덩이',len(np.unique(_l[small])),'칸',int(small.sum())); built&=~small
def n2(s,seed): a=ND.gaussian_filter(np.random.default_rng(seed).standard_normal((H,W)),s); return a/a.std()
gs=ND.gaussian_filter(ND.median_filter(g,7).astype(float),2)
# x, z, 물 반폭, 수면
P=[(3221,2973,2.4,90),(3207,2962,3.0,90),(3194,2958,3.0,88),(3180,2948,3.4,88),(3163,2947,4.0,86),(3146,2938,5,86),(3126,2941,8,84),(3100,2941,13,84),(3080,2962,12,84),(3062,2990,10,84),(3040,3020,9,84),(3006,3030,9.5,84),(2978,3010,10.5,84),(2944,3004,9.5,84),(2918,3030,9,84),(2900,3064,10.5,84),(2866,3076,13,84),(2836,3092,11.5,84),(2828,3126,9,84),(2810,3158,9,84),(2774,3168,10.5,84),(2742,3186,12.5,84),(2736,3222,15,84),(2760,3254,12.5,84),(2758,3288,10,84),(2724,3299,9,84),(2692,3314,9,84),(2686,3348,10,84),(2702,3378,9.5,84),(2690,3408,11,84),(2672,3436,15,84),(2690,3466,14,84),(2726,3470,11,84),(2756,3490,10,84),(2758,3522,10,84),(2734,3544,8.5,84),(2726,3569,8,84)]
LOW=[(2727,3571,8,8),(2727,3582,11.5,8),(2726,3594,7.5,4),(2720,3602,7,0),(2713,3613,7,-4),(2716,3630,8,-7),(2740,3645,9,-7),(2760,3668,9,-7),(2748,3696,10.5,-7),(2728,3718,9.5,-7),(2738,3744,9,-10),(2760,3766,10,-13),(2766,3790,14,-18),(2764,3816,22,-18)]
def curve(P):
    P=np.array(P,float); (tck,u)=splprep(P[:,:2].T,s=len(P)*.8,k=3); t=np.linspace(0,1,6000); c=np.array(splev(t,tck)).T; q_=np.r_[0,np.cumsum(np.hypot(*np.diff(c,axis=0).T))]; s=np.arange(0,q_[-1],.5); c=np.c_[np.interp(s,q_,c[:,0]),np.interp(s,q_,c[:,1])]; su=np.interp(u,t,q_); hw=PchipInterpolator(su,P[:,2])(s); k=np.argmin(np.abs(s[:,None]-(su[:-1]+su[1:])[None]/2),0) if 0 else None; lv=P[np.clip(np.searchsorted(su,s+6,side='right')-1,0,len(P)-1),3]; return np.c_[c,hw,lv],s
Cu,su=curve(P); Cl,sl=curve(LOW); C=np.r_[Cu,Cl]; up=np.r_[np.ones(len(Cu),bool),np.zeros(len(Cl),bool)]; print('길이 위',round(su[-1]),'아래',round(sl[-1]))
T=np.zeros((len(C),2)); T[:len(Cu)]=np.gradient(Cu[:,:2],axis=0); T[len(Cu):]=np.gradient(Cl[:,:2],axis=0); T=ND.gaussian_filter1d(T,6,axis=0); T/=np.hypot(*T.T)[:,None]; an=np.unwrap(np.arctan2(T[:,1],T[:,0])); kv=ND.gaussian_filter1d(np.gradient(an),30)/.5
# 벼랑 아래 수면: 땅을 따라 두세 칸씩 여러 번 내려감(독립 검토 4번)
ST=[(0,8),(18,6),(25,3),(32,1),(39,-2),(46,-4),(54,-7),(213,-9),(228,-11),(241,-13),(254,-15),(268,-18)]; _a=np.array(ST); C[len(Cu):,3]=_a[np.searchsorted(_a[:,0],sl,side='right')-1,1]
d,i=cKDTree(C[:,:2]).query(np.c_[xx.ravel(),zz.ravel()],distance_upper_bound=150); i=np.minimum(i,len(C)-1).reshape(H,W); d=np.minimum(d.reshape(H,W),150)
side=np.sign((xx-C[i,0])*T[i,1]-(zz-C[i,1])*T[i,0]); inner=ND.gaussian_filter(side*-kv[i]*25,3); inner=np.clip(inner,-1,1)      # >0 굽이 안쪽, <0 바깥쪽
hw=C[i,2]; _j=np.round(2*np.where(up[i],.9,1.0)*(1.7*n2(2.4,81)+1.1*n2(6,82))).astype(int); _j=np.where(up[i],np.clip(i+_j,0,len(Cu)-1),np.clip(i+_j,len(Cu),len(C)-1)); LV=C[_j,3].astype(int); upz=up[i]
sd=d-hw-np.clip(hw/8,.35,1.1)*(1.25*n2(6,1)+1.0*n2(2.4,2)); water=(sd<=0)&(d<150)
near=d<62; bas=ND.label((gs<=84.3)&(np.hypot(xx-3098,zz-2946)<75))[0]; bas=bas==bas[2946-Z0,3100-X0]; bas&=ND.gaussian_filter((gs<=84.3).astype(float),3)>.5; water|=bas&(LV==84)&upz
zb=3569+np.round(1.3*np.sin(xx/2.9)+1.1*np.sin(xx/1.7+1)+.6).astype(int); zig=np.round(1.5*np.sin(xx/2.3)).astype(int); fall=(xx<2800)&(zz>3540)&(zz<3600); upz=np.where(fall,zz<=zb,upz); LV=np.where(fall&upz,84,np.where(fall&(zz<3592),np.where(upz,84,8),LV)); 
isl=np.zeros_like(water)
for x,z,a,b in ((3104,2934,7,4.5),(2670,3441,7,4.5),(2737,3221,6.5,4.2)): isl|=((xx-x)/a)**2+((zz-z)/b)**2+.35*n2(2.5,int(x))<1
_wl=np.where(water,LV,999); _lp=water&(ND.minimum_filter(_wl,5)<LV); lipr=_lp&(n2(1.5,83)>.95)&~up[i]
_fx=np.zeros_like(water)
for a_,b_,c_ in ((2721,2722,3),(2728,2730,4),(2734,2734,2)): _fx|=(xx>=a_)&(xx<=b_)&(zz>zb-c_)
lipr|=_fx&water&fall&(zz<=zb); isl|=lipr
water&=~isl; water=ND.binary_opening(water,np.ones((3,3))); l,k=ND.label(water); print('물 덩이',k,np.sort(np.bincount(l.ravel())[1:])[::-1][:8])
_s=ND.label(~water,np.ones((3,3)))[0]; _n=np.bincount(_s.ravel()); lipr|=~water&(_n[_s]<=14)&ND.binary_dilation(lipr,np.ones((3,3)),iterations=2); lipr|=~water&ND.binary_dilation(lipr,np.ones((3,3)))&ND.binary_dilation(water,np.ones((3,3)))&~up[i]; lipr|=~water&~up[i]&(near)&((_n[_s]<=14)|(ND.binary_dilation(_lp&~up[i],np.ones((3,3)),iterations=2)&ND.binary_dilation(water,np.ones((3,3)),iterations=2)))
# 지킬 자리
J=[]
def walk(o):
    if isinstance(o,(list,tuple)):
        if len(o)>=3 and all(isinstance(a,(int,float)) and not isinstance(a,bool) for a in o[:3]) and X0<o[0]<X0+W and Z0<o[2]<Z0+H: J.append((o[0],o[2]))
        else: [walk(a) for a in o]
    elif isinstance(o,dict): [walk(a) for a in o.values()]
for f in ('../40-1/자리.json','../37-1/자리39.json','../37-1/방랑자자리.json','../37-1/새자리.json','../39-0/길목_자리.json','../39-0/앞마당_자리.json','../39-0/길목.json'): walk(json.load(open(f,encoding='utf8')))
J=np.unique(np.round(J,1),axis=0); dj=cKDTree(J).query(np.c_[xx.ravel(),zz.ravel()])[0].reshape(H,W)
# 못 둘(작게)
ponds=[]
for nm_,x,z,a,b,rot,seed in (('남쪽 못',3176,3499,29,17,.1,71),('동쪽 못',3657,3229,27,19,-.5,72)):
    u=(xx-x)*np.cos(rot)+(zz-z)*np.sin(rot); v=-(xx-x)*np.sin(rot)+(zz-z)*np.cos(rot); r=np.hypot(u/a,v/b); th=np.arctan2(v,u); m=r+.13*np.sin(2*th+seed)+.17*np.sin(3*th+seed*2)+.08*np.sin(5*th+seed)+.09*n2(4,seed)<1; m=ND.binary_opening(m,np.ones((3,3))); ring=ND.binary_dilation(m,iterations=7)&~m; L=int(np.percentile(gs[ring],12)); m&=(ND.distance_transform_edt(~built)>10); ponds.append((nm_,x,z,m,L)); print(nm_,'수면',L,'칸',int(m.sum()),'둘레 높이',np.percentile(gs[ring],[0,10,50,90,100]).round(1),'지은 것 거리',round(float(ND.distance_transform_edt(~built)[m].min()),1),'사람·곰 거리',round(float(dj[m].min()),1))
pm=np.zeros_like(water)
for _,_,_,m,L in ponds: pm|=m; mm=ND.binary_dilation(m,iterations=45); LV=np.where(mm&~near,L,LV)
wat=water|pm; Do,ix=ND.distance_transform_edt(~wat,return_indices=True); Din=ND.distance_transform_edt(wat); Lw=LV[ix[0],ix[1]]; inn=np.where(pm[ix[0],ix[1]],.45+.3*n2(14,9),inner+.25*n2(18,10))
# 새 땅: 안쪽 굽이는 완만한 물가, 바깥은 가파른 벼랑
shelf=np.clip(2.6+4.2*inn+1.2*n2(7,11),.6,9); slope=np.clip(.52-.34*inn+.10*n2(12,12),.2,1.15); e=np.maximum(0,Do-shelf); slope=np.where(pm[ix[0],ix[1]],slope*(1+.35*n2(9,86)).clip(.5,1.7),slope); rise=slope*e+.012*slope*e**2+.55*n2(3.5,13)*np.clip(e/4,0,1); G=Lw+np.maximum(0,rise)
lowz=~upz&~pm[ix[0],ix[1]]&near; G=np.where(lowz&(zz<3600),np.where(zz<3588,Lw+2.6*np.maximum(0,Do-1.5)+.8*n2(3,14),G),G)
G=np.where(lipr,LV+(n2(1.2,84)>.2),G); lim=np.where(pm[ix[0],ix[1]],30,58); G=np.where(Do<lim,G,999); cutg=np.minimum(g,np.round(G)); lev=Lw-np.round(.45*np.maximum(0,Do-4+1.2*n2(4,15))); G2=np.where((Do<22)&(wold==-999)&(g<lev)&(lev-g<=6)&~(upz&(zz>3556)&(xx<2800)),lev,cutg).astype(int); G2=np.where(wat,g,G2)
_kb=ND.binary_dilation(built,np.ones((3,3)),iterations=2)|farm; _dk,_ik=ND.distance_transform_edt(~_kb,return_indices=True); _gk=np.round(g[_ik[0],_ik[1]]-.62*_dk-.5*n2(3,85)).astype(int); G2=np.where(~wat&(_dk<16),np.maximum(G2,np.minimum(g,_gk)),G2)   # 지은 것 둘레는 비탈로(3·5번)
mx=ND.maximum_filter(np.where(wat,Lw,-99),3); rim=~wat&(G2<mx); print('둑 높인 열',int(rim.sum()),'원래 땅보다 높게',int((mx-g)[rim].max())); G2=np.where(rim,mx,G2)
dep=np.clip(np.round(1.3+.42*Din+.35*n2(4,16)),1,5).astype(int); dep=np.where((hw<5)&~pm&near&upz,np.clip(dep,1,2),dep)
ford=np.zeros_like(wat)
for x,z,r in ((3018,3030,11),(2687,3340,11),(2731,3731,9)): ford|=np.hypot(xx-x,zz-z)<r
dep=np.where(ford&wat,1,dep); lip=upz&(zz>3565)&(xx<2800); dep=np.where(lip&wat,1,dep)
keep0=(wold>-999)&(zz>3740)&~wat; keep=keep0|ND.binary_dilation(built,np.ones((3,3)),iterations=2)|(dj<3.5)|farm; ch=(wat|(G2!=g)); ch&=(Do<lim); ch&=~((wold>-999)&(zz>3700))
print('지킬 것과 겹치는 열',int((ch&keep).sum()),'물과 겹침',int((wat&keep).sum())); hb=ND.label(ch&keep)[0]; print([(s[1].start+X0,s[1].stop+X0,s[0].start+Z0,s[0].stop+Z0,int((hb[s]==a).sum()),collections.Counter(n[s][(hb[s]==a)].tolist()).most_common(2)) for a,s in enumerate(ND.find_objects(hb),1) if (hb[s]==a).sum()>12])
ch|=lipr&~wat&((G2>g)|(g-LV<=2)); ch&=~keep; cz=ch&~wat&(G2<g); print('깎는 열',int(cz.sum()),'평균',round(float((g-G2)[cz].mean()),1),'최대',int((g-G2)[cz].max()),'돋운 열',int((ch&(G2>g)).sum()),int((G2-g)[ch].max()),'| 물 칸',int((wat&ch).sum()),'강',int((water&ch).sum()),'깎는 부피',int((g-np.where(wat,Lw-dep,G2))[ch].clip(0).sum()))
if __name__=='__main__':
    np.savez_compressed('_평면.npz',g=g,G=np.where(ch,G2,g),wat=wat&ch,LV=Lw,dep=dep,ch=ch,water=water&ch,pm=pm&ch,ford=ford,inn=inn,Do=Do,Din=Din,upz=upz,keep=keep,lip=lip,d=d,C=C,isl=isl,lipr=lipr&ch,hw=hw,tree=tree,J=J); 
    F=np.where(ch&~wat,G2,g).astype(float); gy,gx=np.gradient(F); sh=np.clip(1-.11*(gx+gy),.4,1.45)[...,None]; c=np.stack([95+F*.75,140+F*.42,85+F*.4],-1)*sh; c[(wold>-999)]=(45,110,210); c[wat&ch]=(30,150,235); c[wat&ch&(dep>=4)]=(20,105,200); c[ford&wat]=(120,190,225); c[built]=(150,100,70); c[tree]=(40,90,40)
    I=Image.fromarray(np.clip(c,0,255).astype(np.uint8)); D=ImageDraw.Draw(I)
    for x in range(X0,X0+W,100): D.line([(x-X0,0),(x-X0,H)],fill=(230,230,230) if x%500==0 else (150,170,150)); D.text((x-X0+2,2),str(x),fill=(255,255,0))
    for z in range(Z0,Z0+H,100): D.line([(0,z-Z0),(W,z-Z0)],fill=(150,170,150)); D.text((2,z-Z0+2),str(z),fill=(255,255,0))
    I.save('../../Preview/41-1/평면.png'); I.crop((200,380,900,1330)).resize((1400,1900),0).save('../../Preview/41-1/평면_강.png')
