"""재검토6 ②: 정본 → ① 구역 칠 9판 → ③ 흔적·틈 6판을 얹은 상태 독립 확인(읽기만).
python -I -X utf8 r2_얹기.py → r2_얹기.json
- ① '전' = 정본, ③ '전' 분류(정본 / ① 후 / 둘 다 아님), 겹친 칸
- ③이 바꾼 열 ±3칸 안 모든 식물: 받침(jar 태그), 두 칸 식물 반쪽, 정본에서도 그랬는지
- 뜬 블록(③ 바뀐 칸 둘레 상자, 6연결, 상자 테두리 안 닿음, 정본에선 없던 것)"""
import sys, json, collections, os, zipfile
sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
SRC = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source'); sys.path.insert(0, str(SRC))
import b31_io as io, b94_lib as L
V_, ZV_ = sys.argv[1], sys.argv[2]
HERE = Path(__file__).parent; TT = HERE.parent.parent; ZO = TT.parent / '구역칠'
ZP = json.load(open(ZO / f'plan_구역칠_{ZV_}.json', encoding='utf8'))['칸']
TP = json.load(open(TT / f'plan_흔적틈_{V_}.json', encoding='utf8'))['칸']
nm = lambda s: s.split('[')[0].split(':')[-1]
full = lambda s: s if ':' in s.split('[')[0] else 'minecraft:' + s
def same(a, b):
    a, b = full(a), full(b)
    if a == b: return True
    if '[' not in a or '[' not in b: return nm(a) == nm(b)
    return False
cache = {}
def chunk(cx, cz):
    if (cx, cz) not in cache:
        raw = (L.AR / f'r.{cx >> 5}.{cz >> 5}.mca').read_bytes(); pl = io.payload(raw, (cz & 31) * 32 + (cx & 31))
        cache[(cx, cz)] = io.chunk_volume(io.parse(pl)[1])
    return cache[(cx, cz)]
def world(x, y, z): return io.REG.keys[chunk(x >> 4, z >> 4)[y + 64, z & 15, x & 15]]
res = {}
# 1) 목록 대조
zmap = {(c['x'], c['y'], c['z']): c for c in ZP}; tmap = {(c['x'], c['y'], c['z']): c for c in TP}
res['①칸'] = len(ZP); res['③칸'] = len(TP)
res['①_같은칸두번'] = len(ZP) - len(zmap); res['③_같은칸두번'] = len(TP) - len(tmap)
z_bad = [[*k, world(*k), c['전']] for k, c in zmap.items() if not same(world(*k), c['전'])]
res['①전≠정본'] = len(z_bad); res['①전≠정본_예'] = z_bad[:10]
cat = collections.Counter(); ex = collections.defaultdict(list)
for k, c in tmap.items():
    w = world(*k); z = zmap.get(k)
    if z is not None:
        if same(c['전'], z['후']): t = '겹침_전=①후'
        elif same(c['전'], w): t = '겹침_전=정본(①후와다름)'
        else: t = '겹침_전=둘다아님'
    else:
        t = '안겹침_전=정본' if same(c['전'], w) else '안겹침_전≠정본'
    cat[t] += 1
    if len(ex[t]) < 8 and t not in ('겹침_전=①후', '안겹침_전=정본'): ex[t].append([*k, w, z['후'] if z else None, c['전'], c['후'], c['왜']])
    if same(c['후'], z['후'] if z else w): cat['후=얹기전(아무것도안바뀜)'] += 1
res['③전_분류'] = dict(cat); res['③전_예'] = dict(ex)
res['겹침_왜'] = dict(collections.Counter(c['왜'].split(' → ')[-1][:12] for k, c in tmap.items() if k in zmap))
# 2) 식물·뜬 블록: ③ 바뀐 칸 묶음별 상자
JAR = zipfile.ZipFile(os.path.expandvars(r'%APPDATA%\.minecraft\versions\26.2\26.2.jar'))
def tagx(t):
    p = f'data/minecraft/tags/block/{t}.json'
    if p not in JAR.namelist(): return set()
    s = set()
    for x in json.loads(JAR.read(p))['values']:
        x = x['id'] if isinstance(x, dict) else x
        s |= tagx(x[1:].split(':')[-1]) if x.startswith('#') else {x.split(':')[-1]}
    return s
SUP = tagx('supports_vegetation') or (tagx('dirt') | {'farmland'}); SUPD = tagx('supports_dry_vegetation') or SUP
TWO = {'tall_grass', 'large_fern', 'sunflower', 'lilac', 'rose_bush', 'peony', 'tall_dry_grass_x'}
PLANTS = {'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'firefly_bush', 'dandelion', 'poppy', 'blue_orchid', 'allium', 'azure_bluet', 'red_tulip', 'orange_tulip',
          'white_tulip', 'pink_tulip', 'oxeye_daisy', 'cornflower', 'lily_of_the_valley', 'wildflowers', 'pink_petals', 'sunflower', 'lilac', 'rose_bush', 'peony',
          'sweet_berry_bush', 'open_eyeblossom', 'closed_eyeblossom', 'short_dry_grass', 'tall_dry_grass', 'dead_bush', 'oak_sapling', 'spruce_sapling', 'dark_oak_sapling',
          'torchflower', 'cactus_flower', 'leaf_litter', 'moss_carpet', 'pale_moss_carpet', 'brown_mushroom', 'red_mushroom', 'snow'}
CARP = {'leaf_litter', 'moss_carpet', 'pale_moss_carpet', 'snow', 'brown_mushroom', 'red_mushroom'}
DRY = {'short_dry_grass', 'tall_dry_grass', 'dead_bush'}
NONSOL = PLANTS | {'air', 'cave_air', 'void_air', 'water', 'lava', 'vine', 'glow_lichen', 'resin_clump', 'lantern', 'torch', 'wall_torch', 'pale_hanging_moss'}
# 묶음: 바뀐 칸 xz 를 32칸 격자로 묶어 상자
cells = list(tmap)
grp = collections.defaultdict(list)
for x, y, z in cells: grp[(x // 48, z // 48)].append((x, y, z))
plant_bad = []; half_bad = []; floats = []; kinds_bad = collections.Counter()
for g, pts in grp.items():
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; zs = [p[2] for p in pts]
    x0, x1, z0, z1, y0, y1 = min(xs) - 4, max(xs) + 4, min(zs) - 4, max(zs) + 4, min(ys) - 6, max(ys) + 6
    Vb, (X0, Z0) = L.read_box(x0, z0, x1, z1)
    ids = Vb[y0 + 64:y1 + 65, z0 - Z0:z1 - Z0 + 1, x0 - X0:x1 - X0 + 1]
    K = np.array(io.REG.keys, dtype=object); S0 = K[ids]; S1 = S0.copy(); chg = np.zeros(S0.shape, bool)
    for plan in (ZP, TP):
        for c in plan:
            if x0 <= c['x'] <= x1 and z0 <= c['z'] <= z1 and y0 <= c['y'] <= y1:
                S1[c['y'] - y0, c['z'] - z0, c['x'] - x0] = full(c['후'])
    for x, y, z in pts: chg[y - y0, z - z0, x - x0] = True
    f = np.vectorize(nm, otypes=[object]); N0 = f(S0).astype(str); N1 = f(S1).astype(str)
    # ③가 바꾼 열 ±3 안
    colm = nd.binary_dilation(chg.any(0), iterations=3)
    for yy, zz, xx in np.argwhere(np.isin(N1, list(PLANTS))):
        if not colm[zz, xx] or yy == 0: continue
        n = N1[yy, zz, xx]; s = S1[yy, zz, xx]; b = N1[yy - 1, zz, xx]; a = N1[yy + 1, zz, xx] if yy + 1 < N1.shape[0] else '?'
        X, Y, Z = int(xx + x0), int(yy + y0), int(zz + z0)
        was = (S0[yy, zz, xx] == S1[yy, zz, xx]) and (S0[yy - 1, zz, xx] == S1[yy - 1, zz, xx]) and (yy + 1 >= N1.shape[0] or S0[yy + 1, zz, xx] == S1[yy + 1, zz, xx])
        why = None
        if n in TWO:
            if 'half=upper' in s:
                if b != n: why = '윗반쪽만'
            else:
                if a != n: why = '아랫반쪽만'
                elif b not in SUP: why = f'받침아님({b})'
        elif n in CARP:
            if b in NONSOL: why = f'뜸({b})'
        elif n in DRY:
            if b not in SUPD: why = f'받침아님({b})'
        elif b not in SUP: why = f'받침아님({b})'
        if why:
            kinds_bad['정본부터' if was else '이번에'] += 1
            if not was: plant_bad.append([X, Y, Z, n, why])
    # 뜬 블록
    sol1 = ~np.isin(N1, list(NONSOL)); sol0 = ~np.isin(N0, list(NONSOL))
    st = nd.generate_binary_structure(3, 1)
    lab, n = nd.label(sol1, structure=st)
    edge = set(np.unique(np.concatenate([lab[0].ravel(), lab[:, 0].ravel(), lab[:, -1].ravel(), lab[:, :, 0].ravel(), lab[:, :, -1].ravel()]))) | {0}
    lab0, n0 = nd.label(sol0, structure=st)
    edge0 = set(np.unique(np.concatenate([lab0[0].ravel(), lab0[:, 0].ravel(), lab0[:, -1].ravel(), lab0[:, :, 0].ravel(), lab0[:, :, -1].ravel()]))) | {0}
    fl0 = np.isin(lab0, [i for i in range(1, n0 + 1) if i not in edge0])
    ch_all = S0 != S1
    for i in range(1, n + 1):
        if i in edge: continue
        m = lab == i
        if not (m & ch_all).any(): continue
        if (m & fl0).sum() == m.sum(): continue
        p = np.argwhere(m)[0]
        floats.append([int(m.sum()), int(p[2] + x0), int(p[0] + y0), int(p[1] + z0), sorted(set(N1[m].tolist()))[:4]])
res['식물문제_정본부터/이번에'] = dict(kinds_bad); res['식물문제_이번에'] = plant_bad[:40]; res['식물문제_이번에_수'] = len(plant_bad)
res['식물문제_이번에_종류'] = dict(collections.Counter(p[4].split('(')[0] for p in plant_bad))
res['뜬블록덩어리'] = floats; res['묶음수'] = len(grp)
json.dump(res, open(HERE / f'r2_얹기_{V_}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
print(json.dumps(res, ensure_ascii=False, default=str)[:5000])
