"""09-5 1번(11/25 사용자 "자작나무는 사용하지 않을게"): 09-4 샘플나무로 로비 고원에 심은 자작 샘플(t122 t121 t257 t134 t150 t255 t258)을
걷고, 같은 자리에 높이가 비슷한 참나무 잎 샘플(09-4와 같은 목록)을 심는다.
걷기: 로비 창(2560–4095) 타일마다 자작 원목·나무 블록·잎·울타리 중 09-4 전 백업과 다른 칸 → 백업 블록(공기·풀).
심기: 샘플나무목록.json 의 자작 자리(x,z)에 높이 차 가장 작은 참나무 샘플 셋 중 하나, 돌림 무작위. 자리 검사·줄기 밑 메움은 09-4_샘플나무.py 와 같음.
실행: python -I Source/09-5_자작바꾸기.py [plan|write]"""
import sys, json, time, collections
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'
QA = WS/'QA/09-5'; QA.mkdir(parents=True, exist_ok=True)
TD = WS.parent/'review/claude/나무분류/나무'
BKR = WS/'백업/09-4/건축배치_전/region'
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
OAK = 't071 t078 t202 t124 t125 t126 t072 t082 t199 t123 t056 t242 t243 t244 t245 t241 t037 t039 t040'.split()
WOODS = ('oak', 'spruce', 'birch', 'jungle', 'acacia', 'dark_oak', 'mangrove', 'cherry', 'pale_oak', 'crimson', 'warped')
def parse_key(k):
    if '[' not in k: return k, {}
    n, p = k[:-1].split('[', 1); return n, dict(kv.split('=', 1) for kv in p.split(','))
ROT = {'north': 'east', 'east': 'south', 'south': 'west', 'west': 'north'}
def rot_props(p, r):
    p = dict(p)
    for _ in range(r):
        q = dict(p)
        for a in ('north', 'east', 'south', 'west'):
            if a in p: q[ROT[a]] = p[a]
        if 'facing' in p and p['facing'] in ROT: q['facing'] = ROT[p['facing']]
        if p.get('axis') in ('x', 'z'): q['axis'] = 'z' if p['axis'] == 'x' else 'x'
        p = q
    return p
def load_tree(t):
    d = np.load(TD/f'{t}.npz', allow_pickle=True); v = d['v']; pal = [str(s) for s in d['pal']]
    cells = []
    for i, k in enumerate(pal):
        n, p = parse_key(k); s = n.replace('minecraft:', '')
        if s in ('air', 'white_wool', 'green_wool') or s.endswith(('_sign', '_wool')): continue
        for w in WOODS:
            if s.startswith(w + '_') and s.endswith(('_log', '_wood', '_fence', '_fence_gate', '_planks', '_slab', '_stairs', '_trapdoor', '_button')) and not s.startswith('stripped'):
                s = 'oak' + s[len(w):]; break
            if s.startswith('stripped_' + w + '_'): s = 'stripped_oak' + s[len('stripped_' + w):]; break
        if s.endswith('_leaves'): p = dict(p, persistent='true')
        ys, zs, xs = np.nonzero(v == i); keep = ys >= 75
        for y, z, x in zip(ys[keep], zs[keep], xs[keep]): cells.append((int(x), int(y) - 75, int(z), s, p))
    logs = [(x, z) for x, y, z, s, p in cells if y == 0 and s.endswith(('_log', '_wood'))] or [(x, z) for x, y, z, s, p in cells if y == 0]
    cx = int(round(np.mean([a for a, _ in logs]))); cz = int(round(np.mean([b for _, b in logs])))
    out = [(x - cx, y, z - cz, s, p) for x, y, z, s, p in cells]
    return dict(t=t, cells=out, base={(x - cx, z - cz) for x, z in logs}, h=max(c[1] for c in out) + 1)
OAKS = [load_tree(t) for t in OAK]
PL = json.load(open(WS/'Editing/09-4/샘플나무목록.json'))
BIR = [p for p in PL if p['fam'] == 'birch']
log('자작 자리', len(BIR), collections.Counter(p['t'] for p in BIR))
rng = np.random.default_rng(925)
SAFE = ('air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'bush', 'leaf_litter', 'wildflowers', 'dandelion', 'poppy', 'cornflower', 'oxeye_daisy', 'azure_bluet')
GX0 = GZ0 = 2560; TILE = 256
tiles = collections.defaultdict(list)
for p in BIR: tiles[((p['x']-GX0)//TILE, (p['z']-GZ0)//TILE)].append(p)
BIRCHB = lambda n: n.startswith('birch_') and n.endswith(('_log', '_wood', '_leaves', '_fence'))
st = collections.Counter(); newlist = []
for (tx, tz), lst in sorted(tiles.items()):
    x0, z0 = max(GX0 + tx*TILE - 16, GX0), max(GZ0 + tz*TILE - 16, GZ0)
    x1, z1 = min(GX0 + (tx+1)*TILE + 15, GX0 + 1535), min(GZ0 + (tz+1)*TILE + 15, GZ0 + 1535)
    V, (X0, Z0) = L.read_box(x0, z0, x1, z1); V0 = V.copy()
    B, _ = L.read_box(x0, z0, x1, z1, base=BKR)
    isb = L.lut(lambda i, n: BIRCHB(n))
    m = isb[V] & (V != B)
    V[m] = B[m]; st['자작칸_걷음'] += int(m.sum())
    names = io.REG.names
    for p in lst:
        x, z = p['x'], p['z']; i, k = x - X0, z - Z0
        col = V[:, k, i]; s = np.array([names[v] not in SAFE and not names[v].endswith(('_leaves', '_log', '_wood')) for v in col]); top = int(np.nonzero(s)[0].max())
        if names[col[top]] not in ('grass_block', 'dirt', 'podzol', 'coarse_dirt'): st['땅아님'] += 1; continue
        cand = sorted(OAKS, key=lambda t: abs(t['h'] - p['h']))[:3]
        placed = False
        for tr in [cand[j] for j in rng.permutation(len(cand))]:
            rot = int(rng.integers(4)); y0 = top + 1
            cells = []
            for (dx, dy, dz, s_, p_) in tr['cells']:
                dx, dz = [(dx, dz), (-dz, dx), (-dx, -dz), (dz, -dx)][rot]; cells.append((dx, dy, dz, s_, rot_props(p_, rot)))
            ok = all(0 <= i+dx < V.shape[2] and 0 <= k+dz < V.shape[1] for dx, dy, dz, _, _ in cells)
            if ok:
                for (dx, dy, dz, s_, p_) in cells:
                    cur = names[V[y0+dy, k+dz, i+dx]]
                    if cur not in SAFE and not cur.endswith('_leaves') and (s_.endswith(('_log', '_wood')) or dy < 3): ok = False; break
            if not ok: continue
            for (dx, dy, dz, s_, p_) in cells:
                cur = names[V[y0+dy, k+dz, i+dx]]
                if s_.endswith(('_log', '_wood')) or cur in SAFE: V[y0+dy, k+dz, i+dx] = io.REG.get(s_, **p_)
            for (bx, bz) in tr['base']:
                bx, bz = [(bx, bz), (-bz, bx), (-bx, -bz), (bz, -bx)][rot]; yy = y0 - 1
                while names[V[yy, k+bz, i+bx]] in SAFE and yy > y0 - 4: V[yy, k+bz, i+bx] = io.REG.get('oak_wood', axis='y'); yy -= 1
            names = io.REG.names
            newlist.append(dict(p, t=tr['t'], fam='oak', rot=rot, h=tr['h'], 바꾼자작=p['t'])); placed = True; st['참나무_심음'] += 1; break
        if not placed: st['자리막힘_못심음'] += 1
    D = V != V0; st['바뀐칸'] += int(D.sum())
    if MODE == 'write' and D.any(): L.write_box(V, V0, (X0, Z0), log=lambda *a: None)
    log('타일', tx, tz, len(lst))
st['남은자작칸_검사'] = 0
if MODE == 'write':
    for (tx, tz) in tiles:
        V, _ = L.read_box(GX0 + tx*TILE, GZ0 + tz*TILE, GX0 + tx*TILE + 255, GZ0 + tz*TILE + 255)
        st['남은자작칸_검사'] += int(L.lut(lambda i, n: BIRCHB(n))[V].sum())
    keepl = [p for p in PL if p['fam'] != 'birch'] + newlist
    json.dump(keepl, open(WS/'Editing/09-4/샘플나무목록.json', 'w'), indent=0)
log(dict(st))
json.dump(dict(st), open(QA/f'자작바꾸기_통계{"" if MODE == "write" else "_시험"}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
# 섞인 자작 잎은 09-5_자작잎바꾸기.py 에서 바꿈
