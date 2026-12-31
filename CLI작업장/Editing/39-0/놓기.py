"""39-0 소품을 땅에 맞춰 놓는 공용 도구(정본 읽기만 → 바뀐 칸 목록). 판(상자) → 놓기(묶음,x,z,돌림) → 저장(이름)"""
import sys,os; os.chdir(os.path.dirname(os.path.abspath(__file__))+'/../37-1'); sys.path[:0]=['.','../38-0','../22-0','../../Source']
from 공용 import *; import scipy.ndimage as ND, 건물대조 as GG, math, json; from pathlib import Path
_R=json.load(open('../../QA/12-4/reports/reports/blocks.json',encoding='utf8')); H39=Path('../39-0').resolve()
def bid(n,p=None):
    p=dict(p or {}); d=_R['minecraft:'+n]; D=dict(next(s for s in d['states'] if s.get('default')).get('properties',{})); bad=set(p)-set(D); assert not bad,(n,bad); q={**D,**{k:str(v).lower() for k,v in p.items()}}; assert all(v in d['properties'][k] for k,v in q.items()),(n,q); return io.REG.get(n,**q)
돌=['south','west','north','east']
def turn(p,k):
    p=dict(p)
    if 'facing' in p and p['facing'] in 돌: p['facing']=돌[(돌.index(p['facing'])+k)%4]
    if p.get('axis') in('x','z') and k%2: p['axis']='z' if p['axis']=='x' else 'x'
    if 'rotation' in p: p['rotation']=(int(p['rotation'])+4*k)%16
    return p
def rot(x,z,k):
    for _ in range(k%4): x,z=-z,x
    return x,z
class Kit:
    """묶음. 앞은 남쪽(+z). y=0 이 땅 위 첫 칸, -1 이 땅 겉"""
    def __init__(s): s.b={}; s.땅=set()
    def p(s,x,y,z,n,**a): s.b[x,y,z]=(n,a); return s
NAT=('grass_block','dirt','coarse_dirt','podzol','rooted_dirt','moss_block','sand','red_sand','mud','stone','andesite','gravel','snow_block','sandstone','red_sandstone','terracotta','clay','packed_mud')
class 판:
    def __init__(s,x0,x1,z0,z1,y0=40,y1=160):
        s.O=(x0,y0,z0); s.V=rdw(x0,x1,z0,z1,y0,y1).copy(); s.A=s.V.copy(); nm=np.array(io.REG.names+['?']).astype(str); s.nm0=nm; V=s.V
        s.tree=TT['tree'][V]; s.air=TT['air'][V]; s.plant=TT['plant'][V]; s.fl=TT['fluid'][V]; lit=np.isin(nm,['leaf_litter','wildflowers','pink_petals','snow'])[V]; s.soft=s.air|s.plant|lit
        so=~(s.soft|s.fl|s.tree); s.h=np.where(so.any(0),so.shape[0]-1-np.argmax(so[::-1],0),0); t=np.take_along_axis(V,s.h[None],0)[0]; s.top=nm[t]; s.nat=np.isin(s.top,NAT)
        s.trunk=np.zeros(s.h.shape,bool); s.leaf=np.zeros(s.h.shape,bool); s.wet=np.zeros(s.h.shape,bool); lg=np.array([k.endswith(('_log','_wood','_stem')) for k in nm])[V]
        for d in range(1,8): i=np.minimum(s.h+d,V.shape[0]-1)[None]; g=lambda M:np.take_along_axis(M,i,0)[0]; s.trunk|=g(lg&s.tree); s.leaf|=g(s.tree); (d<3) and s.wet.__ior__(g(s.fl))
        s.art=~s.nat&~s.wet; s.used=np.zeros(s.h.shape,bool); s.말=[]
    def ix(s,x,y,z): return int(y)-s.O[1],int(z)-s.O[2],int(x)-s.O[0]
    def put(s,x,y,z,n,**a): s.V[s.ix(x,y,z)]=bid(n,a)
    def g(s,x,y,z): return io.REG.names[int(s.V[s.ix(x,y,z)])]
    def y(s,x,z): i,j,k=s.ix(x,0,z); return int(s.h[j,k])+s.O[1]
    def 맞나(s,K,x,z,k,ok,dh=2):
        c={rot(a,b,k) for a,_,b in K.b}; J=np.array([(z+b-s.O[2],x+a-s.O[0]) for a,b in c]); m=J.min(0)-1; M=J.max(0)+1
        if m.min()<2 or M[0]>=s.h.shape[0]-2 or M[1]>=s.h.shape[1]-2: return None
        if not ok[J[:,0],J[:,1]].all(): return None
        q=s.h[J[:,0],J[:,1]]; r=s.h[m[0]:M[0]+1,m[1]:M[1]+1]; y=int(np.median(q))
        if q.max()-q.min()>dh or abs(r-y).max()>dh: return None
        return y+s.O[1]+1, float(np.abs(q-y).mean()+.3*np.abs(r-y).mean())
    def 놓(s,K,x,z,k,y,겉='grass_block',여유=6):
        """땅을 y-1 에 맞추고 묶음을 놓음"""
        c={rot(a,b,k) for a,_,b in K.b}
        for a,b in c:
            i,j,l=s.ix(x+a,y-1,z+b); h=s.h[j,l]; t=s.V[h,j,l]
            for e in range(h+1,i): s.V[e,j,l]=bid('dirt') if s.top[j,l] in('grass_block','podzol') else t
            if h!=i: s.V[i,j,l]=t if h<i or s.nat[j,l] else s.V[i,j,l]
            if h<i and s.top[j,l] in('grass_block','podzol'): s.V[h,j,l]=bid('dirt')
            for e in range(i+1,max(i+여유,h+2)): s.V[e,j,l]=AIR if not s.tree[e,j,l] or e<=i+3 else s.V[e,j,l]
            s.h[j,l]=i
        for (a,e,b),(n,p) in K.b.items(): u,w=rot(a,b,k); s.V[s.ix(x+u,y+e,z+w)]=bid(n,turn(p,k))
        for a,b in c:   # 풀밭 위에 딱딱한 것이 놓이면 흙
            i,j,l=s.ix(x+a,y-1,z+b)
            if io.REG.names[int(s.V[i,j,l])]=='grass_block' and io.REG.names[int(s.V[i+1,j,l])].endswith(('planks','_log','bricks','cobblestone','hay_block')): s.V[i,j,l]=bid('dirt')
        J=np.array([(z+b-s.O[2],x+a-s.O[0]) for a,b in c]); s.used[J[:,0],J[:,1]]=1; return c
    def 잇기(s):
        """바뀐 울타리·담·유리판과 그 이웃의 이어짐"""
        nm=np.array(io.REG.names+['?']).astype(str); keys=np.array(io.REG.keys+['?']); fe=np.array([k.endswith('_fence') for k in nm]); wa=np.array([k.endswith('_wall') for k in nm]); pa=np.array([k.endswith(('_pane','iron_bars')) for k in nm]); ga=np.array([k.endswith('_fence_gate') for k in nm])
        full=np.array(['minecraft:'+k in _R and not any(q in k for q in('slab','stairs','leaves','fence','_wall','pane','bars','door','carpet','torch','lantern','chain','potted','flower','bed','sign','banner','button','plate','campfire','anvil','cauldron','composter','bell','candle','head','skull','water','lava','air','path','farmland','grindstone','lectern','stonecutter','rod','rail','ladder','vine','lichen','snow','pumpkin','melon','shulker','chest','pot','hopper','short_','tall_','fern','bush','wheat','carrots','potatoes','beetroots','petals','litter','wildflowers','sapling','roots','kelp','grass','poppy','dandelion','cornflower','oxeye','bluet','tulip','orchid','allium','lily','shelf_','moss_carpet')) or k in('grass_block','bookshelf','pumpkin','melon','carved_pumpkin') for k in nm]); full&=~(np.isin(nm,['pumpkin','melon','carved_pumpkin']))
        ch=s.V!=s.A; T=fe|wa|pa; m=ND.binary_dilation(ch)&T[s.V]; n=0
        U=s.V.copy()
        for y,z,x in np.argwhere(m):
            i=U[y,z,x]; k=nm[i]; up=U[y+1,z,x]; D={}
            for d,(a,b) in dict(south=(0,1),west=(-1,0),north=(0,-1),east=(1,0)).items():
                j=U[y,z+b,x+a]; q=nm[j]; gt=ga[j] and (('facing=north' in keys[j] or 'facing=south' in keys[j])==(a!=0))
                D[d]=bool(full[j] or gt and not pa[i] or (fe[i] and fe[j] and (k=='nether_brick_fence')==(q=='nether_brick_fence')) or (wa[i] and (wa[j] or pa[j])) or (pa[i] and (pa[j] or wa[j])))
            wl='waterlogged=true' in keys[i]
            if wa[i]:
                st=lambda d:('tall' if full[up] or (wa[up] and False) else 'low') if D[d] else 'none'; e=[D[d] for d in('north','south','east','west')]; line=(e==[1,1,0,0]) or (e==[0,0,1,1]); p={d:st(d) for d in D}; p['up']=not line or nm[up] not in('air','cave_air')
            else: p=dict(D)
            j=bid(k,{**p,'waterlogged':wl}); n+=int(j!=i); s.V[y,z,x]=j
        return n
    def 저장(s,이름):
        s.잇기(); V,A=s.V,s.A; nm=np.array(io.REG.names+['?']).astype(str); P=TT['plant']|np.isin(nm,['leaf_litter','wildflowers','pink_petals','snow'])
        for _ in range(2):   # 밑이 바뀌어 뜬 풀
            q=P[V]; q[1:]&=(V[:-1]!=A[:-1])&(TT['air'][V[:-1]]|~np.isin(nm,NAT+('farmland',))[V[:-1]])&(V[1:]==A[1:]); q[0]=0; V[q]=AIR
        L=[]; K=io.REG.keys
        for y,z,x in np.argwhere(V!=A):
            a,b=K[A[y,z,x]],K[V[y,z,x]]
            if TT['air'][V[y,z,x]] and TT['air'][A[y,z,x]]: continue
            L.append(dict(x=int(x)+s.O[0],y=int(y)+s.O[1],z=int(z)+s.O[2],전=a,후=b))
        json.dump(L,open(H39/f'{이름}.json','w',encoding='utf8'),ensure_ascii=False); json.dump(s.말,open(H39/f'{이름}_자리.json','w',encoding='utf8'),ensure_ascii=False,indent=0); np.savez_compressed(H39/f'_{이름}.npz',V=V,A=A,O=s.O,keys=np.array(K)); print(이름,'바뀐 칸',len(L),'놓은 것',len(s.말)); return L
def 사람칸():
    """주민이 선 칸과 걷는 길(칸 집합)"""
    from 카드 import G; K=json.load(open('걷기39.json',encoding='utf8'))['길']; C=set()
    for g in G:
        for k,p in g['사람'].items():
            C.add((int(p[0]//1),int(p[2]//1))); w=K.get(str(g['번호']))
            if w and w[0]==k:
                for t in np.arange(0,float(w[1])+1,.5): C.add((int((p[0]-math.sin(math.radians(w[2]))*t)//1),int((p[2]+math.cos(math.radians(w[2]))*t)//1)))
    return C
# ── 묶음 ──
def 텃밭(r,W='spruce',C=None,모양=0):
    w,l=(int(r.integers(2,4)),int(r.integers(4,6))); C=C or [('wheat',7),('carrots',7),('potatoes',7),('beetroots',3)]; r.shuffle(C); K=Kit(); mid=l//2+1
    for x in range(-w,w+1):
        for z in range(1,l+1):
            if x==0 and z==mid: K.p(x,-1,z,'water',level=0); continue
            K.p(x,-1,z,'farmland',moisture=7); n,a=C[(abs(x+w)//2)%len(C)]; K.p(x,0,z,n,age=int(a if r.random()<.72 else max(1,a-2)))
    for x in range(-w-1,w+2):
        for z in(0,l+1): K.p(x,0,z,W+'_fence')
    for z in range(1,l+1):
        for x in(-w-1,w+1): K.p(x,0,z,W+'_fence')
    K.b={(x,y,-z+l+1):v for (x,y,z),v in K.b.items()}; K.p(0,0,l+1,W+'_fence_gate',facing='south'); K.p(-w-1,0,l+2,'composter',level=int(r.integers(2,7)))
    c=(w-1 if r.random()<.5 else 1-w); K.p(w+1,1,l+1,'lantern'); q=모양%4
    if q==0: K.p(c,-1,1,'coarse_dirt').p(c,0,1,'oak_fence').p(c,1,1,'hay_block',axis='y').p(c,2,1,'carved_pumpkin',facing='south')     # 허수아비
    elif q==1: K.p(-w-2,0,3,'beehive',facing='south',honey_level=5).p(-w-2,0,2,'potted_cornflower').p(-w-2,0,4,'potted_azure_bluet')   # 벌통
    elif q==2:   # 덩굴 시렁
        for x in(-1,1): K.p(x,-1,1,'coarse_dirt').p(x,0,1,W+'_fence').p(x,1,1,W+'_fence')
        for x in(-1,0,1): K.p(x,2,1,'oak_leaves',persistent=True)
        K.p(0,1,1,'flowering_azalea_leaves',persistent=True)
    else: K.p(-w-2,0,3,'barrel',facing='up').p(-w-2,0,2,'hay_block',axis='x').p(-w-2,1,3,W+'_slab')
    return K
def 닭장(r,W='spruce'):
    K=Kit(); S='dark_oak'
    for x in range(-3,4):
        for z in range(0,5):
            if x in(-3,3) or z in(0,4): K.p(x,0,z,W+'_fence')
            else: K.p(x,0,z,'air')
    K.p(1,0,4,W+'_fence_gate',facing='south')
    for x in(-2,-1,0):   # 닭집: 다리 위 한 칸짜리
        for z in(0,1):
            K.p(x,0,z,'hay_block',axis='x') if z==0 else K.p(x,0,z,W+'_slab',type='top'); K.p(x,1,z,W+'_planks' if z==0 or x!=-1 else 'air')
        K.p(x,2,0,S+'_stairs',facing='south',half='bottom'); K.p(x,2,1,S+'_stairs',facing='north',half='bottom')
    K.p(-1,0,2,W+'_stairs',facing='north'); K.p(2,0,1,'water_cauldron',level=2); K.p(2,-1,3,'coarse_dirt'); K.p(0,-1,3,'coarse_dirt'); K.p(1,-1,2,'coarse_dirt'); K.p(4,0,3,'barrel',facing='up'); return K
def 빨래(r,W='spruce'):
    K=Kit(); c=list(r.choice(['white','light_blue','yellow','pink','lime','light_gray','orange'],4,replace=False)); n=int(r.integers(2,4))
    for x in(-n-1,n+1):
        for y in range(3): K.p(x,y,0,W+'_fence')
    for x in range(-n,n+1): K.p(x,2,0,'iron_chain',axis='x')
    xs=[x for x in range(-n,n+1) if (x+n)%2==0]
    for i,x in enumerate(xs):
        K.p(x,1,0,f'{c[i%4]}_wool')
        if i%2==0 and r.random()<.7: K.p(x,0,0,f'{c[i%4]}_wool')
    K.p(-n+1,0,1,'barrel',facing='up'); K.p(-n+1,1,1,'white_carpet'); K.p(n,0,1,'water_cauldron',level=3); K.p(n-1,0,1,W+'_stairs',facing='north'); return K
def 장작(r,W='spruce'):
    K=Kit(); n=int(r.integers(2,4)); logs=['spruce_log','oak_log','dark_oak_log']
    for x in(-n-1,n+1):
        for y in range(3): K.p(x,y,1,W+'_fence')
        for y in range(3): K.p(x,y,0,'stripped_oak_log',axis='y')
    for x in range(-n,n+1):
        for y in range(2 if abs(x)<n or r.random()<.5 else 1): K.p(x,y,0,logs[int(r.integers(3))],axis='z')
        if K.b.get((x,1,0)) is None: K.p(x,1,0,'air')
    for x in range(-n-1,n+2): K.p(x,3,0,'dark_oak_slab',type='top'); K.p(x,3,1,'dark_oak_slab')
    K.p(0,0,3,'stripped_spruce_log',axis='y'); K.p(1,0,3,'oak_trapdoor',facing='west',half='bottom'); K.p(-2,0,3,'spruce_log',axis='x'); K.p(-1,-1,3,'coarse_dirt'); K.p(1,-1,2,'coarse_dirt'); K.p(0,-1,2,'coarse_dirt'); K.p(n,2,1,'lantern',hanging=True); return K
def 우물(r,W='spruce',지붕='dark_oak'):
    K=Kit(); S=['cobblestone','mossy_cobblestone','stone_bricks','cobblestone']
    for x in(-1,0,1):
        for z in(-1,0,1):
            if x or z: K.p(x,-1,z,S[int(r.integers(4))]); K.p(x,0,z,S[int(r.integers(4))] if x and z else 'cobblestone_wall' if x else 'cobblestone_slab')
            else: K.p(0,-2,0,'water',level=0); K.p(0,-1,0,'water',level=0); K.p(0,0,0,'air')
    for x in(-1,1):
        for y in(1,2): K.p(x,y,0,W+'_fence')
        K.p(x,0,0,'cobblestone')
    for z,f in((-1,'south'),(1,'north')):
        for x in(-1,0,1): K.p(x,3,z,지붕+'_stairs',facing=f)
    for x in(-1,0,1): K.p(x,3,0,지붕+'_planks'); K.p(x,4,0,지붕+'_slab')
    K.p(0,2,0,'iron_chain',axis='y'); K.p(0,1,0,'iron_chain',axis='y'); K.p(2,0,0,'water_cauldron',level=3); K.p(-2,0,1,'barrel',facing='up')
    for x,z in((-2,0),(2,1),(0,2),(1,2),(-1,2)): K.p(x,-1,z,S[int(r.integers(4))])
    return K
def 좌판(r,W='spruce',천=('red','white'),물건=('pumpkin','melon','hay_block')):
    """시장 좌판: 파는 쪽이 앞(남)"""
    K=Kit()
    for x in(-2,2):
        for z in(0,2):
            for y in range(3): K.p(x,y,z,W+'_fence')
    for x in range(-2,3):
        for z in range(0,3): K.p(x,3,z,천[x%2]+'_wool')
        K.p(x,2,3,천[x%2]+'_wool') if x%2==0 else K.p(x,2,3,천[x%2]+'_wool')
    for x in(-1,0,1): K.p(x,0,2,'barrel',facing='up') if x else K.p(x,0,2,W+'_planks'); K.p(x,0,0,물건[(x+1)%len(물건)])
    K.p(-1,1,2,'potted_'+str(r.choice(['poppy','dandelion','azure_bluet','cornflower']))); K.p(1,1,2,'lantern'); K.p(0,1,2,str(r.choice(['cake','decorated_pot','melon','pumpkin']))); K.p(-1,1,0,물건[1%len(물건)]) if r.random()<.6 else None
    return K
def 의자(r,W='spruce'):
    K=Kit(); K.p(-1,0,0,W+'_stairs',facing='north').p(0,0,0,W+'_stairs',facing='north').p(1,0,0,W+'_stairs',facing='north'); K.p(-2,0,0,W+'_trapdoor',facing='west',open=True); K.p(2,0,0,W+'_fence').p(2,1,0,W+'_fence').p(2,2,0,'lantern'); return K
def 등대(W='spruce'): K=Kit(); K.p(0,-1,0,'stone_bricks').p(0,0,0,'stone_brick_wall').p(0,1,0,W+'_fence').p(0,2,0,W+'_fence').p(0,3,0,W+'_planks').p(-1,3,0,W+'_trapdoor',facing='west',open=True).p(1,3,0,W+'_trapdoor',facing='east',open=True).p(0,3,1,W+'_trapdoor',facing='south',open=True).p(0,3,-1,W+'_trapdoor',facing='north',open=True).p(0,4,0,'lantern'); return K
