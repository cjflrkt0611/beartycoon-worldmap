"""16-0 늪 개선 A '물길 그물·못 무리' 칸 설계(세계 쓰기 0). 개념 안_개념.npz 의 NEWW·NEWDEP 를 다듬어 칸 목록을 만든다.
→ 늪물길_칸.json (칸마다 x,y,z,전,후,부분), 늪물길_수치.json, 늪물길_마스크.npz
 1) 2D 다듬기: 지킬 곳(길 5·인공 6·장대 마을 10·설치 상자 8·학원 12·나무 3·바다 8·수면 아래 마른 땅 3) 밖, 곧은 16칸 물가 펴기(잡음 굽힘), 작은 조각 지움.
 2) 3D(128칸 창, 둘레 6): 새 물 열 = 바닥(66-깊이) 진흙, 그 위 Y66까지 물, 그 위 공기. 위에 다른 것(잎·인공)이 있으면 그 열 뺌.
    물가 1–4칸 = 둑 비탈(윗면 ≤ 66+거리, 깎기만), 1–2칸은 윗면 진흙(굽은 무리). 깎을 열에 나무·인공 있으면 안 깎음.
 3) 물 샘 검사: 새 물 칸의 4방·아래가 물 또는 단단한 칸이어야 함(풀·공기면 샘) → 샌 열은 물에서 빼고 다시(최대 4번)."""
import sys, json, time, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b94_lib as L, b31_io as io
HERE = Path(__file__).resolve().parent; UP = HERE.parent; WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장')
d = np.load(UP/'판독_늪개선.npz'); M = np.load(UP/'늪_마스크.npz'); A = np.load(UP/'안_개념.npz')
X0, Z0, X1, Z1 = [int(v) for v in d['box']]
HG = d['hg'].astype(np.int32); WY = d['wy'].astype(np.int32); WET = WY > HG; VY = d['vy'].astype(np.int32)
SW, SEA, IW, LAND, VIL, INST = [M[k] for k in ('SW', 'SEA', 'IW', 'LAND', 'VIL', 'INST')]
ART, PATH, TREE = d['art'], d['path'], d['tree']
dist = lambda m: nd.distance_transform_edt(~m)
def box(a, b, c, e):
    m = np.zeros_like(SW); m[max(b-Z0, 0):e-Z0, max(a-X0, 0):c-X0] = True; return m
ACAD = box(1549, 4524, 1868, 4914)
PROT = (dist(PATH) <= 5) | (dist(ART) <= 6) | (dist(VIL) <= 10) | (dist(INST) <= 8) | nd.binary_dilation(ACAD, iterations=12) | (dist(TREE) <= 3) \
       | (dist(SEA) <= 8) | (dist(LAND & (HG <= 65)) <= 3) | (dist(~SW & ~SEA) <= 4)
OKCOL = LAND & (HG >= 66) & (HG <= 70) & ~PROT & (VY <= HG+0)      # 보이는 맨 위 = 땅(위에 잎·인공 없음)
def field(sig, seed):
    r = np.random.default_rng(seed).standard_normal(HG.shape).astype(np.float32); f = nd.gaussian_filter(r, sig); return f/f.std()
# ---------- 1) 2D 다듬기 ----------
W0 = A['NEWW'] & OKCOL
# 곧은 물가 펴기: 잡음으로 테두리 굽힘(±2–3칸), 다시 지킬 곳 안으로
def warp(m, amp, seed):
    ii, jj = np.mgrid[0:m.shape[0], 0:m.shape[1]]
    return nd.map_coordinates(m.astype(np.float32), [ii+amp*field(5, seed), jj+amp*field(5, seed+1)], order=1) > 0.5
def straight_runs(m, n=16):
    """새 물 테두리 중 같은 x(또는 z)로 n칸 넘게 이어진 곧은 변 칸"""
    out = np.zeros_like(m)
    for ax in (0, 1):
        A_ = m if ax == 1 else m.T
        e = A_[:, 1:] != A_[:, :-1]
        r = np.zeros(e.shape, np.int32)
        for i in range(e.shape[0]):
            r[i] = np.where(e[i], (r[i-1] if i else 0)+1, 0)
        bad = r >= n
        o = np.zeros_like(A_); o[:, 1:] |= bad; o[:, :-1] |= bad
        out |= (o if ax == 1 else o.T)
    return out
W = W0.copy()
for it in range(6):
    sr = straight_runs(W) & nd.binary_dilation(W, iterations=1)
    if not sr.any(): break
    reg = nd.binary_dilation(sr, iterations=10)
    Ww = warp(W, 2.5+it, 50+it)
    W = np.where(reg, Ww, W) & OKCOL
# 작은 조각 지움, 기존 물과 이어지지도 않는 120칸 미만 지움
lab, nn = nd.label(W); szs = nd.sum(W, lab, range(1, nn+1)); touch = nd.binary_dilation(IW, iterations=1)
keep = np.zeros(nn+1, bool)
for i in range(nn):
    m_ = lab == i+1; keep[i+1] = szs[i] >= 120 or (szs[i] >= 30 and (m_ & touch).any())
W = keep[lab] & W
DEP = np.zeros(HG.shape, np.int8); ddd = nd.distance_transform_edt(W)
DEP[W] = np.where(ddd[W] <= 1.5, 1, np.where(ddd[W] >= 4.5, 3, 2))
# ---------- 2) 3D ----------
K = {}
def luts():
    n0 = len(io.REG.names)
    if K.get('n') == n0: return K
    N = io.REG.names
    K['A'] = np.array([n in ('air', 'cave_air', 'void_air') for n in N])
    K['WAT'] = np.array([n in ('water', 'bubble_column') for n in N])
    K['WL'] = np.array([io.REG.props[i].get('waterlogged') == 'true' for i in range(n0)])
    SOFTN = {'short_grass', 'tall_grass', 'fern', 'large_fern', 'dead_bush', 'bush', 'firefly_bush', 'leaf_litter', 'dandelion', 'poppy', 'blue_orchid',
             'allium', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'lily_of_the_valley', 'brown_mushroom', 'red_mushroom', 'moss_carpet', 'pink_petals',
             'wildflowers', 'sugar_cane', 'sweet_berry_bush', 'short_dry_grass', 'tall_dry_grass', 'red_tulip', 'white_tulip', 'pink_tulip', 'orange_tulip',
             'open_eyeblossom', 'closed_eyeblossom', 'small_dripleaf', 'big_dripleaf', 'big_dripleaf_stem', 'snow', 'glow_lichen', 'vine', 'seagrass', 'tall_seagrass'}
    K['SOFT'] = np.array([n in SOFTN or n.endswith('_sapling') for n in N])
    K['TREE'] = np.array([n.endswith(('_leaves', '_log', '_wood')) or n in ('mangrove_roots', 'muddy_mangrove_roots') for n in N])
    NAT = {'grass_block', 'dirt', 'coarse_dirt', 'podzol', 'rooted_dirt', 'moss_block', 'mud', 'clay', 'gravel', 'sand', 'stone', 'andesite', 'diorite', 'granite',
           'tuff', 'deepslate', 'dirt_path', 'packed_mud', 'muddy_mangrove_roots', 'cobblestone', 'mossy_cobblestone', 'calcite', 'sandstone', 'smooth_basalt'}
    K['NATG'] = np.array([n in NAT or n.endswith('_ore') for n in N])
    K['SOLID'] = ~(K['A'] | K['WAT'] | K['SOFT'] | K['TREE'])
    K['n'] = n0; return K
WATER = io.REG.get('minecraft:water', level='0'); MUD = io.REG.get('minecraft:mud'); AIR = io.AIR
GRASS = io.REG.get('minecraft:grass_block', snowy='false')
MUDN = field(4, 61)
def softtop(col, top):
    """땅 위로 이어진 풀·사탕수수 같은 무른 칸의 맨 위(없으면 top)"""
    y = top
    while K['SOFT'][col[y+1]]: y += 1
    return y
def bank_plan(Wm):
    """둑 비탈: 새 물에서 1–4칸, 윗면 ≤ 66+거리(깎기만). 진흙: 1–2칸 굽은 무리."""
    dW = nd.distance_transform_edt(~Wm)
    near = (dW >= 0.9) & (dW <= 4.2) & LAND & ~PROT & ~Wm
    tgt = np.where(near, 66+np.ceil(dW).astype(np.int32), 999)
    mudm = near & (dW <= 2.3) & (MUDN > -0.6) | (near & (dW <= 1.2))
    return near, tgt, mudm
def build(Wm, DEPm, log=print):
    near, tgt, mudm = bank_plan(Wm)
    cols = Wm | near
    zs, xs = np.nonzero(cols)
    wins = sorted({((x+X0)//128*128, (z+Z0)//128*128) for z, x in zip(zs, xs)}, key=lambda t: (t[1], t[0]))
    CELLS = {}; leak_cols = set(); skip_cols = set(); st = collections.Counter()
    for (wx, wz) in wins:
        V0, (OX, OZ) = L.read_box(wx-6, wz-6, wx+128+5, wz+128+5)
        Kk = luts(); V = V0.copy(); HY, HZ, HX = V.shape
        # 이 창 안(둘레 6 포함) 모든 계획 열을 얹음(이웃 창 것도 같은 규칙으로 얹어야 샘 검사가 맞음)
        sz0, sx0 = OZ-Z0, OX-X0
        sub = (slice(max(sz0, 0), sz0+HZ), slice(max(sx0, 0), sx0+HX))
        cz, cx = np.nonzero(cols[sub])
        for z2, x2 in zip(cz, cx):
            gz, gx = z2+max(sz0, 0), x2+max(sx0, 0)       # 판독 배열 칸
            lz, lx = gz-sz0, gx-sx0                         # 창 칸
            col = V[:, lz, lx]
            g = Kk['SOLID'][col]; top = HY-1-np.argmax(g[::-1])
            if Wm[gz, gx]:
                bot = 66-int(DEPm[gz, gx])
                above = col[top+1:]
                # 땅 위 공기·풀 말고 다른 것이 있으면(잎·인공) 이 열은 안 됨
                if (~(Kk['A'][above] | Kk['SOFT'][above])).any():
                    skip_cols.add((gx, gz)); continue
                if top-64 > 70 or top-64 < 66:
                    skip_cols.add((gx, gz)); continue
                for y in range(bot+64+1, 66+64+1): V[y, lz, lx] = WATER
                for y in range(66+64+1, softtop(col, top)+1): V[y, lz, lx] = AIR
                if Kk['NATG'][col[bot+64]] and io.REG.names[col[bot+64]] not in ('mud', 'clay'): V[bot+64, lz, lx] = MUD
            else:
                t = int(tgt[gz, gx]); ty = top-64
                if ty > t:
                    above = col[top+1:]
                    if (~(Kk['A'][above] | Kk['SOFT'][above])).any() or not Kk['NATG'][col[top]]: continue
                    topblk = col[top]
                    for y in range(t+64+1, softtop(col, top)+1): V[y, lz, lx] = AIR
                    nm = io.REG.names[topblk]
                    V[t+64, lz, lx] = MUD if mudm[gz, gx] else (GRASS if nm == 'grass_block' else topblk)
                elif mudm[gz, gx] and io.REG.names[col[top]] in ('grass_block', 'dirt', 'coarse_dirt', 'podzol'):
                    V[top, lz, lx] = MUD
        # 샘 검사: 이 창의 안쪽(둘레 6 뺀) 새 물 칸
        Kk = luts()
        newwat = Kk['WAT'][V] & ~Kk['WAT'][V0]
        inner = np.zeros(newwat.shape, bool); inner[:, wz-OZ:wz-OZ+128, wx-OX:wx-OX+128] = True
        nw = newwat & inner
        Wt = Kk['WAT'][V] | Kk['WL'][V]; So = Kk['SOLID'][V]
        okn = Wt | So
        bad = np.zeros_like(nw)
        for dy, dz, dx in ((0, 0, 1), (0, 0, -1), (0, 1, 0), (0, -1, 0), (-1, 0, 0)):
            sh = np.roll(np.roll(np.roll(okn, -dy, 0), -dz, 1), -dx, 2)
            bad |= nw & ~sh
        if bad.any():
            yy, zz, xx = np.nonzero(bad)
            for z2, x2 in set(zip(zz.tolist(), xx.tolist())): leak_cols.add((x2+sx0, z2+sz0))
        # 칸 모음(창 안쪽만)
        ch = (V != V0) & inner
        for yy, zz, xx in zip(*np.nonzero(ch)):
            gx, gz = int(xx+OX), int(zz+OZ)
            part = '물' if Wm[gz-Z0, gx-X0] else ('둑깎기' if V[yy, zz, xx] == AIR or yy-64 == tgt[gz-Z0, gx-X0] else '물가진흙')
            CELLS[(gx, int(yy-64), gz)] = (io.REG.keys[int(V0[yy, zz, xx])], io.REG.keys[int(V[yy, zz, xx])], part)
        st['창'] += 1
        if st['창'] % 20 == 0: log('창', st['창'], '/', len(wins), '칸', len(CELLS), flush=True)
    return CELLS, leak_cols, skip_cols
t0 = time.time()
for rnd in range(5):
    CELLS, leaks, skips = build(W, DEP, log=print)
    print('회', rnd, '칸', len(CELLS), '샌 열', len(leaks), '못 판 열', len(skips), f'{time.time()-t0:.0f}s', flush=True)
    if not leaks and not skips: break
    rm = np.zeros_like(W)
    for (gx, gz) in leaks | skips: rm[gz, gx] = True
    W = W & ~nd.binary_dilation(rm, iterations=1)
    lab, nn = nd.label(W); szs = nd.sum(W, lab, range(1, nn+1)); W = np.isin(lab, 1+np.nonzero(szs >= 30)[0])
    ddd = nd.distance_transform_edt(W); DEP = np.zeros(HG.shape, np.int8)
    DEP[W] = np.where(ddd[W] <= 1.5, 1, np.where(ddd[W] >= 4.5, 3, 2))
cells = [dict(x=x, y=y, z=z, 전=a, 후=b, 부분=p) for (x, y, z), (a, b, p) in sorted(CELLS.items(), key=lambda kv: (kv[0][2], kv[0][0], kv[0][1])) if a != b]
json.dump(dict(칸=cells), open(HERE/'늪물길_칸.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
near, tgt, mudm = bank_plan(W)
np.savez_compressed(HERE/'늪물길_마스크.npz', W=W, DEP=DEP, NEAR=near, TGT=np.where(near, tgt, 0).astype(np.int16), box=d['box'])
# ---------- 검사(2D) ----------
sr = straight_runs(W) & nd.binary_dilation(W, iterations=1)
lab, nn = nd.label(W); circ = []
for i, sl in enumerate(nd.find_objects(lab)):
    m_ = lab[sl] == i+1; a_ = m_.sum()
    per = (m_ & ~nd.binary_erosion(m_)).sum()
    if a_ >= 60: circ.append(round(float(4*np.pi*a_/max(per, 1)**2), 2))
pc = collections.Counter(c['부분'] for c in cells)
wc = sum(1 for c in cells if c['후'].startswith('minecraft:water'))
iw_after = (IW | W).sum()
wcol = {(c['x'], c['z']) for c in cells if c['후'].startswith('minecraft:water')}
zs_, xs_ = np.nonzero(W); miss = sum(1 for z_, x_ in zip(zs_, xs_) if (int(x_+X0), int(z_+Z0)) not in wcol)
out = dict(물열_칸목록에빠짐=miss, 칸=len(cells), 부분=dict(pc), 새물칸_3D=wc, 새물열=int(W.sum()), 깊이=dict(collections.Counter(DEP[W].tolist())),
           물대땅=f"{IW.sum()/SW.sum()*100:.1f} → {iw_after/SW.sum()*100:.1f}", 곧은물가16칸=int(sr.sum()), 물덩어리=int(nn), 원형도_최대=max(circ) if circ else 0,
           원형도_0_85이상=sum(1 for c in circ if c >= 0.85), 최고Y=max(c['y'] for c in cells), 최저Y=min(c['y'] for c in cells),
           리전=sorted({f"r.{c['x']>>9}.{c['z']>>9}.mca" for c in cells}), 자작=sum('birch' in c['후'] for c in cells),
           장대마을까지_최소=float(dist(VIL)[W].min()), 흙길까지_최소=float(dist(PATH)[W | near].min()), 인공까지_최소=float(dist(ART)[W | near].min()))
json.dump(out, open(HERE/'늪물길_수치.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False))
