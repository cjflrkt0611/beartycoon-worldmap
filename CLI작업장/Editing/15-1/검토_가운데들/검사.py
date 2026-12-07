"""15-1 독립 검토: 가운데 들 구조물 17곳(뼈 제외). 정본 읽기만.
실행: python -I -X utf8 검사.py [자리태그...]"""
import sys, json, importlib.util, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
OUTD = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('inst', WS/'Source/15-0_가운데들설치.py')
sys_argv = sys.argv[:]; sys.argv = ['x', 'none', '__nothing__']
inst = importlib.util.module_from_spec(spec); spec.loader.exec_module(inst)   # 함수만(자리 없음, 쓰기 없음)
sys.argv = sys_argv
LPASS = 'lanternpass' in sys.argv; ONLY = set(a for a in sys.argv[1:] if a != 'lanternpass')
R = json.load(open(WS/'QA/15-0/가운데들설치.json', encoding='utf8'))
BK = WS/'백업/15-0/가운데들_전/region'
RD = np.load(WS/'Editing/15-0/길/길칸.npz'); RX0, RZ0 = [int(v) for v in RD['origin']]; ROAD = RD['ROAD']
RD2 = np.load(WS/'Editing/14-2/길칸.npz'); RX2, RZ2 = [int(v) for v in RD2['origin']]; ROAD2 = RD2['ROAD']

def read_B(x0, z0, x1, z1):
    X0, Z0 = x0//16*16, z0//16*16; X1, Z1 = x1//16*16+16, z1//16*16+16
    V = np.full((384, Z1-Z0, X1-X0), io.AIR, np.int32); cache = {}; cur = []
    for Z in range(Z0, Z1, 16):
        for X in range(X0, X1, 16):
            nmr = f'r.{X//512}.{Z//512}.mca'; f = BK/nmr
            if not f.exists(): f = L.AR/nmr; cur.append(nmr)
            if f not in cache: cache[f] = f.read_bytes()
            p = io.payload(cache[f], (Z % 512//16)*32+X % 512//16)
            if p: V[:, Z-Z0:Z-Z0+16, X-X0:X-X0+16] = io.chunk_volume(io.parse(p)[1])
    return V, sorted(set(cur))

def base(n): return n.split('[')[0].split(':')[-1]
import zipfile, os
_JAR = zipfile.ZipFile(os.path.expandvars(r'%APPDATA%\.minecraft\versions\26.2\26.2.jar'))
VALID = {p.split('/')[-1][:-5] for p in _JAR.namelist() if p.startswith('assets/minecraft/blockstates/') and p.endswith('.json')} | {'air', 'cave_air', 'void_air'}
THIN = set(inst.THINN)
PASS_EXTRA = ('torch', 'wall_torch', 'soul_torch', 'soul_wall_torch', 'redstone_torch', 'redstone_wall_torch', 'copper_torch', 'copper_wall_torch', 'ladder', 'vine', 'rail',
              'powered_rail', 'detector_rail', 'activator_rail', 'lever', 'tripwire', 'cobweb', 'light', 'glow_lichen', 'sculk_vein', 'structure_void', 'void_air', 'cave_vines', 'cave_vines_plant',
              'twisting_vines', 'twisting_vines_plant', 'weeping_vines', 'weeping_vines_plant', 'hanging_roots', 'pale_hanging_moss', 'spore_blossom', 'big_dripleaf_stem', 'small_dripleaf',
              'nether_sprouts', 'crimson_roots', 'warped_roots', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant', 'bubble_column', 'resin_clump', 'string')
def props(n):
    if '[' not in n: return {}
    return dict(kv.split('=', 1) for kv in n.split('[', 1)[1].rstrip(']').split(','))
def classify():
    N = io.REG.keys; K = len(N)
    nm = [base(n) for n in N]
    A = {k: np.zeros(K, bool) for k in ('air', 'pas', 'water', 'lava', 'leaf', 'log', 'tall', 'chest', 'ladder', 'opaque', 'fall', 'nat', 'path', 'persist', 'lily')}
    light = np.zeros(K, np.int16)
    for i, (n, full) in enumerate(zip(nm, N)):
        p = props(full)
        air = n in ('air', 'cave_air', 'void_air')
        pas = air or n in THIN or n.endswith(('tulip', '_sapling', '_flower', '_button', '_sign', '_banner', '_pressure_plate', '_carpet', '_door', '_trapdoor', '_fence_gate', 'coral_fan', '_coral'))\
            or n in PASS_EXTRA or (LPASS and n in ('lantern', 'spruce_fence')) or (n == 'snow' and int(p.get('layers', '1')) <= 1) or n.endswith('_rail') or n == 'water'
        A['air'][i] = air; A['pas'][i] = pas
        A['water'][i] = n in ('water', 'bubble_column', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant') or p.get('waterlogged') == 'true'
        A['lava'][i] = n == 'lava'
        A['leaf'][i] = n.endswith('_leaves'); A['persist'][i] = p.get('persistent') == 'true'
        A['log'][i] = (n.endswith(('_log', '_wood', '_stem')) and 'stripped' not in n) or n in ('mangrove_roots', 'muddy_mangrove_roots')
        A['tall'][i] = n.endswith(('_fence', '_wall')) and 'sign' not in n and 'torch' not in n and 'banner' not in n or n in ('iron_bars',) or n.endswith('_bars')
        A['chest'][i] = n in ('chest', 'trapped_chest', 'barrel')
        A['ladder'][i] = n in ('ladder', 'vine', 'scaffolding', 'twisting_vines', 'twisting_vines_plant', 'weeping_vines', 'weeping_vines_plant', 'cave_vines', 'cave_vines_plant')
        A['fall'][i] = n in ('sand', 'red_sand', 'gravel', 'suspicious_sand', 'suspicious_gravel') or n.endswith('concrete_powder')
        A['nat'][i] = n in inst.NATN or (n.endswith('terracotta') and 'glazed' not in n) or n.endswith('_ore')
        A['path'][i] = n == 'dirt_path'; A['lily'][i] = n == 'lily_pad'
        TRANSP = ('slab', 'stairs', 'fence', 'wall', 'pane', 'glass', 'leaves', 'door', 'lantern', 'chain', 'bars', 'candle', 'pot', 'carpet', 'torch', 'ladder', 'rail', 'sign', 'banner',
                  'button', 'lever', 'plate', 'head', 'skull', 'campfire', 'bell', 'anvil', 'chest', 'bed', 'lectern', 'grindstone', 'brewing', 'cauldron', 'hopper', 'scaffolding', 'rod',
                  'cluster', '_bud', 'dripstone', 'azalea', 'water', 'lava', 'ice', 'honey', 'slime', 'barrier', 'light', 'roots', 'spawner', 'beacon', 'conduit', 'cobweb', 'vine',
                  'lichen', 'coral', 'pickle', 'kelp', 'seagrass', 'sapling', 'bush', 'cactus', 'bamboo', 'grate', 'trial', 'vault', 'core', 'decorated', 'trapdoor', 'gate', 'snow',
                  'flower', 'tulip', 'grass', 'fern', 'petals', 'litter', 'moss_carpet', 'mushroom', 'pointed', 'amethyst_cluster', 'farmland', 'dirt_path', 'soul_sand', 'mud', 'stonecutter',
                  'enchanting', 'daylight', 'composter', 'end_portal_frame', 'chorus', 'flowerpot', 'sculk_sensor', 'shrieker', 'calibrated', 'piston_head', 'moving', 'string', 'tripwire',
                  'blossom', 'dripleaf', 'hanging', 'frogspawn', 'turtle_egg', 'sniffer_egg', 'egg', 'cake', 'shelf', 'lightning', 'golem')
        A['opaque'][i] = not pas and not any(t in n for t in TRANSP)
        lv = 0
        if p.get('lit') == 'false': lv = 0
        elif n in ('lantern', 'glowstone', 'sea_lantern', 'shroomlight', 'jack_o_lantern', 'beacon', 'lava', 'fire', 'campfire', 'respawn_anchor', 'conduit', 'end_gateway', 'end_portal',
                   'copper_lantern') or n.endswith(('froglight', '_copper_lantern', 'copper_bulb')) or n == 'redstone_lamp' and p.get('lit') == 'true':
            lv = 15
        elif n in ('torch', 'wall_torch', 'end_rod', 'copper_torch', 'copper_wall_torch') or (n in ('cave_vines', 'cave_vines_plant') and p.get('berries') == 'true'):
            lv = 14
        elif n.startswith('soul_') and n.endswith(('torch', 'lantern', 'campfire', 'fire')) or n == 'crying_obsidian':
            lv = 10
        elif n.endswith('candle') and p.get('lit') == 'true':
            lv = 3 * int(p.get('candles', '1'))
        elif n in ('redstone_torch', 'redstone_wall_torch'): lv = 7
        elif n in ('magma_block', 'sea_pickle', 'glow_lichen', 'amethyst_cluster'): lv = 3 if n != 'amethyst_cluster' else 5
        if n == 'redstone_lamp' and p.get('lit') != 'true': lv = 0
        light[i] = lv
    return nm, A, light

def heightmap(V, A):
    s = ~(A['pas'][V] | A['leaf'][V] | A['log'][V] | A['water'][V] & A['pas'][V])
    H = (V.shape[0] - 1 - np.argmax(s[::-1], 0)).astype(int); H[~s.any(0)] = 0; return H

def blocklight(V, A, light, ylo, yhi):
    S = V[ylo:yhi]; Lg = light[S].astype(np.int16); opq = A['opaque'][S]
    cur = Lg.copy()
    for _ in range(15):
        m = cur.copy()
        for ax in (0, 1, 2):
            for sh in (1, -1):
                r = np.roll(cur, sh, ax)
                if sh == 1: r[(slice(None),) * ax + (0,)] = 0
                else: r[(slice(None),) * ax + (-1,)] = 0
                m = np.maximum(m, r - 1)
        m[opq] = Lg[opq]; m = np.maximum(m, 0)
        if (m == cur).all(): break
        cur = m
    return cur

def walk(V, A, ylo, yhi, start_mask):
    """발 높이 길찾기. 설 칸 S[y,z,x]: y-1 단단(울타리·담 아님) 또는 사다리/물, y·y+1 지나감."""
    S = V[ylo - 1:yhi + 2]
    pas = A['pas'][S]; wat = A['water'][S] & pas; lad = A['ladder'][S]; tall = A['tall'][S]
    sup = ~pas & ~tall & ~A['lava'][S]
    st = np.zeros(pas.shape, bool)
    st[1:-1] = pas[1:-1] & pas[2:] & (sup[:-2] | lad[1:-1] | wat[1:-1] | wat[:-2] | lad[:-2])
    st[1:-1] &= ~A['lava'][S][1:-1]
    seen = np.zeros_like(st)
    from collections import deque
    q = deque()
    ys, zs, xs = np.nonzero(st & start_mask[None])
    # 가장자리 칸은 맨 위 설 칸만 출발
    top = {}
    for y, z, x in zip(ys, zs, xs):
        if top.get((z, x), -1) < y: top[(z, x)] = y
    for (z, x), y in top.items(): seen[y, z, x] = True; q.append((y, z, x))
    NY, NZ, NX = st.shape
    while q:
        y, z, x = q.popleft()
        # 사다리·덩굴 위아래, 물 헤엄
        for dy in (1, -1):
            yy = y + dy
            if 0 < yy < NY - 1 and st[yy, z, x] and not seen[yy, z, x] and (lad[y, z, x] or lad[yy, z, x] or wat[y, z, x] or wat[yy, z, x] or lad[y - 1, z, x]):
                seen[yy, z, x] = True; q.append((yy, z, x))
        for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            zz, xx = z + dz, x + dx
            if not (0 <= zz < NZ and 0 <= xx < NX): continue
            # 오르기 1칸(머리 위 y+2 비어야), 내려가기 4칸까지(사이 칸 비어야)
            if y + 1 < NY - 1 and st[y + 1, zz, xx] and not seen[y + 1, zz, xx] and pas[y + 2, z, x] if y + 2 < NY else False:
                seen[y + 1, zz, xx] = True; q.append((y + 1, zz, xx))
            for d in range(0, 5):
                yy = y - d
                if yy < 1: break
                if d > 0 and not pas[yy + 1, zz, xx]: break
                if st[yy, zz, xx]:
                    if not seen[yy, zz, xx]: seen[yy, zz, xx] = True; q.append((yy, zz, xx))
                    break
        # 대각선(두 옆 칸이 몸 높이만큼 비었을 때만)
        for dz, dx in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            zz, xx = z + dz, x + dx
            if not (0 <= zz < NZ and 0 <= xx < NX): continue
            for yy in (y + 1, y, y - 1):
                if not (0 < yy < NY - 2) or not st[yy, zz, xx] or seen[yy, zz, xx]: continue
                top_ = max(y, yy)
                if yy > y and not pas[y + 2, z, x]: continue
                if all(pas[top_, z, xx] and pas[top_ + 1, z, xx] and pas[top_, zz, x] and pas[top_ + 1, zz, x] for _ in (0,)):
                    seen[yy, zz, xx] = True; q.append((yy, zz, xx)); break
    return st[1:-1], seen[1:-1]   # 배열 Y 기준 ylo..yhi

def run(rec):
    tag = rec['자리']; key = tag.rsplit('_', 1)[0] if tag[-1].isdigit() else tag
    cells = inst.design(key, rec['돌림']); cx, cz = rec['x'], rec['z']; foot = rec['발Y'] + 64
    xs = [c[0] for c in cells]; zs = [c[2] for c in cells]; dys = [c[1] for c in cells]
    M = 22
    x0, x1, z0, z1 = cx + min(xs) - M, cx + max(xs) + M, cz + min(zs) - M, cz + max(zs) + M
    V, (X0, Z0) = L.read_box(x0, z0, x1, z1); B, curreg = read_B(x0, z0, x1, z1)
    nm, A, light = classify()
    ox, oz = cx - X0, cz - Z0
    SZ, SX = V.shape[1:]
    # 설계도 칸 (설치 때 footrow = 판 높이 줄; 뼈 아님 → 평평. foot 그대로)
    dm = np.zeros(V.shape, bool); ok = tot = 0; chests = []
    for (dx, dy, dz, n, v) in cells:
        if n in ('air', 'cave_air'): continue
        y = foot + dy; i, j = oz + dz, ox + dx
        dm[y, i, j] = True; tot += 1; ok += int(V[y, i, j] == v)
        if n in ('chest', 'trapped_chest', 'barrel'): chests.append((y, i, j, base(io.REG.names[V[y, i, j]])))
    badname = collections.Counter(n for (dx, dy, dz, n, v) in cells if n not in VALID)
    inworld = collections.Counter(base(io.REG.keys[w]) for w in np.unique(V[dm]) if base(io.REG.keys[w]) not in VALID)
    fp = dm.any(0)                                     # 설계도 발자국
    fpd = nd.binary_dilation(fp, iterations=2)
    ylo = max(1, foot + min(dys) - 6); yhi = min(380, foot + max(dys) + 12)
    D = (V != B); Dc = D.any(0)
    # ---- 1 통행
    start = np.zeros((SZ, SX), bool); start[:2] = start[-2:] = True; start[:, :2] = start[:, -2:] = True
    st, seen = walk(V, A, ylo, yhi, start)
    def Y(a): return a + ylo
    reach_chest = []
    for (y, i, j, cn) in chests:
        r = False
        for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1), (0, 0)):
            for dy in (0, 1, -1, -2):
                yy = y + dy - ylo; zz, xx = i + dz, j + dx
                if 0 <= yy < st.shape[0] and 0 <= zz < SZ and 0 <= xx < SX and seen[yy, zz, xx] and (dz, dx) != (0, 0): r = True
        reach_chest.append(dict(좌표=(int(X0 + j), int(y - 64), int(Z0 + i)), 블록=cn, 닿음=r))
    # 지붕 덮인 설 칸 (발자국 안, 위 16칸 안에 설계도 블록)
    roof = np.zeros(st.shape, bool)
    dmS = dm[ylo:yhi + 1 + 16]
    for k in range(2, 17):
        roof[:max(0, dmS.shape[0] - k)] |= dmS[k:k + st.shape[0]] if dmS.shape[0] > k else False
    inner = st & roof & fp[None]
    lab, nl = nd.label(inner, structure=nd.generate_binary_structure(3, 3))
    rooms = []
    lt = blocklight(V, A, light, ylo, yhi + 1)
    lt = lt[:st.shape[0]]
    for k in range(1, nl + 1):
        m = lab == k; n_ = int(m.sum())
        if n_ < 4: continue
        y_, z_, x_ = [int(np.median(a)) for a in np.nonzero(m)]
        rooms.append(dict(칸=n_, 가운데=(int(X0 + x_), int(Y(y_) - 64), int(Z0 + z_)), 닿은칸=int((m & seen).sum()), 빛최대=int(lt[m].max()), 어두운칸=int((m & (lt == 0)).sum())))
    # 큰 구멍: 바닥
    hole = None
    if key == 'cen_great_hole':
        fy = np.nonzero((st & fp[None]).any((1, 2)))[0]
        ry = np.nonzero((seen & fp[None]).any((1, 2)))[0]
        hole = dict(가장낮은설칸=int(Y(fy.min()) - 64) if len(fy) else None, 걸어서닿은가장낮은칸=int(Y(ry.min()) - 64) if len(ry) else None)
    # 기계: 몸통 속 (발 높이 위 2~8칸, 발자국 가운데 7칸 안)
    mach = None
    if key == 'cen_machine':
        rr = np.hypot(*np.mgrid[0:SZ, 0:SX] - np.array([oz, ox])[:, None, None])
        core = (rr <= 7)[None] & st
        mach = dict(몸통속설칸=int(core.sum()), 닿음=int((core & seen).sum()))
    # ---- 2 어두운 방은 rooms 에
    # ---- 3 뜬 블록 / 뜬 잎
    H = heightmap(V, A); HB = heightmap(B, A)
    zone2 = nd.binary_dilation(Dc | fp, iterations=3)
    yl2 = max(1, min(foot + min(dys), int(H[zone2].min())) - 8); yh2 = min(383, max(foot + max(dys), int(H[zone2].max())) + 30)
    sol = ~A['air'][V[yl2:yh2]] & ~(A['water'][V[yl2:yh2]] & A['pas'][V[yl2:yh2]]) & zone2[None]
    sol &= ~A['leaf'][V[yl2:yh2]] & ~A['lily'][V[yl2:yh2]]
    labs, ns = nd.label(sol, structure=np.ones((3, 3, 3)))
    gr = np.zeros(sol.shape, bool); gr[0] = True
    edge = zone2 & ~nd.binary_erosion(zone2); gr |= edge[None]
    keep = np.unique(labs[gr & (labs > 0)])
    flo = (labs > 0) & ~np.isin(labs, keep)
    fl = []
    fl_l, fl_n = nd.label(flo, structure=np.ones((3, 3, 3)))
    for k in range(1, fl_n + 1):
        m = fl_l == k; y_, z_, x_ = np.nonzero(m)
        newc = int((m & D[yl2:yh2]).sum())
        fl.append(dict(칸=int(m.sum()), 새칸=newc, 좌표=(int(X0 + x_[0]), int(y_[0] + yl2 - 64), int(Z0 + z_[0])), 블록=sorted({nm[v] for v in V[yl2:yh2][m]})[:4]))
    # 잎: 잎+줄기 덩어리에 줄기가 없거나, 줄기에서 6칸 넘는 잎(자연 잎만)
    def leafcheck(W):
        S = W[yl2:yh2]; lfa = A['leaf'][S] & zone2[None]; lf = lfa & ~A['persist'][S]; lg = A['log'][S]
        lb, nl_ = nd.label(lfa | lg, structure=nd.generate_binary_structure(3, 1))
        haslog = np.zeros(nl_ + 1, bool); haslog[np.unique(lb[lg & (lb > 0)])] = True
        below = np.zeros_like(lfa); below[1:] = ~A['air'][S][:-1] & ~A['leaf'][S][:-1] & ~A['pas'][S][:-1]
        grounded = np.zeros(nl_ + 1, bool); grounded[np.unique(lb[lfa & below & (lb > 0)])] = True
        nolog = lfa & ~haslog[lb] & ~grounded[lb]          # 줄기도 없고 땅에도 안 닿은 잎 덩어리(영구 잎 포함)
        dist = nd.distance_transform_cdt(~lg, metric='taxicab') if lg.any() else np.full(lg.shape, 99)
        far = lf & (dist > 6) & ~nolog
        return nolog, far
    nolog, far = leafcheck(V); nologB, farB = leafcheck(B)
    newnolog = nolog & ~nologB; newfar = far & ~farB
    _lb, _ln = nd.label(newnolog, structure=np.ones((3, 3, 3))); leafcl = []
    for k in range(1, _ln + 1):
        _y, _z, _x = np.nonzero(_lb == k); leafcl.append((int(len(_y)), int(X0 + _x[0]), int(_y[0] + yl2 - 64), int(Z0 + _z[0])))
    leafcl.sort(reverse=True)
    def pts(m, k=5): return [(int(X0 + x_), int(y_ + yl2 - 64), int(Z0 + z_)) for y_, z_, x_ in list(zip(*np.nonzero(m)))[:k]]
    # ---- 4 턱·곧은 면·판·둔덕
    dd = lambda Q: np.maximum.reduce([np.abs(Q - np.roll(Q, s_, a_)) for a_ in (0, 1) for s_ in (1, -1)])
    ring = Dc & ~fpd; ring[:2] = ring[-2:] = False; ring[:, :2] = ring[:, -2:] = False
    ddV, ddB = dd(H), dd(HB)
    newledge = ring & (ddV >= 3) & (ddB < 3)
    lz, lx = np.nonzero(newledge)
    ledges = [(int(X0 + x_), int(H[z_, x_] - 64), int(Z0 + z_), int(ddV[z_, x_])) for z_, x_ in zip(lz, lx)][:8]
    # 곧은 절단: 둘레에서 높이차 2↑ 칸이 x 또는 z 줄로 8칸↑ 이어짐(전에는 없던)
    st2 = ring & (ddV >= 2) & (ddB < 2)
    def runs(m):
        best = 0; where = None
        for ax in (0, 1):
            mm = m if ax == 1 else m.T
            for r_ in range(mm.shape[0]):
                row = np.concatenate([[0], mm[r_].astype(int), [0]]); d_ = np.diff(row); s_ = np.nonzero(d_ == 1)[0]; e_ = np.nonzero(d_ == -1)[0]
                for a, b in zip(s_, e_):
                    if b - a > best: best = b - a; where = (r_, a, ax)
        return best, where
    straight, sw = runs(st2)
    straight_at = None
    if sw:
        r_, a, ax = sw; z_, x_ = (r_, a) if ax == 1 else (a, r_); straight_at = (int(X0 + x_), int(H[z_, x_] - 64), int(Z0 + z_))
    # 네모 판: 바뀐 열 중 높이 같은 덩어리, 발자국 밖으로 넓게 나간 평평한 판
    flatc = Dc & (H != HB) & (ddV == 0)
    fb, fn = nd.label(flatc); plates = []
    for k in range(1, fn + 1):
        m = fb == k; n_ = int(m.sum())
        if n_ < 60: continue
        zz, xx = np.nonzero(m); bb = (zz.max() - zz.min() + 1) * (xx.max() - xx.min() + 1)
        plates.append(dict(칸=n_, 네모채움=round(n_ / bb, 2), 좌표=(int(X0 + int(np.median(xx))), int(H[int(np.median(zz)), int(np.median(xx))] - 64), int(Z0 + int(np.median(zz))))))
    # 둔덕 고리(기계): r 11~18 에서 높아진 칸의 각도 고루 퍼짐
    berm = None
    rr = np.hypot(*np.mgrid[0:SZ, 0:SX] - np.array([oz, ox])[:, None, None]); ang = np.arctan2(*(np.mgrid[0:SZ, 0:SX] - np.array([oz, ox])[:, None, None]))
    if key == 'cen_machine':
        ann = (rr >= 11) & (rr <= 18); up = (H > HB) & ann
        bins = np.floor((ang + np.pi) / (2 * np.pi) * 24).astype(int) % 24
        frac = [float(up[ann & (bins == b)].mean()) for b in range(24)]
        berm = dict(높아진비율=round(float(up[ann].mean()), 2), 높아진각도칸=int(sum(f > 0.4 for f in frac)), 각도24=24)
    # ---- 5 물 샘·모래·물속 공기
    zw = nd.binary_dilation(Dc, iterations=3)[None]
    def wetrisk(W):
        S = W[yl2:yh2]; wet = (A['water'][S] & A['pas'][S]) | A['lava'][S]; air = A['air'][S]
        side = np.zeros_like(air)
        for a_, s_ in ((1, 1), (1, -1), (2, 1), (2, -1)): side |= np.roll(air, s_, a_)
        side[:-1] |= air[1:] & False
        below = np.zeros_like(air); below[1:] = air[:-1]
        leak = wet & (side | below) & zw
        fallm = A['fall'][S] & below & zw
        airw = air & zw & np.vstack([wet[1:], np.zeros((1,) + wet.shape[1:], bool)])
        return leak, fallm, airw
    lk, fa, aw = wetrisk(V); lkB, faB, awB = wetrisk(B)
    nlk, nfa, naw = lk & ~lkB, fa & ~faB, aw & ~awB
    # ---- 6 길
    def road_near(RO, rx, rz):
        out = np.zeros((SZ, SX), bool)
        zs_ = slice(max(0, Z0 - rz), max(0, min(RO.shape[0], Z0 + SZ - rz))); xs_ = slice(max(0, X0 - rx), max(0, min(RO.shape[1], X0 + SX - rx)))
        sub = RO[zs_, xs_]
        if sub.size: out[zs_.start + rz - Z0: zs_.start + rz - Z0 + sub.shape[0], xs_.start + rx - X0: xs_.start + rx - X0 + sub.shape[1]] = sub
        return out
    road = road_near(ROAD, RX0, RZ0) | road_near(ROAD2, RX2, RZ2)
    dfp = nd.distance_transform_edt(~fp)
    pathw = A['path'][V[ylo:yhi]].any(0)
    rd = float(dfp[road].min()) if road.any() else None
    pw = float(dfp[pathw & ~fp].min()) if (pathw & ~fp).any() else None
    road_in = int((road & fpd).sum())
    rec_out = dict(자리=tag, 중심=(cx, rec['발Y'], cz), 설계도일치=round(ok / max(tot, 1), 4), 없는블록이름_설계=dict(badname), 없는블록이름_세계=sorted(inworld), 상자=reach_chest,
                   방=rooms, 큰구멍=hole, 기계=mach,
                   뜬덩어리=[f for f in fl if f['칸'] <= 5000], 새줄기없는잎=int(newnolog.sum()), 새줄기없는잎자리=pts(newnolog), 뜬잎덩어리=leafcl, 새먼잎=int(newfar.sum()), 새먼잎자리=pts(newfar),
                   새3칸턱=int(newledge.sum()), 턱자리=ledges, 곧은절단최장=int(straight), 곧은절단자리=straight_at, 평판=plates, 둔덕=berm,
                   새물샘=int(nlk.sum()), 물샘자리=pts(nlk), 새걸린모래=int(nfa.sum()), 모래자리=pts(nfa), 새물속공기=int(naw.sum()), 물속공기자리=pts(naw),
                   길최소거리=rd, 길칸발자국2칸안=road_in, 흙길블록최소거리=pw, 현재리전으로대신=curreg, 상자범위=(int(X0), int(Z0), int(X0 + SX - 1), int(Z0 + SZ - 1)))
    np.savez_compressed(OUTD/f'{tag}.npz', seen=seen, st=st, ylo=ylo, X0=X0, Z0=Z0, fp=fp, lt=lt)
    return rec_out

out = []
for rec in R['자리']:
    if rec['자리'] == 'cen_giant_bones': continue
    if ONLY and rec['자리'] not in ONLY: continue
    r = run(rec); out.append(r); print(json.dumps(r, ensure_ascii=False), flush=True)
fn = OUTD/('결과.json' if not ONLY else '결과_일부.json')
json.dump(out, open(fn, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print('끝', len(out))



