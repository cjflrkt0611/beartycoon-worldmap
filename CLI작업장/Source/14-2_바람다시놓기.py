"""14-2 정본 바람 마을 건물 다시 놓기(12/04 사용자 "현재 바람마을 건축물의 크기도 1.7배로 … 맵에 설치되어 있는 건축물들도 오류없이 수정",
"뱀 석상은 똬리 튼 모습으로 혀는 없애줘").

대상: 설치 기록(log) 가운데 바람 묶음 설계도(bt_maya_*, 1.7배 목록 pipe09.SCALE)로 놓인 것. 콘도르 석상 자리(b250)는 똬리 뱀 석상 1.7배.
놓는 법(설치팩·09-4 다시 놓기와 같은 변환 T(x,z,R,m), 기준 칸 = 기록의 x,y,z = 발 높이):
 1. 계획: 새(1.7배) 건물 발자국(블록 있는 열)을 기록 자리에 놓아 봄. 큰 건물부터 차례로, 이미 정한 새 발자국(둘레 2칸)이나
    바람 건물이 아닌 인공 블록(신전·다른 건물, 발 높이 위)과 겹치면 가까운 자리로 옮김(2칸 걸음, 48칸까지):
    옮긴 자리 발 높이 = 발자국 땅 높이 중앙값 + 1, 발자국 열의 80% 이상이 발 높이 ±2 안, 받침 흙 8칸 넘는 열 0, 물 0.
 2. 옛 건물 걷기: 옛 설계도(백업 14-2/설계도_전)의 발 높이 위 블록 → 빈칸(새 건물 칸이 덮으면 그 칸은 새 블록).
 3. 새 건물: 블록이 있는 열은 발 높이부터 열 꼭대기+2까지 설계도 그대로(빈칸 포함 → 땅·옛 블록 걷힘), 발 아래는 블록만.
    발 높이 칸에 블록이 있고 그 밑이 비면 흙으로 받침(8칸까지).
 4. 둘레 다듬기: 발자국에서 1–4칸 떨어진 자연 땅이 발 높이-1+거리보다 높으면 깎아 비탈(윗면 잔디). 인공 블록은 건드리지 않음.
 5. 설치 기록: x·y·z(옮겼으면), box(새 칸 범위), ex(box ±12, 아래 14, 위 5), slot 지움(옛 되돌리기 보관본은 1배라 되돌리기 막음), s17 표시.
실행: python -I Source/14-2_바람다시놓기.py [plan|write] [base=리전폴더] [aw=세계폴더]
  plan = 계획·수만, write = 쓰기(게임 꺼짐 확인). base 없으면 정본.
결과: QA/14-2/바람다시놓기_<mode>.json"""
import sys, os, gzip, json, struct, subprocess, time, collections, math
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'
ARG = dict(a.split('=', 1) for a in sys.argv[2:] if '=' in a)
BASE = Path(ARG['base']) if 'base' in ARG else L.AR
AW = Path(ARG['aw']) if 'aw' in ARG else L.AW
if MODE == 'write' and 'javaw.exe' in subprocess.run(['tasklist'], capture_output=True, text=True, errors='replace').stdout.lower(): sys.exit('게임이 켜져 있음')
SCH = Path(os.path.expandvars(r'%APPDATA%\.minecraft\shader-instance-26.2\config\worldedit\schematics'))
OLD = WS/'백업/14-2/설계도_전'
QA = WS/'QA/14-2'; QA.mkdir(parents=True, exist_ok=True)
# ---------------------------------------------------------------- 설계도 읽기(09-4와 같음)
def varints(b):
    a = np.frombuffer(b, np.uint8); end = (a & 0x80) == 0
    gid = np.r_[0, np.cumsum(end)[:-1]]; start = np.r_[0, np.nonzero(end)[0][:-1]+1]; posin = np.arange(len(a))-start[gid]
    return np.bincount(gid, weights=((a & 0x7f).astype(np.float64)*(2.0**(7*posin))), minlength=int(end.sum())).astype(np.int64)
def parse_key(k):
    k = k.replace('minecraft:', '')
    if '[' not in k: return k, {}
    n, p = k[:-1].split('[', 1)
    return n, dict(kv.split('=', 1) for kv in p.split(','))
def load(path):
    name, r = io.parse(gzip.decompress(Path(path).read_bytes()))
    W, H, Lz = io.gint(r, 'Width'), io.gint(r, 'Height'), io.gint(r, 'Length')
    pal = {io.gint(r['Palette'][1], k): k for k in r['Palette'][1]}
    keys = [pal[i] for i in range(max(pal)+1)]
    V = varints(r['BlockData'][1])[:W*H*Lz].reshape(H, Lz, W)
    off = struct.unpack('>3i', r['Offset'][1])
    return keys, V, off
CW = {'north': 'east', 'east': 'south', 'south': 'west', 'west': 'north'}
MIRX = {'east': 'west', 'west': 'east'}
def turn_props(p, R, m):
    p = dict(p)
    if m:
        q = dict(p)
        for a, b in MIRX.items():
            if a in p: q[b] = p[a]
        if p.get('facing') in MIRX: q['facing'] = MIRX[p['facing']]
        if 'shape' in p: q['shape'] = p['shape'].replace('left', '#').replace('right', 'left').replace('#', 'right')
        if 'hinge' in p: q['hinge'] = 'right' if p['hinge'] == 'left' else 'left'
        p = q
    for _ in range(R % 4):
        q = dict(p)
        for a in ('north', 'east', 'south', 'west'):
            if a in p: q[CW[a]] = p[a]
        if p.get('facing') in CW: q['facing'] = CW[p['facing']]
        if p.get('axis') in ('x', 'z'): q['axis'] = 'z' if p['axis'] == 'x' else 'x'
        p = q
    return p
def rot(x, z, R): return [(x, z), (-z, x), (-x, -z), (z, -x)][R % 4]
def T(x, z, R, m): return rot(-x if m else x, z, R)
AIRN = ('air', 'cave_air', 'void_air', 'structure_void')
def cells_of(path, A, R, m):
    """[(x,y,z, 전역번호, 빈칸?)] — 설치팩처럼 기준점 = Offset(앞 가운데 발 높이)."""
    keys, V, off = load(path)
    H, Lz, W = V.shape
    ax, ay, az = -off[0], -off[1], Lz - 1                              # 설치팩과 같음: 앞뒤 기준은 늘 정면 가장자리
    ids = np.array([io.REG.get(parse_key(k)[0], **turn_props(parse_key(k)[1], R, m)) for k in keys])
    isair = np.array([parse_key(k)[0] in AIRN for k in keys])
    out = []
    ly, lz, lx = np.nonzero(np.ones_like(V, bool))
    v = V[ly, lz, lx]
    keep = ~((ly < ay) & isair[v])
    for yy, zz, xx, vv in zip(ly[keep].tolist(), lz[keep].tolist(), lx[keep].tolist(), v[keep].tolist()):
        dx, dz = T(xx - ax, zz - az, R, m)
        out.append((A[0] + dx, A[1] + yy - ay, A[2] + dz, int(ids[vv]), bool(isair[vv])))
    return out
# ---------------------------------------------------------------- 설치 기록
F = AW/'data/bt_place/command_storage.dat'
fname, root = io.parse(gzip.decompress(F.read_bytes()))
LOG = root['data'][1]['contents'][1]['s'][1]['log'][1][1]
gi = lambda e, k: io.gint(e, k)
MENU = json.load(open(WS/'Editing/08-0_설치팩/목록.json', encoding='utf8'))
N2STEM = {e['n']: e['stem'] for e in MENU}
sys.path.insert(0, str(WS.parent/'review/claude/07-2_마을건축'))
import importlib.util
spec = importlib.util.spec_from_file_location('pipe09', WS.parent/'review/claude/07-2_마을건축/pipe09.py'); P9 = importlib.util.module_from_spec(spec)
_argv = sys.argv; sys.argv = ['pipe09']; spec.loader.exec_module(P9); sys.argv = _argv
SCALED = {'bt_' + k for k in P9.SCALE}
ENT = []
for i, e in enumerate(LOG):
    stem = N2STEM.get(e['n'][1])
    if stem in SCALED and not e.get('s17'):
        ENT.append(dict(i=i, n=e['n'][1], stem=stem, label=e['label'][1], A=(gi(e, 'x'), gi(e, 'y'), gi(e, 'z')), r=gi(e, 'r'), m=gi(e, 'm')))
log('대상 기록', len(ENT), sorted(collections.Counter(d['label'] for d in ENT).items()))
for d in ENT:
    d['old'] = cells_of(OLD/f'{d["stem"]}.schem', d['A'], d['r'] % 4, d['m'])
    d['new'] = cells_of(SCH/f'{d["stem"]}.schem', d['A'], d['r'] % 4, d['m'])
OLDSET = set()
for d in ENT:
    for (x, y, z, v, air) in d['old']:
        if not air and y >= d['A'][1]: OLDSET.add((x, y, z))
# ---------------------------------------------------------------- 둘레 지도(땅 높이·바람 건물 아닌 인공 블록)
X0 = min(min(c[0] for c in d['new']) for d in ENT) - 70; X1 = max(max(c[0] for c in d['new']) for d in ENT) + 70
Z0 = min(min(c[2] for c in d['new']) for d in ENT) - 70; Z1 = max(max(c[2] for c in d['new']) for d in ENT) + 70
X0, Z0 = X0 // 16 * 16, Z0 // 16 * 16; X1, Z1 = X1 // 16 * 16 + 15, Z1 // 16 * 16 + 15
SX, SZ = X1 - X0 + 1, Z1 - Z0 + 1
NAT_W = ('air', 'cave_air', 'water', 'lava', 'grass_block', 'dirt', 'coarse_dirt', 'rooted_dirt', 'podzol', 'mycelium', 'stone', 'andesite', 'diorite',
         'granite', 'tuff', 'deepslate', 'gravel', 'sand', 'red_sand', 'clay', 'snow', 'snow_block', 'powder_snow', 'ice', 'packed_ice', 'blue_ice',
         'moss_block', 'moss_carpet', 'calcite', 'dripstone_block', 'pointed_dripstone', 'mud', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush',
         'leaf_litter', 'wildflowers', 'firefly_bush', 'sweet_berry_bush', 'pink_petals', 'dead_bush', 'dandelion', 'poppy', 'cornflower', 'oxeye_daisy',
         'azure_bluet', 'allium', 'lily_of_the_valley', 'blue_orchid', 'short_dry_grass', 'tall_dry_grass', 'vine', 'glow_lichen', 'bedrock', 'cobweb',
         'smooth_basalt', 'basalt', 'magma_block', 'obsidian', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant', 'amethyst_block', 'budding_amethyst')
def natural(n): return n in NAT_W or n.endswith(('_ore', '_leaves', '_log', 'tulip', '_sapling', 'lilac', 'peony', 'rose_bush', 'sunflower'))
G = np.full((SZ, SX), -64, np.int32); FOREIGN_Y = np.full((SZ, SX), -999, np.int32); WET = np.zeros((SZ, SX), bool)
NAT = None
for tz in range(Z0, Z1 + 1, 256):
    for tx in range(X0, X1 + 1, 256):
        V, (vx, vz) = L.read_box(tx, tz, min(tx + 255, X1), min(tz + 255, Z1), base=BASE)
        names = io.REG.names
        nat = np.array([natural(n) for n in names]); solid = np.array([n not in ('air', 'cave_air', 'water', 'lava') and not n.endswith(('_leaves', '_log')) and n not in
                       ('short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'leaf_litter', 'wildflowers', 'firefly_bush', 'snow', 'moss_carpet', 'dandelion',
                        'poppy', 'cornflower', 'oxeye_daisy', 'azure_bluet', 'allium', 'pink_petals', 'short_dry_grass', 'tall_dry_grass', 'vine', 'glow_lichen')
                        and not n.endswith(('tulip', '_sapling')) for n in names])
        wat = np.array([n == 'water' for n in names])
        # 바람 건물 옛 칸은 빈칸으로 봄
        Vm = V.copy()
        sz_, sx_ = V.shape[1], V.shape[2]
        for (x, y, z) in OLDSET:
            if vx <= x < vx + sx_ and vz <= z < vz + sz_: Vm[y + 64, z - vz, x - vx] = io.AIR
        sol = solid[Vm]
        top = (383 - np.argmax(sol[::-1], 0)) - 64; top[~sol.any(0)] = -64
        art = ~nat[Vm]
        yy = np.arange(384)[:, None, None] - 64
        fy = np.where(art, yy, -999).max(0)                              # 인공 블록 가장 높은 높이
        w_ = (wat[V] & (yy >= top[None])).any(0)
        a0, a1 = tz - Z0, tz - Z0 + min(256, Z1 + 1 - tz); b0, b1 = tx - X0, tx - X0 + min(256, X1 + 1 - tx)
        oz, ox = tz - vz, tx - vx
        G[a0:a1, b0:b1] = top[oz:oz + a1 - a0, ox:ox + b1 - b0]
        FOREIGN_Y[a0:a1, b0:b1] = fy[oz:oz + a1 - a0, ox:ox + b1 - b0]
        WET[a0:a1, b0:b1] = w_[oz:oz + a1 - a0, ox:ox + b1 - b0]
        del V, Vm, sol, art
log('둘레 지도', SX, '×', SZ)
# ---------------------------------------------------------------- 1. 계획
def footprint(d, dx=0, dz=0, dy=0):
    A = d['A']; cols = {}
    for (x, y, z, v, air) in d['new']:
        if not air and y >= A[1]:
            k = (x + dx, z + dz); cols[k] = max(cols.get(k, -999), y + dy)
    return cols
def lowcols(d, dx=0, dz=0, dy=0):
    """열마다 가장 낮은 블록 높이(발 아래 받침 포함) — 밑 빈 곳 검사·받침 채움용."""
    lo = {}
    for (x, y, z, v, air) in d['new']:
        if not air:
            k = (x + dx, z + dz); lo[k] = min(lo.get(k, 999), y + dy)
    foot = d['A'][1] + dy
    return {k: v for k, v in lo.items() if v <= foot}                    # 땅에 닿게 설계된 열만(처마·걸린 등불 열은 뺌)
SUPPORT = 6                                                              # 건물 밑과 땅 사이 이보다 크게 비면 그 자리 안 씀(검토 B21)
PLACED = np.zeros((SZ, SX), bool)
plan = []
ENT.sort(key=lambda d: -len(footprint(d)))
def ok_at(d, dx, dz, foot):
    cols = footprint(d, dx, dz)
    ii = np.array([k[1] - Z0 for k in cols]); jj = np.array([k[0] - X0 for k in cols])
    if ii.min() < 0 or jj.min() < 0 or ii.max() >= SZ or jj.max() >= SX: return None
    if PLACED[ii, jj].any(): return None
    if (FOREIGN_Y[ii, jj] >= foot).any(): return None                   # 발 높이 위에 바람 건물 아닌 인공 블록(신전·다른 건물)
    if WET[ii, jj].any(): return None
    g = G[ii, jj] + 1
    if (np.abs(g - foot) <= 2).mean() < 0.8 and (dx or dz) and (dx, dz) not in PREF.values(): return None
    if (foot - g > 8).any() and (dx or dz): return None
    if d['stem'] == 'bt_maya_glider': return cols, ii, jj                 # 활공 발판은 절벽 끝에 내민 설계(받침 검사 뺌)
    lo = lowcols(d, dx, dz, foot - d['A'][1])
    li = np.array([k[1] - Z0 for k in lo]); lj = np.array([k[0] - X0 for k in lo])
    if li.min() < 0 or lj.min() < 0 or li.max() >= SZ or lj.max() >= SX: return None
    if (np.array(list(lo.values())) - (G[li, lj] + 1) > SUPPORT).any(): return None
    return cols, ii, jj
PREF = {85: (12, -18), 86: (12, 0), 87: (12, 18)}                         # 물길 샘 셋은 한 줄 그대로(남북으로만 벌림)
for d in ENT:
    A = d['A']; best = None
    pdx, pdz = PREF.get(d['i'], (0, 0))
    r0 = ok_at(d, pdx, pdz, A[1])
    if r0:
        best = (pdx, pdz, A[1], r0)
    else:
        for rad in range(2, 50, 2):
            cand = []
            for ddx in range(-rad, rad + 1, 2):
                for ddz in range(-rad, rad + 1, 2):
                    if max(abs(ddx), abs(ddz)) != rad: continue
                    cols = footprint(d, ddx, ddz)
                    ii = np.array([k[1] - Z0 for k in cols]); jj = np.array([k[0] - X0 for k in cols])
                    if ii.min() < 0 or jj.min() < 0 or ii.max() >= SZ or jj.max() >= SX: continue
                    foot = int(np.median(G[ii, jj])) + 1
                    rr = ok_at(d, ddx, ddz, foot)
                    if rr: cand.append((math.hypot(ddx, ddz), ddx, ddz, foot, rr))
            if cand:
                cand.sort(key=lambda c: c[0]); _, ddx, ddz, foot, rr = cand[0]; best = (ddx, ddz, foot, rr); break
    if best is None:
        d['plan'] = None; log('자리 못 찾음', d['i'], d['label'], A); continue
    ddx, ddz, foot, (cols, ii, jj) = best
    d['plan'] = (ddx, ddz, foot - A[1])
    dil = np.zeros((SZ, SX), bool); dil[ii, jj] = True; PLACED |= nd.binary_dilation(dil, iterations=2)
    log(d['i'], d['label'], A, '그대로' if (ddx, ddz) == (0, 0) and foot == A[1] else f'옮김 x{ddx:+d} z{ddz:+d} 발 {A[1]}→{foot}')
st = dict(대상=len(ENT), 그대로=sum(1 for d in ENT if d['plan'] == (0, 0, 0)), 옮김=[dict(기록=d['i'], 이름=d['label'], 옛=d['A'], 이동=d['plan']) for d in ENT if d['plan'] and d['plan'] != (0, 0, 0)],
          못찾음=[dict(기록=d['i'], 이름=d['label']) for d in ENT if d['plan'] is None])
if st['못찾음']:
    json.dump(st, open(QA/f'바람다시놓기_{MODE}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str); sys.exit('자리 못 찾은 건물 있음 — 쓰지 않음')
# ---------------------------------------------------------------- 2–4. 쓰기(건물마다 읽고 고쳐 씀)
names = io.REG.names
AIR = io.AIR; DIRT = io.REG.get('dirt'); GRASS = io.REG.get('grass_block', snowy='false')
nat_id = lambda v: natural(io.REG.names[v])
per = []
ALLNEW = {(x + d['plan'][0], y + d['plan'][2], z + d['plan'][1]) for d in ENT for (x, y, z, v, air) in d['new'] if not air}   # 모든 새 건물 블록 칸(옛 칸 걷기가 이웃 새 건물을 지우지 않게)
for d in sorted(ENT, key=lambda d: d['i']):
    ddx, ddz, ddy = d['plan']; A = d['A']; foot = A[1] + ddy
    new = [(x + ddx, y + ddy, z + ddz, v, air) for (x, y, z, v, air) in d['new']]
    xs = [c[0] for c in new + d['old']]; zs = [c[2] for c in new + d['old']]
    bx0, bx1, bz0, bz1 = min(xs) - 6, max(xs) + 6, min(zs) - 6, max(zs) + 6
    V, (vx, vz) = L.read_box(bx0, bz0, bx1, bz1, base=BASE); V0 = V.copy()
    nm = io.REG.names
    isnat = np.array([natural(n) for n in nm]) if len(nm) else None
    def setv(x, y, z, v): V[y + 64, z - vz, x - vx] = v
    def getv(x, y, z): return V[y + 64, z - vz, x - vx]
    newcells = {(x, y, z): (v, air) for (x, y, z, v, air) in new}
    # 2. 옛 건물 걷기
    removed = 0; low = []
    for (x, y, z, v, air) in d['old']:
        if air or (x, y, z) in ALLNEW: continue   # 새 건물 블록이 덮는 칸만 건너뜀(새 빈칸 자리는 걷음)
        if nm[getv(x, y, z)] != nm[v]: continue                          # 이름으로 비교(담장·판 이음 상태는 게임이 바꿈)
        if y >= A[1]: setv(x, y, z, AIR)
        else: low.append((x, y, z))                                      # 발 아래 옛 바닥·수조 → 흙으로 메움
        removed += 1
    for (x, y, z) in sorted(low, key=lambda c: c[1]):
        setv(x, y, z, DIRT)
    for (x, y, z) in low:
        if nm[getv(x, y + 1, z)] in ('air', 'cave_air'): setv(x, y, z, GRASS)
    # 3. 새 건물
    colmax = {}
    for (x, y, z), (v, air) in newcells.items():
        if not air and y >= foot: colmax[(x, z)] = max(colmax.get((x, z), -999), y)
    placed = 0
    for (x, y, z), (v, air) in newcells.items():
        if y >= foot:
            if (x, z) in colmax and y <= colmax[(x, z)] + 2:
                setv(x, y, z, AIR if air else v); placed += 1
        elif not air:
            setv(x, y, z, v); placed += 1
    filled = 0
    nm = io.REG.names
    for (x, z) in ({} if d['stem'] == 'bt_maya_glider' else colmax):     # 활공 발판은 절벽에 내민 설계 → 받침 흙 없음(매달린 흙 생김)
        if newcells.get((x, foot, z), (0, True))[1]: continue
        y = foot - 1
        while y > foot - 9 and nm[getv(x, y, z)] in ('air', 'cave_air', 'short_grass', 'tall_grass', 'water', 'snow', 'fern', 'bush'):
            setv(x, y, z, DIRT); y -= 1; filled += 1
    # 3b. 건물 밑 빈 곳(발 아래 받침·튀어나온 가장자리) → 땅까지 돌로
    STONE = io.REG.get('stone')
    for (x, z), lo_ in ({} if d['stem'] == 'bt_maya_glider' else lowcols(d, ddx, ddz, ddy)).items():
        y = lo_ - 1
        while y > lo_ - 1 - (SUPPORT + 3) and nm[getv(x, y, z)] in ('air', 'cave_air', 'short_grass', 'tall_grass', 'water', 'snow', 'fern', 'bush', 'leaf_litter', 'wildflowers'):
            setv(x, y, z, STONE if y < foot - 1 else DIRT); y -= 1; filled += 1
    # 4. 둘레 다듬기(자연 땅만 깎음)
    FP = np.zeros(V.shape[1:], bool)
    for (x, z) in colmax: FP[z - vz, x - vx] = True
    dist = nd.distance_transform_edt(~FP)
    nm = io.REG.names
    natl = np.array([natural(n) for n in nm])
    solid_l = np.array([n not in ('air', 'cave_air', 'water') and not n.endswith(('_leaves',)) and n not in ('short_grass', 'tall_grass', 'snow', 'fern', 'bush', 'leaf_litter', 'wildflowers') for n in nm])
    cut = 0
    zz_, xx_ = np.nonzero((dist > 0) & (dist <= 4.5))
    soil = ('dirt', 'stone', 'andesite', 'coarse_dirt', 'tuff', 'gravel', 'diorite', 'granite', 'calcite', 'rooted_dirt')
    for i_, j_ in zip(zz_.tolist(), xx_.tolist()):
        lim = foot - 1 + int(math.ceil(dist[i_, j_]))
        col = V[:, i_, j_]; c_ = 0
        for y in range(319, lim, -1):
            v = col[y + 64]
            if v == AIR: continue
            if not natl[v]: break                                        # 인공 블록 만나면 그 열은 그만
            col[y + 64] = AIR; c_ += 1
        if c_:
            cut += c_
            for y in range(lim, lim - 20, -1):
                v = col[y + 64]
                if v == AIR: continue
                if nm[v] in soil: col[y + 64] = GRASS
                break
    D = V != V0
    per.append(dict(기록=d['i'], 이름=d['label'], 설계도=d['stem'], 옛기준=A, 새기준=(A[0] + ddx, foot, A[2] + ddz), 옛블록걷음=removed, 새칸=placed, 받침흙=filled, 둘레깎음=cut, 바뀐칸=int(D.sum())))
    log(per[-1])
    if MODE == 'write' or 'base' in ARG:
        L.write_box(V, V0, (vx, vz), base=BASE, log=lambda *a: None)
    # 5. 기록
    e = LOG[d['i']]
    nb = dict(x1=min(c[0] for c in new), x2=max(c[0] for c in new), z1=min(c[2] for c in new), z2=max(c[2] for c in new),
              y1=min(c[1] for c in new), y2=max(c[1] for c in new))
    ex = dict(x1=nb['x1'] - 12, x2=nb['x2'] + 12, z1=nb['z1'] - 12, z2=nb['z2'] + 12, y1=nb['y1'] - 14, y2=nb['y2'] + 5)
    e['box'] = (10, {k: (3, struct.pack('>i', v)) for k, v in nb.items()})
    e['ex'] = (10, {k: (3, struct.pack('>i', v)) for k, v in ex.items()})
    for k, v in (('x', A[0] + ddx), ('y', foot), ('z', A[2] + ddz)):
        e[k] = (3, struct.pack('>i', v))
    for k, dv in (('px', ddx), ('pz', ddz)):                             # 기록 목록 "가기" 자리도 옮긴 만큼(검토 지적)
        if k in e and dv:
            t_, raw_ = e[k]; f_ = {3: '>i', 5: '>f', 6: '>d', 4: '>q'}[t_]
            e[k] = (t_, struct.pack(f_, struct.unpack(f_, raw_)[0] + dv))
    e.pop('slot', None)
    e['s17'] = (1, b'\x01')
    if d['label'] == '콘도르 석상':
        e['label'] = (8, '뱀 석상')
st['건물별'] = per
json.dump(st, open(QA/f'바람다시놓기_{MODE}{"_작업본" if "base" in ARG else ""}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
if MODE == 'write' or 'base' in ARG:
    F.write_bytes(gzip.compress(io.serialize(fname, root)))
    n2, r2 = io.parse(gzip.decompress(F.read_bytes())); log('기록 다시 읽음', len(r2['data'][1]['contents'][1]['s'][1]['log'][1][1]))
log('끝', json.dumps({k: v for k, v in st.items() if k != '건물별'}, ensure_ascii=False, default=str))
