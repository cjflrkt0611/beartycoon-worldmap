"""31-0 잎새가 속삭이는 곳: 고목에 엮인 밀집 마을(시안, 정본 쓰기 0) → 안_잎새.npz
뿌리 골목집(다닥다닥, 뿌리·나무가 집을 뚫음) + 뿌리 마루 오름길 + 줄기 감는 층층집 + 그늘천·노점"""
import sys,time,json; sys.path[:0]=['../28-0','../26-0']; from 짓기 import *; from 마무리도구 import *; t0=time.time()
d=np.load('숲_깨끗.npz'); o=[int(q) for q in d['o']]; X0,X1,Z0,Z1,Y0=820,1260,2660,3080,-30; V_=ids(d['keys'])[d['v'][:,Z0-o[2]:Z1-o[2],X0-o[0]:X1-o[0]]]; O=(X0,Y0,Z0); A=V_.copy()
KP=np.unpackbits(np.load('고목.npy'))[:200*420*440].reshape(200,420,440).astype(bool); N0=Nm(A); WD=N0.end(('_log','_wood'))&~KP; r=np.random.default_rng(310)
class Bp(Bd):
    P=None; force=False
    def s(s,x,y,z,n,**p):
        i,j,k=int(y)-s.O[1],int(z)-s.O[2],int(x)-s.O[0]
        if 0<=i<s.V.shape[0] and 0<=j<s.V.shape[1] and 0<=k<s.V.shape[2] and (s.force or not s.P[i,j,k]): s.V[i,j,k]=s.id(n,**p)
B=Bp(A,O); B.P=KP|WD; V=B.V; G=B.gnd(); G0=G.copy(); Zn,Xn=G.shape; gi=lambda x,z:int(G[int(z)-Z0,int(x)-X0]); BE=[]
# ───── 0. 밑동에서 넘어가는 아치 뿌리(집보다 먼저, 집이 둘레에 앉음)
KP0=KP.copy(); yy_,zz_,xx_=np.ogrid[:V.shape[0],:Zn,:Xn]; AR_=np.zeros_like(KP); wdid=B.id('dark_oak_wood',axis='y')
for (a,b,ya),(c,e),top,rr in(((1042,2888,7),(1008,2936),17,2.7),((1046,2884,6),(1068,2934),13,2.4),((1004,2889,6),(1012,2952),14,2.3),((1030,2842,8),(1012,2788),16,2.6),((1040,2846,7),(1064,2792),14,2.3),((998,2858,8),(950,2896),15,2.4)):
    L_=np.hypot(c-a,e-b); n=int(L_*2.2); w1,w2=r.uniform(3,5)*r.choice([-1,1]),r.uniform(1,2.4); ye=G[e-Z0,c-X0]-4
    for t in np.linspace(0,1,n):
        k=np.sin(t*np.pi*1.25)*w1+np.sin(t*9)*w2*t; x=a+(c-a)*t-(e-b)/L_*k; z=b+(e-b)*t+(c-a)/L_*k; y=ya+(ye-ya)*t**1.7+(top-ya*.6)*np.sin(np.pi*min(1,t*1.04))**.9*.72*(1-t*.35)+np.sin(t*13+w1)*.7; q=rr*(1-.55*t)+.45*np.sin(t*21+w2)*.5
        i0,i1,j0,j1,k0,k1=int(y-Y0-4),int(y-Y0+5),int(z-Z0-4),int(z-Z0+5),int(x-X0-4),int(x-X0+5); s_=np.s_[i0:i1,j0:j1,k0:k1]; Yg,Zg,Xg=np.mgrid[i0+Y0:i1+Y0,j0+Z0:j1+Z0,k0+X0:k1+X0]; AR_[s_]|=((Yg-y)**2+(Zg-z)**2+(Xg-x)**2)<=q*q
AR_&=~(KP|ART[None]) if False else ~KP; ART0=np.zeros_like(AR_)
RT_=np.where(KP[:75].any(0),74-np.argmax(KP[:75][::-1],0)+Y0,-99)
ART=np.zeros((Zn,Xn),bool)
for e in json.load(open('../../QA/22-8/건물재기.json',encoding='utf8')):
    x,y,z=e['자리']; w,h,l=e['크기']
    if X0<x<X1 and Z0<z<Z1: ART[z-l//2-3-Z0:z+l//2+4-Z0,x-w//2-3-X0:x+w//2+4-X0]=1
AR_&=~ART[None]; l_,n_=ND.label(AR_|KP,np.ones((3,3,3))); AR_&=l_==np.bincount(l_[KP]).argmax(); V[AR_]=wdid; KP|=AR_; B.P=KP|WD|ART[None]; RT_=np.where(KP[:75].any(0),74-np.argmax(KP[:75][::-1],0)+Y0,-99); print('아치 뿌리',int(AR_.sum()))
SKIP=set(map(tuple,json.load(open('_빼기.json')))) if __import__('os').path.exists('_빼기.json') else set()
noise=ND.gaussian_filter(r.standard_normal(V.shape[:1]+(Zn,Xn)).astype(np.float32),1.5); noise/=noise.std()
nz=lambda x,y,z: float(noise[int(np.clip(y-Y0,0,V.shape[0]-1)),z-Z0,x-X0])
pick=lambda l:l[int(r.integers(len(l)))]
CL=['lime_wool','yellow_wool','white_wool','orange_wool','green_wool']; ROAD=['mossy_cobblestone','mossy_cobblestone','cobblestone','mossy_stone_bricks','moss_block']
PLANTS=['short_grass','tall_grass','bush','leaf_litter','fern','dandelion','poppy','moss_carpet','large_fern','oxeye_daisy','cornflower','azure_bluet','allium','flowering_azalea','lily_of_the_valley','firefly_bush']
# ───── 1. 골목
LN=np.zeros((Zn,Xn),bool); road0=np.isin(NM[V[G-Y0,np.arange(Zn)[:,None],np.arange(Xn)[None]]],['mossy_cobblestone','cobblestone','mossy_stone_bricks','stone_bricks','andesite'])&~ART; root=RT_>-99
LANES=[[(1022,2914),(1024,2926),(1031,2941),(1035,2958),(1031,2978)],[(1024,2919),(1042,2915),(1060,2911),(1082,2909)],[(1031,2941),(1045,2937),(1057,2928)],[(1018,2916),(1006,2914),(990,2913),(972,2910),(956,2914)],
 [(1035,2758),(1031,2775),(1037,2794),(1029,2815),(1031,2836)],[(1037,2794),(1052,2789),(1061,2802),(1050,2818),(1029,2815)],[(956,2914),(966,2897),(971,2882),(977,2872)],[(1029,2815),(1012,2822),(1006,2800),(1014,2782),(1031,2775)]]
TUN=[]; CEN=[]
for ln in LANES:
    for (a,b),(c,e) in zip(ln[:-1],ln[1:]):
        n=int(max(abs(c-a),abs(e-b))*1.5); 
        for t in np.linspace(0,1,n+1):
            k=np.sin(t*np.pi)*2.2*np.sin((a+b)*.7); L_=np.hypot(c-a,e-b); CEN.append((a+(c-a)*t-(e-b)/L_*k,b+(e-b)*t+(c-a)/L_*k))
CEN=np.array(CEN); zz,xx=np.mgrid[Z0:Z1,X0:X1]; cl=np.zeros((Zn,Xn),bool); cl[(CEN[:,1]-Z0).round().astype(int),(CEN[:,0]-X0).round().astype(int)]=1; dc=ND.distance_transform_edt(~cl); LN=(dc<=1.9)&~ART
# 골목 바닥을 한 칸씩 오르내리게 고름
H=G.astype(float); sm=ND.gaussian_filter(H,2.6); nr=ND.distance_transform_edt(~cl); w=np.clip((5.5-nr)/3.5,0,1); T_=H*(1-w)+sm*w
T_=np.where((nr<5.5)&~ART,T_,H).round().astype(int); bd=(nr<5.5)&~ART
for _ in range(3): T_=np.where(bd,ND.median_filter(T_,5),T_)
for _ in range(14):                       # 이웃과 한 칸 넘게 차이 나면 깎음
    m=ND.minimum_filter(np.where(nr<5.5,T_,999),footprint=[[0,1,0],[1,1,1],[0,1,0]])+1; T_=np.where(bd&(nr<4.6),np.minimum(T_,m),T_)
def terr(i,j,t,top):
    g=int(G[i,j]); x,z=j+X0,i+Z0
    for y in range(t+1,g+1): B.s(x,y,z,'air')
    for y in range(min(g,t),t): B.s(x,y,z,'dirt')
    B.s(x,t,z,top)
    for y in range(max(t,g)+1,max(t,g)+3):
        if NM[V[y-Y0,i,j]] in PLANTS and (t!=g or top!='grass_block'): B.s(x,y,z,'air')
    G[i,j]=t
for i,j in np.argwhere((nr<5.5)&~ART):
    if LN[i,j]: terr(i,j,int(T_[i,j]),pick(ROAD))
    elif T_[i,j]!=G[i,j]: terr(i,j,int(T_[i,j]),'moss_block' if r.random()<.3 else 'grass_block')
# 골목이 뿌리를 만나면 아치 굴
B.force=True; cut=0
for i,j in np.argwhere(LN):
    y0=int(G[i,j]); q=dc[i,j]; h=4 if q<1.2 else 3
    for y in range(y0+1,y0+h+1):
        if KP[y-Y0,i,j]: V[y-Y0,i,j]=AIR; B.P[y-Y0,i,j]=0; cut+=1
    for y in range(y0+1,y0+4):
        if WD[y-Y0,i,j]: V[y-Y0,i,j]=AIR; B.P[y-Y0,i,j]=0
    if (root[i,j] and KP[y0-Y0-1:y0-Y0+1,i,j].any()): V[y0-Y0,i,j]=B.id('mossy_cobblestone')
B.force=False; print('골목 칸',int(LN.sum()),'뿌리 굴',cut)
# ───── 2. 골목집
occ=LN|ART; occ[2894-Z0:2916-Z0,1081-X0:1110-X0]=1; HUT=[]; LV=N0.end('_leaves')
PAL=[dict(w=['packed_mud','mud_bricks','packed_mud'],t='stripped_oak_log',p='oak_planks',g='spruce'),dict(w=['white_terracotta','smooth_sandstone','white_terracotta'],t='dark_oak_log',p='dark_oak_planks',g='dark_oak'),dict(w=['oak_wood','spruce_wood','oak_wood'],t='stripped_spruce_log',p='spruce_planks',g='spruce'),dict(w=['mud_bricks','packed_mud','light_gray_terracotta'],t='spruce_log',p='spruce_planks',g='dark_oak')]
def nest(x,z,f,w,l,fl,sd,y,roof):
    """앞면 가운데 (x,z). 칸 u=-hw..hw', v=0..l-1. 위층은 골목 쪽으로 한 칸 나옴"""
    q=np.random.default_rng(sd); F_=Fr(B,x,y,z,f); hw=w//2; us=list(range(-hw,w-hw)); u0,u1=us[0],us[-1]; pa=PAL[sd%4]; jut=1 if fl>1 and q.random()<.6 else 0; ax='x' if f in('north','south') else 'z'; av='z' if ax=='x' else 'x'; hh=4*fl; cc=CL[int(q.integers(5))]
    for u in range(u0-1,u1+2):       # 잎 걷기
        for v in range(-2,l+1):
            X,Z=F_.w(u,v); i,j=Z-Z0,X-X0
            for h in range(1,hh+7):
                k=y+h-Y0
                if k<V.shape[0] and not B.P[k,i,j] and (LV[k,i,j] or (u0<=u<=u1 and 0<=v<l)): V[k,i,j]=AIR
    for u in us:
        for v in range(-jut,l):
            X,Z=F_.w(u,v); g=gi(X,Z); side=u in(u0,u1)
            if v>=0:
                for yy in range(min(g,y)-1,y+1): B.s(X,yy,Z,pick(['mossy_cobblestone','cobblestone','mossy_cobblestone','stone_bricks']) if y-yy<3 or y-g<6 else 'dark_oak_wood')
                F_.p(u,v,0,pa['p'] if not(side or v in(0,l-1)) else 'mossy_cobblestone')
            for h in range(1,hh+1):
                k=(h-1)//4; fr=0 if k==0 else -jut; 
                if v<fr: continue
                e=side or v in(fr,l-1); co=side and v in(fr,l-1); lv=h%4==0
                if lv and h<hh+1:
                    if e: F_.p(u,v,h,pa['t'],axis=ax if v in(fr,l-1) else av)
                    else: F_.p(u,v,h,pa['p'])
                elif co: F_.p(u,v,h,pa['t'],axis='y')
                elif e: F_.p(u,v,h,'mossy_cobblestone' if h==1 and nz(X,y+h,Z)>-.3 else pa['w'][0 if nz(X,y+h,Z)<.5 else 1 if nz(X,y+h,Z)<1.4 else 2])
                else: F_.p(u,v,h,'air')
            if jut and v==-1: F_.p(u,v,4,pa['t'],axis=ax if u not in(u0,u1) else av)
    fr=-jut
    # 문, 창, 들보
    F_.p(0,0,1,pa['g']+'_door',facing='back',half='lower'); F_.p(0,0,2,pa['g']+'_door',facing='back',half='upper'); F_.p(0,0,3,pa['t'],axis=ax)
    for u in(-1,0,1):
        X,Z=F_.w(u,-1); 
        if not jut and u0<=u<=u1 and q.random()<.9: F_.p(u,-1,3,cc if u%2 else 'white_wool')
    for k in range(fl):
        v_=0 if k==0 else fr; h=4*k+2
        for u in range(u0+1,u1):
            if (k==0 and abs(u)<2) or (u-u0)%3==0 and w>6 or (u+sd)%2 and w<=6: continue
            F_.p(u,v_,h,'glass'); (k>0 or q.random()<.5) and F_.p(u,v_,h+1,'glass')
            if q.random()<.6: F_.p(u,v_-1,h-1,pa['g']+'_trapdoor',facing='front',half='top',open='false'); q.random()<.6 and F_.p(u,v_-1,h,pick(['potted_poppy','potted_azure_bluet','potted_fern','potted_dandelion']))
        for v in range(2,l-2,3):
            for u,uu in((u0,'left'),(u1,'right')): F_.p(u,v,h,'glass'); k and F_.p(u,v,h+1,'glass')
        F_.p(0,l-1,h,'glass')
        for u in range(u0,u1+1,2):    # 튀어나온 들보
            if 4*(k+1)<=hh: F_.p(u,(fr if k+1<fl or jut else 0)-1 if k+1<=fl else -1,4*(k+1),pa['t'],axis=av)
    # 안살림
    F_.p(u0+1,l-2,1,'barrel',facing='up',open='false'); BE.append((*F_.w(u0+1,l-2),y+1,'barrel')); F_.p(u1-1,l-2,1,'crafting_table'); F_.p(u0+1,1,1,'bookshelf')
    for v in range(2,l-2):
        for u in range(u0+2,u1-1): F_.p(u,v,1,cc.replace('wool','carpet'))
    for k in range(fl): F_.p(0,l//2,4*k+3,'lantern',hanging='true')
    lu,lv=u1-1,max(1,l//2)
    if fl>1 or roof=='마당':
        top=hh if roof=='마당' else 4*(fl-1)
        for h in range(1,top+1): F_.p(lu,lv,h,'ladder',facing='left'); 
        for h in range(4,top+1,4): F_.p(lu-1,lv,h,pa['p'])
        for h in range(1,top+1): B.s(*(lambda a:(a[0],y+h,a[1]))(F_.w(u1,lv)),pa['w'][0] if h%4 else pa['t'])
        if roof=='마당': F_.p(lu,lv,hh+1,'air')
    # 지붕
    if roof=='마당':
        for u in us:
            for v in range(fr,l):
                e=u in(u0,u1) or v in(fr,l-1); X,Z=F_.w(u,v)
                if not e and (u,v)!=(lu,lv): F_.p(u,v,hh,'moss_block' if nz(X,y+hh,Z)>-.2 else pa['p'])
                if e: F_.p(u,v,hh+1,pick(['oak_leaves','flowering_azalea_leaves','oak_leaves',pa['g']+'_fence',pa['g']+'_fence']) if not(u in(u0,u1) and v in(fr,l-1)) else pa['t'])
        if q.random()<.3:            # 잎 그늘막
            for u in(u0,u1):
                for v in(fr,l-1): [F_.p(u,v,hh+h,pa['g']+'_fence') for h in(2,3)]
            for u in us:
                for v in range(fr,l):
                    if u in(u0,u1): F_.p(u,v,hh+4,pa['t'],axis=av)
                    elif (v-fr)%2==0: F_.p(u,v,hh+4,pa['g']+'_slab') if (u+v)%5 else F_.p(u,v,hh+4,'oak_leaves')
            F_.p(0,l//2,hh+3,'lantern',hanging='true')
        else:
            F_.p(u0+1,1,hh+1,'hay_block'); F_.p(u0+1,2,hh+1,'composter'); F_.p(0,l-2,hh+1,'potted_flowering_azalea_bush'); F_.p(u0+1,l-2,hh+1,'lantern',hanging='false')
    elif roof=='박공':
        R1,R2=(('dark_oak_stairs','dark_oak_planks') if pa['g']=='spruce' else ('spruce_stairs','spruce_planks')); mid=(u0+u1)/2; n=(w+1)//2+1
        for a in range(n):
            for v in range(fr-1,l+1):
                h=hh+a; ul,ur=u0-1+a,u1+1-a
                if ul>ur: break
                mv='moss_block' if q.random()<.22 else None
                if ul==ur: F_.p(ul,v,h,R2 if mv is None else mv); continue
                if a==0: F_.p(ul,v,h,R1,facing='right'); F_.p(ur,v,h,R1,facing='left'); continue
                F_.p(ul,v,h,mv or R1,**({} if mv else dict(facing='right'))); F_.p(ur,v,h,mv or R1,**({} if mv else dict(facing='left')))
                for u in range(ul+1,ur):
                    if v in(fr,l-1): F_.p(u,v,h,pa['w'][0]) if h<hh+n else None
                    elif fr<v<l-1 and h>hh: F_.p(u,v,h,'air')
        F_.p(int(mid),fr,hh+2,'glass')
    else:                             # 이끼 둥근 지붕
        ru,rv=w/2+.9,(l-fr)/2+.9; cu,cv=(u0+u1)/2,(fr+l-1)/2; top=max(3,int(min(ru,rv)*.8))
        for h in range(0,top+1):
            s_=np.sqrt(max(0,1-(h/(top+.7))**2)); s2=np.sqrt(max(0,1-((h+1)/(top+.7))**2)) if h<top else 0
            for u in range(u0-1,u1+2):
                for v in range(fr-1,l+1):
                    e=(abs((u-cu)/ru)**3+abs((v-cv)/rv)**3)**(1/3)
                    if e<=s_ and (e>s2-.28 or h==top) and not(h==0 and u0<=u<=u1 and fr<=v<l): F_.p(u,v,hh+h,pick(['moss_block','moss_block','oak_leaves','flowering_azalea_leaves']))
                    elif e<=s_ and h>0: F_.p(u,v,hh+h,'air')
    # 문 앞 등
    F_.p(next(u for u in range(u0,u1+1,2) if u>=1),fr-1,3,'lantern',hanging='true') if jut else F_.p(2 if u1>=2 else -2,-1,2,'lantern',hanging='false')
    if not jut: F_.p(2 if u1>=2 else -2,-1,1,pa['g']+'_fence')
    HUT.append((x,z,f,w,l,fl,y,roof,hh,jut)); return F_
cand=[]; edge=ND.binary_dilation(LN,iterations=3)&~LN
for f,(dx,dz) in DI.items():
    for i,j in np.argwhere(edge):
        x,z=j+X0,i+Z0; a=(i+dz*2,j+dx*2)
        if not(0<=a[0]<Zn and 0<=a[1]<Xn and (LN[a] or LN[min(i+dz,Zn-1),min(j+dx,Xn-1)])): continue
        for w in(5,6,7,8,9):
            for l in(6,7,8,9): cand.append((f,x,z,w,l))
r.shuffle(cand); cand.sort(key=lambda c:-int(c[3])*int(c[4])+r.integers(0,40)); rej=dict(occ=0,ptp=0,door=0,root=0); trc=0; dt=np.hypot(xx-1028,zz-2864)
for f,x,z,w,l in cand:
    x,z,w,l=int(x),int(z),int(w),int(l); dx,dz=DI[f]; hw=w//2; F_=Fr(B,x,0,z,f); c=[F_.w(u,v) for u in(-hw,w-hw-1) for v in(0,l-1)]; x0,x1=min(p[0] for p in c),max(p[0] for p in c); z0,z1=min(p[1] for p in c),max(p[1] for p in c); s=np.s_[z0-Z0:z1-Z0+1,x0-X0:x1-X0+1]
    if occ[s].any() or (x,z,f) in SKIP: rej['occ']+=1; continue
    xd,zd=x+dx,z+dz; y=gi(xd,zd); g=G[s]
    if g.max()-y>4 or y-g.min()>5: rej['ptp']+=1; continue
    dr=[F_.w(u,v) for u in(-1,0,1) for v in(-1,0,1)]
    if any(B.P[y+1-Y0:y+5-Y0,b-Z0,a-X0].any() for a,b in dr): rej['door']+=1; continue
    lu,lv=w-hw-2,max(1,l//2)
    if any(B.P[y+1-Y0:y+15-Y0,b-Z0,a-X0].any() for a,b in [F_.w(lu,lv),F_.w(lu-1,lv),F_.w(lu-1,lv-1)]+[F_.w(0,v) for v in range(1,lv+1)][:0]): rej['door']+=1; continue
    k=(B.P[y+1-Y0:y+5-Y0][(slice(None),)+s]).mean()
    if k>.42: rej['root']+=1; continue
    near=dt[s].min(); fl=1+(r.random()<.82)+(r.random()<(.55 if near<62 else .2)); roof=pick(['마당','마당','박공','이끼','박공'] if fl>1 else ['마당','이끼','박공']); nest(x,z,f,w,l,int(fl),int(r.integers(1<<20)),y,roof); occ[s]=1; trc+=k>.02
    F2=Fr(B,x,0,z,f); X,Z=F2.w(0,-1); 
print('골목집',len(HUT),'나무·뿌리가 뚫은 집',trc,rej)
exec(open('마을2.py',encoding='utf8').read())
