"""31-2 고목 입구 앞 숲마을(시안, 정본 쓰기 0) → 안_숲마을.npz
통나무 굴 → 숲 빈터 마을(그루터기 집) → 뿌리 문 → 폭포 굴 바위 턱 → 고목"""
import sys,time,json,os; sys.path[:0]=['../28-0','../26-0']; from 짓기 import *; from 마무리도구 import *; t0=time.time()
d=np.load('../31-1/_자리.npz'); o=[int(q) for q in d['o']]; X0,X1,Z0,Z1,Y0=1196,1462,2690,2870,-40; A=ids(d['keys'])[d['v'][:114,Z0-o[2]:Z1-o[2],X0-o[0]:X1-o[0]]]; O=(X0,Y0,Z0); ORG=A.copy(); LAB=np.load('_나무.npz')['lab']; CUT=np.load('_나무.npz')['cut']; A=A.copy(); A[np.isin(LAB,CUT)]=AIR; N0=Nm(A); r=np.random.default_rng(312)
WD=N0.end(('_log','_wood')); LV=N0.end('_leaves'); wat=N0.isin(['water']); PROP=N0.end(('_stained_glass','_fence','_planks','_trapdoor','_stairs','_slab','_door'))|N0.isin(['glowstone','red_mushroom_block','mushroom_stem','cave_vines','cave_vines_plant'])
class Bp(Bd):
    P=None; force=False
    def s(s,x,y,z,n,**p):
        i,j,k=int(y)-s.O[1],int(z)-s.O[2],int(x)-s.O[0]
        if 0<=i<s.V.shape[0] and 0<=j<s.V.shape[1] and 0<=k<s.V.shape[2] and (s.force or not s.P[i,j,k]): s.V[i,j,k]=s.id(n,**p)
B=Bp(A,O); B.P=WD|PROP|wat; V=B.V; G=B.gnd(); G0=G.copy(); Zn,Xn=G.shape; BE=[]; HS=[]; gi=lambda x,z:int(G[int(round(z))-Z0,int(round(x))-X0]); zz,xx=np.mgrid[Z0:Z1,X0:X1]
LAKE=wat[-14-Y0]&(G<-14); noise=ND.gaussian_filter(r.standard_normal(A.shape).astype(np.float32),1.4); noise/=noise.std(); nz=lambda x,y,z: float(noise[int(np.clip(y-Y0,0,V.shape[0]-1)),int(np.clip(z-Z0,0,Zn-1)),int(np.clip(x-X0,0,Xn-1))]); pick=lambda l:l[int(r.integers(len(l)))]
n2=ND.gaussian_filter(r.standard_normal((Zn,Xn)),2.2); n2/=n2.std()
PLANTS=['short_grass','tall_grass','bush','leaf_litter','fern','dandelion','poppy','moss_carpet','large_fern','oxeye_daisy','cornflower','azure_bluet','allium','flowering_azalea','lily_of_the_valley','firefly_bush']
TR=np.zeros((Zn,Xn),bool)                      # 나무 밑동
for k in(1,2,3): TR|=np.take_along_axis(WD|PROP,(np.clip(G+k,Y0,60)-Y0)[None],0)[0]
dT=ND.distance_transform_edt(~TR)
def curve(pts,step=.4):
    """점들을 부드럽게 잇는 곡선(캣멀롬)"""
    p=np.array([pts[0]]+list(pts)+[pts[-1]],float); o=[]
    for i in range(1,len(p)-2):
        n=max(2,int(np.linalg.norm(p[i+1]-p[i])/step))
        for t in np.linspace(0,1,n,endpoint=False): o.append(.5*(2*p[i]+(p[i+1]-p[i-1])*t+(2*p[i-1]-5*p[i]+4*p[i+1]-p[i+2])*t*t+(3*p[i]-p[i-1]-3*p[i+1]+p[i+2])*t**3))
    return np.array(o+[p[-1]])
def dmap(cs):
    m=np.zeros((Zn,Xn),bool)
    for c in cs:
        for q in c: i,j=int(round(q[1]))-Z0,int(round(q[0]))-X0; m[np.clip(i,0,Zn-1),np.clip(j,0,Xn-1)]=1
    return ND.distance_transform_edt(~m)
PZ=(1404,2771)
ROADS=[curve(p) for p in([(1368,2747),(1370,2753),(1376,2760),(1387,2765),(1396,2768),PZ],[PZ,(1394,2774),(1384,2776),(1372,2777),(1361,2779),(1353,2784),(1346,2789)],[PZ,(1414,2773),(1427,2775),(1437,2777),(1445,2779)],[PZ,(1409,2762),(1413,2753),(1414,2743),(1405,2731),(1401,2717),(1403,2706)],[PZ,(1410,2779),(1415,2787),(1424,2794),(1431,2795)],[(1368,2716),(1367,2709),(1364,2703)])]
BR=curve([(1337,2769),(1344,2768),(1353,2767),(1363,2768),(1372,2769),(1378,2776),(1381,2784),(1382,2791),(1381,2797),(1380,2801)]); dR=dmap(ROADS); dB=dmap([BR])
# ───── 1. 집 자리: 바라는 곳 둘레에서 나무·길·개울을 비켜 찾음
WANT=[('촌장',1427,2761,7,3),('가게',1391,2756,5.4,2),('나무집',1403,2749,4.7,3),('나무집',1424,2744,4.7,3),('꺾인',1427,2786,5.4,3),('그루',1401,2788,5,2),('그루',1390,2783,4.4,2),('버섯',1441,2788,4.2,2),('통나무',1443,2767,4.3,1),('언덕',1351,2747,6.2,1),('그루',1414,2726,5.2,2),('꺾인',1395,2729,4.8,2),('두그루',1413,2709,5,2),('그루',1394,2709,4.6,1),('언덕',1380,2740,6,1),('그루',1431,2801,4.6,2),('그루',1356,2773,3.8,1),('두그루',1413,2797,4.6,2),('그루',1377,2765,3.8,1),('언덕',1428,2727,5.6,1)]
dP0=np.hypot(xx-PZ[0],zz-PZ[1]); SKIP=set(json.load(open('_빼기.json'))) if os.path.exists('_빼기.json') else set(); PL=[]
for n_,(k,x,z,R,fl) in enumerate(WANT):
    if n_ in SKIP: continue
    best=None; ext=R+(4.5 if k=='두그루' else 4 if k=='통나무' else 1)
    for dx in range(-9,10):
        for dz in range(-9,10):
            a,b=x+dx,z+dz; i,j=b-Z0,a-X0; e=np.hypot(dx,dz)
            if not(12<i<Zn-12 and 12<j<Xn-12) or e>9.5: continue
            if dT[i,j]<ext+(1.4 if R>4.5 else .7) or dR[i,j]<R+2 or dP0[i,j]<R+8.5 or dB[i,j]<R+(3.2 if R>4.5 else 2.4) or any(np.hypot(a-q[1],b-q[2])<R+q[3]+3.6+(3 if '두그루' in(k,q[0]) or '통나무' in(k,q[0]) else 0) for q in PL): continue
            m=(xx-a)**2+(zz-b)**2<=(R+1)**2
            if LAKE[m].any(): continue
            s=np.ptp(G0[m]); 
            if s>5: continue
            c=e+s*1.6+max(0,dR[i,j]-R-7)*.8
            if best is None or c<best[0]: best=(c,a,b)
    if best is None: print('자리 없음',k,x,z); continue
    _,a,b=best; m=(xx-a)**2+(zz-b)**2<=(R+.5)**2; y=int(round(np.median(G0[m]))); q=[]
    for f,(dx,dz) in DI.items():
        u,w=b+dz*int(R+3)-Z0,a+dx*int(R+3)-X0; q.append((dR[u,w]+(40 if dT[u,w]<2 or LAKE[u,w] or dB[u,w]<3 else 0)+abs(int(G0[u,w])-y)*3,f))
    PL.append((k,a,b,R,fl,y,min(q)[1],n_))
print('집 자리',len(PL),[(q[0],q[1],q[2],q[5],q[6]) for q in PL])
# ───── 2. 땅: 집터·개울·길
Tg=G0.astype(float)
for k,x,z,R,fl,y,f,_ in PL:
    e=np.hypot(xx-x,zz-z); w=np.clip((R+5.5-e)/4,0,1); Tg=np.where(w>0,Tg*(1-w)+y*w,Tg)
bed=[int(np.min(G0[int(round(q[1]))-Z0-1:int(round(q[1]))-Z0+2,int(round(q[0]))-X0-1:int(round(q[0]))-X0+2])) for q in BR]; sf=ND.minimum_filter1d(np.array(bed)-1,9); sf=np.minimum.accumulate(sf); sf=np.maximum(sf,-14)
for k in range(1,len(sf)):                     # 한 번에 한 칸씩, 여섯 칸 넘게 평평하게
    pass
DD=np.sqrt(((xx[...,None]-BR[None,None,::3,0])**2+(zz[...,None]-BR[None,None,::3,1])**2)); ix=DD.argmin(-1); SF=sf[::3][ix]; dBr=DD.min(-1); wB=1.5+.45*n2; CH=(dBr<=wB)&~TR&~LAKE&(G0>-14); w=np.clip((5.2-dBr)/3.2,0,1); Tg=np.where((dBr<5.2)&~TR,Tg*(1-w)+np.minimum(Tg,SF+1.2)*w,Tg)
w=np.clip((3.6-dR)/2.2,0,1); sm=ND.gaussian_filter(Tg,2.2); Tg=np.where((w>0)&(dBr>3),Tg*(1-w)+sm*w,Tg); T_=np.where(dT<1.5,G0,Tg.round()).astype(int); T_=np.where(LAKE|(xx<1337)|(G0>4)|(G0-ND.median_filter(G0,9)>3),G0,T_)
TOP={'grass_block':1}
def terr(i,j,t):
    g=int(G[i,j]); x,z=j+X0,i+Z0; top=NM[V[g-Y0,i,j]]; top=top if top in('grass_block','podzol','moss_block','coarse_dirt') else 'grass_block'
    if t<g:
        for y in range(t+1,g+3):
            if y<=g or NM[V[y-Y0,i,j]] in PLANTS: B.s(x,y,z,'air')
    else:
        for y in range(g,t): B.s(x,y,z,'dirt')
        for y in(t+1,t+2): NM[V[y-Y0,i,j]] in PLANTS and B.s(x,y,z,'air')
    B.s(x,t,z,top); G[i,j]=t
for i,j in np.argwhere(T_!=G0): terr(i,j,int(T_[i,j]))
for i,j in np.argwhere(CH):                     # 개울
    x,z=j+X0,i+Z0; s=int(SF[i,j]); g=int(G[i,j])
    for y in range(s+1,max(g,s)+3): NM[V[y-Y0,i,j]] not in('air','water') and not LV[y-Y0,i,j] and B.s(x,y,z,'air')
    B.s(x,s,z,'water'); dp=2 if dBr[i,j]<wB[i,j]-.7 else 1
    if dp==2: B.s(x,s-1,z,'water')
    B.s(x,s-dp,z,pick(['gravel','mossy_cobblestone','clay','stone','gravel'])); B.s(x,s-dp-1,z,'dirt'); G[i,j]=s
for i,j in np.argwhere(ND.binary_dilation(CH)&~CH&~LAKE):    # 둑
    if TR[i,j]: continue
    s=int(max(SF[i+a,j+b] for a,b in((0,1),(0,-1),(1,0),(-1,0)) if CH[i+a,j+b])) if any(CH[i+a,j+b] for a,b in((0,1),(0,-1),(1,0),(-1,0))) else None
    if s is None: continue
    if G[i,j]<s: terr(i,j,s)
    if r.random()<.34: B.s(j+X0,int(G[i,j]),i+Z0,pick(['mossy_cobblestone','stone','andesite','moss_block']))
for i,j in np.argwhere(CH):                     # 떨어지는 물
    s=int(SF[i,j]); u=max([int(SF[i+a,j+b]) for a,b in((0,1),(0,-1),(1,0),(-1,0)) if CH[i+a,j+b]]+[s])
    if u>s:
        for y in range(s+1,u): B.s(j+X0,y,i+Z0,'water',level=8)
        B.s(j+X0,u,i+Z0,'water',level=1)
ROAD=['mossy_cobblestone','mossy_cobblestone','cobblestone','moss_block','coarse_dirt','rooted_dirt','coarse_dirt']; LN=np.zeros((Zn,Xn),bool)
def pave(m,dd,wd):
    for i,j in np.argwhere(m):
        if CH[i,j] or LAKE[i,j] or TR[i,j]: continue
        LN[i,j]=1; e=dd[i,j]/wd
        if r.random()<1.12-.62*e*e: B.s(j+X0,int(G[i,j]),i+Z0,pick(ROAD))
        for y in range(int(G[i,j])+1,int(G[i,j])+5):
            q=NM[V[y-Y0,i,j]]
            if q in PLANTS and r.random()<.93 or LV[y-Y0,i,j]: B.s(j+X0,y,i+Z0,'air')
pave(dR<=1.7+.35*n2,dR,1.7); dP=np.hypot((xx-PZ[0])/1.15,zz-PZ[1])+.8*n2; pave(dP<=5,dP,5)
exec(open('숲마을2.py',encoding='utf8').read()); exec(open('숲마을3.py',encoding='utf8').read())
