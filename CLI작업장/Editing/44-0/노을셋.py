"""바스락노을숲 세 곳 시안(정본 읽기만): 개울목(단풍 든 물굽이)·금빛나무(언덕의 큰 나무)·나무꾼(그루터기 빈터). python 노을셋.py <이름…>"""
import 들도구 as D; from 들도구 import *
큰=['t022','t253','t254','t151','t054','t021']; 중=['t019','t020','t024','t200','t023','t245']; 작=['t242','t243','t244','t202','t201']
def 잡(r,L): return L[int(r.integers(len(L)))]
a1,a2=결(401,2.4),결(402,6)
def 막힘(x,z,r):
    i,j=z-P.O[2],x-P.O[0]; q=np.s_[max(i-r,0):i+r+1,max(j-r,0):j+r+1]; return P.art[q].any() or P.trunk[q].any() or P.wet[q].any() or D.LOCK[q].any()
def 무리(cx,cz,rx,rz,n,틈,목록,피=()):
    """둘레에 나무 n그루. 피=[(x,z,r)…] 비워 둘 곳"""
    c=0
    for _ in range(3000):
        if c>=n: break
        a,r=R.uniform(0,2*math.pi),math.sqrt(R.random()); x,z=int(cx+rx*r*math.cos(a)),int(cz+rz*r*math.sin(a)); t=잡(R,목록)
        if 막힘(x,z,2) or any(math.hypot(x-p,z-q)<틈+.35*w for p,q,w in D.잎) or any(math.hypot(x-p,z-q)<w for p,q,w in 피) or P.leaf[z-P.O[2]-2:z-P.O[2]+3,x-P.O[0]-2:x-P.O[0]+3].any(): continue
        나무(t,x,z,int(R.integers(4))); c+=1
    return c
def 낙엽(밀=.75,번짐=9):
    """수관 밑은 빽빽하게, 바깥은 바람결 따라 흩어지게. 짙은 곳 밑은 회백토"""
    g=흐름(403,2.5,9,35); CX,CZ=D.CX,D.CZ
    for z in range(CZ-92,CZ+93):
        for x in range(CX-92,CX+93):
            i,j=z-P.O[2],x-P.O[0]
            if D.LOCK[i,j] or P.wet[i,j]: continue
            s=min((math.hypot(x-a,z-b)-r for a,b,r in D.잎),default=99); w=min(1,max(0,(92-math.hypot(x-CX,z-CZ))/25)); d=밀*(1 if s<-2 else max(0,1-(s+2)/번짐))*(.75+.3*g[i,j])*w
            if R.random()<d:
                y=h(x,z)
                if P.g(x,y,z)!='grass_block' or not P.soft[P.ix(x,y+1,z)]: continue
                심기(x,z,'leaf_litter')
                if s<-1.5 and a2[z%300,x%300]>.12 and P.g(x,y+1,z)=='leaf_litter': P.put(x,y,z,'podzol')
def 버섯(x,z,n):
    y=h(x,z)
    if P.g(x,y,z) in('grass_block','podzol','dirt') and P.soft[P.ix(x,y+1,z)] and not D.LOCK[z-P.O[2],x-P.O[0]]: P.put(x,y,z,'podzol'); P.soft[P.ix(x,y+2,z)] and P.g(x,y+2,z)!='air' and P.put(x,y+2,z,'air'); P.put(x,y+1,z,n); lock(x,z)
def 이끼(x,z,n=None):
    if P.g(x,h(x,z),z) not in('grass_block','gravel','coarse_dirt','dirt','podzol') or D.LOCK[z-P.O[2],x-P.O[0]]: return
    y=h(x,z); P.put(x,y,z,'moss_block'); P.soft[P.ix(x,y+2,z)] and P.g(x,y+2,z)!='air' and P.put(x,y+2,z,'air'); P.put(x,y+1,z,n or 'air'); lock(x,z)
def 땅위(x,z,n,**p): P.put(x,h(x,z)+1,z,n,**p); lock(x,z)
def 비움칸(x,z,t): [P.put(x,y,z,'air') for y in range(h(x,z)+1,h(x,z)+t+1) if P.g(x,y,z)!='air' and P.soft[P.ix(x,y,z)]]
def 개울목():
    global P,R
    P=D.P=열기(2955,2176,5510,-40,60); R=D.R; print('비탈',비탈()); W=-3; e=결(411,4); 물칸=set()
    for z in range(2160,2200):
        for x in range(2930,2982):
            u,v=x-2954,z-2181; t=math.radians(38); a,b=u*math.cos(t)+v*math.sin(t),-u*math.sin(t)+v*math.cos(t); q=math.hypot(a/13.5,b/7.2)+.28*e[z%300,x%300]+.12*math.sin(a*.55+.7)
            if q<1 and not P.trunk[z-P.O[2]-1:z-P.O[2]+2,x-P.O[0]-1:x-P.O[0]+2].any() and not P.art[z-P.O[2],x-P.O[0]]: 물칸.add((x,z,q))
    K={(x,z) for x,z,q in 물칸}
    for x,z,q in 물칸:
        g=h(x,z); d=1 if q>.82 else 2 if q>.5 else 3; [P.put(x,y,z,'air') for y in range(W+1,g+3) if P.g(x,y,z)!='air']; [P.put(x,y,z,'water') for y in range(W-d+1,W+1)]; u=a1[z%300,x%300]; P.put(x,W-d,z,'gravel' if u>.0 else 'clay' if u<-.45 else 'dirt' if u<-.2 else 'sand'); P.put(x,W-d-1,z,'stone'); seth(x,z,W-d); lock(x,z); P.wet[z-P.O[2],x-P.O[0]]=1
        d>1 and R.random()<.2 and P.put(x,W-d+1,z,'seagrass'); d==1 and R.random()<.05 and P.put(x,W+1,z,'lily_pad')
    wet=lambda x,z:bool(P.wet[z-P.O[2],x-P.O[0]])
    for x,z in K:
        for a,b in((1,0),(-1,0),(0,1),(0,-1)):
            if not wet(x+a,z+b) and h(x+a,z+b)<W: 땅바꿈(x+a,z+b,W)
    for _ in range(3):   # 물가를 한 칸씩 낮게
        for z in range(2150,2212):
            for x in range(2920,2995):
                if wet(x,z) or D.LOCK[z-P.O[2],x-P.O[0]] or P.trunk[z-P.O[2],x-P.O[0]] or P.art[z-P.O[2],x-P.O[0]]: continue
                s=min(math.hypot(x-p,z-q) for p,q in K); lim=W+int(max(0,s/2.6+1.5*a2[z%300,x%300]+.5*a1[z%300,x%300])); s<14 and h(x,z)>max(W,lim) and 땅바꿈(x,z,h(x,z)-1)
    # 징검돌: 못 허리를 비스듬히 건넘
    돌=['stone','andesite','mossy_cobblestone','cobblestone']; L=[]
    for i in range(0,26): L.append((round(2944+i*.62),round(2171+i*.86+1.4*math.sin(i*.5))))
    for i,(x,z) in enumerate(dict.fromkeys(L)):
        if i%3==2 or not wet(x,z): continue
        for y in range(h(x,z)+1,W+1): P.put(x,y,z,잡(R,돌))
        P.g(x,W+1,z)=='lily_pad' and P.put(x,W+1,z,'air')
    # 쓰러져 걸친 통나무 다리(동쪽 개울)
    xs=2988; y=-1   # 양 끝은 둑에 박히고 가운데만 물 위에 걸침
    for z in range(2178,2200):
        for dx in(0,1):
            X=xs+dx+(z-2178)//7
            if h(X,z)>y+1 or P.trunk[z-P.O[2],X-P.O[0]]: continue
            [P.put(X,yy,z,'air') for yy in range(y+1,y+4) if P.g(X,yy,z)!='air' and P.soft[P.ix(X,yy,z)]]
            if h(X,z)==y+1: P.put(X,y+1,z,'air')
            P.put(X,y,z,'oak_log',axis='z'); dx==0 and R.random()<.45 and P.put(X,y+1,z,'moss_carpet'); lock(X,z)
    for a in((2966,2172,3.6,2.6,2.7,40,14,.4,91),(2971,2176,2.2,1.9,1.8,110,12,.38,92),(2939,2190,2.8,2.1,2.2,150,13,.4,93),(2938,2168,2,1.6,1.7,20,12,.35,94),(2980,2193,2.2,1.7,1.8,70,12,.36,95)): 바위(*a[:8],seed=a[8],이끼=.6)
    피=[(2954,2181,13),(2989,2187,7),(2966,2172,6)]
    for t,x,z,k in(('t254',2958,2164,0),('t253',2970,2191,2),('t151',2978,2172,3)): print(t,'막힘' if 막힘(x,z,1) else 나무(t,x,z,k))
    print('나무',무리(2955,2146,34,13,9,6,중+큰,피),무리(2915,2182,10,22,4,6,중+작,피),무리(2966,2212,30,9,5,6,중+작,피),무리(3010,2172,14,10,4,6,중,피),무리(2955,2165,50,26,7,4,작,피))
    KA=np.array(list(K)); G=결(412,3)
    for z in range(2150,2212):
        for x in range(2920,2995):
            s=np.hypot(KA[:,0]-x,KA[:,1]-z).min(); v=G[z%300,x%300]
            if 0<s<8 and v>s*.07-.02: u=R.random(); 이끼(x,z,'fern' if u<.2 else 'moss_carpet' if u<.3 else None)
            elif 0<s<3 and not wet(x,z) and v<-.3 and P.g(x,h(x,z),z)=='grass_block' and not D.LOCK[z-P.O[2],x-P.O[0]]: 비움칸(x,z,2); P.put(x,h(x,z),z,'gravel'); lock(x,z)
    for x,z in((2961,2168),(2962,2167),(2944,2177),(2956,2160),(2973,2190),(2969,2194),(2980,2176)): 버섯(x,z,'brown_mushroom' if (x+z)%2 else 'red_mushroom')
    낙엽(.72,8); 풀밭([('azure_bluet',1.9,.2,(-20,20)),('orange_tulip',2.1,.22,(-20,20))],풀=('short_grass','large_fern'),빽=.7,반=88); 끝('개울목','단풍 든 물굽이')
def 금빛나무():
    global P,R
    P=D.P=열기(3562,2046,5520,-10,95); R=D.R; X,Z=3564,2042; H0=h(X,Z)+2; 새={}
    for z in range(Z-26,Z+27):
        for x in range(X-26,X+27):
            r=math.hypot(x-X,z-Z)*(1+.16*a2[z%300,x%300]); w=np.clip(1-(r-5)/15,0,1); w=w*w*(3-2*w); v=int(round(h(x,z)+(H0-h(x,z))*w))
            if v!=h(x,z): 새[x,z]=v
    for (x,z),v in 새.items(): 땅바꿈(x,z,v)
    print('비탈',비탈(),'밑동 높이',h(X,Z)); print(나무('t303',X,Z,1,내림=1))
    for k in range(9):   # 드러난 뿌리
        a=2*math.pi*k/9+R.uniform(-.25,.25); L=int(R.integers(6,13)); x,z=X+2.5*math.cos(a),Z+2.5*math.sin(a)
        for i in range(L):
            a+=R.uniform(-.3,.3); x+=math.cos(a); z+=math.sin(a); p,q=int(round(x)),int(round(z)); y=h(p,q)
            if P.g(p,y,q) not in('grass_block','dirt'): continue
            if i<L*.45 and P.soft[P.ix(p,y+1,q)]: P.put(p,y+1,q,'oak_wood',axis='x' if abs(math.cos(a))>.7 else 'z')
            else: P.put(p,y,q,'oak_wood' if i<L*.8 else 'rooted_dirt',**({'axis':'x' if abs(math.cos(a))>.7 else 'z'} if i<L*.8 else {})); P.soft[P.ix(p,y+1,q)] and P.g(p,y+1,q)!='air' and P.put(p,y+1,q,'air')
            lock(p,q)
    # 아래쪽 턱을 받치는 바위와 비탈의 굴러 내린 돌
    for a in((3580,2054,5,4.2,3.6,55,12,.45,101),(3573,2062,3.4,2.8,2.6,20,13,.42,102),(3586,2046,2.6,2.2,2,95,12,.4,103),(3596,2068,2.4,1.9,1.9,10,12,.38,104),(3583,2074,1.9,1.6,1.6,60,12,.36,105),(3545,2029,3.2,2.3,2.5,140,13,.42,106),(3606,2083,2,1.7,1.7,30,12,.36,107)): 바위(*a[:8],seed=a[8],이끼=.45)
    # 밟아 닳은 디딤돌: 남쪽 아래에서 올라옴, 드문드문
    for i in range(0,40):
        t=i/39; x=round(3548+9*t+5*math.sin(t*5)); z=round(2104-50*t)
        if i%3==1 or R.random()<.18 or D.LOCK[z-P.O[2],x-P.O[0]]: continue
        for p in((x,z),(x+1,z)) if R.random()<.6 else ((x,z),):
            if P.g(p[0],h(*p),p[1])=='grass_block': 비움칸(*p,2); P.put(p[0],h(*p),p[1],잡(R,['stone','mossy_cobblestone','andesite','cobblestone'])); lock(*p)
    피=[(X,Z,30),(3552,2078,9),(3550,2098,8)]
    print('나무',무리(3608,2030,10,26,6,6,중,피),무리(3588,2112,24,10,7,6,중+작,피),무리(3506,2096,16,18,6,6,중,피),무리(3506,2030,10,22,4,7,작,피),무리(3560,2075,55,45,7,5,작,피))
    for _ in range(26): a,r=R.uniform(0,6.28),R.uniform(4,15); x,z=int(X+r*math.cos(a)),int(Z+r*math.sin(a)); R.random()<.35 and 버섯(x,z,잡(R,['brown_mushroom','red_mushroom','brown_mushroom']))
    낙엽(.8,12); 풀밭([('dandelion',1.7,.2,(0,60)),('oxeye_daisy',1.9,.2,(0,60))],풀=('short_grass','tall_grass'),빽=.75,반=90); 끝('금빛나무','언덕의 금빛 큰 나무')
def 나무꾼():
    global P,R
    P=D.P=열기(2585,2178,5530,-45,60); R=D.R; print('비탈',비탈()); cx,cz=2586,2180
    def 고름(x0,x1,z0,z1,Y):
        for x in range(x0-1,x1+2):
            for z in range(z0-1,z1+2): h(x,z)!=Y and 땅바꿈(x,z,Y); 비움칸(x,z,5)
    med=lambda x0,x1,z0,z1:int(np.median([h(x,z) for x in range(x0,x1+1) for z in range(z0,z1+1)]))
    # 움막: 앞(남동)이 트인 외쪽지붕
    x0,x1,z0,z1=2570,2576,2166,2170; Y=med(x0,x1,z0,z1); 고름(x0,x1,z0,z1,Y)
    for x in range(x0,x1+1):
        for z in range(z0,z1+1): P.put(x,Y,z,잡(R,['coarse_dirt','coarse_dirt','spruce_planks','packed_mud'])); lock(x,z)
    for x in(x0,x1): [P.put(x,y,z0,'oak_log',axis='y') for y in(Y+1,Y+2)]; [P.put(x,y,z1,'oak_log',axis='y') for y in range(Y+1,Y+4)]; [P.put(x,y,z,'spruce_planks') for z in range(z0+1,z1) for y in(Y+1,Y+2) if not(x==x1 and z==z1-1)]; [P.put(x,Y+3,z,'spruce_planks') for z in(z1-2,z1-1)]
    for x in range(x0+1,x1): [P.put(x,y,z0,'spruce_planks') for y in(Y+1,Y+2) if not(x==2573 and y==Y+2)]
    P.put(x0,Y+3,z1-3,'spruce_slab',type='bottom'); P.put(x1,Y+3,z1-3,'spruce_slab',type='bottom')
    for x in range(x0-1,x1+2):   # 지붕: 뒤에서 앞으로 반 칸씩 높아짐
        for z,(y,t) in {z0-1:(2,'top'),z0:(3,'bottom'),z0+1:(3,'top'),z0+2:(4,'bottom'),z0+3:(4,'bottom'),z1:(4,'top'),z1+1:(4,'top')}.items():
            if (x,z) in((2575,z0+1),(2576,z0+1)) : continue
            P.put(x,Y+y,z,'mossy_cobblestone_slab' if R.random()<.0 else 'spruce_slab',type=t)
    P.put(x0+1,Y+1,z0+1,'hay_block',axis='x'); P.put(x0+2,Y+1,z0+1,'hay_block',axis='x'); P.put(x1-1,Y+1,z0+1,'barrel',facing='up'); P.put(x1-1,Y+1,z0+2,'crafting_table'); P.put(x0+1,Y+1,z1-1,'barrel',facing='south')
    # 꺼진 모닥불과 통나무 걸상
    f=(2579,2175); 고름(f[0]-1,f[0]+1,f[1]-1,f[1]+1,h(*f)); P.put(f[0],h(*f)+1,f[1],'campfire',lit='false',facing='north',signal_fire='false',waterlogged='false'); lock(*f)
    for x,z,a in((2579,2178,'x'),(2580,2178,'x'),(2576,2175,'z'),(2576,2176,'z')): 비움칸(x,z,2); P.put(x,h(x,z)+1,z,'stripped_oak_log',axis=a); lock(x,z)
    for a in(-1,0,1):
        for b in(-1,0,1): (a or b) and P.put(f[0]+a,h(*f),f[1]+b,잡(R,['coarse_dirt','gravel','coarse_dirt'])); lock(f[0]+a,f[1]+b)
    # 숯가마: 흙으로 덮은 둥근 더미, 남쪽 아궁이
    kx,kz=2603,2171; Y=med(kx-4,kx+4,kz-4,kz+4); 고름(kx-4,kx+4,kz-4,kz+4,Y)
    for x in range(kx-5,kx+6):
        for z in range(kz-5,kz+6):
            r=math.hypot(x-kx,z-kz)+.35*a1[z%300,x%300]
            if r<5.4: P.put(x,Y,z,잡(R,['coarse_dirt','coarse_dirt','gravel','dirt'])); lock(x,z)
            for y in range(1,5):
                q=math.hypot(r/4.1,(y-.6)/4.)
                if q<1: P.put(x,Y+y,z,잡(R,['coarse_dirt','packed_mud','dirt','coarse_dirt','rooted_dirt','packed_mud']) if q>.62 else 'air'); lock(x,z)
    for z in range(kz+2,kz+6):
        for dx in(0,): P.put(kx+dx,Y+1,z,'air'); z<kz+4 and P.put(kx+dx,Y+2,z,'air')
    [P.put(kx,y,kz,'air') for y in(Y+3,Y+4)]; P.put(kx-1,Y+1,kz-1,'coal_block'); P.put(kx+1,Y+1,kz-1,'coal_block'); P.put(kx,Y+1,kz-1,'black_terracotta'); P.put(kx,Y+1,kz,'campfire',lit='false',facing='north',signal_fire='false',waterlogged='false')
    for x,z in((kx-5,kz+4),(kx-6,kz+3),(kx-6,kz+4)): 비움칸(x,z,2); 땅위(x,z,'coal_block' if x==kx-6 and z==kz+4 else 'black_terracotta')
    # 쌓아 둔 통나무 세 더미
    def 더미(x,z,ax,L,단):
        for a in range(-1,L+1):
            for b in range(-1,단+1): X,Z_=(x+a,z+b) if ax=='x' else (x+b,z+a); h(X,Z_)!=h(x,z) and 땅바꿈(X,Z_,h(x,z)); 비움칸(X,Z_,4)
        g=h(x,z)
        for k in range(단):
            for b in range(k,단):
                if k and (b-k)%2==0 and b+1>단: continue
                for a in range(L):
                    if k==단-1 and a in(0,): continue
                    X,Z_=(x+a,z+b-(k+1)//2) if ax=='x' else (x+b-(k+1)//2,z+a)
                    P.put(X,g+1+k,Z_,'oak_log' if (b+k)%3 else 'dark_oak_log',axis=ax); lock(X,Z_)
        for a in(0,L-1):
            for b in(-1,단): X,Z_=(x+a,z+b) if ax=='x' else (x+b,z+a); P.put(X,g+1,Z_,'oak_fence'); P.put(X,g+2,Z_,'oak_fence') if b==-1 else None; lock(X,Z_)
    더미(2588,2163,'x',7,4); 더미(2612,2184,'z',6,4); 더미(2570,2190,'x',6,3)
    # 톱질대
    sx,sz=2592,2178; 고름(sx,sx+4,sz,sz,h(sx+2,sz)); g=h(sx+2,sz)
    for a in(1,3): P.put(sx+a,g+1,sz,'oak_fence')
    for a in range(5): P.put(sx+a,g+2,sz,'stripped_oak_log',axis='x'); lock(sx+a,sz)
    # 그루터기
    n=0; 피=[(2573,2168,8),(2603,2171,9),(2579,2175,6),(2594,2178,5),(2591,2165,7),(2613,2187,6),(2573,2191,6)]; 그=[]
    for _ in range(4000):
        if n>=22: break
        a,r=R.uniform(0,6.28),R.uniform(6,34); x,z=int(cx+r*1.15*math.cos(a)),int(cz+r*math.sin(a))
        if 막힘(x,z,2) or any(math.hypot(x-p,z-q)<w for p,q,w in 피) or any(math.hypot(x-p,z-q)<6 for p,q in 그): continue
        굵=R.random()<.4; C=[(x,z)]+([(x+1,z),(x,z+1),(x+1,z+1)] if 굵 else []); g=min(h(*c) for c in C)
        for p,q in C: 비움칸(p,q,2); [P.put(p,y,q,'oak_log' if y==g+1 else 'oak_wood',axis='y') for y in range(g+1,g+2)]; lock(p,q)
        for p,q in((x-1,z),(x,z-1),(x+(2 if 굵 else 1),z),(x,z+(2 if 굵 else 1))):
            if R.random()<.35 and h(p,q)==g and not D.LOCK[q-P.O[2],p-P.O[0]]: 버섯(p,q,잡(R,['brown_mushroom','red_mushroom'])) if R.random()<.4 else 이끼(p,q,'moss_carpet' if R.random()<.5 else 'fern')
        if R.random()<.3: P.put(x,g+2,z,'moss_carpet')
        그.append((x,z)); n+=1
    print('그루터기',n)
    for x,z,d_,L in((2598,2193,25,9),(2560,2178,100,8)):   # 아직 안 치운 줄기
        t=math.radians(d_); C=list(dict.fromkeys((round(x+math.cos(t)*i),round(z+math.sin(t)*i)) for i in range(L))); ax='x' if abs(math.cos(t))>.7 else 'z'; y0=int(np.median([h(*c) for c in C]))+1
        for p,q in C: 비움칸(p,q,2); [P.put(p,y,q,'dirt') for y in range(h(p,q)+1,y0)] if y0-h(p,q)<=2 else None; P.put(p,max(y0,h(p,q)+1),q,'oak_log',axis=ax); lock(p,q)
    # 수레바퀴 자국: 남쪽으로 나가며 옅어짐
    for i in range(0,60):
        t=i/59; x=2590+10*math.sin(t*2.4)+t*6; z=2184+i
        for o in(-1,2):
            p=round(x+o)
            if R.random()<.95-t*.85 and not D.LOCK[z-P.O[2],p-P.O[0]] and P.g(p,h(p,z),z)=='grass_block': 비움칸(p,z,2); P.put(p,h(p,z),z,'coarse_dirt'); lock(p,z)
    for a in((2622,2170,2.8,2.1,2.2,60,13,.4,111),(2557,2196,2.4,1.9,2,120,12,.38,112)): 바위(*a[:8],seed=a[8],이끼=.5)
    피+=[(cx,cz,27),(2602,2215,8),(2606,2235,8)]
    print('나무',무리(2580,2140,40,13,9,6,큰+중,피),무리(2540,2180,14,30,8,6,큰+중,피),무리(2634,2185,15,32,8,6,중+큰,피),무리(2580,2226,40,14,8,6,중,피),무리(2586,2180,62,52,9,4,작,피))
    낙엽(.7,9); 풀밭([('azure_bluet',1.9,.2,(-30,30)),('poppy',2.1,.18,(-30,30))],풀=('short_grass','tall_grass'),빽=.75,반=90); 끝('나무꾼','그루터기 빈터')
if __name__=='__main__':
    import subprocess; ks=sys.argv[1:] or ['개울목','금빛나무','나무꾼']
    if len(ks)==1: print('==',ks[0]); globals()[ks[0]]()
    else: [print(p.communicate()[0][-1300:]) for p in [subprocess.Popen([sys.executable,'-W','ignore','-X','utf8',H44+'/노을셋.py',k],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf8') for k in ks]]
