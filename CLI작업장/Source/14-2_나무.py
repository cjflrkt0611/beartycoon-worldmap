"""14-2 황혼의 숲·툰드라 나무 다시 심기(길 뒤, 12/04 사용자 "길을 먼저 깔고 난 후 나무", "황혼은 옛 여러 색감 유지"). 권장안대로:
 자리 = 09-2에서 걷은 옛 나무 자리(QA/09-2/걷은나무.csv) — 옛 단풍 바이옴(maple·russet·amber·olive·copper) 자리라 잎 색이 옛 색감대로 물듦.
 나무 = 사용자 샘플 나무(09-4 참나무 목록, 자작 잎 섞인 t123–t126 뺌) / 짙은 참나무 = 같은 샘플을 짙은 참나무 원목·잎으로 / 가문비 = 14-0 가문비 샘플.
 종류는 옛 나무 줄기대로(참나무 → 참나무, 짙은 참나무 → 짙은 참나무, 가문비 → 가문비, 자작 → 참나무(황혼)·가문비(툰드라)), 높이는 옛 나무 높이와 가까운 샘플.
 솎기: 샘플 왕관이 옛 나무보다 커서 줄기 사이 max(4, 0.75×(두 왕관 반지름 평균))보다 가까우면 뺌.
 비움: 길 2칸 안 줄기 금지, 길 칸 위 길+5 아래로 잎·가지 금지, 설치 건물 상자+3 안 금지, 물·인공 블록과 겹치면 다른 돌림·샘플로 다시, 그래도 안 되면 뺌.
실행: python -I -X utf8 Source/14-2_나무.py [plan|write] [base=리전폴더] [aw=세계폴더(설치 기록)]"""
import sys, json, time, gzip, csv, subprocess, collections, math
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
MODE = sys.argv[1] if len(sys.argv) > 1 and '=' not in sys.argv[1] else 'plan'
ARG = dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a)
BASE = Path(ARG['base']) if 'base' in ARG else L.AR
AW = Path(ARG['aw']) if 'aw' in ARG else L.AW
DOWRITE = MODE == 'write' or 'base' in ARG
if MODE == 'write' and 'base' not in ARG and 'javaw.exe' in subprocess.run(['tasklist'], capture_output=True, text=True, errors='replace').stdout.lower():
    sys.exit('게임(javaw)이 켜져 있어 쓰지 않음')
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
rng = np.random.default_rng(1424)
# ---------------------------------------------------------------- 샘플
src = (WS/'Source/09-5_자작바꾸기.py').read_text(encoding='utf8'); nsT = {'__file__': str(WS/'Source/09-5_자작바꾸기.py')}
exec(compile(src[:src.index('PL = json.load')], 'tz', 'exec'), nsT)
load_tree, rot_props = nsT['load_tree'], nsT['rot_props']
OAKN = [t for t in nsT['OAK'] if t not in ('t123', 't124', 't125', 't126')]           # 자작 잎 섞인 샘플 뺌
def recolor(tr, wood, leaves):
    c = []
    for (x, y, z, s, p) in tr['cells']:
        if s.startswith('oak_') and s.endswith(('_log', '_wood', '_fence')): s = wood + s[3:]
        elif s.startswith('stripped_oak'): s = 'stripped_' + wood + s[len('stripped_oak'):]
        if s.endswith('_leaves') and leaves: s = leaves
        c.append((x, y, z, s, p))
    return dict(tr, cells=c)
def rad(tr): return max(math.hypot(x, z) for x, y, z, s, p in tr['cells'])
OAKS = [load_tree(t) for t in OAKN]
DARK = [dict(recolor(t, 'dark_oak', 'dark_oak_leaves'), t=t['t'] + 'd') for t in OAKS]
SPR = [recolor(load_tree(t), 'spruce', None) for t in 't148 t285 t206 t208 t220 t009'.split()]
for lst in (OAKS, DARK, SPR):
    for t in lst: t['r'] = rad(t)
FAM = {'oak': OAKS, 'dark_oak': DARK, 'spruce': SPR}
for lst in FAM.values():                                                  # 블록 번호를 미리 모두 등록(표 길이 고정)
    for t in lst:
        for (x, y, z, s_, p_) in t['cells']:
            for r_ in range(4): io.REG.get(s_, **rot_props(p_, r_))
io.REG.get('dirt')
# ---------------------------------------------------------------- 옛 자리
AREAS = {'황혼': (2066, 890, 3492, 1950), '툰드라': (3550, 270, 4825, 1293)}
rows = list(csv.DictReader(open(WS/'QA/09-2/걷은나무.csv', encoding='utf-8-sig')))
OLD = []
for r in rows:
    x, z = int(r['x']), int(r['z'])
    for a, (x0, z0, x1, z1) in AREAS.items():
        if x0 <= x <= x1 and z0 <= z <= z1:
            stem = r['줄기'].replace('_log', '')
            if a == '황혼': fam = {'birch': 'oak'}.get(stem, stem)
            else: fam = 'spruce' if stem in ('spruce', 'birch') else 'oak'
            if fam not in FAM: fam = 'oak'
            OLD.append(dict(x=x, z=z, y=int(r['y']), h=int(r['꼭대기Y']) - int(r['y']) + 1, fam=fam, area=a))
log('옛 자리', len(OLD), collections.Counter((o['area'], o['fam']) for o in OLD))
# 샘플 고르기: 같은 종류에서 높이 가까운 셋 중 하나
for o in OLD:
    lst = sorted(FAM[o['fam']], key=lambda t: abs(t['h'] - o['h']))[:3]
    o['tr'] = lst[int(rng.integers(len(lst)))]; o['rot'] = int(rng.integers(4))
# ---------------------------------------------------------------- 길·건물 상자
C = np.load(WS/'Editing/14-2/길칸.npz'); RX0, RZ0 = [int(v) for v in C['origin']]; ROAD, RH = C['ROAD'], C['RH']
RD2 = nd.binary_dilation(ROAD, iterations=2)
def onroad(x, z): return 0 <= z - RZ0 < ROAD.shape[0] and 0 <= x - RX0 < ROAD.shape[1] and ROAD[z - RZ0, x - RX0]
def nearroad(x, z): return 0 <= z - RZ0 < ROAD.shape[0] and 0 <= x - RX0 < ROAD.shape[1] and RD2[z - RZ0, x - RX0]
_, root = io.parse(gzip.decompress((AW/'data/bt_place/command_storage.dat').read_bytes()))
BOXES = []
for e in root['data'][1]['contents'][1]['s'][1]['log'][1][1]:
    if 'box' in e:
        b = {k: io.gint(e['box'][1], k) if False else int.from_bytes(v[1], 'big', signed=True) for k, v in e['box'][1].items()}
        BOXES.append((b['x1'] - 3, b['z1'] - 3, b['x2'] + 3, b['z2'] + 3))
def inbox(x, z): return any(a <= x <= c and b <= z <= d for a, b, c, d in BOXES)
# ---------------------------------------------------------------- 솎기
order = rng.permutation(len(OLD)); kept = []; grid = collections.defaultdict(list); st = collections.Counter()
for k in order:
    o = OLD[k]
    if nearroad(o['x'], o['z']): st['뺌_길옆줄기'] += 1; continue
    if inbox(o['x'], o['z']): st['뺌_건물상자'] += 1; continue
    ok = True
    for gx in range(o['x'] // 16 - 1, o['x'] // 16 + 2):
        for gz in range(o['z'] // 16 - 1, o['z'] // 16 + 2):
            for q in grid[(gx, gz)]:
                if math.hypot(q['x'] - o['x'], q['z'] - o['z']) < max(4, 0.75 * (q['tr']['r'] + o['tr']['r']) / 2 * 1.0 + 1.5): ok = False; break
            if not ok: break
        if not ok: break
    if not ok: st['뺌_솎기'] += 1; continue
    kept.append(o); grid[(o['x'] // 16, o['z'] // 16)].append(o)
log('솎은 뒤', len(kept), dict(st))
# ---------------------------------------------------------------- 심기
SAFE = ('air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'leaf_litter', 'wildflowers', 'dandelion', 'poppy', 'cornflower', 'oxeye_daisy',
        'azure_bluet', 'snow', 'firefly_bush', 'pink_petals', 'allium', 'moss_carpet', 'short_dry_grass', 'tall_dry_grass', 'sweet_berry_bush', 'dead_bush', 'lily_of_the_valley')
GROUND = ('grass_block', 'dirt', 'podzol', 'coarse_dirt', 'moss_block', 'snow_block', 'rooted_dirt')
TILE = 512; MG = 14
tiles = collections.defaultdict(list)
for o in kept: tiles[((o['x'] // TILE) * TILE, (o['z'] // TILE) * TILE)].append(o)
placed = collections.Counter(); regs = set(); planted = []
for (tx, tz), lst in sorted(tiles.items()):
    xs = [o['x'] for o in lst]; zs = [o['z'] for o in lst]
    V, (vx, vz) = L.read_box(min(xs) - MG, min(zs) - MG, max(xs) + MG, max(zs) + MG, base=BASE); V0 = V.copy()
    N = io.REG.names
    safe = np.array([n in SAFE for n in N]); leafl = np.array([n.endswith('_leaves') for n in N]); gr = np.array([n in GROUND for n in N])
    solidnat = ~safe & ~leafl & ~np.array([n.endswith(('_log', '_wood')) for n in N])
    natb = np.array([n in GROUND or n in ('stone', 'andesite', 'diorite', 'granite', 'tuff', 'gravel', 'calcite', 'deepslate', 'clay', 'sand', 'mud', 'cobblestone', 'mossy_cobblestone', 'packed_ice', 'ice', 'powder_snow', 'dirt_path') or n.endswith(('_ore', '_log', '_wood')) for n in N])
    ID = {}
    def gid(s, p):
        k = (s, tuple(sorted(p.items())))
        if k not in ID: ID[k] = io.REG.get(s, **p)
        return ID[k]
    for o in lst:
        i, k = o['x'] - vx, o['z'] - vz
        col = V[:, k, i]; top = int(np.nonzero(solidnat[col])[0].max())
        if not gr[col[top]]: placed['못_땅아님'] += 1; continue
        y0 = top + 1
        done = False
        tries = [(o['tr'], o['rot'])] + [(o['tr'], r) for r in range(4) if r != o['rot']] + [(t, int(rng.integers(4))) for t in sorted(FAM[o['fam']], key=lambda t: t['r'])[:2]]
        for tr, rot in tries:
            cells = []
            bad = False
            for (dx, dy, dz, s, p) in tr['cells']:
                dx, dz = [(dx, dz), (-dz, dx), (-dx, -dz), (dz, -dx)][rot]
                a, b, c = i + dx, y0 + dy, k + dz
                if not (0 <= a < V.shape[2] and 0 <= c < V.shape[1]): bad = True; break
                wx, wz = a + vx, c + vz
                if onroad(wx, wz) and b - 64 < RH[wz - RZ0, wx - RX0] + 5: bad = True; break
                cur = V[b, c, a]
                islog = s.endswith(('_log', '_wood', '_fence'))
                if islog and not (safe[cur] or leafl[cur]) and dy > 0: bad = True; break
                if not (safe[cur] or leafl[cur] or natb[cur]): bad = True; break  # 인공 블록·물과 겹침 → 다른 돌림
                if not islog and not (safe[cur] or leafl[cur]): continue        # 잎은 땅·바위에 묻히는 칸만 건너뜀
                if not safe[cur] and not islog: continue                       # 이웃 나무 잎은 그대로
                cells.append((b, c, a, gid(s, rot_props(p, rot))))
            if bad: continue
            for (b, c, a, v) in cells: V[b, c, a] = v
            for (bx, bz) in tr['base']:
                dx, dz = [(bx, bz), (-bz, bx), (-bx, -bz), (bz, -bx)][rot]
                a, c = i + dx, k + dz; y = y0 - 1
                while safe[V[y, c, a]] and y > y0 - 7: V[y, c, a] = io.REG.get('dirt'); y -= 1
            if V[y0 - 1, k, i] != V0[y0 - 1, k, i] or io.REG.names[V[y0 - 1, k, i]] == 'grass_block': V[y0 - 1, k, i] = io.REG.get('dirt')
            done = True; placed[f'심음_{o["area"]}_{o["fam"]}'] += 1; planted.append(dict(x=o['x'], y=y0 - 64, z=o['z'], t=tr['t'], fam=o['fam'], area=o['area'], rot=rot)); break
        if not done: placed['못_겹침·길위'] += 1
    D = V != V0
    if D.any():
        regs |= {f'r.{X // 512}.{Z // 512}.mca' for X in range(vx, vx + V.shape[2], 16) for Z in range(vz, vz + V.shape[1], 16) if D[:, Z - vz:Z - vz + 16, X - vx:X - vx + 16].any()}
        if DOWRITE: L.write_box(V, V0, (vx, vz), base=BASE, log=lambda *a: None)
    log('타일', tx, tz, dict(placed))
    del V, V0
st.update(placed); st['바뀐리전'] = sorted(regs)
json.dump(dict(통계=dict(st), 심은나무=planted), open(WS/f'QA/14-2/나무_{MODE}{"_작업본" if "base" in ARG else ""}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=int)
log('끝', json.dumps(dict(st), ensure_ascii=False, default=int))
