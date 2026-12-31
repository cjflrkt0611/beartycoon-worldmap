"""38-0 가구 묶음과 놓는 규칙. 벽을 등지고 놓는 묶음(u=벽 따라, v=벽에서 방 쪽, h=바닥 위)과 방 가운데 묶음."""
from 실내 import *
DIR={'n':(0,-1),'s':(0,1),'w':(-1,0),'e':(1,0)}; NM={'n':'north','s':'south','w':'west','e':'east'}; OPP=dict(n='s',s='n',w='e',e='w'); CW=dict(n='e',e='s',s='w',w='n'); CCW={v:k for k,v in CW.items()}
_R=json.load(open('../../QA/12-4/reports/reports/blocks.json',encoding='utf8'))
def B(n,**p):
    d=_R['minecraft:'+n]; D=dict(next(s for s in d['states'] if s.get('default')).get('properties',{})); bad=set(p)-set(D); assert not bad,(n,bad); return io.REG.get(n,**{**D,**p})
얇은=('candle','potted','lantern','pressure','carpet','cake','brewing')
class 방판:
    """한 층의 한 방. C=설 수 있는 칸(z,x), k=배열 높이, H=바닥 위 빈 높이"""
    def __init__(s,V,k,C,rng,막=None): s.V=V; s.k=k; s.C=C.copy(); s.C0=C.copy(); s.rng=rng; s.R=np.zeros_like(C) if 막 is None else 막.copy(); s.items={}; s.done=collections.Counter(); s.nm=np.array(io.REG.names+['?']).astype(str); s.seat=[]
    def n(s,y,z,x): return io.REG.names[int(s.V[y,z,x])]
    def air(s,y,z,x): return s.n(y,z,x) in('air','cave_air')
    def wallrun(s,z,x,d,h):
        """벽 쪽 d 로 h 높이까지 딱딱한 벽인가. 유리면 0(낮은 것만), 문이면 -1"""
        dx,dz=DIR[d]; a=[s.n(s.k+i,z+dz,x+dx) for i in range(h)]
        if any(q.endswith('_door') or q=='ladder' for q in a): return -1
        if s.n(s.k,z+dz,x+dx) in('air','cave_air') or s.C0[z+dz,x+dx]: return -1
        return int(all(q not in('air','cave_air') and 'pane' not in q and 'glass' not in q and 'stairs' not in q for q in a))
    def tryput(s,cells,solid=None,front=(),name='',force=False):
        """cells: {(y,z,x):상태번호}. 자리가 비고, 길을 막지 않으면 놓음"""
        for y,z,x in cells:
            if not s.air(y,z,x): return False
        for (y,z,x),b in cells.items():   # 바닥 위로 솟은 가구는 옆이라도 창에 붙이지 않음
            if y>s.k and not any(q in io.REG.names[b] for q in 얇은) and any('pane' in s.n(y,z+q,x+p) or 'glass' in s.n(y,z+q,x+p) for p,q in DIR.values()): return False
        G={(z,x) for y,z,x in cells if y in(s.k,s.k+1)}
        if solid is not None: G=set(solid)
        for z,x in G:
            if not(0<=z<s.C.shape[0] and 0<=x<s.C.shape[1]) or not s.C[z,x] or s.R[z,x]: return False
        for z,x in front:
            if not s.C[z,x]: return False
        C=s.C.copy(); 
        for q in G: C[q]=0
        if not C.any(): return False
        l,c=ND.label(C); l0,c0=ND.label(s.C)
        if c>c0:
            m=np.bincount(l.ravel()); m[0]=0
            if sorted(m)[:-1] and sum(sorted(m)[1:-1])>0: return False
        for q in cells: s.V[q]=cells[q]
        s.C=C
        for q in front: s.R[q]=1
        s.done[name]+=1; return True
    def 벽(s,z,x,d,L,name,front=1,solid=None):
        """벽 d 를 등진 자리. L: [(u,v,h,이름 또는 (이름,속성))], 방향 값 F=방 쪽 K=벽 쪽 R/L=옆"""
        o=OPP[d]; f=DIR[o]; r=CW[o]; rv=DIR[r]; W=max(q[0] for q in L)+1; D=max(q[1] for q in L if q[2]<2)+1 if any(q[2]<2 for q in L) else 0; cells={}
        hi=max(q[2] for q in L)+1; lowwin=False
        for u in range(W):
            zz,xx=z+rv[1]*u,x+rv[0]*u; hh=max([q[2] for q in L if q[0]==u and q[1]==0],default=-1)+1
            if not(1<=zz<s.C.shape[0]-1 and 1<=xx<s.C.shape[1]-1): return False
            w=s.wallrun(zz,xx,d,max(1,hh))
            if w<1: return False
        turn={'F':NM[o],'K':NM[d],'R':NM[r],'L':NM[OPP[r]]}
        for u,v,h,b in L:
            zz,xx=z+rv[1]*u+f[1]*v,x+rv[0]*u+f[0]*v; n,p=b if isinstance(b,tuple) else (b,{}); p={a:turn.get(c,c) if a=='facing' else (('x' if r in 'we' else 'z') if c=='U' else ('x' if o in 'we' else 'z') if c=='V' else c) if a=='axis' else c for a,c in p.items()}
            it=p.pop('물건',None); q=(s.k+h,zz,xx); cells[q]=B(n,**p)
            if it: s.items[q]=it
        G=None if solid is None else {(z+rv[1]*u+f[1]*v,x+rv[0]*u+f[0]*v) for u,v in solid}
        fr=[(z+rv[1]*u+f[1]*(D+i),x+rv[0]*u+f[0]*(D+i)) for u in range(W) for i in range(front)]
        fr=[q for q in fr if 0<=q[0]<s.C.shape[0] and 0<=q[1]<s.C.shape[1]]
        ok=s.tryput(cells,G,fr,name)
        if not ok:
            for q in list(cells): s.items.pop(q,None) if s.V[q]!=cells[q] else None
        return ok
    def 벽자리(s,W):
        """벽 따라 시작 칸 후보: 구석부터 차곡차곡"""
        P=[]
        for d in 'nswe':
            dx,dz=DIR[d]; r=DIR[CW[OPP[d]]]
            for z,x in np.argwhere(s.C):
                if not s.C0[z+dz,x+dx] and all(0<=z+r[1]*u<s.C.shape[0] and 0<=x+r[0]*u<s.C.shape[1] and s.C[z+r[1]*u,x+r[0]*u] for u in range(W)):
                    pre=(z-r[1],x-r[0]); post=(z+r[1]*W,x+r[0]*W); P.append((0 if not s.C[pre] or not s.C[post] else 1,d,int(z),int(x)))
        return P
# ── 묶음들. P = 색·나무 묶음
def 물(*a): return list(a)
def 가구(P):
    w=P['나무']; c=P['색']; pl=w+'_planks'; sl=w+'_slab'; st=w+'_stairs'; td=w+'_trapdoor'; fe=w+'_fence'; lg=P['통']; T=lambda b,**k:(b,k); top=T(sl,type='top'); ch=lambda f:T(st,facing=f); shelf=lambda *it:T(w+'_shelf',facing='F',물건=list(it)); pot=lambda n:'potted_'+n; can=lambda n=3,k=c:T(k+'_candle',candles=str(n),lit='true')
    책=T('chiseled_bookshelf',facing='F',**{f'slot_{i}_occupied':v for i,v in enumerate(['true','true','false','true','true','true'])}); 통=T('barrel',facing='F'); 통위=T('barrel',facing='up'); 등=T('lantern',hanging='false')
    F={}
    F['책장']=[(0,0,0,'bookshelf'),(0,0,1,책),(0,0,2,'bookshelf'),(1,0,0,'bookshelf'),(1,0,1,'bookshelf'),(1,0,2,책),(2,0,0,책),(2,0,1,'bookshelf'),(2,0,2,'bookshelf')]
    F['넓은책장']=F['책장']+[(3,0,0,lg),(3,0,1,lg),(3,0,2,lg),(4,0,0,'bookshelf'),(4,0,1,'bookshelf'),(4,0,2,책),(5,0,0,책),(5,0,1,책),(5,0,2,'bookshelf')]
    F['침대']=[(0,0,0,T(c+'_bed',facing='K',part='head')),(0,1,0,T(c+'_bed',facing='K',part='foot')),(1,0,0,통),(1,0,1,등),(0,2,0,T('chest',facing='F'))]
    F['두침대']=[(0,0,0,T(c+'_bed',facing='K',part='head')),(0,1,0,T(c+'_bed',facing='K',part='foot')),(1,0,0,통),(1,0,1,등),(2,0,0,T(c+'_bed',facing='K',part='head')),(2,1,0,T(c+'_bed',facing='K',part='foot')),(1,0,2,shelf('book','clock'))]
    F['이층침대']=[(0,0,0,T(c+'_bed',facing='L',part='head')),(1,0,0,T(c+'_bed',facing='L',part='foot')),(0,0,1,top),(1,0,1,top),(0,0,2,T('white_bed',facing='L',part='head')),(1,0,2,T('white_bed',facing='L',part='foot')),(2,0,0,통),(2,0,1,통위)]
    F['책상']=[(0,0,0,T(st,facing='L',half='top')),(1,0,0,top),(2,0,0,T(st,facing='R',half='top')),(0,0,1,can(2)),(1,0,1,T('oak_pressure_plate')),(2,0,1,pot('fern')),(1,1,0,ch('F')),(1,0,2,shelf('book','feather','writable_book'))]
    F['창가책상']=[(0,0,0,T(st,facing='L',half='top')),(1,0,0,top),(2,0,0,T(st,facing='R',half='top')),(1,1,0,ch('F'))]
    F['창가긴의자']=[(0,0,0,ch('K')),(1,0,0,ch('K')),(2,0,0,ch('K'))]
    F['창가화분']=[(0,0,0,T(lg)),(1,0,0,T('flowering_azalea_leaves',persistent='true')),(2,0,0,T(lg))]
    F['창가통']=[(0,0,0,통),(1,0,0,통위)]
    F['창가책장']=[(0,0,0,'bookshelf'),(1,0,0,책),(2,0,0,'bookshelf')]
    F['창가서랍']=[(0,0,0,통),(1,0,0,top),(2,0,0,통)]
    F['창가침대']=[(0,0,0,T(c+'_bed',facing='L',part='head')),(1,0,0,T(c+'_bed',facing='L',part='foot')),(2,0,0,통)]
    F['창가밥상']=[(0,0,0,ch('L')),(1,0,0,top),(2,0,0,top),(3,0,0,ch('R'))]
    F['창가조리대']=[(0,0,0,top),(1,0,0,T('water_cauldron',level='3')),(2,0,0,top),(3,0,0,통)]
    F['창가작업대']=[(0,0,0,'crafting_table'),(1,0,0,top),(2,0,0,T('grindstone',facing='F',face='floor'))]
    F['창가상자']=[(0,0,0,T('chest',facing='F')),(1,0,0,통위)]
    F['창가실험대']=[(0,0,0,top),(1,0,0,T('water_cauldron',level='2')),(2,0,0,top),(0,1,0,ch('F'))]
    F['긴의자']=[(0,0,0,T(st,facing='K',shape='straight')),(1,0,0,ch('K')),(2,0,0,ch('K')),(1,0,2,T(c+'_wall_banner',facing='F'))]
    br=P['벽돌']; F['벽난로']=[(0,0,0,br),(0,0,1,br),(0,0,2,br),(1,0,0,T('campfire',facing='F',signal_fire='false')),(1,0,2,br),(2,0,0,br),(2,0,1,br),(2,0,2,br),(0,1,0,T(P['벽돌계단'],facing='K')),(2,1,0,T(P['벽돌계단'],facing='K'))]
    F['화덕']=[(0,0,0,br),(0,0,1,T('smoker',facing='F',lit='true')),(0,0,2,br),(1,0,0,T('furnace',facing='F',lit='true')),(1,0,1,T('smoker',facing='F')),(1,0,2,br),(2,0,0,br),(2,0,1,T('smoker',facing='F',lit='true')),(2,0,2,br)]
    F['조리대']=[(0,0,0,통),(0,0,1,pot('red_mushroom')),(0,0,2,shelf('bread','carrot','potato')),(1,0,0,T('smoker',facing='F')),(1,0,2,shelf('bowl','honey_bottle','sweet_berries')),(2,0,0,T('water_cauldron',level='3')),(3,0,0,top),(3,0,1,'cake'),(3,0,2,shelf('apple','pumpkin_pie','cookie'))]
    F['그릇장']=[(0,0,0,통),(0,0,1,shelf('bowl','bowl','bowl')),(0,0,2,shelf('honey_bottle','glass_bottle','bowl')),(1,0,0,통),(1,0,1,shelf('flower_pot','bowl','bowl')),(1,0,2,shelf('bread','cookie','apple'))]
    F['술통벽']=[(u,0,h,통) for u in(0,1,2) for h in(0,1)]+[(0,0,2,top),(1,0,2,top),(2,0,2,top)]
    F['짐더미']=[(0,0,0,통위),(1,0,0,T('chest',facing='F')),(0,0,1,통),(0,1,0,통)]
    F['짐선반']=[(0,0,0,통),(1,0,0,통위),(2,0,0,T('chest',facing='F')),(0,0,1,shelf('string','leather','paper')),(1,0,1,통),(2,0,1,shelf('bread','iron_ingot','torch')),(0,0,2,top),(1,0,2,top),(2,0,2,top)]
    F['곡식']=[(0,0,0,T('hay_block',axis='U')),(1,0,0,T('hay_block',axis='V')),(0,0,1,T('hay_block',axis='V')),(2,0,0,통위),(1,1,0,T('composter',level='5'))]
    F['연장벽']=[(0,0,0,'crafting_table'),(1,0,0,top),(2,0,0,통),(0,0,1,shelf('iron_axe','iron_pickaxe','iron_shovel')),(1,0,1,can(2)),(2,0,1,shelf('shears','iron_hoe','stick')),(1,0,2,shelf('string','lead','bucket'))]
    F['목공대']=[(0,0,0,'crafting_table'),(1,0,0,T('stonecutter',facing='F')),(2,0,0,T('stripped_oak_log',axis='U')),(3,0,0,T('stripped_spruce_log',axis='U')),(3,0,1,T('stripped_oak_log',axis='U')),(0,0,1,shelf('iron_axe','stick','oak_planks')),(1,0,2,shelf('iron_axe','shears','stick'))]
    F['모루대']=[(0,0,0,'smithing_table'),(1,0,0,T('anvil',facing='F')),(2,0,0,T('grindstone',facing='F',face='floor')),(0,0,2,shelf('iron_sword','iron_axe','iron_pickaxe')),(1,0,2,shelf('iron_helmet','iron_ingot','iron_boots')),(2,0,2,shelf('golden_sword','iron_shovel','iron_hoe'))]
    F['용광로']=[(0,0,0,br),(0,0,1,br),(0,0,2,br),(1,0,0,T('blast_furnace',facing='F',lit='true')),(1,0,1,T('blast_furnace',facing='F',lit='true')),(1,0,2,br),(2,0,0,T('blast_furnace',facing='F')),(2,0,1,br),(2,0,2,br),(3,0,0,T('lava_cauldron')),(3,0,1,'iron_bars')]
    F['작은용광로']=[(0,0,0,T('blast_furnace',facing='F',lit='true')),(0,0,1,br),(1,0,0,T('lava_cauldron'))]
    F['홑침대']=[(0,0,0,T(c+'_bed',facing='K',part='head')),(0,1,0,T(c+'_bed',facing='K',part='foot')),(1,0,0,통)]
    F['담금질']=[(0,0,0,T('water_cauldron',level='3')),(1,0,0,통위),(1,0,1,T('iron_bars'))]
    F['무기장']=[(0,0,0,통),(1,0,0,통),(0,0,1,shelf('iron_sword','stone_sword','iron_axe')),(1,0,1,shelf('shield','bow','arrow')),(0,0,2,shelf('iron_chestplate','iron_helmet','iron_leggings')),(1,0,2,shelf('crossbow','spyglass','compass'))]
    F['진열장']=[(0,0,0,통),(0,0,1,shelf('potion','honey_bottle','glass_bottle')),(0,0,2,shelf('lantern','torch','candle')),(1,0,0,T('chest',facing='F')),(1,0,2,shelf('bucket','flint_and_steel','clock')),(2,0,0,통),(2,0,1,shelf('apple','bread','carrot')),(2,0,2,shelf('string','leather','feather'))]
    F['약장']=[(0,0,0,통),(0,0,1,shelf('glass_bottle','potion','honey_bottle')),(0,0,2,shelf('nether_wart','brown_mushroom','red_mushroom')),(1,0,0,top),(1,0,1,'brewing_stand'),(1,0,2,shelf('amethyst_shard','glowstone_dust','redstone')),(2,0,0,통),(2,0,1,shelf('sugar','potion','glass_bottle')),(2,0,2,shelf('fern','dandelion','blue_orchid'))]
    F['실험대']=[(0,0,0,T('water_cauldron',level='2')),(1,0,0,top),(2,0,0,top),(3,0,0,T('cauldron')),(1,0,1,'brewing_stand'),(2,0,1,can(3)),(1,1,0,ch('F')),(1,0,2,shelf('potion','potion','glass_bottle')),(2,0,2,shelf('writable_book','feather','amethyst_shard'))]
    F['표본장']=[(0,0,0,'amethyst_block'),(0,0,1,T('amethyst_cluster',facing='up')),(1,0,0,통),(1,0,1,pot('crimson_fungus')),(2,0,0,'moss_block'),(2,0,1,pot('red_mushroom')),(1,0,2,shelf('amethyst_shard','echo_shard','quartz'))]
    F['지도대']=[(0,0,0,'cartography_table'),(1,0,0,top),(1,0,1,can(1)),(2,0,0,T('lectern',facing='F')),(0,0,2,shelf('map','compass','spyglass')),(1,0,2,shelf('paper','map','feather'))]
    F['베틀']=[(0,0,0,T('loom',facing='F')),(1,0,0,T(c+'_wool')),(1,0,1,'white_wool'),(2,0,0,'light_gray_wool'),(0,0,2,shelf('string',c+'_dye','shears'))]
    F['화분대']=[(0,0,0,top),(1,0,0,통위),(0,0,1,pot('azalea_bush')),(1,0,1,pot('oxeye_daisy'))]
    F['큰화분']=[(0,0,0,T('composter',level='8')),(0,0,1,T('flowering_azalea_leaves',persistent='true'))]
    F['세면대']=[(0,0,0,T('water_cauldron',level='3')),(1,0,0,top),(1,0,1,can(1)),(1,0,2,shelf('white_dye','honeycomb','sponge'))]
    F['옷장']=[(0,0,0,pl),(1,0,0,pl),(0,0,1,T(td,facing='F',open='true',half='bottom')),(1,0,1,T(td,facing='F',open='true',half='bottom')),(0,0,2,T(st,facing='K',half='bottom')),(1,0,2,T(st,facing='K',half='bottom'))]
    F['옷장']=[(0,0,0,T('barrel',facing='F')),(1,0,0,T('barrel',facing='F')),(0,0,1,shelf('leather_chestplate','leather_helmet','leather_leggings')),(1,0,1,shelf('leather_boots','leather','white_wool')),(0,0,2,T(st,facing='K')),(1,0,2,T(st,facing='K'))]
    F['장난감']=[(0,0,0,T('chest',facing='F')),(1,0,0,'yellow_wool'),(1,0,1,'red_wool'),(2,0,0,'light_blue_wool'),(0,0,2,shelf('rabbit_hide','slime_ball','egg'))]
    F['악기']=[(0,0,0,T('note_block')),(1,0,0,'jukebox'),(2,0,0,T('note_block')),(1,0,2,T(c+'_wall_banner',facing='F'))]
    F['알림판']=[(0,0,0,통),(0,0,1,T('lectern',facing='F')),(1,0,0,통),(1,0,1,can(2)),(0,0,2,shelf('paper','map','paper')),(1,0,2,shelf('paper','writable_book','paper'))]
    F['깃발']=[(0,0,0,통),(0,0,1,pot('dandelion')),(0,0,2,T(c+'_wall_banner',facing='F'))]
    return F
def 가운데(P):
    """방 가운데 묶음. (가로,세로,[(x,z,h,블록)],앉는자리) 방향은 그대로(n s w e)"""
    w=P['나무']; c=P['색']; sl=w+'_slab'; st=w+'_stairs'; fe=w+'_fence'; T=lambda b,**k:(b,k); top=T(sl,type='top'); can=lambda n=3:T(c+'_candle',candles=str(n),lit='true'); C=lambda f:T(st,facing=f)
    G={}
    def 식탁(L,on):   # 가로 L칸 상, 위아래 의자
        q=[]
        for i in range(L): q+=[(i,1,0,top),(i,0,0,C('north')),(i,2,0,C('south'))]
        for i,b in on: q.append((i,1,1,b))
        return (L,3,q)
    G['식탁2']=식탁(2,[(0,'cake'),(1,can(2))]); G['식탁3']=식탁(3,[(0,'potted_poppy'),(1,can(3)),(2,'cake')]); G['식탁5']=식탁(5,[(0,can(1)),(1,'cake'),(2,'potted_azure_bluet'),(4,can(3))])
    G['긴상']=식탁(7,[(0,can(1)),(2,'potted_oxeye_daisy'),(3,can(3)),(5,'cake'),(6,'potted_fern')])
    G['회의상']=(7,4,[(i,j,0,top) for i in range(7) for j in(1,2)]+[(i,0,0,C('north')) for i in(1,3,5)]+[(i,3,0,C('south')) for i in(1,3,5)]+[(1,1,1,can(3)),(3,1,1,'white_carpet'),(3,2,1,'light_blue_carpet'),(4,1,1,'lime_carpet'),(4,2,1,'green_carpet'),(5,2,1,can(2))])
    G['지도상']=(5,5,[(i,j,0,top) for i in(1,2,3) for j in(1,2,3)]+[(1,1,1,'light_blue_carpet'),(2,1,1,'white_carpet'),(3,1,1,'white_carpet'),(1,2,1,'red_carpet'),(2,2,1,'lime_carpet'),(3,2,1,'yellow_carpet'),(1,3,1,'green_carpet'),(2,3,1,'lime_carpet'),(3,3,1,'blue_carpet'),(0,2,0,C('west')),(4,2,0,C('east')),(2,0,0,C('north')),(2,4,0,C('south'))])
    G['실험상']=(4,3,[(i,1,0,top) for i in range(4)]+[(0,1,1,'brewing_stand'),(1,1,1,can(3)),(2,1,1,'potted_blue_orchid'),(3,1,1,'brewing_stand'),(1,0,0,C('north')),(2,2,0,C('south'))])
    G['작업상']=(4,3,[(0,1,0,'crafting_table'),(1,1,0,top),(2,1,0,top),(3,1,0,'fletching_table'),(1,1,1,'oak_pressure_plate'),(2,1,1,can(2)),(1,2,0,C('south'))])
    G['진열상']=(3,2,[(0,0,0,T('barrel',facing='up')),(1,0,0,T('composter',level='7')),(2,0,0,T('barrel',facing='up')),(0,1,0,T('composter',level='6')),(1,1,0,T('barrel',facing='up')),(2,1,0,T('composter',level='8')),(0,0,1,'potted_dandelion'),(2,0,1,T('lantern',hanging='false')),(1,1,1,'melon'),])
    G['짐가운데']=(3,2,[(0,0,0,T('barrel',facing='up')),(1,0,0,T('barrel',facing='south')),(2,0,0,T('hay_block')),(0,1,0,T('hay_block',axis='x')),(1,1,0,T('barrel',facing='up')),(0,0,1,T('barrel',facing='up'))])
    G['보따리']=(3,2,[(0,0,0,'white_wool'),(1,0,0,c+'_wool'),(0,1,0,T('chest',facing='south')),(1,1,0,T('barrel',facing='up')),(2,1,0,'light_gray_wool'),(0,0,1,c+'_carpet'),(1,0,1,'white_carpet')])
    G['목재더미']=(3,2,[(i,j,0,T('stripped_spruce_log' if (i+j)%2 else 'stripped_oak_log',axis='x')) for i in(0,1,2) for j in(0,1)]+[(0,0,1,T('stripped_oak_log',axis='x')),(1,0,1,T('stripped_oak_log',axis='x')),(2,1,1,T('lantern',hanging='false'))])
    G['곡식더미']=(3,3,[(0,0,0,'hay_block'),(1,0,0,T('hay_block',axis='x')),(0,1,0,T('hay_block',axis='z')),(1,1,0,'hay_block'),(0,0,1,T('hay_block',axis='x')),(2,1,0,T('composter',level='6')),(1,2,0,T('composter',level='4'))])
    G['작은짐']=(2,1,[(0,0,0,T('barrel',facing='up')),(1,0,0,T('hay_block',axis='x'))])
    G['작은화분']=(1,1,[(0,0,0,T('stripped_spruce_log')),(0,0,1,T('flowering_azalea_leaves',persistent='true'))])
    G['가운데침대']=(2,2,[(0,0,0,T(c+'_bed',facing='north',part='head')),(0,1,0,T(c+'_bed',facing='north',part='foot')),(1,0,0,T('barrel',facing='up'))])
    G['차상']=(3,3,[(1,1,0,T('stripped_oak_log')),(1,1,1,can(2)),(0,1,0,C('west')),(2,1,0,C('east'))])
    G['책읽기']=(4,3,[(1,1,0,top),(2,1,0,top),(1,1,1,can(3)),(2,1,1,'potted_fern'),(0,1,0,C('west')),(3,1,0,C('east')),(1,2,0,C('south')),(2,0,0,C('north'))])
    G['맷돌']=(3,3,[(1,1,0,'smooth_stone'),(0,1,0,'smooth_stone_slab'),(2,1,0,'smooth_stone_slab'),(1,0,0,'smooth_stone_slab'),(1,2,0,'smooth_stone_slab'),(0,0,0,'smooth_stone_slab'),(2,2,0,'smooth_stone_slab'),(0,2,0,'smooth_stone_slab'),(2,0,0,'smooth_stone_slab'),(1,1,1,T('grindstone',face='floor'))])
    return G
