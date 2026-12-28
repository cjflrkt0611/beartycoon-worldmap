"""상태재기.py <상자> : 받침·이음·뜬 것·물·잎 썩음·밭·모래를 직접 재고 전에 없던 것만 추림"""
from 공검 import *
BX=dict(황혼서=(1970,2160,890,1540,-20,60),황혼서남=(1970,2580,1520,2060,-20,60),황혼남=(2560,3100,1500,2060,-50,60),황혼남동=(3040,3470,1880,2030,-20,80),바람북서=(4580,4860,1330,1660,100,190),바람북동=(5260,5600,1340,1730,110,190),바람서=(4310,4710,1750,2130,110,185),바람가운데1=(4700,5080,1520,2070,110,215),바람가운데2=(5060,5440,1520,2070,110,215),바람남=(4880,5270,2090,2400,90,170),바람남동=(5240,5600,1930,2310,110,185),
 사막1=(4250,4720,2680,3130,-24,88),사막2=(4700,5130,2680,3130,-24,88),사막3=(5110,5630,2680,3130,-24,88),사막4=(4250,4720,3110,3600,-24,88),사막5=(4700,5270,3110,3600,-24,88),사막6=(5250,5630,3110,3600,-24,88),사막7=(4250,4720,3580,4080,-24,88),사막8=(4700,5190,3580,4080,-24,88),사막9=(5180,5630,3580,4080,-24,88))
D4={'north':(-1,0),'south':(1,0),'west':(0,-1),'east':(0,1)}; OP=dict(north='south',south='north',west='east',east='west')
SOIL=('grass_block','dirt','coarse_dirt','podzol','moss_block','rooted_dirt','mud','farmland','mycelium')
def full(n,p):
    if n in('air','cave_air','water','lava','cactus','chest','campfire','lantern','iron_chain','ladder','vine','lectern','decorated_pot','farmland','dirt_path','cobweb','bamboo','end_rod','anvil','bell','brewing_stand','hopper','cauldron','water_cauldron','composter','light','snow','candle','torch','wall_torch'): return False
    if C.PLANT(n) or n.endswith(('_fence','_wall','_pane','_slab','_stairs','_door','_gate','_carpet','_leaves','_trapdoor','_sign','_banner','_bed','_button','_plate','_rail','_head','_skull','iron_bars','_cluster','_bud','_candle','_roots')) or n.startswith('potted') or n in CROPS: return n.endswith('_slab') and p.get('type')=='double'
    return True
CROPS=('wheat','carrots','potatoes','beetroots','flower_pot','melon_stem','pumpkin_stem')
def run(k):
    b=BX[k]; t=time.time(); A,V=ld('전',*b),ld('후',*b); N=names(); PR=io.REG.props; FU=tabn(full); O=(b[0],b[4],b[2]); ch=A!=V; at=lambda p:(int(p[2])+O[0],int(p[0])+O[1],int(p[1])+O[2]); H,Z,X=V.shape; R={}; nr=ND.binary_dilation(ch)
    air=np.isin(N,['air','cave_air']); fl=np.isin(N,['water','lava']); pas=tabn(lambda n,p:n in('air','cave_air') or C.PLANT(n) and n!='cactus' or n in CROPS or n.endswith('_carpet'))
    def add(t_,m,f=lambda p:str(N[V[tuple(p)]])): 
        q=np.argwhere(m)
        if len(q): R[t_]=(len(q),[(at(p),f(p)) for p in q[::max(1,len(q)//6)][:7]])
    dn=np.zeros_like(V); dn[1:]=V[:-1]; dn[0]=V[0]; up=np.zeros_like(V); up[:-1]=V[1:]; bel=lambda p:f'{N[V[tuple(p)]]} 밑 {N[V[p[0]-1,p[1],p[2]]]}'
    fls=tabn(lambda n,p:n in('short_grass','fern','bush','dandelion','allium','azure_bluet','cornflower','oxeye_daisy','poppy','lily_of_the_valley','firefly_bush') or n in('tall_grass','large_fern') and p.get('half')=='lower'); soil=np.isin(N,SOIL)
    add('풀 밑 흙 없음',fls[V]&~soil[dn]&nr,bel); dry=np.isin(N,['dead_bush','short_dry_grass']); ds=tabn(lambda n,p:n in SOIL or n in('sand','red_sand','suspicious_sand') or n.endswith('terracotta')); add('마른풀 받침',dry[V]&~ds[dn]&nr,bel)
    hi=tabn(lambda n,p:n in('tall_grass','large_fern','tall_dry_grass') and p.get('half')=='upper'); lo=tabn(lambda n,p:n in('tall_grass','large_fern','tall_dry_grass') and p.get('half')=='lower'); add('두 칸 풀 반쪽',(hi[V]&~lo[dn]|lo[V]&~hi[up])&nr); add('낙엽·카펫 밑 빔',np.isin(N,['leaf_litter'])[V]&~FU[dn]&nr|tabn(lambda n,p:n.endswith('_carpet'))[V]&air[dn]&nr,bel)
    cr=np.isin(N,['wheat','carrots','potatoes','beetroots']); fm=N=='farmland'; add('작물 밑 밭 아님',cr[V]&~fm[dn],bel); w=(N=='water')[V]; f=fm[V]&ch
    if f.any():
        wn=ND.maximum_filter(w,(1,9,9)); wn[:-1]|=wn[1:]; add('물 닿지 않는 밭',f&~wn); print('  밭',int(f.sum()),'젖음 값',collections.Counter(PR[i].get('moisture') for i in V[f].tolist())); add('밭 위 막힘',f&FU[up])
    fa=np.isin(N,['sand','red_sand','gravel']); add('떨어질 모래',fa[V]&(pas[dn]|fl[dn])&nr,bel); ca=N=='cactus'; so=FU|(N=='cactus'); s=np.zeros(V.shape,bool); s[:,1:]|=so[V[:,:-1]]; s[:,:-1]|=so[V[:,1:]]; s[:,:,1:]|=so[V[:,:,:-1]]; s[:,:,:-1]|=so[V[:,:,1:]]; add('선인장 깨짐',ca[V]&(s|~(np.isin(N,['sand','red_sand','cactus'])[dn]))&nr)
    # 이음·사다리·등
    q=np.argwhere(tabn(lambda n,p:n.endswith(('_fence','_wall')) or n in('ladder','lantern','iron_bars'))[V]&nr); bad=collections.defaultdict(list)
    for y,z,x in q:
        if not(0<y<H-1 and 0<z<Z-1 and 0<x<X-1): continue
        i=V[y,z,x]; n,p=N[i],PR[i]
        if n=='ladder': a,c=D4[OP[p['facing']]]; FU[V[y,z+a,x+c]] or bad['사다리 벽 없음'].append((at((y,z,x)),str(N[V[y,z+a,x+c]]))); continue
        if n=='lantern':
            u=V[y+1,z,x] if p.get('hanging')=='true' else V[y-1,z,x]
            if pas[u] or fl[u]: bad['등 받침 없음'].append((at((y,z,x)),str(N[u])))
            continue
        for d,(a,c) in D4.items():
            j=V[y,z+a,x+c]; m=N[j]; solid=FU[j] and m not in('pumpkin','melon','barrier') and not m.endswith('_leaves') or m.endswith('_stairs') and PR[j].get('facing')==OP[d]; gate=m.endswith('_fence_gate') and (PR[j]['facing'] in(('north','south') if d in('east','west') else ('east','west')))
            same=(m.endswith('_fence') and (m=='nether_brick_fence')==(n=='nether_brick_fence')) if n.endswith('_fence') else (m.endswith(('_wall','_pane')) or m=='iron_bars'); want=bool(solid or gate or same); have=p.get(d,'false') not in('false','none')
            if want!=have: bad['이음 틀림:'+str(n)].append((at((y,z,x)),d,'있어야' if want else '없어야',str(m))); break
    for a,v in bad.items(): R[a]=(len(v),v[:6])
    # 잎: 줄기까지 거리
    lf=tabn(lambda n,p:n.endswith('_leaves')); lg=tabn(lambda n,p:n.endswith(('_log','_wood','_stem'))); L_=lf[V]; 
    if (L_&ch).any():
        per=tabn(lambda n,p:n.endswith('_leaves') and p.get('persistent')=='true'); D=np.where(lg[V],0,99).astype(np.int8); 
        for s in range(1,8):
            m=ND.binary_dilation(D<s)&L_&(D==99); D[m]=s
        add('썩을 잎(7칸 넘고 persistent 아님)',L_&~per[V]&(D>6)&ch); add('줄기와 안 이어진 새 잎(7칸 넘음)',L_&(D>6)&ch); print('  새 잎 persistent',f'{per[V][L_&ch].mean():.0%}')
    # 물
    def leak(U):
        w=(N=='water')[U]; e=pas[U]; m=np.zeros(U.shape,bool); m[1:]|=w[1:]&e[:-1]; m[:,1:]|=w[:,1:]&e[:,:-1]; m[:,:-1]|=w[:,:-1]&e[:,1:]; m[:,:,1:]|=w[:,:,1:]&e[:,:,:-1]; m[:,:,:-1]|=w[:,:,:-1]&e[:,:,1:]; return m
    add('물 새로 빈칸에 닿음',leak(V)&~leak(A)); wa,wb=(N=='water')[A],w; print('  물 칸',int(wa.sum()),'→',int(wb.sum()))
    # 뜬 덩이
    for nm,S in(('6방',None),('26방',np.ones((3,3,3)))):
        s=~air[V]&~fl[V]; l,n_=ND.label(s,S); e=np.zeros(n_+1,bool); 
        for g in(l[0],l[:,0],l[:,-1],l[:,:,0],l[:,:,-1]): e[np.unique(g)]=1
        e[0]=1; z=np.bincount(l.ravel(),minlength=n_+1); new=np.unique(l[ch&s]); new=[i for i in new if not e[i]]; s0=~air[A]&~fl[A]; ob=ND.find_objects(l); LL=[]
        for i in new:
            m=l[ob[i-1]]==i; frac=ch[ob[i-1]][m].mean(); c=np.argwhere(m)[0]+[g.start for g in ob[i-1]]; LL.append((int(z[i]),at(c),collections.Counter(N[V[ob[i-1]][m]].tolist()).most_common(2),round(float(frac),2)))
        LL.sort(key=lambda t:-t[0]); R['뜬 덩이(바뀐 칸 낀) '+nm]=(len(LL),LL[:12])
    print('=====',k,V.shape,'바뀐',int(ch.sum()),f'{time.time()-t:.0f}s'); 
    for a,v in R.items(): print('  ',a,v[0],v[1])
if __name__=='__main__':
    for k in sys.argv[1:]: run(k); sys.stdout.flush()
