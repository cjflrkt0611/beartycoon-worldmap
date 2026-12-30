exec(open('검토/검3_공.py',encoding='utf8').read())
EM={'lantern':15,'soul_lantern':10,'shroomlight':15,'sea_lantern':15,'lava':15,'glowstone':15,'jack_o_lantern':15,'beacon':15,'end_rod':14,'cave_vines':0,'torch':14,'wall_torch':14,'soul_torch':10,'soul_wall_torch':10,'crying_obsidian':10,'amethyst_cluster':5,'large_amethyst_bud':4,'medium_amethyst_bud':2,'small_amethyst_bud':1,'glow_lichen':7,'magma_block':3,'campfire':15,'soul_campfire':10,'enchanting_table':7,'fire':15,'soul_fire':10,'nether_portal':11,'conduit':15,'redstone_torch':7,'firefly_bush':2,'copper_lantern':15,'light':15,'open_eyeblossom':0,'sculk_catalyst':6,'ender_chest':7,'brewing_stand':1,'dragon_egg':1,'redstone_lamp':0,'candle':0}
def 밝기표():
    e=[]
    for k in io.REG.keys:
        n,_,p=k.replace('minecraft:','').partition('['); p=dict(q.split('=') for q in p[:-1].split(',') if '=' in q); v=EM.get(n,0)
        if n.endswith('_froglight'): v=15
        if n.startswith('cave_vines') and p.get('berries')=='true': v=14
        if n.endswith('candle') and p.get('lit')=='true': v=3*int(p.get('candles',1))
        if n.endswith(('campfire',)) and p.get('lit')=='false': v=0
        if n=='redstone_lamp' and p.get('lit')=='true': v=15
        if n=='sea_pickle' and p.get('waterlogged')=='true': v=3+3*int(p.get('pickles',1))
        if n.endswith('copper_bulb') and p.get('lit')=='true': v=15
        if n.endswith('_lantern') and n not in EM and n!='sea_lantern': v=15
        if n=='light': v=int(p.get('level',15))
        e.append(v)
    return np.array(e+[0],np.int8)
def 투과():
    lo,hi=충돌(); r=[]
    for i,k in enumerate(io.REG.keys):
        n=k.replace('minecraft:','').partition('[')[0]; full=lo[i]==0 and hi[i]==1 and not n.endswith(('glass','_leaves','_pane','_bars','_chain','cluster','bud','_stairs','_grate','scaffolding','bamboo','_wall','_fence','brewing_stand','hopper','cauldron','pointed_dripstone','end_rod','lightning_rod','ice_')) and n not in('ice','iron_bars','iron_chain','spawner','end_rod','bamboo','barrier','beacon','chorus_plant','bell','anvil','lectern','decorated_pot','conduit')
        r.append(not full)
    return np.array(r+[True])
def 빛(V):
    e=밝기표()[V]; t=투과()[V]; L=e.copy()
    for i in range(15):
        m=np.zeros_like(L)
        for ax in(0,1,2):
            for s in(1,-1):
                q=np.roll(L,s,ax)-1; ix=[slice(None)]*3; ix[ax]=0 if s==1 else -1; q[tuple(ix)]=0; m=np.maximum(m,q)
        N=np.maximum(L,np.where(t,m,0)); 
        if (N==L).all(): break
        L=N
    return L,t
if __name__=='__main__':
  for n in map(int,sys.argv[1:]):
    P,f=SITE[n]; O,V,B,ch=싣기(n); W=lambda q:(int(q[2])+O[0],int(q[0])+O[1],int(q[1])+O[2]); N=names(V); NB=names(B); lo,hi=충돌(); sol=hi[V]>lo[V]; print(f'===== 던{n}')
    # 뜬 것: 6방향, 풀·물·눈·깔개 뺌
    def fl(V_,N_,web):
        s=(~(TT['air']|TT['plant']|TT['fluid'])[V_])&~np.isin(N_,['snow','cobweb','vine','pale_hanging_moss','glow_lichen','ladder'])&~np.char.endswith(N_,'_carpet')
        lb,k=ND.label(s); c=np.bincount(lb.ravel()); c[0]=0; big=set(np.unique(np.r_[lb[0].ravel(),lb[:,0].ravel(),lb[:,-1].ravel(),lb[:,:,0].ravel(),lb[:,:,-1].ravel()]))|{int(c.argmax())}; return s,lb,c,big
    s,lb,c,big=fl(V,N,0); s0,l0,c0,b0=fl(B,NB,0); nr=ND.binary_dilation(ch); ids=[i for i in np.unique(lb[nr]) if i and i not in big]; print('뜬 덩이(6방향)',len(ids))
    for i in ids[:25]:
        q=np.argwhere(lb==i); newer=ch[tuple(q.T)].sum(); was=(l0[tuple(q.T)]>0)&~np.isin(l0[tuple(q.T)],list(b0)); print('   ',W(q[0]),len(q),dict(collections.Counter(N[tuple(q.T)])),'새 칸',int(newer),'전에도 떠 있던 칸',int(was.sum()))
    up=lambda q:(q[0]+1,q[1],q[2]); dn=lambda q:(q[0]-1,q[1],q[2]); bad=collections.defaultdict(list); six=[(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)]
    for q in np.argwhere(nr&~np.isin(N,['air','cave_air','water'])):
        q=tuple(q); m=N[q]; k=io.REG.keys[V[q]]
        full=lambda p:lo[V[p]]==0 and hi[V[p]]==1
        if m in('lantern','soul_lantern'):
            h='hanging=true' in k; t=up(q) if h else dn(q)
            if not sol[t]: bad['등'].append(W(q))
        if m=='iron_chain' and not(sol[up(q)]) and 'axis=y' in k: bad['사슬 위 빔'].append(W(q))
        if m=='iron_chain' and 'axis=y' not in k:
            a=(0,0,1) if 'axis=x' in k else (0,1,0); e=[tuple(np.add(q,np.multiply(a,g))) for g in(1,-1)]
            if not any(sol[x] for x in e): bad['옆 사슬 끊김'].append(W(q))
        if m=='cobweb' and not any(sol[tuple(np.add(q,d))] for d in six):
            bad['거미줄 허공(이웃 거미줄 '+str(any(N[tuple(np.add(q,d))]=='cobweb' for d in six))+')'].append(W(q))
        if m=='ladder':
            g={'north':(0,1,0),'south':(0,-1,0),'west':(0,0,1),'east':(0,0,-1)}[k.split('facing=')[1].split(',')[0].rstrip(']')]
            if not full(tuple(np.add(q,g))): bad['사다리 뒤 빔'].append(W(q))
        if TT['plant'][V[q]] and m not in('cobweb','vine','pale_hanging_moss','cave_vines','cave_vines_plant','hanging_roots','glow_lichen','ladder') and TT['air'][V[dn(q)]] : bad['밑 빈 풀 '+m].append(W(q))
        if (m=='snow' or m.endswith('_carpet')) and not sol[dn(q)]: bad['밑 빈 '+m].append(W(q))
        if m in('cave_vines','cave_vines_plant','hanging_roots','pale_hanging_moss') and not(sol[up(q)] or N[up(q)]==m or N[up(q)].startswith('cave_vines')): bad['위 빈 '+m].append(W(q))
        if m=='vine':
            D={'north':(0,-1,0),'south':(0,1,0),'west':(0,0,-1),'east':(0,0,1),'up':(1,0,0)}
            if not any(f'{a}=true' in k and full(tuple(np.add(q,d))) for a,d in D.items()) and N[up(q)]!='vine': bad['붙을 곳 없는 덩굴'].append(W(q))
        if m in('sand','red_sand','gravel') and not sol[dn(q)]: bad['받침 없는 모래'].append(W(q))
        if (TT['plant'][V[q]] or m.startswith('lantern')) and dn(q) and '_slab' in N[dn(q)] and 'type=bottom' in io.REG.keys[V[dn(q)]]: bad['반블록 위 틈 '+m].append(W(q))
    print('받침',{k:(len(v),v[:5]) for k,v in bad.items()} or '이상 없음')
    # 물·용암: 원천/흐름 옆 빈칸(새로 생긴 것)
    for fluid in('water','lava'):
        w=N==fluid; L=[]
        for q in np.argwhere(w&ND.binary_dilation(ch,iterations=2)):
            for d in six[1:]:
                p=tuple(np.add(q,d))
                if TT['air'][V[p]] or (TT['plant'][V[p]] and N[p] not in('kelp','kelp_plant','seagrass','tall_seagrass')): 
                    if not(V[tuple(q)]==B[tuple(q)] and V[p]==B[p]): L.append((W(q),io.REG.keys[V[tuple(q)]],W(p),N[p]))
        print(fluid,'새로 흐를 수 있는 곳',len(L),L[:5],'둘레 물칸',int((w&nr).sum()))
        fl_=[W(q) for q in np.argwhere(w&ch)]; print('   새로 놓은',fluid,len(fl_),fl_[:3],collections.Counter(io.REG.keys[V[tuple(q)]] for q in np.argwhere(w&ch)))
    pool=(NB=='water')&(V==B)&ND.binary_dilation(ch&TT['air'][V],iterations=1); print('   원래 물이 새로 트인 빈칸에 닿음',int(pool.sum()),[W(q) for q in np.argwhere(pool)[:4]])
    # 문 자리
    x,y,z=P; ax=(1,0) if f in('south','north') else (0,1); nx_=(0,1) if f in('south','north') else (1,0)
    for tn in(0,):
        rows=[]
        for h in range(-1,9):
            r=''
            for u in range(-6,7):
                p=(y+h-O[1],z+ax[1]*u+nx_[1]*tn-O[2],x+ax[0]*u+nx_[0]*tn-O[0]); r+='.' if not sol[p] and N[p] not in('cobweb','water') else 'w' if N[p]=='water' else 'x' if N[p]=='cobweb' else '#'
            rows.append(r)
        print('문 자리 단면(위→아래)'); [print('    ',r) for r in rows[::-1]]
    blk=[];
    for t in(-1,0,1):
        for u in range(-2,3):
            for h in range(0,8):
                p=(y+h-O[1],z+ax[1]*u+nx_[1]*t-O[2],x+ax[0]*u+nx_[0]*t-O[0])
                if (sol[p] or N[p] in('cobweb','water','lava')) : blk.append((W(p),N[p]))
    fl0=[(u,t,N[y-1-O[1],z+ax[1]*u+nx_[1]*t-O[2],x+ax[0]*u+nx_[0]*t-O[0]]) for t in(-1,0,1) for u in(-2,-1,0,1,2)]; print('폭5·깊이3·높이8 네모 안 막힌 칸',len(blk),blk[:10],'바닥 빔',[q for q in fl0 if q[2] in('air','water','cave_air')],collections.Counter(q[2] for q in fl0))
    # 어두운 바닥
    pk=f'{os.environ["SC"]}/걸음{n}.pkl'; import pickle; Di=pickle.load(open(pk,'rb'))['Di']; Lt,t=빛(V); L0,t0=빛(B); sky=np.cumprod(t[::-1],0)[::-1].astype(bool); b3=ND.binary_dilation(ch,iterations=3); top=lambda V_:(hi[V_]==1)&~np.char.endswith(names(V_),('_leaves','glass')) 
    q=[(int(np.floor(k[2]+.01))-O[1],k[1]-O[2],k[0]-O[0]) for k in Di]; q=[k for k in q if b3[k] and k[0]>0 and hi[V[dn(k)]]==1 and not sol[k] and N[k]!='water' and not N[dn(k)].endswith(('_leaves','glass'))]; q=list(set(q)); dk=[k for k in q if Lt[k]==0]; ins=[k for k in dk if not sky[k]]; was=[k for k in ins if L0[k]==0 and not (hi[B[k]]>lo[B[k]])]; print('둘레 3칸 걷는 바닥',len(q),'블록 빛 0',len(dk),'지붕 밑',len(ins),'(전에도 어두웠던',len(was),')',[W(k) for k in ins[:3]]); 
    if ins: a=np.array([W(k) for k in ins]); print('   어두운 범위',a.min(0),a.max(0))
    # 낮은 새 천장: 걷는 높이에 끼인 반칸
    print('사라진 특별한 것',[(W(q),NB[tuple(q)]) for q in np.argwhere(ch) if NB[tuple(q)] in('chest','barrel','lectern','spawner','command_block','chain_command_block','repeating_command_block','beehive','loom','lever','lantern','candle','iron_chain','redstone_wire','repeater','observer','tripwire','tripwire_hook','trapped_chest','dispenser','decorated_pot') or NB[tuple(q)].endswith(('_sign','_button','_plate','_door','_trapdoor'))])
