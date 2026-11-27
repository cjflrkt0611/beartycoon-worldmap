import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
from common import *
import b31_io as io
RG = Path(r'C:\Users\처리\AppData\Local\Temp\claude\38cc650df89c5242\a7603fd1-8044-47b4-aaf4-68e87003ad76\scratchpad\정본분석사본\dimensions\minecraft\overworld\region')
g=load('ground',False); f=load('fluid',False); gn=load('gname',False)
rng=np.random.default_rng(7)
DIRT={'dirt','coarse_dirt','rooted_dirt','mud','clay','podzol','grass_block','moss_block','farmland','dirt_path','gravel'}
STONE={'stone','andesite','diorite','granite','tuff','deepslate','cobblestone','calcite','mossy_cobblestone','smooth_basalt','basalt','blackstone','dripstone_block'}
def fam(n):
    if n in ('grass_block','podzol','mycelium','moss_block'): return 'G'
    if n in DIRT: return 'D'
    if n in STONE: return 'S'
    if n in ('sand','red_sand'): return 's'
    if 'sandstone' in n: return 'T'
    if 'terracotta' in n: return 'C'
    if n in ('snow_block','powder_snow'): return 'W'
    if 'ice' in n: return 'I'
    if n.endswith('ore'): return 'S'
    if n.endswith('air'): return '_'
    if n in ('water','lava'): return '~'
    return '?'
cols={}
for r,(x0,z0,x1,z1) in REG.items():
    pts=[]
    while len(pts)<200:
        x=int(rng.integers(x0,x1)); z=int(rng.integers(z0,z1))
        if f[z,x]<=g[z,x] and g[z,x]>-64: pts.append((x,z))
    cols[r]=pts
cache={}
def vol(cx,cz):
    k=(cx,cz)
    if k not in cache:
        rx,rz=cx>>5,cz>>5
        raw=(RG/f'r.{rx}.{rz}.mca').read_bytes()
        pl=io.payload(raw,32*(cz&31)+(cx&31)); cache[k]=io.chunk_volume(io.parse(pl)[1])
    return cache[k]
res={}
for r,pts in cols.items():
    pats=[]; bad=0; ex=[]
    for x,z in pts:
        v=vol(x>>4,z>>4); y=int(g[z,x])
        seq=[io.REG.names[v[yy+64,z&15,x&15]] for yy in range(y,y-10,-1)]
        p=''.join(fam(n) for n in seq)
        top=p[0]
        # 문법 검사
        ok=True; why=''
        if top=='G':
            rest=p[1:]
            if not rest.startswith('D'): ok=False; why='잔디 밑 흙 없음'
        elif top=='S' and p[1]=='D': ok=False; why='돌 판이 흙 위(뒤집힌 층)'
        elif top=='s':
            if p[1] not in 'sTSD~': ok=False; why='모래 밑 이상'
        elif top=='C':
            if p[1] not in 'CSs': ok=False; why='테라코타 밑 이상'
        if '_' in p[:4]: ok=False; why='4칸 안 빈칸(뜬 판)'
        if not ok: bad+=1; ex.append(dict(x=x,z=z,y=y,층=seq[:6],이유=why))
        pats.append(p[:6])
    from collections import Counter
    res[r]=dict(표본=len(pts), 문법어긋남=bad, 흔한단면=Counter(pats).most_common(6), 예=ex[:6])
    print(r, res[r]['문법어긋남'], res[r]['흔한단면'][:4], [ (e['x'],e['z'],e['층'][:4],e['이유']) for e in ex[:3]])
json.dump(res,open(A/'columns.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
