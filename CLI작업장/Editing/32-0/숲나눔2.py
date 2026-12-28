"""숲마을 2단: 잔디·돌길·광장·돌담 산울타리·문·새 집·밭·우리·우물·장터 → 안_숲나눔.npz"""
from 도구 import *; import re; t0=time.time()
d=np.load('_숲나눔1.npz'); V=ids(d['keys'])[d['v']]; O=tuple(int(q) for q in d['o']); X0,Y0,Z0=O; H,Zn,Xn=V.shape; A=rdw(X0,X0+Xn,Z0,Z0+Zn,Y0,Y0+H); RG,C,dO,dI,BLT=d['RG'],d['C'],d['dO'],d['dI'],d['BLT']; B=Bd(V,O); V=B.V; r=np.random.default_rng(3205); pick=lambda l:l[int(r.integers(len(l)))]; zz,xx=np.mgrid[Z0:Z0+Zn,X0:X0+Xn]; D4_=((1,0),(-1,0),(0,1),(0,-1)); BE_=[]
n2=ND.gaussian_filter(r.standard_normal((Zn,Xn)),2.2); n2/=n2.std()
# (a) 나무가 없어져 떠 버린 것(유리 조각 등)
def unfloat():
    so=~(TT['air']|TT['plant']|TT['fluid'])[V]; l,n=ND.label(so,np.ones((3,3,3))); an=np.zeros(n+1,bool); an[0]=1
    for e in(l[0],l[:,0],l[:,-1],l[:,:,0],l[:,:,-1]): an[np.unique(e)]=1
    f=~an[l]; c=collections.Counter(names(V)[f].tolist()).most_common(6); V[f]=AIR; return int(f.sum()),c
print('떠 버린 것 걷음',unfloat())
G=hmap(V,O); N=Nm(V); atop=lambda k:np.take_along_axis(V,np.clip(G+k-Y0,0,H-1)[None],0)[0]
hard=~(TT['air']|TT['plant']|TT['fluid'])
OC=np.zeros((Zn,Xn),bool)
for k in range(1,5): OC|=hard[atop(k)]
bi=BLT&(~(TT['air']|TT['plant'])[V])&~np.isin(names(V),['grass_block','dirt','coarse_dirt','moss_block','podzol','cobblestone','mossy_cobblestone','gravel','andesite','rooted_dirt','stone','shroomlight'])
OC|=bi[20:62].any(0); farm=np.isin(names(atop(0)),['farmland','water'])|np.isin(names(atop(1)),['spruce_fence','spruce_fence_gate']); OC|=farm; WAT=(TT['fluid'][V])[18:].any(0)&np.isin(names(atop(1)),['water','lily_pad','flowing_water'])|np.isin(names(atop(0)),['water']); 
L_=np.load('../31-2/_길.npz'); LN=np.zeros((Zn,Xn),bool); a,b_=2690-Z0,1196-X0; h_,w_=L_['LN'].shape; j0=max(0,b_); LN[a:min(Zn,a+h_),0:min(Xn,w_+b_)]=L_['LN'][:Zn-a,-b_:][:, :Xn]
LN&=(RG|(dO<10)); REG_=RG|(dO<8)
# (b) 잔디 고르기
tp=names(atop(0)); lawn=REG_&~LN&~WAT&~farm&np.isin(tp,['podzol','coarse_dirt','rooted_dirt','moss_block','dirt','mossy_cobblestone','gravel','cobblestone','mud'])&(G<4)
for i,j in np.argwhere(lawn&~OC): V[G[i,j]-Y0,i,j]=B.id('grass_block',snowy='false')
PL_=TT['plant']; clr=0
for i,j in np.argwhere(REG_&~farm):
    for k in(1,2):
        q=V[G[i,j]+k-Y0,i,j]
        if PL_[q] and nx(q) not in('wheat','carrots','potatoes','beetroots','lily_pad','vine') and not nx(q).startswith('potted') and not nx(q).endswith('carpet') and (LN[i,j] or not BLT[G[i,j]+k-Y0,i,j] or r.random()<.75): V[G[i,j]+k-Y0,i,j]=AIR; clr+=1
print('걷은 풀',clr)
# (c) 새 집 셋: 31-2 집 생성기를 그대로 씀
src=open('../31-2/숲마을2.py',encoding='utf8').read(); CH=np.zeros((Zn,Xn),bool); CH|=WAT; LAKE=WAT.copy(); TR=np.zeros((Zn,Xn),bool); dT=np.full((Zn,Xn),50.); G0=G.copy(); PLANTS=['short_grass','tall_grass','bush','leaf_litter','fern','dandelion','poppy','moss_carpet','large_fern','oxeye_daisy','cornflower','azure_bluet','allium','flowering_azalea','lily_of_the_valley','firefly_bush']; BE=[]
noise=ND.gaussian_filter(r.standard_normal(V.shape).astype(np.float32),1.4); noise/=noise.std(); nz=lambda x,y,z: float(noise[int(np.clip(y-Y0,0,H-1)),int(np.clip(z-Z0,0,Zn-1)),int(np.clip(x-X0,0,Xn-1))])
def terr(i,j,t):
    g=int(G[i,j]); x,z=j+X0,i+Z0
    if t<g:
        for y in range(t+1,g+3): (y<=g or nx(V[y-Y0,i,j]) in PLANTS) and B.s(x,y,z,'air')
    else:
        for y in range(g,t): B.s(x,y,z,'dirt')
    B.s(x,t,z,'grass_block',snowy='false'); G[i,j]=t
NEWP=np.zeros((Zn,Xn),bool)
def pave(m,dd,wd):
    for i,j in np.argwhere(m):
        if not(CH[i,j] or OCC[i,j]): NEWP[i,j]=1; LN[i,j]=1
def lawnok(x,z,R,rd=1.2):
    m=(xx-x)**2+(zz-z)**2<=R*R; return not(OC|OCCN|WAT|LN|farm)[m].any() and RG[m].all() and (dI[m]>rd).all() and np.ptp(G[m])<=5 and G[m].max()<3
OCCN=np.zeros((Zn,Xn),bool); dL=ND.distance_transform_edt(~LN); PL=[]
for sd,k,R,fl,want in((0,'그루',4.8,2,(1377,2752)),(3,'두그루',4.8,2,(1394,2741)),(6,'그루',4.6,2,(1352,2762)),(8,'그루',4.6,2,(1427,2773)),(13,'그루',4.4,1,(1412,2794)),(16,'꺾인',4.8,2,(1407,2737))):
    best=None
    for dx in range(-14,15):
        for dz in range(-14,15):
            x,z=want[0]+dx,want[1]+dz
            if not(X0+14<x<X0+Xn-14 and Z0+14<z<Z0+Zn-14) or not lawnok(x,z,R+1.9+(4 if k=='두그루' else 0)): continue
            c=np.hypot(dx,dz)*.5+abs(dL[z-Z0,x-X0]-R-4)*.8+np.ptp(G[z-Z0-5:z-Z0+6,x-X0-5:x-X0+6])
            if best is None or c<best[0]: best=(c,x,z)
    if best is None: print('새 집 자리 없음',k,want); continue
    _,x,z=best; m=(xx-x)**2+(zz-z)**2<=(R+1)**2; y=int(round(np.median(G[m]))); f=min(DI,key=lambda f:dL[z+DI[f][1]*int(R+4)-Z0,x+DI[f][0]*int(R+4)-X0]); PL.append((k,x,z,R,fl,y,f,sd)); OCCN|=(xx-x)**2+(zz-z)**2<=(R+2)**2
print('새 집',[(q[0],q[1],q[2],q[6]) for q in PL])
for k,x,z,R,fl,y,f,sd in PL:
    e=np.hypot(xx-x,zz-z); w=np.clip((R+5-e)/3.5,0,1); T_=np.round(G*(1-w)+y*w).astype(int)
    for i,j in np.argwhere((w>0)&(T_!=G)&~OC&~LN&~WAT): terr(i,j,int(T_[i,j]))
G0=G.copy(); OCC=OC.copy(); N0=Nm(V); LV=N0.end('_leaves'); spur_src=src
exec(src.split('# ───── 4. 집 짓기')[0]); OCC|=OC
def spur(p):
    bl=OCC|LAKE; a,b=int(p[0]),int(p[1]); bl[b-Z0-1:b-Z0+2,a-X0-1:a-X0+2]=0; c=route(B,G,(a,b),LN,bl)
    if not c: print('길 못 이음',p); return
    m=np.zeros((Zn,Xn),bool)
    for u,v in wide(c,1): 0<=v-Z0<Zn and 0<=u-X0<Xn and not OCC[v-Z0,u-X0] and m.__setitem__((v-Z0,u-X0),1)
    pave(m,None,1)
exec('GRV=[]\nfor k,x,z'+src.split('# ───── 4. 집 짓기')[1].split('for k,x,z',1)[1]); NEWD=list(DOORS)
H,Zn,Xn=V.shape; OC|=OCC; G=np.where(OC,G,hmap(V,O))
# (d) 광장·길 돌바닥
PZ=(1404,2771); dP=np.hypot((xx-PZ[0])/1.12,zz-PZ[1])+.35*n2; PLZ=(dP<=9.2)&~OC&~WAT&(np.abs(G-G[PZ[1]-Z0,PZ[0]-X0])<=2); east=np.zeros((Zn,Xn),bool)
c=route(B,G,(1465,2774),LN,OC|WAT); 
if c:
    for u,v in wide(c,1): 
        if 0<=v-Z0<Zn and 0<=u-X0<Xn and not OC[v-Z0,u-X0]: LN[v-Z0,u-X0]=1
LNw=ND.binary_dilation(LN,iterations=1)&~OC&~WAT&(ND.maximum_filter(G,3)-ND.minimum_filter(G,3)<=2)&REG_; ROADM=LNw|PLZ; e_=ND.distance_transform_edt(ROADM)
hold=np.isin(names(atop(1)),['campfire','stripped_oak_log','oak_log','barrel','spruce_fence'])
for i,j in np.argwhere(ROADM):
    if nx(V[G[i,j]-Y0,i,j]) in('spruce_planks','spruce_slab','dark_oak_planks','spruce_stairs','shroomlight','water','campfire') : continue
    if PLZ[i,j]:
        a=dP[i,j]; n='stone_bricks' if 3.6<=a<4.5 or 8.2<=a else pick(['cobblestone','andesite','polished_andesite','stone_bricks','mossy_cobblestone']) if a<3.6 else pick(['polished_andesite','andesite','andesite','cobblestone','mossy_stone_bricks'])
        if 4.5<=a<8.2 and int((np.degrees(np.arctan2(zz[i,j]-PZ[1],xx[i,j]-PZ[0]))+360)%45<7): n='stone_bricks'
    else: n=pick(['cobblestone','andesite','stone_bricks','cobblestone','mossy_cobblestone','andesite','mossy_stone_bricks']) if e_[i,j]>1.2 else pick(['gravel','gravel','mossy_cobblestone','cobblestone','coarse_dirt'])
    V[G[i,j]-Y0,i,j]=B.id(n)
    for k in(1,2): 
        if PL_[V[G[i,j]+k-Y0,i,j]] and not nx(V[G[i,j]+k-Y0,i,j]).endswith('carpet'): V[G[i,j]+k-Y0,i,j]=AIR
dR=ND.distance_transform_edt(~ROADM)
# (e) 돌담 + 산울타리
wallc=[]; seen=set(); pos=np.r_[0,np.cumsum(np.hypot(*np.diff(C,axis=0).T))]; Lp=pos[-1]; TUN=(xx>=1360)&(xx<=1377)&(zz>=2700)&(zz<=2747); slope=ND.maximum_filter(G,3)-ND.minimum_filter(G,3); STONE=np.isin(names(atop(0)),['stone','andesite','granite','diorite','sand','clay','gravel'])&~ROADM
def okw(i,j): return 0<=i<Zn and 0<=j<Xn and not(OC[i,j] or WAT[i,j] or TUN[i,j] or dR[i,j]<1.5 or slope[i,j]>4 or G[i,j]>2 or G[i,j]<-13 or (STONE[i,j] and ND.uniform_filter(STONE.astype(float),5)[i,j]>.7))
STU=ND.uniform_filter(STONE.astype(float),5)>.7
prev=None
for s in np.arange(0,Lp,.4):
    x,z=(int(round(np.interp(s,pos,C[:,k]))) for k in(0,1)); 
    if prev and (x,z)!=prev and x!=prev[0] and z!=prev[1]: wallc.append((x,prev[1],s))
    if (x,z)!=prev: wallc.append((x,z,s)); prev=(x,z)
last=-99; nw=0; WL_=np.zeros((Zn,Xn),bool)
for x,z,s in wallc:
    i,j=z-Z0,x-X0
    if (x,z) in seen or not(0<=i<Zn and 0<=j<Xn): continue
    seen.add((x,z))
    if OC[i,j] or WAT[i,j] or TUN[i,j] or dR[i,j]<1.5 or slope[i,j]>4 or G[i,j]>2 or G[i,j]<-13 or STU[i,j]: continue
    g=int(G[i,j]); WL_[i,j]=1; nw+=1
    for k in(1,2,3): PL_[V[g+k-Y0,i,j]] and B.s(x,g+k,z,'air')
    if s-last>=9: 
        last=s; B.s(x,g+1,z,'stone_bricks'); B.s(x,g+2,z,'mossy_stone_bricks'); B.s(x,g+3,z,'stone_brick_wall'); B.s(x,g+4,z,'lantern',hanging='false')
    else:
        B.s(x,g+1,z,pick(['cobblestone','mossy_cobblestone','stone_bricks','andesite','mossy_cobblestone']))
        B.s(x,g+2,z,'flowering_azalea_leaves' if n2[i,j]>1.1 else 'oak_leaves' if n2[i,j]>-.6 else 'azalea_leaves')
OC|=WL_; print('돌담 칸',nw)
# (f) 문
def gate(x,z,ax):
    """ax='x' 이면 길이 동서로 지나감(문기둥은 남북)"""
    y=int(G[z-Z0,x-X0]); P_=lambda u,v:(x+(v if ax=='x' else u),z+(u if ax=='x' else v))
    for sg in(-1,1):
        for v in(0,1):
            a,b=P_(sg*4,v); g=int(G[b-Z0,a-X0]); [B.s(a,q,b,pick(['stone_bricks','mossy_stone_bricks','cobblestone'])) for q in range(min(g,y),y+3)]; [B.s(a,q,b,'stripped_dark_oak_log',axis='y') for q in range(y+3,y+6)]; OC[b-Z0,a-X0]=1
        a,b=P_(sg*3,0); B.s(a,y+5,b,'spruce_stairs',facing=({'x':('north','south')} if ax=='x' else {'x':('west','east')})['x'][sg>0],half='top')
    for u in range(-5,6):
        for v in(0,1): a,b=P_(u,v); B.s(a,y+6,b,'dark_oak_log',axis='z' if ax=='x' else 'x')
        for v,fc in((-1,('east','south')),(2,('west','north'))): a,b=P_(u,v); B.s(a,y+6,b,'spruce_stairs',facing=fc[ax!='x'])
        for v in(0,1): a,b=P_(u,v); B.s(a,y+7,b,'spruce_slab' if abs(u)>1 else 'moss_block')
    for u in(-2,2): a,b=P_(u,0); B.s(a,y+5,b,'lantern',hanging='true')
    a,b=P_(0,0); B.s(a,y+5,b,'spruce_planks'); a,b=P_(1,0); B.s(a,y+5,b,'spruce_slab',type='top'); a,b=P_(-1,0); B.s(a,y+5,b,'spruce_slab',type='top')
cr=[(x,z) for x,z,s in wallc if dR[np.clip(z-Z0,0,Zn-1),np.clip(x-X0,0,Xn-1)]==0]; gx=[q for q in cr if q[0]>1445]; gw=[q for q in cr if q[0]<1360 and q[1]>2770]
for g_ in(gx,):
    if g_: x,z=(int(round(np.mean([q[k] for q in g_]))) for k in(0,1)); gate(x,z,'x'); print('문',x,z)
# (g) 밭·우리·우물·장터
def free(x0,x1,z0,z1): 
    s=np.s_[z0-Z0:z1-Z0+1,x0-X0:x1-X0+1]; return not(OC|ROADM|WAT)[s].any() and RG[s].all() and np.ptp(G[s])<=4 and G[s].max()<4 and dI[s].min()>.9
def spot(w,l,want,far=0):
    best=None
    for x in range(X0+4,X0+Xn-w-4):
        for z in range(Z0+4,Z0+Zn-l-4):
            c=np.hypot(x+w/2-want[0],z+l/2-want[1])
            if (best is None or c<best[0]) and c<34 and free(x-1,x+w,z-1,z+l): best=(c,x,z)
    return best and best[1:]
def level(x0,x1,z0,z1):
    s=np.s_[z0-Z0:z1-Z0+1,x0-X0:x1-X0+1]; y=int(np.median(G[s])); [terr(z-Z0,x-X0,y) for z in range(z0,z1+1) for x in range(x0,x1+1)]; OC[s]=1; return y
def field(w,l,want,crop):
    q=spot(w,l,want) or spot(w-2,l-2,want) or spot(7,6,want)
    if q: w,l=[(a,b) for a,b in((w,l),(w-2,l-2),(7,6)) if spot(a,b,want)][0]
    if not q: print('밭 자리 없음',want); return
    x0,z0=q; x1,z1=x0+w-1,z0+l-1; y=level(x0,x1,z0,z1)
    for x in range(x0,x1+1):
        for z in range(z0,z1+1):
            ed=x in(x0,x1) or z in(z0,z1); co=x in(x0,x1) and z in(z0,z1)
            if co: B.s(x,y+1,z,'spruce_log',axis='y'); B.s(x,y+2,z,'moss_carpet'); continue
            if ed: B.s(x,y+1,z,'spruce_fence') if not(z==z1 and x==x0+w//2) else B.s(x,y+1,z,'spruce_fence_gate',facing='south',open='false',powered='false',in_wall='false'); continue
            if (x-x0)%5==3 : B.s(x,y,z,'water')
            else: B.s(x,y,z,'farmland',moisture=7); c=crop[((x-x0)//5)%len(crop)]; B.s(x,y+1,z,c,age=3 if c=='beetroots' else 7)
    sx,sz=x0+2,z0+l//2; B.s(sx,y,sz,'coarse_dirt'); B.s(sx,y+1,sz,'spruce_fence'); B.s(sx,y+2,sz,'hay_block',axis='y'); B.s(sx,y+3,sz,'carved_pumpkin',facing='south'); print('밭',x0,z0,w,l)
field(11,9,(1456,2766),['wheat','carrots']); field(10,8,(1354,2736),['potatoes','wheat']); field(9,7,(1380,2718),['beetroots','wheat']); field(9,7,(1422,2712),['wheat','carrots'])
q,w,l=next(((spot(w,l,p),w,l) for w,l in((12,9),(11,8),(10,7),(9,7)) for p in((1454,2785),(1385,2738),(1440,2745),(1400,2695)) if spot(w,l,p)),(None,0,0))
if q:
    x0,z0=q; x1,z1=x0+w-1,z0+l-1; y=level(x0,x1,z0,z1)
    for x in range(x0,x1+1):
        for z in range(z0,z1+1):
            if x in(x0,x1) or z in(z0,z1): B.s(x,y+1,z,'spruce_fence') if not(x==x0 and z==z0+l//2) else B.s(x,y+1,z,'spruce_fence_gate',facing='west',open='false',powered='false',in_wall='false')
    for x in range(x1-5,x1): 
        for z in range(z0+1,z0+5): B.s(x,y+4,z,'spruce_slab'); (z==z0+1) and [B.s(x,y+k,z,'spruce_planks') for k in(1,2,3)]
        x in(x1-5,x1-1) and [B.s(x,y+k,z0+4,'spruce_log',axis='y') for k in(1,2,3)]
    for a,b in((x1-1,z0+2),(x1-2,z0+2),(x1-1,z0+3)): B.s(a,y+1,b,'hay_block',axis='y')
    B.s(x1-1,y+2,z0+2,'hay_block',axis='x'); B.s(x1-3,y+3,z0+3,'lantern',hanging='true')
    for k in range(3): B.s(x0+2+k,y+1,z1-1,'water_cauldron',level=3)
    print('우리',x0,z0)
def well(want):
    c=[(abs(np.hypot(x-PZ[0],z-PZ[1])-6),x,z) for x in range(PZ[0]-9,PZ[0]+10) for z in range(PZ[1]-9,PZ[1]+10) if not (OC|WAT)[z-3-Z0:z+4-Z0,x-3-X0:x+4-X0].any() and np.ptp(G[z-3-Z0:z+4-Z0,x-3-X0:x+4-X0])<=2 and np.hypot(x-PZ[0],z-PZ[1])>5]
    if not c: print('우물 자리 없음'); return
    _,cx,cz=min(c); y=level(cx-3,cx+3,cz-3,cz+3)
    for a in range(-3,4):
        for b in range(-3,4):
            e=max(abs(a),abs(b)); np.hypot(a,b)<3.6 and B.s(cx+a,y,cz+b,pick(['cobblestone','stone_bricks','andesite'])); 
            if e<=1: [B.s(cx+a,k,cz+b,'water' if (a,b)==(0,0) else 'stone_bricks') for k in range(y-4,y+1)]
            if e==1: B.s(cx+a,y+1,cz+b,'mossy_stone_bricks' if (a+b)%2 else 'stone_bricks')
    for a in(-2,2): 
        [B.s(cx+a,y+k,cz,'stripped_oak_log',axis='y') for k in(1,2,3,4)]
    for a in range(-3,4):
        for b,fc in((-2,'south'),(-1,'south'),(1,'north'),(2,'north')): B.s(cx+a,y+(4 if abs(b)==2 else 5),cz+b,'spruce_stairs',facing=fc)
        B.s(cx+a,y+5,cz,'spruce_planks'); B.s(cx+a,y+6,cz,'spruce_slab')
    B.s(cx,y+4,cz,'iron_chain',axis='y',waterlogged='false'); B.s(cx,y+3,cz,'lantern',hanging='true'); print('우물',cx,cz)
well((1409,2759))
for want,cz_ in(((1396,2778),'red'),((1412,2780),'yellow'),((1393,2764),'blue')):
    q=spot(6,5,want)
    if not q: print('좌판 자리 없음'); continue
    x0,z0=q; y=level(x0,x0+5,z0,z0+4)
    for a in(0,5): [B.s(x0+a,y+k,z0+b,'spruce_fence') for k in(1,2,3) for b in(0,4)]
    for a in range(6):
        for b in range(5): B.s(x0+a,y+4,z0+b,f'{cz_}_wool' if a%2 else 'white_wool')
    for a in range(1,5): B.s(x0+a,y+1,z0+3,'barrel' if a in(1,4) else 'spruce_planks',**(dict(facing='up',open='false') if a in(1,4) else {})); B.s(x0+a,y+2,z0+3,pick(['pumpkin','melon','potted_red_mushroom','potted_cornflower','cake']) if a%2 else 'flower_pot')
    B.s(x0+2,y+1,z0+1,'hay_block',axis='x'); B.s(x0+3,y+3,z0+2,'lantern',hanging='true'); print('좌판',x0,z0)
def thing(want,w,l,fn):
    q=spot(w,l,want); 
    if q: y=level(q[0],q[0]+w-1,q[1],q[1]+l-1); fn(q[0],y,q[1])
def laundry(x,y,z):
    for a in(0,6): [B.s(x+a,y+k,z+1,'spruce_fence') for k in(1,2,3)]
    for a in range(1,6): B.s(x+a,y+3,z+1,'spruce_fence'); a%2 and B.s(x+a,y+2,z+1,pick(['white_wool','light_blue_wool','yellow_wool','pink_wool']))
def wood(x,y,z):
    for a in range(4):
        for k in range(1,3-(a==3)): B.s(x+a,y+k,z,'oak_log',axis='z'); B.s(x+a,y+k,z+1,'oak_log',axis='z')
    B.s(x,y+1,z+3,'stripped_oak_log',axis='y'); 
def bees(x,y,z):
    for a in(0,2,4): B.s(x+a,y+1,z,'spruce_fence'); B.s(x+a,y+2,z,'beehive',facing='south',honey_level=0)
def cart(x,y,z):
    for a in range(1,4): B.s(x+a,y+1,z+1,'spruce_planks'); B.s(x+a,y+2,z,'spruce_trapdoor',facing='north',half='bottom',open='true'); B.s(x+a,y+2,z+2,'spruce_trapdoor',facing='south',half='bottom',open='true')
    B.s(x+1,y+2,z+1,'hay_block',axis='x'); B.s(x+2,y+2,z+1,'pumpkin'); B.s(x+3,y+2,z+1,'hay_block',axis='x'); B.s(x,y+1,z+1,'spruce_fence'); 
    for b in(0,2): B.s(x+2,y+1,z+b,'dark_oak_trapdoor',facing='north' if b==0 else 'south',half='bottom',open='true')
thing((1385,2748),7,3,laundry); thing((1433,2750),7,3,laundry); thing((1420,2738),4,4,wood); thing((1360,2756),4,4,wood); thing((1440,2794),5,3,bees); thing((1414,2766),5,3,cart); thing((1372,2782),5,3,cart)
# 꽃밭: 집 벽 둘레와 담 안쪽
G=np.where(OC,G,hmap(V,O)); dH=ND.distance_transform_edt(~OC); fr=RG&~OC&~ROADM&~WAT&(np.isin(names(atop(0)),['grass_block']))
for i,j in np.argwhere(fr):
    if V[G[i,j]+1-Y0,i,j]!=AIR: continue
    p=.42 if dH[i,j]<2 and n2[i,j]>-.2 else .07
    if r.random()<p: V[G[i,j]+1-Y0,i,j]=B.id(pick(['poppy','dandelion','cornflower','oxeye_daisy','azure_bluet','allium','short_grass','fern']) if p>.2 else pick(['short_grass','short_grass','short_grass','dandelion','oxeye_daisy']))
save('_숲나눔2.npz',B); np.savez_compressed('_숲나눔2판.npz',ROADM=ROADM,OC=OC,RG=RG,WL=WL_,G=G); json.dump([[str(q[0]),int(q[1]),int(q[2]),int(q[3]),q[4],int(q[5]),float(q[6])] for q in NEWD],open('_숲새집.json','w')); topmap(V,O,'_숲나눔2.png',5,20)
print(round(time.time()-t0,1))

h=G
def e(x,z,u): return (x,int(h[z-Z0,x-X0])+u,z)
eyes(V,O,[('하늘에서 남동',(1470,40,2830),(1400,-8,2750),62),('하늘에서 북서',(1335,42,2700),(1410,-10,2765),62),('광장',e(1396,2776,3),(1420,-6,2756),85),('서쪽 길',e(1356,2783,3),e(1395,2773,3),85),('동문 안',e(1456,2774,3),(1467,-6,2774),90),('동쪽 빈터',(1469,-2,2790),(1445,-9,2776),85)],'_숲나눔2눈.png')
from collections import Counter
s_=np.s_[2745-Z0:2800-Z0,1440-X0:1472-X0]; q=(OC*1+ROADM*2+WAT*4+(~RG)*8)[s_]; print('\n'.join(''.join('.#=#~#~~x#x#x#xx'[v] if v<16 else '?' for v in row) for row in q[::2]))
