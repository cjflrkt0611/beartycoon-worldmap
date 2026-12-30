import sys; _n=sys.argv[1]; exec(open('검토/공.py',encoding='utf8').read()); SITE['광6']=((4312,-7,1928),'west',(4298,4323,-8,18,1911,1944))
from collections import Counter
P,f,b,O,V,A,l=싣기(_n,25,25,15); ch=V!=A; near=ND.binary_dilation(ch,iterations=1); NV=names(V); H,Z,X=V.shape
W=lambda q:(int(q[2])+O[0],int(q[0])+O[1],int(q[1])+O[2]); K=lambda q:io.REG.keys[int(V[q])]; Nn=lambda q:io.REG.names[int(V[q])]; Pp=lambda q:props(K(q))
D4={'north':(0,-1,0),'south':(0,1,0),'west':(0,0,-1),'east':(0,0,1)}; op={'north':'south','south':'north','west':'east','east':'west'}; cw={'north':'east','east':'south','south':'west','west':'north'}; ccw={v:k for k,v in cw.items()}
ad=lambda q,d:(q[0]+d[0],q[1]+d[1],q[2]+d[2])
R=json.load(open('../../QA/12-4/reports/reports/blocks.json',encoding='utf8'))
softset=TT['air']|TT['plant']|TT['fluid']; NF=('_slab','_stairs','_fence','_wall','_carpet','_button','_door','_trapdoor','iron_bars','iron_chain','lantern','rail','_cluster','snow','leaf_litter','candle','_pane','campfire','anvil','_leaves','barrel_')
def full(q): n=Nn(q); return not softset[V[q]] and not n.endswith(NF)
def sturdy(q,face):
    n=Nn(q); p=Pp(q)
    if softset[V[q]]: return False
    if n.endswith('_leaves'): return False
    if n.endswith('_slab'): return p['type']=='double' or (face=='up' and p['type']=='top') or (face=='down' and p['type']=='bottom')
    if n.endswith('_stairs'): return (face=='up' and p['half']=='top') or (face=='down' and p['half']=='bottom') or face==p['facing']
    return full(q)
out=Counter(); ex={}
def add(k,q,t=''): out[k]+=1; ex.setdefault(k,[]).append((W(q),t)) if len(ex.get(k,[]))<6 else None
def shape(q):
    p=Pp(q); fc,hf=p['facing'],p['half']; isS=lambda r:Nn(r).endswith('_stairs') and Pp(r)['half']==hf
    def can(d): r=ad(q,D4[d]); return not(Nn(r).endswith('_stairs') and Pp(r)['facing']==fc and Pp(r)['half']==hf)
    r=ad(q,D4[fc])
    if isS(r):
        g=Pp(r)['facing']
        if g not in(fc,op[fc]) and can(op[g]): return 'outer_left' if g==ccw[fc] else 'outer_right'
    r=ad(q,D4[op[fc]])
    if isS(r):
        g=Pp(r)['facing']
        if g not in(fc,op[fc]) and can(g): return 'inner_left' if g==ccw[fc] else 'inner_right'
    return 'straight'
for q in np.argwhere(near):
    q=tuple(map(int,q)); 
    if not all(2<=a<s-2 for a,s in zip(q,V.shape)): continue
    n=Nn(q); k=K(q)
    if n in('air','cave_air','stone'): continue
    p=Pp(q); new=bool(ch[q]); up,dn=ad(q,(1,0,0)),ad(q,(-1,0,0))
    if new:
        d=R.get('minecraft:'+n)
        if d is None: add('없는 블록',q,n); continue
        if set(p)!=set(d.get('properties',{})): add('속성 빠짐',q,k)
    if n.endswith('_stairs') and shape(q)!=p['shape']: add('계단 꺾임 값이 이웃과 다름',q,k+'→'+shape(q))
    if n.endswith(('_fence','iron_bars','glass_pane')):
        for s,v in D4.items():
            r=ad(q,v); m=Nn(r); w=(m.endswith('_fence') and n.endswith('_fence')) or sturdy(r,op[s]) 
            if (p[s]=='true')!=w: add('울타리 이음',q,f'{n} {s}={p[s]} 이웃 {m}')
    if n.endswith('_wall'):
        for s,v in D4.items():
            r=ad(q,v); m=Nn(r); w=m.endswith('_wall') or sturdy(r,op[s]) or m.endswith('iron_bars')
            if (p[s]!='none')!=w: add('담장 이음',q,f'{n} {s}={p[s]} 이웃 {m}')
    if n in('lantern','soul_lantern'):
        t=up if p['hanging']=='true' else dn; m=Nn(t)
        if softset[V[t]] or (t==up and m.endswith('_slab') and Pp(t)['type']=='top') : add('등 받침',q,k+' '+m)
    if n=='rail':
        c=p['shape'].replace('ascending_',''); E={'north_south':('north','south'),'east_west':('east','west')}.get(c) or tuple(c.split('_')); e=[Nn(ad(q,D4[s]))=='rail' or Nn(ad(ad(q,D4[s]),(-1,0,0)))=='rail' or Nn(ad(ad(q,D4[s]),(1,0,0)))=='rail' for s in E]
        if not all(e): add('광차 길 끝',q,c+' '+','.join(s for s,o in zip(E,e) if not o)+':'+','.join(Nn(ad(q,D4[s])) for s,o in zip(E,e) if not o))
        if not sturdy(dn,'up'): add('광차 길 밑',q,Nn(dn))
        s2=[s for s in D4 if Nn(ad(q,D4[s]))=='rail' and s not in E]
        if s2: add('광차 길이 옆 길과 안 이어짐',q,c+str(s2))
    if n in('red_mushroom','brown_mushroom') and Nn(dn) not in('podzol','mycelium'):
        add('버섯이 회백토·균사 아님',q,Nn(dn))
    if n in('short_grass','tall_grass','fern','large_fern','bush','short_dry_grass','tall_dry_grass','dead_bush') and p.get('half')!='upper' and softset[V[dn]]: add('풀 밑 빔',q,n)
    if n in('large_fern','tall_grass'):
        o=up if p['half']=='lower' else dn
        if Nn(o)!=n: add('반쪽 두 칸 풀',q,k)
    if n.endswith('_carpet') and TT['air'][V[dn]]: add('카펫 밑 빔',q,n)
    if n in('snow','leaf_litter') and not (sturdy(dn,'up')) : add('눈·낙엽 밑',q,n+' '+Nn(dn))
    if n=='snow' and Nn(dn) in('ice','packed_ice'): add('눈이 얼음 위',q)
    if n=='amethyst_cluster':
        s=p['facing']; d={**D4,'up':(1,0,0),'down':(-1,0,0)}[s]; r=ad(q,(-d[0],-d[1],-d[2]))
        if not full(r): add('자수정 붙을 곳',q,Nn(r))
    if n=='grass_block' and new:
        if full(up): add('덮인 잔디',q,Nn(up))
    if n in('grass_block','podzol') and (p.get('snowy')=='true')!=(Nn(up) in('snow','snow_block','powder_snow')): add('눈 덮임 값',q,k+' 위 '+Nn(up))
    if n.endswith(('_slab','_stairs','_fence','_wall')) and p.get('waterlogged')=='false' and new and any(Nn(ad(q,v))=='water' for v in [*D4.values()]) : add('물 옆 마른 조각',q,n)
    if n.endswith('mushroom_block') or n=='mushroom_stem':
        F={**D4,'up':(1,0,0),'down':(-1,0,0)}
        for s,v in F.items():
            r=ad(q,v)
            if p[s]=='false' and softset[V[r]] and new: add('버섯 속살(구멍 무늬)이 겉으로',q,n+' '+s); 
    if n=='iron_chain' and p['axis']=='y' and (softset[V[up]]): add('사슬 위 빔',q)
print('==',_n,dict(out)); [print('  ',k,v) for k,v in ex.items()]
# 유체 속: 물 상태
wt=[(W(q),K(tuple(q))) for q in np.argwhere(ch&(NV=='water')) if 'level=0' not in K(tuple(q))]; print('  흐르는 새 물',len(wt))
lt=[(W(q),K(tuple(q))) for q in np.argwhere(ch&(NV=='lava')) if 'level=0' not in K(tuple(q))]; print('  흐르는 새 용암',len(lt))
# 새 빈 곳이 옛 빈 곳과 만나는 자리
air=TT['air'][V]; na=ch&air; oa=TT['air'][A]&air
j=na&ND.binary_dilation(oa,iterations=1); lb,c=ND.label(ND.binary_dilation(j,iterations=2)); r=[]
for i in range(1,c+1):
    q=np.argwhere(j&(lb==i)); r.append((len(q),W(q.min(0)),W(q.max(0))))
print('  새 빈칸이 옛 빈 곳과 맞닿은 무리',len(r),sorted(r,reverse=True)[:8])
