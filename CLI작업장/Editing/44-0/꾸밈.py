"""44-0 들판 한 곳을 자연스럽게: 언덕 위 외딴 나무, 비탈에 드러난 바위, 골짜기 작은 못, 빈 집터와 낮은 돌담, 나무 무리, 풀·꽃 흐름. 정본 읽기만 → 본/꾸밈.json(바뀐 칸)
python 꾸밈.py"""
import sys,os; H44=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H44+'/../39-0',H44+'/../37-1']
from 놓기 import *; import 놓기 as N; N.H39=Path(H44+'/본')
CX,CZ=2335,3462; P=판(CX-150,CX+150,CZ-150,CZ+150,-40,80); R=np.random.default_rng(440); H0=P.h.copy()+P.O[1]; TD=Path(H44+'/../../../review/claude/나무분류/나무')
h=lambda x,z:int(P.h[z-P.O[2],x-P.O[0]])+P.O[1]
def seth(x,z,v): P.h[z-P.O[2],x-P.O[0]]=v-P.O[1]
def 결(seed,s):   # 부드러운 얼룩 -1~1
    q=ND.gaussian_filter(np.random.default_rng(seed).standard_normal((300,300)),s,mode='wrap'); return q/np.abs(q).max()
LOCK=np.zeros((300,300),bool)   # 풀을 안 심을 칸
def lock(x,z): LOCK[z-P.O[2],x-P.O[0]]=1
def 비움(x,y,z): return P.soft[P.ix(x,y,z)] or P.g(x,y,z) in('air','short_grass','fern','large_fern','tall_grass','bush','leaf_litter')
# ── 바위: 비스듬한 면 여럿으로 깎은 덩어리 ──
n1,n2,n3=결(1,3),결(2,2),결(3,5)
def 재질(x,y,z,땅):
    a,b,c=n1[(z+y*3)%300,(x+y)%300],n2[(z-y*2)%300,(x+y*2)%300],n3[z%300,x%300]
    if y-땅<=2 and b>.05: return 'mossy_cobblestone'
    return 'andesite' if a>.12 else 'tuff' if a<-.34 else 'cobblestone' if b<-.38 else 'stone'
def 바위(x,z,sx,sy,sz,도,기울=12,묻힘=.35,seed=0,이끼=.5):
    """가운데 (x,z), 반지름 sx·sz, 높이 sy. 결 방향 도(도), 윗면은 한쪽으로 기움"""
    r=np.random.default_rng(seed+77); t=math.radians(도); u=np.array([math.cos(t),math.sin(t)]); v=np.array([-u[1],u[0]]); base=h(x,z); cy=base+1-sy*묻힘
    F=[]   # 면: 안쪽은 n·p<=1
    for k in range(7): a=2*math.pi*(k+r.uniform(-.28,.28))/7; F.append((math.cos(a),r.uniform(.28,.75),math.sin(a),r.uniform(.86,1.06)))
    g=math.radians(기울); F.append((math.sin(g),math.cos(g),math.sin(g)*r.uniform(-.5,.5),r.uniform(.92,1.))); F.append((-.5,.8,r.uniform(-.4,.4),r.uniform(.9,1.05)))
    c={}; m=int(max(sx,sz)+3)
    for i in range(-m,m+1):
        for j in range(-m,m+1):
            a,b=(i*u[0]+j*u[1])/sx,(i*v[0]+j*v[1])/sz
            if abs(a)>1.4 or abs(b)>1.4: continue
            for y in range(int(cy)-4,int(cy+sy)+3):
                w=(y-cy)/sy
                if all(f[0]*a+f[1]*max(w,0)+f[2]*b<=f[3] for f in F) and w>-1.2: c[x+i,y,z+j]=1
    top={}
    for (X,y,Z) in c: top[X,Z]=max(y,top.get((X,Z),-99))
    m0={k:top.get(k,h(*k)) for k in {(X+a,Z+b) for X,Z in top for a in(-1,0,1) for b in(-1,0,1)}}
    for _ in range(2):   # 뾰족한 한 칸 기둥을 눌러 면으로
        m0={k:(int(np.median([m0.get((k[0]+a,k[1]+b),h(k[0]+a,k[1]+b)) for a in(-1,0,1) for b in(-1,0,1)])) if k in top else v) for k,v in m0.items()}
    top={k:m0[k] for k in top}
    for (X,Z),yt in top.items():
        g0=h(X,Z)
        if yt<=g0: continue
        for y in range(g0,yt+1):
            P.put(X,y,Z,재질(X,y,Z,g0))
        q=[top.get((X+a,Z+b),h(X+a,Z+b)) for a,b in((1,0),(-1,0),(0,1),(0,-1))]; lo=min(q); 평=sum(w==yt for w in q)
        if yt-g0<=1 and 평>=2 and r.random()<.75: P.put(X,yt,Z,'grass_block'); P.h[Z-P.O[2],X-P.O[0]]=yt-P.O[1]; r.random()<.4 and 발치.append((X,Z)); continue
        if 평>=3 and r.random()<이끼: P.put(X,yt,Z,'moss_block' if r.random()<.55 or yt-g0<2 else 'mossy_cobblestone'); r.random()<.35 and P.put(X,yt+1,Z,'short_grass' if P.g(X,yt,Z)=='moss_block' else 'air')
        elif lo<yt-0 and 평<=1 and r.random()<.3: P.put(X,yt+1,Z,['stone_slab','andesite_slab','mossy_cobblestone_slab'][int(r.integers(3))])
        P.h[Z-P.O[2],X-P.O[0]]=yt-P.O[1]; lock(X,Z)
        for a in range(-1,2):
            for b in range(-1,2):   # 바위 발치 풀
                if (X+a,Z+b) not in top and not LOCK[Z+b-P.O[2],X+a-P.O[0]] and r.random()<.16: 발치.append((X+a,Z+b))
발치=[]
# ── 못 ──
def 못():
    L=-1; n=결(9,4); W=set()
    for x in range(2284,2322):
        for z in range(3436,3478):
            t=math.radians(-28); a=(x-2301)*math.cos(t)+(z-3456)*math.sin(t); b=-(x-2301)*math.sin(t)+(z-3456)*math.cos(t); d=(a/11.5)**2+((b+1.8*math.sin(a/5.))/6.6)**2+n[z%300,x%300]*.55
            if d<1 and h(x,z)<=1: W.add((x,z,1 if d>.5 else 2 if d>.16 else 3))
    S={(a,b) for a,b,_ in W}
    for _ in range(12): W={w for w in W if all(h(w[0]+a,w[1]+b)>=L or (w[0]+a,w[1]+b) in S for a in(-1,0,1) for b in(-1,0,1))}; S={(a,b) for a,b,_ in W}
    for x,z,dp in sorted(W):
        for y in range(L+1,h(x,z)+3): P.put(x,y,z,'air')
        for e in range(dp): P.put(x,L-e,z,'water')
        u=n2[z%300,x%300]; P.put(x,L-dp,z,'clay' if u>.35 else 'gravel' if u<-.3 else 'mud'); P.put(x,L-dp-1,z,'dirt') if P.soft[P.ix(x,L-dp-1,z)] else None; seth(x,z,L-dp); lock(x,z); P.wet[z-P.O[2],x-P.O[0]]=1
        if dp>=2 and R.random()<.3: P.put(x,L-dp+1,z,'seagrass')
        elif dp==1 and R.random()<.08: P.put(x,L+1,z,'lily_pad')
    rim={(x+a,z+b) for x,z in S for a in(-1,0,1) for b in(-1,0,1)}-S; n4=결(12,3)
    for x,z in rim:
        k=h(x,z); near=any((x+a,z+b) in S for a,b in((1,0),(-1,0),(0,1),(0,-1))); u=n4[z%300,x%300]
        if k==L and near and u>.22: [P.put(x,L+1+e,z,'sugar_cane') for e in range(int(R.integers(2,4)))]; lock(x,z)
        elif k==L and u<-.45: P.put(x,L,z,'mud' if R.random()<.6 else 'gravel'); lock(x,z)
        elif k>=L and R.random()<.3: 발치.append((x,z))
    for x,z in list(rim)[:]:
        if h(x,z)==L and n4[z%300,x%300]>.0 and not LOCK[z-P.O[2],x-P.O[0]] and R.random()<.4: P.put(x,L+1,z,'firefly_bush'); lock(x,z)
    return len(S)
# ── 나무(사용자 샘플) ──
WOODS=('oak','spruce','birch','jungle','acacia','dark_oak','mangrove','cherry','pale_oak'); 잎=[]
def 나무(t,x,z,k,내림=0):
    d=np.load(TD/f'{t}.npz',allow_pickle=True); v=d['v']; C=[]
    for i,q in enumerate(d['pal']):
        q=str(q); s=q.split('[')[0].replace('minecraft:',''); p=dict(w.split('=') for w in q[:-1].split('[')[1].split(',')) if '[' in q else {}
        if s=='air' or s.endswith(('_wool','_sign')): continue
        for w in WOODS:
            if s.startswith(w+'_') and not s.endswith('_leaves'): s='oak'+s[len(w):]; break
        if s=='birch_leaves': s='oak_leaves'   # 자작 금지
        if s.endswith('_leaves'): p={'persistent':'true','distance':p.get('distance','7')}
        ys,zs,xs=np.nonzero(v==i); C+=[(int(a),int(y)-75,int(b),s,p) for y,b,a in zip(ys,zs,xs) if y>=75]
    lo=[(a,b) for a,y,b,s,p in C if y==0 and s.endswith(('_log','_wood'))] or [(a,b) for a,y,b,s,p in C if y==0]; mx,mz=(int(round(np.mean(q))) for q in zip(*lo)); B=[rot(a-mx,b-mz,k) for a,b in lo]; Y=min(h(x+a,z+b) for a,b in B)+1-내림
    for a,y,b,s,p in C:
        u,w=rot(a-mx,b-mz,k); q=P.ix(x+u,Y+y,z+w); cur=P.g(x+u,Y+y,z+w)
        if s.endswith('_leaves'): 비움(x+u,Y+y,z+w) and P.put(x+u,Y+y,z+w,s,**p)
        else: P.V[q]=bid(s,turn(p,k))
    for a,b in B:
        g=h(x+a,z+b); [P.put(x+a,y,z+b,'oak_wood' if 1 else '') for y in range(g+1,Y)]; P.g(x+a,g,z+b)=='grass_block' and P.put(x+a,g,z+b,'dirt'); lock(x+a,z+b)
        for c in range(-3,4):
            for e in range(-3,4): R.random()<.22 and 발치.append((x+a+c,z+b+e))
    r=max(math.hypot(a-mx,b-mz) for a,y,b,s,p in C); 잎.append((x,z,r)); return t,(x,Y,z),round(r,1)
# ── 집터(돌로 쌓은 작은 농가, 서쪽 박공·굴뚝만 온전) ──
def 집터(ox,oz,Y):
    M=lambda:['cobblestone','cobblestone','mossy_cobblestone','stone_bricks','cracked_stone_bricks','andesite'][int(R.integers(6))]; W,D=12,9   # x 0..11, z 0..8 ; Y=바닥 칸 높이
    def q(x,y,z,n,**a): P.put(ox+x,Y+y,oz+z,n,**a)
    for x in range(-1,W+1):
        for z in range(-1,D+1):
            X,Z=ox+x,oz+z; g=h(X,Z); 안=0<=x<W and 0<=z<D
            if not 안 and g>=Y-1 and g<=Y: continue
            if 안:
                for y in range(Y+1,max(g,Y)+4): P.put(X,y,Z,'air')
                for y in range(min(g,Y),Y+1): P.put(X,y,Z,M() if x in(0,W-1) or z in(0,D-1) else 'dirt')
                seth(X,Z,Y); lock(X,Z)
    top=lambda x,z:{0:5}.get(x) if x==0 else (5 if x<4 else 4 if x<6 else 3 if x<7 else 2 if x<9 else 1) if z==0 else ((3 if x<6 else 2 if x<7 else 1 if x<9 else 0) if z==D-1 else (1 if z<4 else 2 if z<6 else 0))
    for x in range(W):
        for z in range(D):
            if not(x in(0,W-1) or z in(0,D-1)): continue
            for y in range(1,top(x,z)+1): q(x,y,z,M())
    for k,y in enumerate((6,7,8,9)):   # 서쪽 박공
        for z in range(k+(k>0),D-k-(k>0)): q(0,y,z,M())
    for y in(2,3): q(0,y,6,'air')   # 박공 창
    q(0,4,6,'spruce_log',axis='z')
    for y in(2,3): q(3,y,0,'air')   # 북쪽 창
    for y in(1,2): q(4,y,D-1,'air')
    for x in(3,4,5): q(x,3,D-1,'stripped_spruce_log',axis='x')   # 문 위 가로대
    for y in range(1,12):   # 굴뚝(박공 바깥)
        for z in(2,3,4): (y<8 or z==3 or y<10 and z==4) and q(-1,y,z,M())
    for z in(2,3,4):
        for y in range(h(ox-1,oz+z)-Y,1): q(-1,y,z,M())
    q(0,1,3,'air'); q(0,2,3,'air'); q(-1,1,3,'campfire',lit=False,facing='east'); q(0,3,3,'stripped_spruce_log',axis='z'); q(0,3,2,'stripped_spruce_log',axis='z'); q(0,3,4,'stripped_spruce_log',axis='z'); q(0,0,3,'bricks'); q(1,0,3,'bricks'); q(1,0,2,'bricks')
    for x in range(0,6): q(x,9,4,'stripped_spruce_log',axis='x') if x<5 else None   # 마룻대와 남은 서까래·지붕
    for x in range(0,5):
        for k in range(5):   # 북쪽 지붕만 남음
            if x in(1,2) or x==3 and k<4 or x==4 and k<2 or x==0: q(x,5+k,-1+k if k else -1,'spruce_stairs',facing='south',half='bottom')
    for k in range(4): k<3 and q(1,8-k,5+k,'spruce_stairs',facing='north',half='bottom'); q(0,8-k,5+k,'spruce_stairs',facing='north',half='bottom')
    q(3,5,0,'stripped_spruce_log',axis='x'); q(4,5,0,'stripped_spruce_log',axis='x')
    for x in range(1,W-1):   # 바닥
        for z in range(1,D-1):
            if P.g(ox+x,Y,oz+z)=='bricks': continue
            n='spruce_planks' if x<5 and R.random()<.8 else 'coarse_dirt' if R.random()<.25 and x<8 else 'grass_block'; q(x,0,z,n); n=='grass_block' and LOCK.__setitem__((oz+z-P.O[2],ox+x-P.O[0]),False); n=='grass_block' and R.random()<.5 and 발치.append((ox+x,oz+z))
    for i,(a,b) in enumerate(((6,3),(7,4),(8,4),(9,5))): q(a,1,b,'stripped_spruce_log',axis='x'); lock(ox+a,oz+b)   # 떨어진 들보
    q(1,1,1,'barrel',facing='up'); q(2,1,1,'decorated_pot') if 0 else None; q(1,8,4,'lantern',hanging=True); q(1,1,6,'moss_carpet'); q(3,1,5,'moss_carpet'); q(2,1,6,'spruce_stairs',facing='west')
    for a,b,c in((12,2,1),(13,3,1),(12,4,2),(13,4,1),(12,5,1),(14,5,1),(10,9,1),(9,9,1),(10,7,1),(13,7,1),(11,10,1),(8,10,1)):   # 동남쪽으로 무너진 돌
        X,Z=ox+a,oz+b; g=h(X,Z); [P.put(X,g+e,Z,M()) for e in range(1,c+1)]; R.random()<.5 and P.put(X,g+c+1,Z,'mossy_cobblestone_slab'); P.g(X,g,Z)=='grass_block' and P.put(X,g,Z,'dirt'); lock(X,Z)
    X,Z=ox+12,oz+3; P.put(X,h(X,Z),Z,'dirt'); P.put(X,h(X,Z)+1,Z,'mossy_cobblestone'); lock(X,Z)   # 돌 틈 한 칸 구덩이 막음
    for a,b in((4,9),(4,10),(5,11),(5,12),(4,13),(6,14)):   # 문 앞 디딤돌 흔적
        X,Z=ox+a,oz+b; P.put(X,h(X,Z),Z,['cobblestone','mossy_cobblestone','gravel'][int(R.integers(3))]); P.put(X,h(X,Z)+1,Z,'air'); lock(X,Z)
def 돌담(pts,틈):
    L=[]
    for (a,b),(c,d) in zip(pts,pts[1:]):
        m=max(abs(c-a),abs(d-b)); L+=[(round(a+(c-a)*t/m),round(b+(d-b)*t/m)) for t in range(m)]
    o=[]
    for i,(x,z) in enumerate(dict.fromkeys(L)):
        o.append((x,z)); 
        if o[1:] and abs(o[-2][0]-x)+abs(o[-2][1]-z)==2: o.insert(-1,(o[-2][0],z))
    w=결(21,2.5)
    for i,(x,z) in enumerate(o):
        if LOCK[z-P.O[2],x-P.O[0]] or any(a<=i<=b for a,b in 틈): 
            (not LOCK[z-P.O[2],x-P.O[0]]) and R.random()<.25 and (P.put(x,h(x,z)+1,z,'mossy_cobblestone_slab'),lock(x,z)); continue
        g=h(x,z); u=w[i%300,7]; P.g(x,g,z)=='grass_block' and P.put(x,g,z,'dirt'); P.put(x,g+1,z,['cobblestone','mossy_cobblestone','andesite','cobblestone'][int(R.integers(4))]); u>.1 and P.put(x,g+2,z,['cobblestone_wall','mossy_cobblestone_slab','cobblestone_slab'][int(R.integers(3))]); lock(x,z)
        for s in((1,0),(-1,0),(0,1),(0,-1)): R.random()<.3 and 발치.append((x+s[0],z+s[1]))
def 쓰러진나무(x,z,dx,L):
    for i in range(L): g=h(x+i*dx,z); y=h(x,z)+1; P.put(x+i*dx,max(y,g+1),z,'oak_log',axis='x'); lock(x+i*dx,z); R.random()<.45 and P.put(x+i*dx,max(y,g+1)+1,z,'moss_carpet' if R.random()<.7 else 'brown_mushroom' if 0 else 'moss_carpet')
    P.put(x-2*dx,h(x-2*dx,z)+1,z,'oak_log',axis='y'); lock(x-2*dx,z)
# ── 놓기 ──
def 땅바꿈(x,z,v):
    g=h(x,z); t=P.g(x,g,z); 
    for y in range(min(g,v),max(g,v)+3): P.put(x,y,z,'air') if y>v else P.put(x,y,z,'dirt')
    P.put(x,v,z,t if P.nat[z-P.O[2],x-P.O[0]] else 'grass_block'); seth(x,z,v)
def 비탈고르기():
    w=P.wet&LOCK; d=ND.distance_transform_edt(~w); ok=~(ND.binary_dilation(P.art|P.trunk,np.ones((3,3)),iterations=2)|P.wet|P.leaf|LOCK); yy,xx=np.mgrid[:300,:300]; near=np.hypot(xx-CX+P.O[0],yy-CZ+P.O[2])<92; n=0; wob=결(41,3)
    for j,i in np.argwhere(ok&(d<11)):   # 못가는 완만하게
        t=int(round(.2+(d[j,i]-1)*(.5+.3*wob[j,i]))); x,z=i+P.O[0],j+P.O[2]
        if h(x,z)>t: 땅바꿈(x,z,max(t,-1)); n+=1
    for _ in range(4):   # 두 칸 넘는 흙벽은 아래를 한 칸씩 돋움
        q=ND.maximum_filter(P.h,footprint=np.array([[0,1,0],[1,1,1],[0,1,0]])); J=np.argwhere(ok&near&(q-P.h>=2)&(d>1.5))
        for j,i in J: 땅바꿈(i+P.O[0],j+P.O[2],int(P.h[j,i])+P.O[1]+1); n+=1
    return n
print('못',못(),'비탈',비탈고르기())
for a in ((2327,3455,10,7,6.5,78,16,.4,1),(2326,3443,7,5,5,60,13,.4,2),(2332,3467,8,5,5,102,14,.4,3),(2319,3451,4,4,3,70,15,.35,4),(2321,3463,4.5,3.5,3,110,12,.35,5),(2316,3458,2.3,2.4,2,20,14,.3,6),(2314,3446,2,1.8,1.6,130,10,.3,7),(2317,3437,2.8,2.6,2.2,40,12,.3,8),
          (2352,3455,3.4,3,2.6,30,12,.35,9),(2355,3458,1.8,1.6,1.5,80,10,.3,10),(2366,3443,2.4,2.2,2,150,14,.3,11),(2290,3445,2.6,2.2,2,20,12,.35,12),(2312,3466,1.6,1.5,1.4,60,10,.3,13),(2376,3462,4,3.6,3,95,14,.35,14),(2379,3467,2,1.9,1.7,10,10,.3,15),(2372,3466,1.6,1.3,1.3,10,10,.3,16)): 바위(*a[:5],a[5],a[6],a[7],seed=a[8])
집터(2338,3480,6)
돌담([(2337,3488),(2330,3492),(2318,3492),(2306,3486),(2294,3488)],[(7,9),(19,24),(33,35)]); 돌담([(2350,3484),(2358,3488),(2364,3496),(2363,3506)],[(9,12),(20,22)])
for t in (('t325',2359,3447,0,1),('t194',2296,3424,1,0),('t095',2309,3416,2,0),('t082',2286,3432,0,0),('t199',2304,3429,1,0),('t202',2317,3424,3,0),('t071',2280,3421,0,0),('t253',2283,3449,2,0),('t243',2362,3489,1,0),('t180',2372,3500,1,0),('t082',2383,3492,2,0),('t078',2377,3509,0,0)): print(나무(*t))
쓰러진나무(2300,3436,1,7)
# ── 풀·꽃: 얼룩이 아니라 흐름(바람결 방향으로 긴 무리), 가장자리는 지금 들판으로 옅어짐 ──
def 흐름(seed,a,b,도):
    q=np.random.default_rng(seed).standard_normal((420,420)); q=ND.gaussian_filter(q,(a,b)); q=ND.rotate(q,도,reshape=False,order=1)[60:360,60:360]; return (q-q.mean())/q.std()
G1,G2,G3,G4,G5=흐름(31,4,12,25),흐름(32,4,10,40),흐름(33,5,11,10),흐름(34,4,8,60),흐름(35,3,7,30); cnt={}
def 심기(x,z,n,키큰=False):
    y=h(x,z)+1
    if P.g(x,y-1,z)!='grass_block' or not P.soft[P.ix(x,y,z)] or LOCK[z-P.O[2],x-P.O[0]] or P.V[P.ix(x,y,z)]!=P.A[P.ix(x,y,z)]: return
    if 키큰:
        if not P.soft[P.ix(x,y+1,z)]: return
        P.put(x,y,z,n,half='lower'); P.put(x,y+1,z,n,half='upper')
    else:
        if P.g(x,y+1,z) in('tall_grass','large_fern') : P.put(x,y+1,z,'air')
        P.put(x,y,z,n)
    lock(x,z); cnt[n]=cnt.get(n,0)+1
for x,z in 발치: abs(x-CX)<140 and abs(z-CZ)<140 and (심기(x,z,'tall_grass',True) if R.random()<.3 else 심기(x,z,'short_grass' if R.random()<.75 else 'fern'))
for z in range(CZ-95,CZ+96):
    for x in range(CX-95,CX+96):
        i,j=z-P.O[2],x-P.O[0]; w=np.clip((93-math.hypot(x-CX,z-CZ))/30,0,1); u=R.random(); near=min((math.hypot(x-a,z-b)-r*.8 for a,b,r in 잎),default=99)
        if w<=0 or LOCK[i,j]: continue
        y=h(x,z)
        if near<0 and u<.10*w: 심기(x,z,'fern'); continue
        if near<2 and u>.72 and R.random()<w: 심기(x,z,'leaf_litter'); continue
        if G2[i,j]>1.25 and y>5: u<.34*w and 심기(x,z,'oxeye_daisy'); 
        elif G3[i,j]>1.45 and y<=6: u<.30*w and 심기(x,z,'cornflower')
        elif G4[i,j]>1.7: u<.28*w and 심기(x,z,'poppy')
        elif G5[i,j]>1.75: u<.3*w and 심기(x,z,'azure_bluet')
        if not LOCK[i,j] and G1[i,j]>.25: R.random()<(.14+.22*min(G1[i,j],2))*w and (심기(x,z,'tall_grass',True) if G1[i,j]>1.5 and R.random()<.4 else 심기(x,z,'short_grass'))
print('풀',cnt)
# 마무리(독립 검토): 따로 만든 난수라 풀·꽃 자리는 그대로
r9=np.random.default_rng(4401); nn=lambda M:np.array([k in M for k in io.REG.names+['?']])
J=np.argwhere(nn({'leaf_litter'})[P.V]&(P.V!=P.A))
for y,z,x in J: P.V[y,z,x]=bid('leaf_litter',dict(facing=돌[int(r9.integers(4))],segment_amount=int(r9.integers(1,5))))
for y in(3,4,5): P.put(2303,y,3436,'air')   # 쓰러진 줄기가 부러진 틈
for y,z,x in np.argwhere(nn({'tall_grass','large_fern','sunflower','rose_bush','peony','lilac'})[P.V]):   # 짝 잃은 두 칸 식물
    k=io.REG.keys[int(P.V[y,z,x])]; up='half=upper' in k; o=io.REG.names[int(P.V[y-1 if up else y+1,z,x])]
    if o!=io.REG.names[int(P.V[y,z,x])]: P.V[y,z,x]=AIR; print('짝 잃은 풀 걷음',x+P.O[0],y+P.O[1],z+P.O[2])
hard=np.array([k.endswith(('_log','_wood','_planks','bricks','cobblestone')) or k in('stone','andesite','tuff','barrel','moss_block') for k in io.REG.names+['?']])
for y,z,x in np.argwhere(nn({'grass_block'})[P.V[:-1]]&hard[P.V[1:]]&(P.V[1:]!=P.A[1:])): P.V[y,z,x]=bid('dirt')
so=~TT['air'][P.V]&~TT['plant'][P.V]&~TT['fluid'][P.V]; L_,c_=ND.label(so,np.ones((3,3,3))); g_=np.isin(L_,np.unique(L_[0])); f_=so&~g_&(P.V!=P.A); P.V[f_]=AIR; print('뜬 잎 걷음',int(f_.sum()))
P.말.append(dict(것='들판 시범',집='꾸밈',x=CX,y=h(CX,CZ)+1,z=CZ,돌림=0)); P.저장('꾸밈')
