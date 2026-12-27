"""28-0 시안 짓기 도구: 배열에 세계 좌표로 블록 놓기, 목골 집, 길 잇기"""
import sys, heapq; import numpy as np; from 그림도구 import *; 
class _N:
    def __getitem__(s,k): return np.array(io.REG.names)[k]
NM=_N()
DI={'south':(0,1),'west':(-1,0),'north':(0,-1),'east':(1,0)}; RT=['south','west','north','east']
class Bd:
    def __init__(s,V,O): s.V=V.copy(); s.O=O; s.cache={}
    def id(s,n,**p):
        if n.endswith('_stairs'): p={'half':'bottom','shape':'straight','waterlogged':'false',**p}
        elif n.endswith('_slab'): p={'type':'bottom','waterlogged':'false',**p}
        elif n.endswith('_trapdoor'): p={'half':'bottom','open':'false','powered':'false','waterlogged':'false','facing':'north',**p}
        elif n.endswith(('_log','_wood','_froglight','basalt','quartz_pillar','hay_block')) and n!='smooth_basalt': p={'axis':'y',**p}
        elif n.endswith('_leaves'): p={'distance':'1','persistent':'true','waterlogged':'false',**p}
        elif n.endswith('_door'): p={'hinge':'left','open':'false','powered':'false',**p}
        elif n.endswith('lantern') and n!='sea_lantern': p={'hanging':'false','waterlogged':'false',**p}
        elif n=='campfire': p={'facing':'north','lit':'true','signal_fire':'false','waterlogged':'false',**p}
        elif n=='water' or n=='lava': p={'level':'0',**p}
        k=(n,tuple(sorted(p.items())))
        if k not in s.cache: s.cache[k]=io.REG.get(n,**{a:str(b).lower() if isinstance(b,bool) else str(b) for a,b in p.items()})
        return s.cache[k]
    def s(s,x,y,z,n,**p):
        i,j,k=int(y)-s.O[1],int(z)-s.O[2],int(x)-s.O[0]
        if 0<=i<s.V.shape[0] and 0<=j<s.V.shape[1] and 0<=k<s.V.shape[2]: s.V[i,j,k]=s.id(n,**p)
    def g(s,x,y,z): return NM[s.V[int(y)-s.O[1],int(z)-s.O[2],int(x)-s.O[0]]]
    def gnd(s):
        from importlib import import_module; sys.path.insert(0,'../26-0'); C=import_module('공통').C; T=C.tables(); V=s.V; k=~(T['air'][V]|T['plant'][V]|T['fluid'][V]|T['tree'][V]); return np.where(k.any(0),V.shape[0]-1-np.argmax(k[::-1],0),0)+s.O[1]
class Fr:
    """집 좌표: u 오른쪽, v 안쪽(앞이 0), h 위. f=앞이 보는 쪽"""
    def __init__(s,B,x,y,z,f): s.B,s.x,s.y,s.z=B,x,y,z; s.f=f; s.d=DI[f]; s.r=(-s.d[1],s.d[0]); s.i=RT.index(f)
    def w(s,u,v): return s.x+u*s.r[0]*-1-v*s.d[0], s.z+u*s.r[1]*-1-v*s.d[1]
    def F(s,q): return {'front':s.f,'back':RT[(s.i+2)%4],'left':s.dirv(-1),'right':s.dirv(1)}[q]
    def dirv(s,k): t=(-s.r[0]*k,-s.r[1]*k); return [a for a,b in DI.items() if b==t][0]
    def p(s,u,v,h,n,**a):
        if 'facing' in a and a['facing'] in('front','back','left','right'): a['facing']=s.F(a['facing'])
        x,z=s.w(u,v); s.B.s(x,s.y+h,z,n,**a)
ROOF={'벽돌':('brick_stairs','bricks'),'너와':('dark_oak_stairs','dark_oak_planks'),'청록':('dark_prismarine_stairs','dark_prismarine'),'진흙':('mud_brick_stairs','mud_bricks'),'가문비':('spruce_stairs','spruce_planks'),'석판':('deepslate_tile_stairs','deepslate_tiles')}
def house(B,x,y,z,f,w=9,l=9,fl=2,roof='벽돌',gable=False,seed=0,porch=True):
    """목골 살림집. (x,z)=앞면 가운데, y=바닥(땅) 높이"""
    q=Fr(B,x,y,z,f); H=w//2; r=np.random.default_rng(seed); ST,RB=ROOF[roof]; top=1+4*fl
    for u in range(-H-1,H+2):
        for v in range(-1,l+1):
            for h in range(1,top+w): q.p(u,v,h,'air')
    for u in range(-H,H+1):
        for v in range(l):
            for h in range(-5,1): q.p(u,v,h,['cobblestone','stone_bricks','mossy_cobblestone'][r.integers(3)])
            q.p(u,v,0,'spruce_planks')
            e=u in(-H,H) or v in(0,l-1)
            for h in range(1,top+1):
                if e:
                    c=u in(-H,H) and v in(0,l-1); post=c or (v in(0,l-1) and u%4==0 and abs(u)!=0 and w>9)
                    if h==1: n='stone_bricks'
                    elif h%4==1: n=None
                    else: n='white_terracotta'
                    if post and h>1: q.p(u,v,h,'dark_oak_log')
                    elif n is None: q.p(u,v,h,'stripped_dark_oak_log',axis=('z' if (u in(-H,H))==(f in('north','south')) else 'x'))
                    else: q.p(u,v,h,n)
                elif h%4==1 and h<top: q.p(u,v,h,'spruce_planks')
    # 문·창
    q.p(0,0,1,'dark_oak_door',facing='back',half='lower'); q.p(0,0,2,'dark_oak_door',facing='back',half='upper'); q.p(0,-1,0,'stone_brick_slab',type='top')
    for k in range(fl):
        h=2+4*k
        for u in range(-H+2,H-1,3 if w>9 else 2):
            for v,ff in((0,'front'),(l-1,'back')):
                if k==0 and v==0 and abs(u)<2: continue
                for a in(0,1): q.p(u,v,h+a+(k>0)*0,'glass')
                vv=-1 if v==0 else l
                q.p(u,vv,h-1,'spruce_trapdoor',facing=ff,half='top',open='false'); 
                if r.random()<.5: q.p(u,vv,h,['potted_poppy','potted_azure_bluet','potted_dandelion'][r.integers(3)])
        for v in range(2,l-2,3):
            for u in(-H,H):
                for a in(0,1): q.p(u,v,h+a,'glass')
    # 지붕: 처마 한 칸
    if gable:   # 용마루가 앞뒤
        for i in range(H+2):
            for v in range(-1,l+1):
                q.p(-H-1+i,v,top+i,ST,facing='right'); q.p(H+1-i,v,top+i,ST,facing='left')
            for v in(0,l-1):
                for u in range(-H+i,H-i+1): q.p(u,v,top+i,'white_terracotta' if (u%3 or i==0) else 'dark_oak_log')
        for v in range(-1,l+1): q.p(0,v,top+H+1,RB); q.p(0,v,top+H+2,ST.replace('stairs','slab'))
        q.p(0,0,top+2,'glass'); ch=(H-2,l-3)
        rh=top+H+1
    else:
        L=(l+1)//2
        for i in range(L+1):
            for u in range(-H-1,H+2):
                q.p(u,-1+i,top+i,ST,facing='back'); q.p(u,l-i,top+i,ST,facing='front')
            for u in(-H,H):
                for v in range(i,l-i): q.p(u,v,top+i,'white_terracotta' if v%3 else 'dark_oak_log')
        for u in range(-H-1,H+2): q.p(u,l//2,top+L+(l%2)-1,RB); q.p(u,l//2,top+L+(l%2),ST.replace('stairs','slab'))
        rh=top+L; ch=(H-2,l//2+2)
    for h in range(top,rh+3): q.p(ch[0],ch[1],h,'bricks' if h<rh+2 else 'campfire')
    q.p(1,-1,3,'lantern',hanging='false') if not porch else None
    if porch:
        for u in(-2,2):
            for h in(1,2): q.p(u,-2,h,'dark_oak_fence')
        for u in range(-2,3): q.p(u,-1,3,ST,facing='back') ; q.p(u,-2,3,ST.replace('stairs','slab'))
        q.p(1,-1,2,'lantern',hanging='true')
    return q
def lay(B,G,cells,r,mix=('stone_bricks','cobblestone','mossy_cobblestone','andesite','stone_bricks')):
    for x,z in cells:
        i,j=z-B.O[2],x-B.O[0]
        if 0<=i<G.shape[0] and 0<=j<G.shape[1]:
            y=G[i,j]
            if B.g(x,y,z) in('grass_block','dirt','podzol','moss_block','coarse_dirt','dirt_path','rooted_dirt'):
                B.s(x,y,z,mix[r.integers(len(mix))])
                if NM[B.V[y+1-B.O[1],i,j]] in('short_grass','tall_grass','bush','leaf_litter','fern','dandelion','poppy','moss_carpet','large_fern','oxeye_daisy','cornflower','azure_bluet') : B.s(x,y+1,z,'air')
def route(B,G,a,goal,block):
    """땅 따라 a에서 goal(참 배열)까지 걷기 길"""
    H,W_=G.shape; s=(a[1]-B.O[2],a[0]-B.O[0]); D={s:0}; pr={}; q=[(0,s)]
    while q:
        d,c=heapq.heappop(q)
        if d>D[c]: continue
        if goal[c]: 
            o=[c]
            while c in pr: c=pr[c]; o.append(c)
            return [(j+B.O[0],i+B.O[2]) for i,j in o]
        for di in(-1,0,1):
            for dj in(-1,0,1):
                n=(c[0]+di,c[1]+dj)
                if (di or dj) and 0<=n[0]<H and 0<=n[1]<W_ and not block[n]:
                    st=abs(int(G[n])-int(G[c]))
                    if st>1: continue
                    e=d+np.hypot(di,dj)*(1+st*2)
                    if e<D.get(n,1e9): D[n]=e; pr[n]=c; heapq.heappush(q,(e,n))
    return []
def wide(p,k=1): return {(x+a,z+b) for x,z in p for a in range(-k,k+1) for b in range(-k,k+1) if abs(a)+abs(b)<=k}
def lamp(B,x,y,z):
    B.s(x,y+1,z,'cobblestone_wall'); [B.s(x,y+h,z,'dark_oak_fence') for h in(2,3)]; B.s(x,y+4,z,'lantern',hanging='false')
def stall(B,x,y,z,f,c):
    q=Fr(B,x,y,z,f)
    for u in(-2,2):
        for v in(0,3): [q.p(u,v,h,'spruce_fence') for h in(1,2,3)]
    for u in range(-2,3):
        for v in range(-1,4): q.p(u,v,4,c+'_wool' if u%2 else 'white_wool')
        q.p(u,0,1,'barrel' if u%2 else 'spruce_planks')
    q.p(-1,1,1,'pumpkin'); q.p(1,2,1,'hay_block'); q.p(0,2,1,'melon')
def garden(B,G,x0,x1,z0,z1,r):
    """울타리 텃밭"""
    ys=[G[z-B.O[2],x-B.O[0]] for x in(x0,x1) for z in(z0,z1)]; y=int(np.median(ys)); cr=['wheat','carrots','potatoes','beetroots'][r.integers(4)]
    for x in range(x0,x1+1):
        for z in range(z0,z1+1):
            for h in range(-3,1): B.s(x,y+h,z,'dirt')
            for h in range(1,7): B.s(x,y+h,z,'air')
            if x in(x0,x1) or z in(z0,z1): B.s(x,y,z,'grass_block'); B.s(x,y+1,z,'spruce_fence')
            elif (x-x0)%4==0: B.s(x,y,z,'water')
            else: B.s(x,y,z,'farmland'); B.s(x,y+1,z,'wheat',age=7) if cr=='wheat' else B.s(x,y+1,z,cr,age=(3 if cr=='beetroots' else 7))
def arch(B,x,y,z,f,w=7,h=9,n='stone_bricks'):
    q=Fr(B,x,y,z,f)
    for u in range(-w//2-1,w//2+3):
        a=abs(u-.5)*2/w
        for k in range(-3,h+3):
            for v in range(3):
                if a>1 or k>h-2*(1-min(a,1))*0-((a>.6)*1): 
                    if a>1 or k>=h-1: q.p(u,v,k,n if (u+k)%5 else 'mossy_stone_bricks')
    for u in range(-w//2-2,w//2+4):
        for v in range(-1,4): q.p(u,v,h+3,'dark_oak_slab')
    for u in(-w//2-1,w//2+2): q.p(u,-1,5,'lantern',hanging='false'); q.p(u,-1,4,'dark_oak_fence')
def save(f,B): u,i=np.unique(B.V,return_inverse=True); np.savez_compressed(f,v=i.reshape(B.V.shape).astype(np.uint16),keys=np.array([io.REG.keys[k] for k in u]),o=np.array(B.O))
