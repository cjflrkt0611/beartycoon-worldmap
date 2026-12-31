"""39-0 새벽녘 북동문 → 강 → 사막 어귀 약 1.1km 길목 시범: 작은 볼거리 9 + 다음이 보이는 표지 3. python 길목.py → 길목.json
길은 내지 않음(마을 사이 길 없음 규칙). 재료는 지역마다: 서쪽 풀밭 = 이끼 돌·가문비, 강 건너 사바나 = 아카시아·황토, 협곡 어귀 = 붉은 사암"""
from 놓기 import *
FL=['poppy','cornflower','oxeye_daisy','azure_bluet','allium','dandelion']
def gy(P,x,z): return P.y(x,z)
def 덮(P,x,z,*L,깊=0):
    """그 칸 땅 위에 차례로 쌓음. L: (이름,속성)"""
    y=gy(P,x,z); i,j,k=P.ix(x,y,z)
    for e in range(1,max(4,len(L)+2)):
        if P.soft[i+e,j,k]: P.V[i+e,j,k]=AIR
    for e,q in enumerate(L): n,a=(q,{}) if isinstance(q,str) else q; P.put(x,y+1+e-깊,z,n,**a)
    if L and 깊==0 and P.g(x,y,z)=='grass_block' and not (L[0] if isinstance(L[0],str) else L[0][0]) in FL+['fern','short_grass','poppy','bush','potted_poppy','moss_carpet','leaf_litter']: P.put(x,y,z,'dirt')
    P.used[j,k]=1
def 겉(P,x,z,n,**a):
    y=gy(P,x,z); P.put(x,y,z,n,**a); i,j,k=P.ix(x,y+1,z); P.V[i,j,k]=AIR if P.soft[i,j,k] else P.V[i,j,k]
def 평평(P,x,z,r,R,ok,큰=0,dh=2):
    for w in(0,1,2,4,7):
        try: q=_평평(P,x,z,r,R,ok,w,dh); w and print('   높이 차',dh+w); return q
        except AssertionError: pass
    raise SystemExit(f'자리 없음 {x},{z} r{r}')
def _평평(P,x,z,r,R,ok,큰=0,dh=2):
    """(x,z) 둘레 R 안에서 반지름 r 원판이 가장 고른 자리"""
    ox,oy,oz=P.O; best=None; rr=int(np.ceil(r)); yy,xx=np.mgrid[-rr:rr+1,-rr:rr+1]; D=np.argwhere(xx**2+yy**2<=r*r)-rr
    for a in range(x-R,x+R+1,2):
        for b in range(z-R,z+R+1,2):
            j,k=b-oz,a-ox
            if not(rr<j<P.h.shape[0]-rr-1 and rr<k<P.h.shape[1]-rr-1): continue
            J=D+[j,k]
            if not ok[J[:,0],J[:,1]].all(): continue
            q=P.h[J[:,0],J[:,1]]; s=float(q.std())*3+(q.max()-q.min())*.6+math.hypot(a-x,b-z)*.035
            if q.max()-q.min()<=dh+큰 and (best is None or s<best[0]): best=(s,a,b)
    assert best,('자리 없음',x,z,r); return best[1],best[2]
def 기록(P,n,x,z,멀=10,위=4.2,돌림=0,종류='볼거리'): P.말.append(dict(집=종류,것=n,x=int(x),y=gy(P,x,z)+1,z=int(z),돌림=돌림,멀=멀,위=위)); print(종류,n,(x,gy(P,x,z)+1,z))
def 꽃고리(P,x,z,r):
    for t in range(0,360,9):
        R=5+.45*math.sin(math.radians(t*3)); a,b=int(round(x+R*math.cos(math.radians(t)))),int(round(z+R*math.sin(math.radians(t)))); 덮(P,a,b,FL[(t//9)%6] if t%27 else 'moss_carpet')
        if r.random()<.6: a,b=int(round(x+(R+1)*math.cos(math.radians(t+4)))),int(round(z+(R+1)*math.sin(math.radians(t+4)))); 덮(P,a,b,FL[int(r.integers(6))])
    for i,t in enumerate((10,75,130,200,262,318)):   # 드문드문 이끼 낀 돌
        a,b=int(round(x+6.8*math.cos(math.radians(t)))),int(round(z+6.8*math.sin(math.radians(t)))); 덮(P,a,b,'mossy_cobblestone',*([('mossy_cobblestone_wall',{})] if i in(1,4) else [('mossy_cobblestone_slab',{})] if i==2 else []))
    덮(P,x,z,('stripped_oak_log',dict(axis='y')),'potted_oxeye_daisy'); 덮(P,x+1,z+1,('spruce_stairs',dict(facing='west')))
def 수레(P,x,z,r):
    K=Kit(); W='spruce'
    for u in(-1,0,1):
        for v in(-1,0,1): K.p(u,0,v,W+'_slab',type='top') if v<1 else K.p(u,0,v,W+'_slab')
    for v in(-1,0): K.p(-2,0,v,W+'_trapdoor',facing='west',open=True)
    K.p(-2,1,-1,W+'_trapdoor',facing='west',open=True); K.p(3,0,1,W+'_trapdoor',facing='north',half='bottom'); K.p(4,0,1,W+'_trapdoor',facing='north',half='bottom')   # 빠져 누운 바퀴
    K.p(0,0,2,W+'_fence').p(0,0,3,W+'_fence'); K.p(-1,1,-1,'hay_block',axis='x').p(0,1,-1,'barrel',facing='east'); K.p(1,1,-1,'hay_block',axis='y')
    y=gy(P,x,z)+1; P.놓(K,x,z,1,y)
    for a,b,L in((4,-3,['pumpkin']),(5,0,['pumpkin']),(3,-5,['melon']),(6,-2,[('barrel',dict(facing='north'))]),(-4,3,[('hay_block',dict(axis='z'))]),(5,3,[('spruce_log',dict(axis='x'))]),(7,1,['pumpkin'])): 덮(P,x+a,z+b,*L)
    for t in range(4,15):   # 끊긴 바퀴 자국
        for s in(-1,1):
            if r.random()<.72: 겉(P,x-t,z+s+int(t>9),'coarse_dirt')
def 종탑(P,x,z,r,H=19):
    y=gy(P,x,z)+1; K=Kit(); L='stripped_spruce_log'
    for a in range(-2,3):
        for b in range(-2,3): K.p(a,-1,b,'cobblestone' if (a+b)%2 else 'mossy_cobblestone')
    for a in(-2,2):
        for b in(-2,2):
            K.p(a,0,b,'cobblestone').p(a,1,b,'cobblestone_wall')
            for h in range(2,H): K.p(a,h,b,'spruce_log',axis='y')
    for h in(5,12,H-1):
        for t in(-1,0,1): K.p(t,h,-2,L,axis='x').p(t,h,2,L,axis='x').p(-2,h,t,L,axis='z').p(2,h,t,L,axis='z')
    for t in(-1,0,1): K.p(t,H-1,0,L,axis='x')
    K.p(0,H-2,0,'bell',attachment='ceiling',facing='south'); K.p(-1,H-2,-1,'air')
    for d in range(0,4):   # 뾰족지붕
        R=3-d
        for a in range(-R,R+1):
            for b in range(-R,R+1):
                if max(abs(a),abs(b))==R:
                    if R==0: K.p(a,H+d,b,'dark_oak_planks'); continue
                    f='south' if b==-R else 'north' if b==R else 'east' if a==-R else 'west'
                    if abs(a)==R and abs(b)==R: K.p(a,H+d,b,'dark_oak_slab',type='bottom')
                    else: K.p(a,H+d,b,'dark_oak_stairs',facing=f)
    K.p(0,H+4,0,'spruce_fence').p(0,H+5,0,'lantern')
    for a,b in((-2,-2),(2,2)): K.p(a*1,4,b,'spruce_log',axis='y')
    K.p(-1,11,2,'lantern',hanging=True).p(-1,4,-2,'lantern',hanging=True).p(1,4,2,'lantern',hanging=True)
    P.놓(K,x,z,0,y,여유=26)
def 나루(P,x,z,d,r,길이=9,W='spruce',배=True):
    """물가 (x,z)에서 d(±x)쪽 물로 뻗은 낡은 선착장"""
    ox,oy,oz=P.O; j=z-oz; k=x-ox; wl=[i for i in range(P.V.shape[0]) if P.fl[i,j,k+d*7]]; w=wl[-1]+oy; print('물 높이',w,'물가 땅',gy(P,x-d,z))
    for t in range(-2,길이):
        for s in(-1,0,1):
            if t>1 and (t,s) in((4,1),(6,-1),(길이-1,0),(길이-1,1)): continue     # 빠진 널
            i=P.ix(x+d*t,w,z+s)
            if t<2 and gy(P,x+d*t,z+s)>w: continue
            P.put(x+d*t,w+1,z+s,W+'_slab',type='bottom')
        if t%3==1:
            for s in(-2,2):
                e=w+1
                while e>w-9 and (P.fl[P.ix(x+d*t,e,z+s)] or P.soft[P.ix(x+d*t,e,z+s)]): P.put(x+d*t,e,z+s,W+'_log',axis='y') if e<=w else None; e-=1
                P.put(x+d*t,w+1,z+s,W+'_fence'); (t==1 or t==길이-2) and s==2 and P.put(x+d*t,w+2,z+s,'lantern')
    if 배:   # 매어 둔 조각배(앞뒤가 들린 통배)
        a,b=x+d*5,z+4+(0)
        for t in range(-2,3):
            if abs(t)<2: P.put(a+t,w+1,b-1,W+'_trapdoor',facing='north',open=True,half='bottom'); P.put(a+t,w+1,b+1,W+'_trapdoor',facing='south',open=True,half='bottom'); P.put(a+t,w,b,W+'_slab',type='top',waterlogged=True)
            else: P.put(a+t,w+1,b,W+'_stairs',facing='east' if t>0 else 'west',half='top'); P.put(a+t,w,b,W+'_slab',type='top',waterlogged=True)
        P.put(a,w+1,b,'barrel',facing='up')
def 말뚝(P,x,z,r):
    """강 건너: 그물 말리는 시렁·엎어 둔 배·통나무 의자·꺼진 모닥불"""
    K=Kit(); W='acacia'
    for a in(-3,0,3): K.p(a,0,-2,W+'_fence').p(a,1,-2,W+'_fence').p(a,2,-2,W+'_fence')
    for a in(-2,-1,1,2): K.p(a,2,-2,W+'_fence'); (a in(-2,1,2)) and K.p(a,1,-2,'brown_wool' if 0 else 'cobweb') if 0 else None
    for a in(-2,-1,2): K.p(a,1,-2,'iron_bars')
    K.p(0,0,1,'campfire',lit=False).p(-2,0,1,'acacia_log',axis='z').p(-2,0,2,'acacia_log',axis='z').p(2,0,0,'acacia_stairs',facing='east').p(3,0,1,'barrel',facing='up')
    for a in(0,1,2,3): K.p(a,0,4,'spruce_stairs',facing='south',half='bottom').p(a,0,5,'spruce_stairs',facing='north',half='bottom')
    P.놓(K,x,z,1,gy(P,x,z)+1)
def 돌탑(P,x,z,r):
    M=['cobblestone','andesite','granite','stone']; m=lambda:M[int(r.integers(4))]
    for a,b,h,R in((0,0,5,1),(4,2,3,0),(-3,4,2,0),(3,-4,2,0)):
        if R:
            for u in(-1,0,1):
                for v in(-1,0,1): 덮(P,x+a+u,z+b+v,*[m() for _ in range(h if not(u or v) else 2 if not(u and v) else 1)])
            y=gy(P,x+a,z+b)+1
            for u,v in((1,0),(-1,0),(0,1),(0,-1)): r.random()<.6 and P.put(x+a+u,y+2,z+b+v,'cobblestone_wall' if (u+v)>0 else 'granite_wall')
            P.put(x+a,y+h,z+b,'andesite_wall'); P.put(x+a,y+h+1,z+b,'smooth_stone_slab')
        else: 덮(P,x+a,z+b,*[m() for _ in range(h-1)],'andesite_wall','cobblestone_slab')
    for _ in range(9): a,b=int(r.integers(-6,7)),int(r.integers(-6,7)); abs(a)+abs(b)>4 and (덮(P,x+a,z+b,'cobblestone_slab') if r.random()<.5 else 겉(P,x+a,z+b,'coarse_dirt'))
    덮(P,x-1,z+3,('lantern',{}))
def 천장대(P,x,z,r,H=23):
    y=gy(P,x,z)+1; K=Kit()
    for u in(-1,0,1):
        for v in(-1,0,1):
            K.p(u,-1,v,'cobblestone'); (u or v) and K.p(u,0,v,'granite_stairs' if u*v==0 else 'granite_slab',**(dict(facing={(1,0):'west',(-1,0):'east',(0,1):'north',(0,-1):'south'}[u,v]) if u*v==0 else {}))
    for h in range(H): K.p(0,h,0,'stripped_acacia_log',axis='y')
    K.p(0,H,0,'acacia_fence').p(0,H+1,0,'lantern'); C=['orange_wool','yellow_wool','white_wool']
    for i in range(1,7):   # 동쪽(사막)으로 나부끼는 천 자락
        for h in range(3 if i<3 else 2 if i<6 else 1): K.p(i,H-1-h-(i//3),int(i in(3,4))-int(i==6),C[(h+i//4)%3])
    Z=lambda i:int(i in(3,4))-int(i==6)
    for i in range(2,7):   # 꺾이는 데는 앞 칸 줄에도 한 겹 두어 면으로 닿게
        if Z(i)!=Z(i-1): [K.p(i,q,Z(i-1),K.b[i,q,Z(i)][0].replace('minecraft:','')) for q in range(H) if (i,q,Z(i)) in K.b and (i-1,q,Z(i-1)) in K.b]
    P.놓(K,x,z,0,y,여유=26)
    덮(P,x+3,z+2,('acacia_log',dict(axis='x'))); 덮(P,x+4,z+2,('acacia_log',dict(axis='x')))
def 담(P,x,z,r):
    """무너진 농가: ㄱ자 담, 문간, 화덕, 내려앉은 들보"""
    M=['mossy_cobblestone','cobblestone','stone_bricks','cracked_stone_bricks','mossy_stone_bricks','granite']; H=lambda t:max(0,int(round(2.2+1.4*math.sin(t*.9+.5)+r.normal(0,.45))))
    for t in range(12):
        if t not in(4,5): 덮(P,x-6+t,z-4,*[M[int(r.integers(6))] for _ in range(min(4,H(t)))])
    for t in range(1,9): 덮(P,x-6,z-4+t,*[M[int(r.integers(6))] for _ in range(min(4,H(t+3)))])
    for t in(1,2,5): 덮(P,x+5,z-4+t,*[M[int(r.integers(6))] for _ in range(1+(t==1))])
    for h in(0,1,2,3): y=gy(P,x+2,z-3)+1; P.put(x+2,y+h,z-3,'bricks'); h<3 and P.put(x+4,y+h,z-3,'bricks') if h<2 else None
    덮(P,x+3,z-3,('campfire',dict(lit=False,facing='south')))
    for t in range(6): 덮(P,x-4+t,z-1+t//2,*(['cobblestone_slab'] if 0 else []),('stripped_oak_log',dict(axis='x')))
    for a,b,n in((0,2,'coarse_dirt'),(1,2,'gravel'),(-2,3,'coarse_dirt'),(2,1,'coarse_dirt'),(-3,2,'packed_mud'),(-4,1,'packed_mud'),(1,-2,'packed_mud'),(0,-2,'packed_mud'),(2,-1,'packed_mud'),(3,0,'packed_mud')): 겉(P,x+a,z+b,n)
    for a,b in((-5,2),(-4,3),(4,1),(-7,-2),(7,-3),(3,3)): 덮(P,x+a,z+b,'bush' if r.random()<.5 else 'short_grass')
    덮(P,x-5,z-3,'decorated_pot'); 덮(P,x+3,z+2,'cobblestone_slab'); 덮(P,x+7,z,'mossy_cobblestone')
def 샘(P,x,z,r):
    """협곡 앞 마지막 샘: 바위 틈에서 물이 나와 고임"""
    y=int(np.median([gy(P,x+a,z+b) for a in range(-4,5) for b in range(-3,4)])); S=['red_sandstone','terracotta','smooth_red_sandstone','orange_terracotta','granite']; q=lambda:S[int(r.integers(5))]
    for a in range(-7,8):
        for b in range(-6,7):
            d=math.hypot(a/4.3,b/3.2)+.12*math.sin(math.atan2(b,a)*3+1); X,Z=x+a,z+b
            if d>1.42: continue
            j=P.ix(X,0,Z); g=gy(P,X,Z)
            for e in range(y+1,g+3): P.put(X,e,Z,'air')
            for e in range(g,y+1): P.put(X,e,Z,'dirt')
            if d<1: P.put(X,y,Z,'water',level=0); P.put(X,y-1,Z,'water',level=0) if d<.5 else P.put(X,y-1,Z,'clay' if r.random()<.5 else 'sand' if 0 else 'coarse_dirt'); d<.5 and P.put(X,y-2,Z,'clay')
            else: P.put(X,y,Z,'grass_block' if r.random()<.6 else 'coarse_dirt'); P.put(X,y-1,Z,'dirt')
            P.h[j[1],j[2]]=y-P.O[1]; P.used[j[1],j[2]]=1
    for a,b,h in((-4,-4,3),(-3,-4,4),(-2,-4,3),(-5,-3,2),(-1,-4,2),(-3,-5,3),(-4,-5,2),(0,-4,1),(-5,-4,1),(-2,-5,2)):
        for e in range(h): P.put(x+a,y+1+e,z+b,q())
        P.put(x+a,y,z+b,q())
    P.put(x-2,y+2,z-4,'water',level=0); P.put(x-2,y+3,z-4,q()); P.put(x-2,y+2,z-5,q()); P.put(x-2,y+2,z-3,'water',level=1); P.put(x-2,y+1,z-3,'water',level=8); P.put(x-2,y,z-3,'water',level=0); P.put(x-2,y-1,z-3,'clay')
    for a,b in((4,1),(4,-1),(3,3),(-4,2)):
        j=P.ix(x+a,y,z+b); wet=any(P.g(x+a+u,y,z+b+v)=='water' for u,v in((1,0),(-1,0),(0,1),(0,-1)))
        if P.g(x+a,y,z+b)!='water' and wet: P.put(x+a,y,z+b,'grass_block'); [P.put(x+a,y+1+e,z+b,'sugar_cane') for e in range(2+int(r.random()<.5))]
    P.put(x+1,y+1,z+1,'lily_pad'); P.put(x-2,y+1,z+1,'lily_pad') if P.g(x-2,y,z+1)=='water' else None
    for a,b in((5,0),(2,4),(-1,4),(6,2),(-5,1)): 덮(P,x+a,z+b,'short_grass' if a%2 else 'bush') if P.g(x+a,y,z+b)=='grass_block' else None
    덮(P,x+5,z+3,('acacia_log',dict(axis='x'))); 덮(P,x+6,z+3,('acacia_log',dict(axis='x')))
def 연기탑(P,x,z,r,H=9):
    """협곡 어귀 붉은 돌탑 위 연기(건초 위 모닥불 = 높은 연기)"""
    y=gy(P,x,z)+1; K=Kit(); S=['red_sandstone','cut_red_sandstone','terracotta','smooth_red_sandstone']
    for h in range(-1,H):
        R=2 if h<2 else 1.5 if h<5 else 1
        for a in(-2,-1,0,1,2):
            for b in(-2,-1,0,1,2):
                if max(abs(a),abs(b))<=int(R) and not(R!=1 and abs(a)==2 and abs(b)==2) or (R==1.5 and abs(a)+abs(b)<=1): K.p(a,h,b,S[int(r.integers(4))])
    for a in range(-2,3):
        for b in range(-2,3):
            if max(abs(a),abs(b))==2 and not(abs(a)==2 and abs(b)==2): K.p(a,H-1,b,'red_sandstone_stairs',half='top',facing='south' if b==-2 else 'north' if b==2 else 'east' if a==-2 else 'west') ; K.p(a,H,b,'red_sandstone_wall' if (a+b)%2==0 else 'red_sandstone_slab')
            elif max(abs(a),abs(b))<2: K.p(a,H,b,'cut_red_sandstone')
    K.p(0,H,0,'hay_block',axis='y').p(0,H+1,0,'campfire',lit=True,signal_fire=True)
    for h in range(H+1): K.p(2 if h<2 else 2,h,0,'ladder',facing='east') if h>=2 and h<H-1 else None
    P.놓(K,x,z,0,y,여유=16)
    for a,b in((4,1),(-4,2),(3,-4),(-3,-3)): 덮(P,x+a,z+b,'red_sandstone_slab' if a>0 else 'red_sandstone')
def 우리(P,x,z,r):
    """양치기 돌우리: 둥근 막돌 담, 한쪽 트임, 짚 덮은 그늘막"""
    for t in range(0,360,7):
        if 60<t<95: continue
        a,b=int(round(x+6.2*math.cos(math.radians(t)))),int(round(z+5.6*math.sin(math.radians(t)))); j=P.ix(a,0,b)
        if P.used[j[1],j[2]]: continue
        덮(P,a,b,'cobblestone' if t%21 else 'mossy_cobblestone',*(['cobblestone_wall'] if r.random()<.55 else []))
    for a in(-3,-1,1):
        for b in(-4,-2): y=gy(P,x-1,z-3)+1; (a!=-1) and [P.put(x+a,gy(P,x+a,z+b)+1+e,z+b,'acacia_fence') for e in range(y+2-gy(P,x+a,z+b)-1)]
    y=gy(P,x-1,z-3)+1
    for a in range(-4,3):
        for b in range(-5,-1): P.put(x+a,y+2,z+b,'hay_block',axis='x') if (a+b)%5 else P.put(x+a,y+2,z+b,'acacia_slab')
    for a,b,L in((-2,-4,[('hay_block',dict(axis='x'))]),(0,-4,[('barrel',dict(facing='up'))]),(3,2,[('hay_block',dict(axis='y')),]),(-3,2,[('composter',dict(level=3))]),(-4,1,[('water_cauldron',dict(level=2))])): 덮(P,x+a,z+b,*L)
    for _ in range(10): a,b=int(r.integers(-4,5)),int(r.integers(-1,4)); (not P.used[P.ix(x+a,0,z+b)[1:]]) and 겉(P,x+a,z+b,'coarse_dirt')
def 통나무(P,x,z,r):
    """쓰러진 큰 통나무와 버섯, 쉬어 간 자리"""
    for t in range(-6,7):
        s=int(round(t*.35)); 
        for b in(0,1): 덮(P,x+t,z+s+b,('oak_log',dict(axis='x')),*([('oak_log',dict(axis='x'))] if t<4 and not(b and t%4==0) else []))
        t%3==0 and P.put(x+t,gy(P,x+t,z+s)+3 if t<4 else gy(P,x+t,z+s)+2,z+s,'moss_carpet')
    for b in(-1,2): 덮(P,x-7,z-2+b,('oak_wood',dict(axis='x')),'mangrove_roots' if 0 else 'oak_wood')
    for a,b,n in((-3,3,'brown_mushroom'),(-1,4,'red_mushroom'),(2,4,'brown_mushroom'),(0,-3,'fern'),(3,-2,'fern'),(-5,-4,'red_mushroom'),(5,4,'fern')): 겉(P,x+a,z+b,'podzol'); 덮(P,x+a,z+b,n)
    for a,b in((-2,3),(1,4),(-4,3),(2,-3)): 겉(P,x+a,z+b,'podzol')
    덮(P,x+4,z+6,('stripped_oak_log',dict(axis='y')),'lantern')
def 물가(P,z,x0,x1,d):
    """z 줄에서 x0→x1 로 가다 처음 물을 만나는 x"""
    j=z-P.O[2]
    for x in range(x0,x1,1 if x1>x0 else -1):
        if P.wet[j,x-P.O[0]]: return x
if __name__=='__main__':
    X=[(3560,4100),(4030,4560)]; r=np.random.default_rng(391); ALL=[]
    P=판(3480,4500,2790,3170,-40,130); C=사람칸(); ok=~ND.binary_dilation(P.art|P.trunk|P.wet|P.leaf,np.ones((3,3)),iterations=2); ox,oy,oz=P.O
    def go(f,n,x,z,R,rad,*a,**k): q=평평(P,x,z,rad,R,ok); f(P,*q,r,*a); j,i=q[1]-oz,q[0]-ox; ok[max(0,j-14):j+15,max(0,i-14):i+15]=0; 기록(P,n,*q,**k); return q
    go(꽃고리,'들꽃 고리',3684,2850,34,7,멀=11,위=5.5)
    go(수레,'부서진 수레',3796,2895,34,7,멀=11)
    z=2950; x=물가(P,z,3860,3980,1); 나루(P,x,z,1,r); 기록(P,'서쪽 낡은 나루',x-2,z,멀=13,위=5,돌림=2)
    go(종탑,'나루 종탑',x-11,z+7,8,4,종류='표지',멀=26,위=9)
    z2=2938; x2=물가(P,z2,4110,3960,-1); 나루(P,x2,z2,-1,r,7,'acacia',False); go(말뚝,'강 건너 그물 말리는 자리',x2+12,z2,10,6,멀=11)
    go(돌탑,'돌탑 셋',4186,2966,34,7,멀=12)
    go(천장대,'나부끼는 천 장대',4262,2958,26,3,종류='표지',멀=27,위=9)
    go(담,'무너진 농가 담',4322,2900,34,9,멀=14,위=6)
    go(샘,'협곡 앞 샘',4404,2946,30,8,멀=13,위=6)
    go(연기탑,'협곡 어귀 연기탑',4440,2962,22,4,종류='표지',멀=17,위=6)
    go(우리,'양치기 돌우리',4204,3088,34,8,멀=14,위=7)
    go(통나무,'쓰러진 통나무',3968,3118,34,8,멀=13,위=6)
    hit=[(x_,z_) for x_,z_ in C if 0<=z_-oz<P.h.shape[0] and 0<=x_-ox<P.h.shape[1] and P.used[z_-oz,x_-ox]]; print('사람과 겹침',hit); P.저장('길목')
