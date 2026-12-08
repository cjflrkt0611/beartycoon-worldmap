"""품질 기준 항목별 독립 측정(읽기만). r1_판독.npz + plan_구역칠_10.json + 바이옴_구역칠_10.json → r3_품질.json, r3_뒤.npz"""
import sys, json, collections
sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
HERE = Path(__file__).parent; Z = HERE.parent
R = np.load(HERE.parent / '검토' / 'r1_판독.npz'); OX, OZ = [int(v) for v in R['origin']]
KEYS = [str(k) for k in R['keys']]; NMA = np.array([k.split('[')[0].split(':')[-1] for k in KEYS]); BN = np.array([str(b).split(':')[-1] for b in R['bionames']] + ['-'])
gy = R['gy'].astype(np.int32); H, W = gy.shape
G0 = NMA[R['gk']]; U0 = NMA[R['u1']]
G1 = G0.copy(); U1 = U0.copy()
cells = json.load(open(Z / 'plan_구역칠_10.json', encoding='utf8'))['칸']
zone_of = np.full((H, W), '', object)
for c in cells:
    zi, xi = c['z'] - OZ, c['x'] - OX; n = c['후'].split('[')[0].split(':')[-1]
    if c['왜'].endswith('지면'): G1[zi, xi] = n
    else: U1[zi, xi] = n
    zone_of[zi, xi] = c['왜'].split()[0]
bl = json.load(open(Z / '바이옴_구역칠_10.json', encoding='utf8'))['칸']
B0 = BN[R['bsurf']]; B1 = B0.copy(); ZC = np.full(B0.shape, '', object)
for c in bl:
    I, J = (c['z'] - OZ) // 4, (c['x'] - OX) // 4; B1[I, J] = c['후']; ZC[I, J] = c['구역']
ZP = np.repeat(np.repeat(ZC, 4, 0), 4, 1)[:H, :W]          # 칸 단위 구역(바이옴)
BP0 = np.repeat(np.repeat(B0, 4, 0), 4, 1)[:H, :W]
wet = R['f_wat']; tree = R['f_tree']
sl = np.hypot(*np.gradient(nd.uniform_filter(gy.astype(np.float32), 3)))
res = {}
zz, xx = np.mgrid[0:H, 0:W]
def tp(z, x): return f'/tp @s {int(x + OX)} {int(gy[z, x]) + 1} {int(z + OZ)}'
# ---------- 1. 구역 모양(B1): 원형도, 고리, 곧은 경계(4×4 바이옴 경계 자체와 흐린 모양 ±1칸)
def runs(mask):
    best = 0; where = None
    for T in (False, True):
        A = mask.T if T else mask
        for i, row in enumerate(A):
            if not row.any(): continue
            d = np.diff(np.r_[0, row.astype(np.int8), 0]); s = np.nonzero(d == 1)[0]; e = np.nonzero(d == -1)[0]
            k = int(np.argmax(e - s))
            if e[k] - s[k] > best: best = int(e[k] - s[k]); where = (int(s[k]), i) if T else (i, int(s[k]))
    return best, where
def runs_tol(edge, tol=1):
    """±tol 칸 안에서 곧게 이어지는 경계 최대 길이(x·z 방향)"""
    best = 0
    for T in (False, True):
        A = edge.T if T else edge
        # 줄 i 주변 ±tol 을 합쳐 한 줄로
        acc = np.zeros_like(A)
        for dd in range(-tol, tol + 1): acc |= np.roll(A, dd, 0)
        for row in acc:
            if not row.any(): continue
            d = np.diff(np.r_[0, row.astype(np.int8), 0]); s = np.nonzero(d == 1)[0]; e = np.nonzero(d == -1)[0]
            best = max(best, int((e - s).max()))
    return best
shape = {}
for z in ('가', '나', '다'):
    m = ZP == z
    if not m.any(): continue
    lab, n = nd.label(m); sz = np.bincount(lab.ravel())[1:]
    sm = nd.gaussian_filter(m.astype(np.float32), 6) > 0.5
    e = sm & ~nd.binary_erosion(sm); per = e.sum() * 1.12
    circ = 4 * np.pi * sm.sum() / per ** 2
    cz, cx = nd.center_of_mass(sm); ez, ex = np.nonzero(e); r = np.hypot(ez - cz, ex - cx)
    e4 = m & ~nd.binary_erosion(m)
    # 4×4 원래 경계: 곧은 줄(블록) — 한 줄로 이어진 같은 방향 경계 칸
    er, ew = runs(e4)
    shape[z] = dict(넓이=int(m.sum()), 조각=int(n), 조각크기=sorted(sz.tolist(), reverse=True)[:4], x범위=[int(np.nonzero(m.any(0))[0].min() + OX), int(np.nonzero(m.any(0))[0].max() + OX)],
                    z범위=[int(np.nonzero(m.any(1))[0].min() + OZ), int(np.nonzero(m.any(1))[0].max() + OZ)], 원형도_흐림6=round(float(circ), 3),
                    반지름_표준편차비=round(float(r.std() / r.mean()), 3), 바이옴경계_곧은줄_최대=er, 그자리=tp(*ew) if ew else None,
                    흐린경계_pm1칸_곧은줄=runs_tol(e, 1))
res['1_구역모양'] = shape
# 톱니(경계 끊기로 생긴 4×4 한 칸 돌출·홈): 경계를 따라 1칸 튀어나온 칸 수
mz = ZC != ''
nb = sum(np.roll(np.roll(mz, a, 0), b, 1).astype(int) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
res['1_한칸돌출(이웃1개만 같은 구역)'] = int((mz & (nb == 1)).sum()); res['1_한칸홈(이웃3개가 구역인 빈칸)'] = int((~mz & (nb >= 3)).sum())
# ---------- 2. 이웃 바이옴(섬·침범)
nbr = {}
for z in ('가', '나', '다'):
    m = ZC == z; ring = nd.binary_dilation(m, iterations=1) & ~m
    nbr[z] = collections.Counter(B1[ring].tolist()).most_common(8)
res['2_구역둘레_바깥바이옴(4x4칸)'] = nbr
pg_old = B0 == 'pale_garden'; pg_new = (ZC == '나')
res['2_새pale_garden과_기존pale_garden_닿음(4x4칸)'] = int((nd.binary_dilation(pg_new, iterations=2) & pg_old).sum())
res['2_기존pale_garden까지_최소거리(칸)'] = float(nd.distance_transform_edt(~pg_old)[pg_new].min() * 4) if pg_old.any() else None
mead = B0 == 'meadow'; res['2_meadow(로비)까지_최소거리(칸)'] = {z: float(nd.distance_transform_edt(~mead)[ZC == z].min() * 4) for z in '가나다'}
volc = np.isin(B0, ['pale_garden', 'windswept_hills', 'taiga', 'meadow'])
res['2_화산둘레·로비 바이옴까지_최소거리(칸)'] = {z: float(nd.distance_transform_edt(~volc)[ZC == z].min() * 4) for z in '가나다'}
# 나무(엘프·황혼 숲 침범): 구역 안 나무 기둥 비율, 1000칸당 나무 무리 수
trl, ntr = nd.label(R['f_tree'] & np.isin(NMA[R['tk']], [n for n in set(NMA) if n.endswith('_leaves') or n.endswith('_log')]))
cen = nd.center_of_mass(np.ones_like(trl), trl, range(1, ntr + 1)) if ntr else []
cz_ = np.array([int(c[0]) for c in cen]); cx_ = np.array([int(c[1]) for c in cen])
tsz = np.bincount(trl.ravel())[1:]
tr = {}
for z in ('가', '나', '다'):
    m = ZP == z; sel = m[cz_, cx_] & (tsz >= 6)
    tr[z] = dict(나무열비율=round(float(tree[m].mean()), 4), 나무무리_6칸이상=int(sel.sum()), 천칸당=round(1000 * sel.sum() / m.sum(), 2))
# 비교: 엘프 바깥(x<1620,z>2010 forest류) 과 황혼(copper 등) 지금 밀도
for nmx, m in (('엘프_forest류_x1300-1700_z2000-2900(구역 밖)', (np.isin(BP0, ['forest', 'dark_forest', 'flower_forest'])) & (xx + OX < 1700) & (xx + OX >= 1300) & (zz + OZ > 2000) & (ZP == '')),
               ('황혼_바이옴(구역 밖)', np.isin(BP0, ['copper', 'amber', 'maple', 'russet', 'olive']) & (ZP == '')),
               ('plains(구역 밖)', (BP0 == 'plains') & (ZP == ''))):
    sel = m[cz_, cx_] & (tsz >= 6); tr[nmx] = dict(나무열비율=round(float(tree[m].mean()), 4), 천칸당=round(1000 * sel.sum() / max(1, m.sum()), 2))
res['2_나무(숲침범)'] = tr
# 구역 안 나무 중 바이옴 바뀌는 잎 칸 수(잎 색이 바뀜)
res['2_바이옴바뀌는칸_위_나무열'] = {z: int((tree & (ZP == z)).sum()) for z in '가나다'}
# ---------- 3. 경계가 물·숲 가장자리를 같은 폭으로 따라 도는지(10행)
watd = nd.distance_transform_edt(~wet)
edge_all = (ZP != '') & ~nd.binary_erosion(ZP != '', iterations=1)
side = {}
for z in ('가', '나', '다'):
    e = (ZP == z) & ~nd.binary_erosion(ZP == z)
    near = e & (watd <= 6)
    lab, n = nd.label(nd.binary_dilation(near, iterations=1), structure=np.ones((3, 3)))
    lens = [int(((lab == i) & near).sum()) for i in range(1, n + 1)]
    side[z] = dict(물6칸안_경계칸=int(near.sum()), 가장긴무리=max(lens) if lens else 0)
    if lens:
        i = int(np.argmax(lens)) + 1; zs, xs = np.nonzero((lab == i) & near); side[z]['그자리'] = tp(zs[len(zs) // 2], xs[len(xs) // 2])
    # 숲 가장자리와 나란한지: 경계 칸의 나무까지 거리가 4–40 이고 64칸 넘게 ±3 안에서 일정
    td = nd.distance_transform_edt(~nd.binary_opening(tree, iterations=2))
    ee = e & (td >= 4) & (td <= 40)
    lab2, n2 = nd.label(ee, structure=np.ones((3, 3))); best = 0; bw_ = None
    for i in range(1, n2 + 1):
        v = td[lab2 == i]
        if len(v) >= 64 and v.std() < 3:
            if len(v) > best: best = len(v); zs, xs = np.nonzero(lab2 == i); bw_ = tp(zs[len(zs) // 2], xs[len(xs) // 2])
    side[z]['숲가장자리와_나란한_무리(64칸↑,±3)'] = best; side[z]['그자리2'] = bw_
res['3_물·숲따라도는경계'] = side
# ---------- 4. 상자·리전 경계(B10)
b10 = {}
for z in ('가', '나', '다'):
    m = ZP == z
    xs = np.nonzero(m.any(0))[0] + OX; zs = np.nonzero(m.any(1))[0] + OZ
    b10[z] = dict(상자끝까지_최소=int(min(xs.min() - 1300, 3950 - xs.max(), zs.min() - 1550, 2950 - zs.max())))
e = (ZP != '') & ~nd.binary_erosion(ZP != '')
lines = {}
for X in (1536, 2048, 2560, 3072, 3584):
    c = X - OX
    if 0 < c < W: lines[f'x={X}'] = runs(e[:, c - 1:c + 1].T.copy())[0] if e[:, c - 1:c + 1].any() else 0
for Zl in (2048, 2560):
    c = Zl - OZ; lines[f'z={Zl}'] = runs(e[c - 1:c + 1, :].copy())[0] if e[c - 1:c + 1].any() else 0
b10['리전선_위_곧은경계_최대'] = lines
# 장식(블록 바뀜) 밀도의 바깥선이 리전·청크선을 따라 끊기는지: 바뀐 칸 밀도 8칸 흐림의 x·z 한 줄 차이
chg = np.zeros((H, W), bool)
for c in cells: chg[c['z'] - OZ, c['x'] - OX] = True
den = nd.uniform_filter(chg.astype(np.float32), 9)
jump = {}
for X in range(1536, 3600, 512):
    c = X - OX; jump[f'x={X}'] = round(float(np.abs(den[:, c] - den[:, c - 1]).max()), 3)
for Zl in (2048, 2560):
    c = Zl - OZ; jump[f'z={Zl}'] = round(float(np.abs(den[c] - den[c - 1]).max()), 3)
jump['비교_아무줄(x=2300)'] = round(float(np.abs(den[:, 2300 - OX] - den[:, 2299 - OX]).max()), 3)
b10['바뀐칸밀도_리전선_건너뜀최대'] = jump
res['4_상자·리전경계'] = b10
# ---------- 5. 지면 재질(11·13·14행)
GRASSY = {'grass_block', 'podzol', 'moss_block', 'pale_moss_block', 'mycelium'}
DIRTY = {'coarse_dirt', 'gravel', 'dirt', 'rooted_dirt', 'sand', 'andesite', 'stone', 'mud', 'tuff', 'cobblestone', 'mossy_cobblestone', 'dirt_path'}
gm = {}
for z in ('가', '나', '다'):
    m = (ZP == z) | (zone_of == z)
    land = m & ~wet
    kinds = collections.Counter(G1[land].tolist()).most_common(8); kinds0 = collections.Counter(G0[land].tolist()).most_common(8)
    # 덩어리(기존 거친 흙·자갈과 합쳐서 8연결)
    d1 = land & np.isin(G1, ['coarse_dirt', 'gravel'])
    lab, n = nd.label(d1, structure=np.ones((3, 3))); sz = np.bincount(lab.ravel()); sz[0] = 0
    ms = nd.mean(sl, lab, range(1, n + 1)) if n else np.array([])
    big = [(int(sz[i]), round(float(ms[i - 1]), 2)) for i in np.nonzero(sz >= 600)[0]]
    flatbig = [b for b in big if b[1] < 0.3]
    # 새로 생긴(바뀐 칸이 든) 덩어리 크기 분포
    newlab = np.unique(lab[chg & d1]); nsz = sz[newlab[newlab > 0]]
    # 11행: 평지·물 12칸 밖·잔디 둘러싸인 흙 덩어리
    flat_iso = 0; ex11 = None
    ring_ok = 0
    for i in newlab[newlab > 0]:
        pass
    sel = (ms < 0.3) if n else np.array([], bool)
    wd_min = nd.minimum(watd, lab, range(1, n + 1)) if n else np.array([])
    cand = [i + 1 for i in range(n) if sel[i] and wd_min[i] > 12 and (i + 1) in set(newlab.tolist())]
    flat_iso = len(cand)
    if cand:
        i = cand[len(cand) // 2]; zs, xs = np.nonzero(lab == i); ex11 = tp(zs[0], xs[0])
    # 13행: 32×32 창 거친 흙 비율
    cdf = nd.uniform_filter((land & (G1 == 'coarse_dirt')).astype(np.float32), 32); lf = nd.uniform_filter(land.astype(np.float32), 32)
    r32 = np.where(lf > 0.5, cdf / np.maximum(lf, 1e-6), 0); r32[~m] = 0
    mz_, mx_ = np.unravel_index(np.argmax(r32), r32.shape)
    # 14행: 64×64 창(32칸 걸음) 주재질 비율·재질 수(1% 이상)
    bad85 = 0; tot = 0; worst = (1.0, None); many = 0
    for a in range(0, H - 63, 32):
        for b in range(0, W - 63, 32):
            mm = land[a:a + 64, b:b + 64]
            if mm.sum() < 0.5 * 4096: continue
            if sl[a:a + 64, b:b + 64][mm].mean() >= 0.3: continue
            if not (chg[a:a + 64, b:b + 64].any()): continue
            tot += 1; cnt = collections.Counter(G1[a:a + 64, b:b + 64][mm].tolist()); top = cnt.most_common(1)[0][1] / mm.sum()
            nk = sum(1 for v in cnt.values() if v / mm.sum() >= 0.01)
            if top < 0.85: bad85 += 1
            if nk > 3: many += 1
            if top < worst[0]: worst = (round(top, 3), tp(a + 32, b + 32), cnt.most_common(4))
    # 자갈 점(블록 단위 점 섞임): 4연결 1–3칸 자갈 조각
    gv = (G1 == 'gravel') & chg & m; lg, ng = nd.label(gv); gsz = np.bincount(lg.ravel())[1:]
    gm[z] = dict(지면재질_전=kinds0, 지면재질_후=kinds, 흙덩어리_600칸이상=big, 평지600칸이상=flatbig, 새흙덩어리_수=int(len(nsz)),
                 새흙덩어리_크기분포={'1to7': int((nsz < 8).sum()), '8to49': int(((nsz >= 8) & (nsz < 50)).sum()), '50to199': int(((nsz >= 50) & (nsz < 200)).sum()), '200to599': int(((nsz >= 200) & (nsz < 600)).sum()), '600up': int((nsz >= 600).sum())},
                 평지_물12칸밖_새흙덩어리=flat_iso, 예=ex11, 거친흙_32창최대비율=round(float(r32.max()), 3), 그자리=tp(mz_, mx_),
                 거친흙_32창_30넘는칸비율=round(float((r32 > 0.3)[m].mean()), 4),
                 평지64창_바뀐곳=tot, 주재질85미만창=bad85, 재질4종이상창=many, 가장나쁜창=worst,
                 자갈조각=int(ng), 자갈_1to3칸조각=int((gsz <= 3).sum()), 자갈최대조각=int(gsz.max()) if ng else 0)
res['5_지면재질'] = gm
# ---------- 6. 덮개 밀도(12행·B25), 받침
cov = {}
PL = {'short_grass', 'fern', 'bush', 'leaf_litter', 'short_dry_grass', 'tall_dry_grass', 'dead_bush', 'pale_moss_carpet', 'dandelion', 'poppy', 'cornflower', 'orange_tulip', 'red_tulip', 'wildflowers', 'tall_grass', 'large_fern', 'oxeye_daisy', 'azure_bluet', 'allium', 'pink_tulip', 'white_tulip', 'lily_of_the_valley', 'pink_petals', 'sweet_berry_bush', 'firefly_bush', 'moss_carpet', 'open_eyeblossom', 'closed_eyeblossom', 'sunflower', 'lilac', 'rose_bush', 'peony'}
for z in ('가', '나', '다'):
    m = ((ZP == z) | (zone_of == z)) & np.isin(G0, list(GRASSY)) & ~wet & ~tree
    b = np.isin(U0[m], list(PL)).mean(); a = np.isin(U1[m], list(PL)).mean()
    bare0 = ((U0[m] == 'air') & (G0[m] == 'grass_block')).mean(); bare1 = ((U1[m] == 'air') & (G1[m] == 'grass_block')).mean()
    cov[z] = dict(덮개_전=round(float(b), 3), 덮개_후=round(float(a), 3), 맨잔디_전=round(float(bare0), 3), 맨잔디_후=round(float(bare1), 3),
                  덮개종류_후=collections.Counter(U1[m].tolist()).most_common(9))
res['6_덮개'] = cov
SUP = {'grass_block', 'podzol', 'mycelium', 'dirt', 'coarse_dirt', 'rooted_dirt', 'mud', 'moss_block', 'pale_moss_block', 'farmland'}
placed = np.isin(U1, list(PL - {'pale_moss_carpet'})) & (U1 != U0)
res['6_받침_식물놓는칸_받침아님'] = int((placed & ~np.isin(G1, list(SUP))).sum())
res['6_지면바뀐칸_위_식물_받침아님'] = int((np.isin(U1, list(PL - {'pale_moss_carpet'})) & ~np.isin(G1, list(SUP)) & (G1 != G0)).sum())
res['6_자갈위_식물'] = int((np.isin(U1, list(PL)) & (G1 == 'gravel') & (G1 != G0)).sum())
res['6_흙(거친흙)위_이끼깔개'] = int(((U1 == 'pale_moss_carpet') & (G1 != 'grass_block')).sum())
# 받침 없앤 식물: 위 칸 공기로 만든 곳 중 지면이 잔디 그대로인 곳(풀 걷기)
res['6_잔디위_풀걷음(후=air, 지면 그대로)'] = int(((U1 == 'air') & (U0 != 'air') & (G1 == G0)).sum())
# 덮개 줄·격자: 놓은 덮개 마스크의 자기상관(1–12칸) 최대
pm = ((U1 != U0) & (U1 != 'air')).astype(np.float32)
sub = pm[(ZP != '')].mean()
acs = {}
for z in ('가', '나', '다'):
    m = ZP == z; ys, xs2 = np.nonzero(m); a0, a1, b0, b1 = ys.min(), ys.max() + 1, xs2.min(), xs2.max() + 1
    P = pm[a0:a1, b0:b1] - pm[a0:a1, b0:b1].mean(); F = np.fft.rfft2(P); ac = np.fft.irfft2(F * np.conj(F), s=P.shape); ac /= ac[0, 0]
    pk = max(float(ac[0, 3:13].max()), float(ac[3:13, 0].max()))
    acs[z] = round(pk, 3)
res['6_놓은덮개_자기상관_3-12칸_최대(0이면 무늬없음)'] = acs
# 눈(B3)
res['7_바이옴바뀌는칸_눈'] = int((R['f_snow'] & (ZP != '')).sum())
res['7_구역칸_고도'] = {z: [int(np.percentile(gy[ZP == z], 1)), int(np.percentile(gy[ZP == z], 99))] for z in '가나다'}
json.dump(res, open(HERE / 'r3_품질.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
np.savez_compressed(HERE / 'r3_뒤.npz', G1=G1.astype(str), U1=U1.astype(str), ZP=ZP.astype(str), B1=B1.astype(str), B0=B0.astype(str))
print(json.dumps(res, ensure_ascii=False, default=str))
