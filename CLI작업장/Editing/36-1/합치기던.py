"""python 합치기던.py 던N : 시안 마지막 판을 정본에 쓸 목록 합_던N.npz 로. 합치기.py와 같은 손질(받침 없는 것·상태 이름)에 매달린 이끼·사다리·꽃을 더함"""
import sys; _n=sys.argv[1]; exec(open(_n+'.py',encoding='utf8').read().split("if __name__=='__main__'")[0]); V[:]=np.where((V!=A)|~TT['plant'][A],V,A); 뜬것걷기(V,A,O); 뜬것걷기(V,A,O)
_z=np.load('새_'+_n+'.npz'); print(_n,'시안과 같은 칸 수',int((V!=A).sum()),len(_z['c']) if 'c' in _z.files else '옛 형식 2670'); assert _n!='던1' or int((V!=A).sum())==2670
R=json.load(open('../../QA/12-4/reports/reports/blocks.json',encoding='utf8')); AIRL=('air','cave_air'); W=lambda p:(int(p[2])+O[0],int(p[0])+O[1],int(p[1])+O[2])
SOIL={'grass_block','dirt','coarse_dirt','podzol','rooted_dirt','moss_block','mud','mycelium','muddy_mangrove_roots','farmland','clay','pale_moss_block'}; DRY=SOIL|{'sand','red_sand','suspicious_sand'}
NOTFULL=('_slab','_stairs','_fence','_wall','_carpet','_button','_door','_trapdoor','iron_bars','iron_chain','lantern','rail','_cluster','snow','leaf_litter','candle','_pane')
key=lambda q:io.REG.keys[int(V[tuple(q)])]; nm=lambda q:io.REG.names[int(V[tuple(q)])]
def solid(q):
    n=nm(q); return not(TT['air'][V[tuple(q)]] or TT['plant'][V[tuple(q)]] or TT['fluid'][V[tuple(q)]])
def full(q):
    n=nm(q); return solid(q) and (not n.endswith(NOTFULL) or n.endswith('_slab') and 'type=bottom' not in key(q) or n.endswith('_stairs') and 'half=top' in key(q))
import 마무리도구 as MD
def fillprops():
    for i in np.unique(V[V!=A]):
        k=io.REG.keys[int(i)]; n=io.REG.names[int(i)]; p=dict(a.split('=') for a in k[k.index('[')+1:-1].split(',')) if '[' in k else {}; d=R['minecraft:'+n]; D=next(s for s in d['states'] if s.get('default')).get('properties',{})
        if set(p)!=set(D) and set(p)<=set(D): V[(V==i)&(V!=A)]=io.REG.get(n,**{**D,**p})
fillprops(); print('이음 고침',MD.connect(V,V!=A))
H=V.shape; log=collections.Counter(); ex={}
def kill(q,why): V[tuple(q)]=AIR; log[why]+=1; ex.setdefault(why,W(q))
for it in range(4):
    ch=V!=A; near=ND.binary_dilation(ch,iterations=1); N0=V.copy()
    for q in np.argwhere(near):
        y,z,x=map(int,q); n=nm(q)
        if n in AIRL or not(1<=y<H[0]-1 and 1<=z<H[1]-1 and 1<=x<H[2]-1): continue
        k=key(q); dn=(y-1,z,x); up=(y+1,z,x); b=nm(dn)
        if 'half=lower' in k and TT['plant'][V[y,z,x]] and nm(up)!=n: kill(q,'반쪽 큰 풀')
        elif 'half=upper' in k and TT['plant'][V[y,z,x]] and nm(dn)!=n: kill(q,'반쪽 큰 풀')
        elif 'half=upper' in k: pass
        elif n in('red_mushroom','brown_mushroom'):
            if not full(dn): kill(q,'받침 없는 버섯')
            elif b not in('podzol','mycelium'): V[dn]=io.REG.get('podzol',snowy='false') if b in SOIL else V[dn]; log['버섯 밑 흙']+=1
        elif n in('short_grass','tall_grass','fern','large_fern','bush','firefly_bush','azalea','flowering_azalea','dandelion','poppy','azure_bluet','oxeye_daisy','cornflower','allium','lily_of_the_valley','sweet_berry_bush','pink_petals','wildflowers') and b not in SOIL: kill(q,'흙 없는 풀')
        elif n in('short_dry_grass','tall_dry_grass','dead_bush') and b not in DRY and not b.endswith('terracotta'): kill(q,'흙 없는 풀')
        elif n in('leaf_litter','rail','candle') or n=='snow' or n.endswith('_carpet'):
            ok=(not b in AIRL) if n.endswith('_carpet') else full(dn)
            if n=='snow' and b in('ice','packed_ice'): ok=False
            if not ok: kill(q,'받침 없는 '+n)
        elif n in('lantern','soul_lantern'):
            t=up if 'hanging=true' in k else dn; ok=(solid(t) if t==up else full(t) or nm(t).endswith(('_fence','_wall','_slab')))
            if not ok: kill(q,'받침 없는 등')
        elif n in('hanging_roots','cave_vines','cave_vines_plant','spore_blossom') and not(full(up) or nm(up).startswith('cave_vines')): kill(q,'매달 곳 없는 것')
        elif n=='amethyst_cluster':
            f=k.split('facing=')[1].split(',')[0].rstrip(']'); d={'up':(-1,0,0),'down':(1,0,0),'north':(0,1,0),'south':(0,-1,0),'west':(0,0,1),'east':(0,0,-1)}[f]
            if not full((y+d[0],z+d[1],x+d[2])): kill(q,'붙을 곳 없는 결정')
        elif n=='pale_hanging_moss':
            if not(full(up) or nm(up)=='pale_hanging_moss'): kill(q,'매달 곳 없는 이끼')
            elif ('tip=true' in k)!=(nm(dn)!='pale_hanging_moss'): V[y,z,x]=io.REG.get('pale_hanging_moss',tip=str(nm(dn)!='pale_hanging_moss').lower()); log['이끼 끝']+=1
        elif n in('closed_eyeblossom','open_eyeblossom') and b not in SOIL: kill(q,'흙 없는 꽃')
        elif n=='ladder':
            f=k.split('facing=')[1].split(',')[0].rstrip(']'); d={'north':(0,1,0),'south':(0,-1,0),'west':(0,0,1),'east':(0,0,-1)}[f]
            if not full((y+d[0],z+d[1],x+d[2])): kill(q,'붙을 곳 없는 사다리')
        elif n=='sea_pickle' and not full(dn): V[y,z,x]=io.REG.get('water',level='0'); log['받침 없는 바다 불빛']+=1
        elif n in('vine','glow_lichen') and ch[max(y-1,0):y+2,z-1:z+2,x-1:x+2].any():
            D={'north':(0,-1,0),'south':(0,1,0),'west':(0,0,-1),'east':(0,0,1),'up':(1,0,0),'down':(-1,0,0)}
            if not any(f'{s}=true' in k and full((y+d[0],z+d[1],x+d[2])) for s,d in D.items()) and not(n=='vine' and nm(up)=='vine'): kill(q,'붙을 곳 없는 덩굴')
        elif n in('sand','red_sand','gravel') and not solid(dn) and ch[y-1:y+1,z,x].any(): V[y,z,x]=io.REG.get('stone'); log['받침 없는 모래']+=1
        elif n in('grass_block','podzol') and full(up) and ch[y,z,x] : V[y,z,x]=io.REG.get('dirt'); log['덮인 잔디를 흙으로']+=1
        elif n=='grass_block' and 'snowy=' in k and ('snowy=true' in k)!=(nm(up) in('snow','snow_block')): V[y,z,x]=io.REG.get('grass_block',snowy=str(nm(up) in('snow','snow_block')).lower())
    if (N0==V).all(): break
fillprops(); ch=V!=A; bad=collections.Counter()
for i in np.unique(V[ch]):
    k=io.REG.keys[int(i)]; n=io.REG.names[int(i)]; p=dict(a.split('=') for a in k[k.index('[')+1:-1].split(',')) if '[' in k else {}; d=R.get('minecraft:'+n)
    if d is None: bad['없는 블록 '+n]+=1; continue
    P=d.get('properties',{})
    if set(p)!=set(P) or any(p[a] not in P[a] for a in p if a in P): bad[k+' 있어야 할 것 '+','.join(P)]+=1
f=뜬것(V,A,O); lst('합_'+_n,A,V,O); print(_n,'돈 횟수',it+1,'손본 것',dict(log),ex,'\n  상태 이름 어긋남',dict(bad),'| 뜬 것',len(f),f[:4])
