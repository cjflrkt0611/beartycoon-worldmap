"""31-1 깊은숨폭포 앞 호숫가 본마을(시안, 정본 쓰기 0) → 안_물가.npz
절벽에 매달린 층층집 길(남쪽 물 → 폭포가 보이는 끝) + 물가 선반 골목 + 말뚝집과 판자길"""
import sys,time,json,os; sys.path[:0]=['../28-0','../26-0']; from 짓기 import *; from 마무리도구 import *; t0=time.time()
d=np.load('_자리.npz'); o=[int(q) for q in d['o']]; X0,X1,Z0,Z1,Y0=1300,1600,2780,3080,-40; V_=ids(d['keys'])[d['v'][:150,Z0-o[2]:Z1-o[2],X0-o[0]:X1-o[0]]]; O=(X0,Y0,Z0); A=V_.copy(); N0=Nm(A); r=np.random.default_rng(311)
WD=N0.end(('_log','_wood')); LV=N0.end('_leaves'); MU=N0.isin(['red_mushroom_block','mushroom_stem']); wat=N0.isin(['water'])
class Bp(Bd):
    P=None; force=False
    def s(s,x,y,z,n,**p):
        i,j,k=int(y)-s.O[1],int(z)-s.O[2],int(x)-s.O[0]
        if 0<=i<s.V.shape[0] and 0<=j<s.V.shape[1] and 0<=k<s.V.shape[2] and (s.force or not s.P[i,j,k]):
            if 'waterlogged' not in p and i<=-14-s.O[1] and wat[i,j,k] and n.endswith(('_fence','_wall','_slab','_stairs','chain','lantern')): p['waterlogged']='true'
            s.V[i,j,k]=s.id(n,**p)
B=Bp(A,O); FALL=np.zeros(A.shape[1:],bool); FALL[:2874-Z0,:1370-X0]=1; B.P=WD|MU|FALL[None]; V=B.V; G=B.gnd(); G0=G.copy(); Zn,Xn=G.shape; gi=lambda x,z:int(G[int(z)-Z0,int(x)-X0]); BE=[]
LAKE=wat[-14-Y0]&(G<-14); zz,xx=np.mgrid[Z0:Z1,X0:X1]; ART=ND.binary_dilation(MU.any(0),iterations=1)|FALL; KP=np.zeros_like(WD); KP0,AR_=KP,KP
noise=ND.gaussian_filter(r.standard_normal(A.shape).astype(np.float32),1.5); noise/=noise.std(); nz=lambda x,y,z: float(noise[int(np.clip(y-Y0,0,V.shape[0]-1)),z-Z0,x-X0]); pick=lambda l:l[int(r.integers(len(l)))]
CL=['light_blue_wool','cyan_wool','white_wool','lime_wool','yellow_wool']; ROAD=['mossy_cobblestone','mossy_cobblestone','cobblestone','mossy_stone_bricks','moss_block']
PLANTS=['short_grass','tall_grass','bush','leaf_litter','fern','dandelion','poppy','moss_carpet','large_fern','oxeye_daisy','cornflower','azure_bluet','allium','flowering_azalea','lily_of_the_valley','firefly_bush']
SKIP=set(map(tuple,json.load(open('_빼기.json')))) if os.path.exists('_빼기.json') else set(); DY=-12
# ───── 1. 길: 물가 골목과 판자길
LAND=[[(1392,2857),(1398,2875),(1396,2892),(1405,2905),(1408,2925),(1403,2940)],[(1398,2872),(1414,2862),(1431,2866),(1436,2884),(1428,2901),(1405,2905)]]
DECKS=[[(1433,2878),(1450,2875),(1468,2880),(1484,2894),(1488,2914),(1478,2934),(1458,2945),(1436,2940),(1420,2931),(1407,2926)],[(1458,2945),(1444,2962),(1424,2976),(1402,2985),(1384,2992),(1375,2996)],[(1488,2914),(1508,2907),(1527,2912)],[(1468,2880),(1474,2862),(1463,2846)],[(1450,2875),(1455,2896),(1449,2916),(1436,2940)],[(1375,2996),(1375,3014),(1385,3031),(1394,3043)]]
def line(ln):
    o=[]
    for (a,b),(c,e) in zip(ln[:-1],ln[1:]):
        n=int(max(abs(c-a),abs(e-b))*2); L_=np.hypot(c-a,e-b)
        for t in np.linspace(0,1,n+1): k=np.sin(t*np.pi)*1.8*np.sin((a+b)*.7); o.append((a+(c-a)*t-(e-b)/L_*k,b+(e-b)*t+(c-a)/L_*k))
    return o
def dist(ls):
    m=np.zeros((Zn,Xn),bool)
    for ln in ls:
        for x,z in line(ln): m[int(round(z))-Z0,int(round(x))-X0]=1
    return ND.distance_transform_edt(~m)
dl,dk=dist(LAND),dist(DECKS); nr=dl; LNL=(dl<=1.9)&~ART&~LAKE; LND=(dk<=1.9)&~ART&(LAKE|ND.binary_dilation(LAKE,iterations=3)|(G<DY))&~LNL; dc=np.minimum(dl,dk)
H=G.astype(float); sm=ND.gaussian_filter(np.where(LAKE,-14,np.minimum(H,-6)),2.6); w=np.clip((5.5-nr)/3.5,0,1); T_=H*(1-w)+sm*w; bd=(nr<5.5)&~ART&~LAKE; T_=np.where(bd,T_,H).round().astype(int)
for _ in range(3): T_=np.where(bd,ND.median_filter(T_,5),T_)
for _ in range(14):
    m=ND.minimum_filter(np.where(nr<5.5,np.maximum(T_,-15),999),footprint=[[0,1,0],[1,1,1],[0,1,0]])+1; T_=np.where(bd&(nr<4.6),np.minimum(T_,m),T_)
T_=np.where(bd,np.maximum(T_,-15),T_)
def terr(i,j,t,top):
    g=int(G[i,j]); x,z=j+X0,i+Z0
    for y in range(t+1,g+1): B.s(x,y,z,'air')
    for y in range(min(g,t),t): B.s(x,y,z,'dirt')
    B.s(x,t,z,top)
    for y in range(max(t,g)+1,max(t,g)+3):
        if NM[V[y-Y0,i,j]] in PLANTS and (t!=g or top!='grass_block'): B.s(x,y,z,'air')
    G[i,j]=t
for i,j in np.argwhere(bd):
    if LNL[i,j]: terr(i,j,int(T_[i,j]),pick(ROAD))
    elif T_[i,j]!=G[i,j]: terr(i,j,int(T_[i,j]),'moss_block' if r.random()<.3 else 'grass_block')
B.force=True
for i,j in np.argwhere(LNL|LND):         # 길 위 나무는 비킴
    y0=int(G[i,j]) if LNL[i,j] else DY
    for y in range(y0+1,y0+4):
        if WD[y-Y0,i,j] or LV[y-Y0,i,j]: V[y-Y0,i,j]=AIR
B.force=False
dL=ND.distance_transform_edt(~LNL); LVL=np.full((Zn,Xn),DY); ii=ND.distance_transform_edt(~LNL,return_indices=True)[1]; ld=G[ii[0],ii[1]]; LVL=np.where(dL<6,np.minimum(DY,ld+np.maximum(1,np.ceil(dL)).astype(int)),DY); shore=~LAKE&(G<DY)
dS,i2=ND.distance_transform_edt(~(shore&(np.abs(zz-3043)<16)),return_indices=True); LVL=np.where(dS<=6,np.minimum(LVL,G0[i2[0],i2[1]]+np.ceil(dS).astype(int)),LVL)
for i,j in np.argwhere(LND):
    x,z=j+X0,i+Z0; y=int(LVL[i,j]); B.s(x,y,z,'spruce_planks' if (x*3+z*5)%7 else 'oak_planks')
    for k in range(1,4): NM[V[y+k-Y0,i,j]] in PLANTS and B.s(x,y+k,z,'air')
    if dk[i,j]>1.2 and (x*2+z*3)%9==0:
        for yy in range(int(G0[i,j])+1,y): B.s(x,yy,z,'stripped_spruce_log')
    G[i,j]=y
LN=LNL|LND; print('물가 골목',int(LNL.sum()),'판자길',int(LND.sum()))
# ───── 2. 집 짓는 함수는 고목 마을 것을 그대로
src=open('../31-0/마을.py',encoding='utf8').read(); src=src[src.index('occ=LN|ART;'):src.index("cand=[]; edge")]; src='\n'.join(l for l in src.split('\n') if not l.startswith('occ=')); q0="                for yy in range(min(g,y)-1,y+1): B.s(X,yy,Z,"; i=src.index(q0); j=src.index('\n',i); src=src[:i]+"                fnd(X,Z,y,u in(u0,u1),v,l,u-u0,av)"+src[j:]
MODE='뭍'
def fnd(X,Z,y,side,v,l,k,av):
    g=int(G0[Z-Z0,X-X0])
    if MODE=='뭍':
        for yy in range(min(g,y)-1,y+1): B.s(X,yy,Z,pick(['mossy_cobblestone','cobblestone','mossy_cobblestone','stone_bricks']))
    else:
        B.s(X,y-1,Z,'stripped_dark_oak_log' if v%3==0 or side else 'spruce_planks',axis=av)
        if (side or k%3==0) and (v%3==0 or v==l-1):
            for yy in range(g+1,y-1): B.s(X,yy,Z,'stripped_spruce_log')
occ=LN|ART; HUT=[]; exec(src)
# ───── 3. 절벽 층층길
exec(open('절벽.py',encoding='utf8').read())
ns=0; sp=np.argwhere(ND.binary_dilation(LNL)&~LN); r.shuffle(sp); used=[]
for i,j in sp:
    if ns>=3: break
    x,z=int(j+X0),int(i+Z0)
    for f,(dx,dz) in DI.items():
        if not LN[i+dz*2,j+dx*2]: continue
        F_=Fr(B,x,0,z,f); q=np.array([(F_.w(u,v)[1]-Z0,F_.w(u,v)[0]-X0) for u in range(-3,4) for v in range(0,4)]); y=gi(x+dx*2,z+dz*2)
        if occ[q[:,0],q[:,1]].any() or np.ptp(G[q[:,0],q[:,1]])>1 or any(B.P[y+1-Y0:y+5-Y0,a,b].any() for a,b in q) or any(abs(x-u)+abs(z-v)<14 for u,v in used): continue
        stall(B,x,y,z,f,CL[ns%5].replace('_wool','')); occ[q[:,0],q[:,1]]=1; used.append((x,z)); ns+=1; break
# ───── 4. 골목집·말뚝집 앉히기
edge=ND.binary_dilation(LN,iterations=3)&~LN; cand=[]
for f,(dx,dz) in DI.items():
    for i,j in np.argwhere(edge):
        if not(6<i<Zn-6 and 6<j<Xn-6 and (LN[i+dz*2,j+dx*2] or LN[i+dz,j+dx])): continue
        for w in(5,6,7,8):
            for l in(6,7,8): cand.append((f,int(j)+X0,int(i)+Z0,w,l))
r.shuffle(cand); cand.sort(key=lambda c:-int(c[3])*int(c[4])+r.integers(0,45)); cnt={'뭍':0,'물':0}; WAT=[]
for f,x,z,w,l in cand:
    x,z,w,l=int(x),int(z),int(w),int(l); dx,dz=DI[f]; hw=w//2; F_=Fr(B,x,0,z,f); c=[F_.w(u,v) for u in(-hw,w-hw-1) for v in(0,l-1)]; x0,x1=min(p[0] for p in c),max(p[0] for p in c); z0,z1=min(p[1] for p in c),max(p[1] for p in c); s=np.s_[z0-Z0:z1-Z0+1,x0-X0:x1-X0+1]
    if occ[s].any() or (x,z,f) in SKIP: continue
    a,b=(x+dx,z+dz) if LN[z+dz-Z0,x+dx-X0] else (x+2*dx,z+2*dz); y=gi(a,b); wt_=LAKE[s].mean(); stilt=wt_>.15 or LND[b-Z0,a-X0]
    if stilt and y!=DY: continue
    g=G0[s]
    if g.max()-y>4 or (not stilt and y-g.min()>4) or (stilt and cnt['물']>=34): continue
    if stilt and r.random()<.25: continue
    lu,lv=w-hw-2,max(1,l//2); 
    if any(B.P[y+1-Y0:y+14-Y0,q[1]-Z0,q[0]-X0].any() for q in [F_.w(lu,lv),F_.w(lu-1,lv)]+[F_.w(u,v) for u in(-1,0,1) for v in(-1,0,1)]): continue
    if B.P[y+1-Y0:y+5-Y0][(slice(None),)+s].mean()>.3: continue
    MODE='물' if stilt else '뭍'; fl=(1+(r.random()<.62)) if stilt else 1+(r.random()<.85)+(r.random()<.35); nest(x,z,f,w,l,int(fl),int(r.integers(1<<20)),y,pick(['박공','박공','이끼','마당'] if stilt else ['마당','박공','이끼','박공'])); occ[s]=1; cnt['물' if stilt else '뭍']+=1
    if (LAKE[s].any()): WAT.append((x,z,f,w,l))
    if not LN[z+dz-Z0,x+dx-X0]:
        for u in(-1,0,1): q=F_.w(u,-1); (LAKE[q[1]-Z0,q[0]-X0] or stilt) and B.s(q[0],y,q[1],'spruce_planks')
print('물가 집',cnt['뭍'],'말뚝집',cnt['물'])
exec(open('물가2.py',encoding='utf8').read()); src3=open('../31-0/마을3.py',encoding='utf8').read().replace("'안_잎새.npz'","'안_물가.npz'"); exec(src3)
boats(); connect(V,V!=A); save('안_물가.npz',B); json.dump(BE,open('_안_엔티티.json','w'),default=int)
