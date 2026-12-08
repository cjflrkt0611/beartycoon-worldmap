"""15-2 독립검토 2: 길 칸 전/후 검사(읽기만). 흙길 위 막힘·풀, 발 높이차, 공중 반블록, 사막 모래, 툰드라 눈, 가루눈·물·걸린 모래, 곧은 가장자리."""
import sys, json, collections
from pathlib import Path
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import numpy as np, b31_io as io, b94_lib as L
HERE = Path(__file__).parent
BK = WS/'백업/15-2/흙길_전/region'
def read_any(x0, z0, x1, z1, base):
    X0, Z0 = x0//16*16, z0//16*16; X1, Z1 = x1//16*16+16, z1//16*16+16
    V = np.full((384, Z1-Z0, X1-X0), io.AIR, np.int32); cache = {}
    for Z in range(Z0, Z1, 16):
        for X in range(X0, X1, 16):
            fn = f'r.{X//512}.{Z//512}.mca'; f = base/fn
            if not f.exists(): f = L.AR/fn
            if f not in cache: cache[f] = f.read_bytes()
            p = io.payload(cache[f], (Z % 512//16)*32+X % 512//16)
            if p: V[:, Z-Z0:Z-Z0+16, X-X0:X-X0+16] = io.chunk_volume(io.parse(p)[1])
    return V, (X0, Z0)
D = np.load(WS/'Editing/15-2/길지도.npz'); SRC = D['SRC']; RH = D['RH']; BIO = D['BIO']
BN = json.load(open(WS/'QA/15-2/길재질조사.json', encoding='utf8'))['바이옴이름']
SNOWB = {i for i, n in enumerate(BN) if n.split(':')[1] in ('snowy_plains', 'snowy_taiga', 'snowy_slopes', 'frozen_peaks', 'frozen_river', 'grove', 'ice_spikes', 'jagged_peaks', 'snowy_beach')}
DESB = {i for i, n in enumerate(BN) if n.split(':')[1] == 'desert'}
FX = json.load(open(WS/'Editing/15-2/고침_흙길.json', encoding='utf8'))['칸']
CHG = np.zeros((6000, 6000), bool)
for c in FX: CHG[c['z'], c['x']] = True
PLANTS = {'short_grass', 'tall_grass', 'fern', 'large_fern', 'dead_bush', 'pink_petals', 'leaf_litter', 'firefly_bush', 'bush', 'short_dry_grass', 'tall_dry_grass', 'wildflowers', 'dandelion', 'poppy', 'cornflower', 'oxeye_daisy', 'azure_bluet', 'allium', 'blue_orchid', 'lily_of_the_valley', 'sweet_berry_bush', 'red_tulip', 'white_tulip', 'pink_tulip', 'orange_tulip', 'brown_mushroom', 'red_mushroom', 'moss_carpet', 'rose_bush', 'lilac', 'peony', 'sunflower', 'torchflower', 'open_eyeblossom', 'closed_eyeblossom', 'cactus_flower', 'pale_moss_carpet', 'seagrass', 'kelp', 'kelp_plant', 'tall_seagrass', 'lily_pad', 'vine', 'glow_lichen', 'hanging_roots', 'sugar_cane', 'spore_blossom', 'big_dripleaf', 'small_dripleaf_block'}
def mk():
    nm = io.REG.names; ks = io.REG.keys
    air = np.array([n in ('air', 'cave_air', 'void_air') for n in nm])
    plant = np.array([n in PLANTS or n.endswith('_sapling') or n.endswith('_carpet') for n in nm])
    liquid = np.array([n in ('water', 'lava', 'bubble_column') for n in nm])
    small = np.array([n in ('torch', 'wall_torch', 'lantern', 'soul_lantern', 'snow', 'rail', 'redstone_wire') or n.endswith('_button') or n.endswith('_sign') or n.endswith('_banner') or n.endswith('pressure_plate') for n in nm])
    leaves = np.array([n.endswith('_leaves') for n in nm])
    soft = air | plant | liquid | small | leaves          # 지면 찾을 때 건너뜀
    passable = air | plant | liquid | small                 # 몸이 지나감(눈 덮개는 따로)
    h = np.ones(len(nm))
    for i, (n, k) in enumerate(zip(nm, ks)):
        if n.endswith('_slab') and 'type=bottom' in k: h[i] = .5
        elif n.endswith('_stairs') and 'half=bottom' in k: h[i] = .5   # 오르는 계단은 반 칸 턱으로 본다
        elif n in ('dirt_path', 'farmland'): h[i] = 1.0               # 15/16 이지만 걷기엔 1
        elif n in ('mud', 'soul_sand'): h[i] = .875
        elif n.endswith('_fence') or n.endswith('_wall') or n.endswith('_fence_gate'): h[i] = 1.5
    fall = np.array([n in ('sand', 'red_sand', 'gravel', 'suspicious_sand', 'suspicious_gravel') or n.endswith('concrete_powder') for n in nm])
    return nm, ks, air, plant, liquid, soft, passable, h, leaves, fall
def snowk(k):
    return int(k.split('layers=')[1].split(']')[0].split(',')[0]) if 'layers=' in k else 0
T = 128
tiles = sorted({(z//T, x//T) for z, x in zip(*np.nonzero(SRC))})
FA = {}; FB = {}; TOPA = {}; TOPB = {}
R = collections.Counter(); S = collections.defaultdict(list)
def samp(key, d):
    R[key] += 1
    if len(S[key]) < 400: S[key].append(d)
for n, (tz, tx) in enumerate(tiles):
    x0, z0 = tx*T, tz*T
    A, (X0, Z0) = read_any(x0-2, z0-2, x0+T+1, z0+T+1, L.AR)
    B, _ = read_any(x0-2, z0-2, x0+T+1, z0+T+1, BK)
    nm, ks, air, plant, liquid, soft, passable, h, leaves, fall = mk()
    ZS, XS = A.shape[1], A.shape[2]
    sub = SRC[Z0:Z0+ZS, X0:X0+XS] > 0; rh = RH[Z0:Z0+ZS, X0:X0+XS]
    for tag, V, F, TOP in (('후', A, FA, TOPA), ('전', B, FB, TOPB)):
        for z, x in zip(*np.nonzero(sub)):
            Z, X = Z0+z, X0+x
            if not (z0 <= Z < z0+T and x0 <= X < x0+T): continue
            c = V[:, z, x]; r = rh[z, x]
            lo, hi = (max(r-6, -63), min(r+8, 318)) if r > -900 else (-63, 318)
            y = None
            for yy in range(hi, lo-1, -1):
                if not soft[c[yy+64]]: y = yy; break
            if y is None: continue
            a = y+64; f = y+h[c[a]]
            if nm[c[a+1]] == 'snow': f = y+1+max(snowk(ks[c[a+1]])-1, 0)/8
            F[(X, Z)] = f; TOP[(X, Z)] = (y, ks[c[a]], ks[c[a+1]], ks[c[a+2]], ks[c[a-1]])
            if tag != '후': continue
            top = nm[c[a]]; bi = int(BIO[Z, X]); reg = 'T' if bi in SNOWB else 'D' if bi in DESB else 'P'
            stand = (X, y+1 if h[c[a]] >= 1 else y+1, Z)
            if top == 'dirt_path':
                if not (air[c[a+1]] or nm[c[a+1]] in ('snow',)):
                    if plant[c[a+1]]: samp('2 흙길 위 풀·꽃', (X, y+1, Z, ks[c[a+1]]))
                    elif not passable[c[a+1]] or leaves[c[a+1]]: samp('2 흙길 바로 위 단단(흙 됨)', (X, y+1, Z, ks[c[a+1]]))
                    else: samp('2 흙길 바로 위 기타', (X, y+1, Z, ks[c[a+1]]))
                if not passable[c[a+2]] or leaves[c[a+2]]: samp('2 흙길 2칸 위 막힘(머리)', (X, y+2, Z, ks[c[a+2]]))
            if top == 'mud_brick_slab' and 'type=bottom' in ks[c[a]]:
                if air[c[a-1]] or liquid[c[a-1]] or plant[c[a-1]]: samp('3 진흙벽돌 반블록 밑 빔', (X, y, Z, ks[c[a-1]]))
                if not (passable[c[a+1]] and passable[c[a+2]]) or leaves[c[a+1]] or leaves[c[a+2]]: samp('3 반블록 위 머리 막힘', (X, y+1, Z, ks[c[a+1]], ks[c[a+2]]))
            if fall[c[a]] and (passable[c[a-1]] or air[c[a-1]]):
                samp(f'4/6 떨어질 모래·자갈({reg})' + (' 바뀐칸' if CHG[Z, X] else ''), (X, y, Z, ks[c[a]], ks[c[a-1]]))
            if nm[c[a+1]] == 'snow':
                if nm[c[a+2]] == 'snow': samp('5 눈 덮개 위 눈 덮개', (X, y+1, Z))
            if nm[c[a]] == 'powder_snow' or nm[c[a+1]] == 'powder_snow': samp('6 길 위 가루눈', (X, y, Z))
    # 바뀐 칸 주변: 새 공기 칸이 물 옆, 공중 눈, 걸린 모래(전후 비교), 가루눈
    zz, xx = np.nonzero(CHG[Z0+2:Z0+ZS-2, X0+2:X0+XS-2]); zz += 2; xx += 2
    for z, x in zip(zz, xx):
        Z, X = Z0+z, X0+x
        if not (z0 <= Z < z0+T and x0 <= X < x0+T): continue
        for a in np.nonzero(A[:, z, x] != B[:, z, x])[0]:
            na, nb = A[a, z, x], B[a, z, x]
            if passable[na] and not passable[nb] or (air[na] and not air[nb]):
                nb6 = [A[a+1, z, x], A[a, z+1, x], A[a, z-1, x], A[a, z, x+1], A[a, z, x-1]]
                if any(liquid[q] for q in nb6): samp('6 새 빈칸이 물·용암 옆', (X, a-64, Z, ks[nb], ks[na]))
            if nm[na] == 'snow' and (passable[A[a-1, z, x]] or nm[A[a-1, z, x]].endswith('_slab') and 'type=bottom' in ks[A[a-1, z, x]]):
                samp('5 공중·반블록 위 눈', (X, a-64, Z, ks[A[a-1, z, x]]))
            if nm[na] == 'powder_snow': samp('6 새 가루눈', (X, a-64, Z))
            # 이 칸이 빠져서 위 모래가 걸렸나
            if passable[na] and fall[A[a+1, z, x]]: samp('6 바꾼 칸 위 걸린 모래', (X, a-63, Z))
    if n % 20 == 0: print(n, len(tiles), dict(R), flush=True)
# 3 발 높이차
road = set(FA)
def diffs(F):
    out = collections.Counter(); big = []
    for (X, Z), f in F.items():
        for dx, dz in ((1, 0), (0, 1)):
            q = (X+dx, Z+dz)
            if q in F:
                d = abs(F[q]-f)
                if d > 1.01: out['>1(1.5 이상)'] += 1; big.append((X, Z, dx, dz, round(f, 3), round(F[q], 3)))
                elif d > .51: out['=1(뛰어야 함)'] += 1
                elif d > .01: out['반 칸'] += 1
    return out, big
ca, biga = diffs(FA); cb, bigb = diffs(FB)
sb = {(a, b, c, d) for a, b, c, d, *_ in bigb}
newbig = [t for t in biga if t[:4] not in sb]
# 지역별 =1 증가
def jumps(F, cond):
    n = 0
    for (X, Z), f in F.items():
        if not cond(X, Z): continue
        for dx, dz in ((1, 0), (0, 1)):
            q = (X+dx, Z+dz)
            if q in F and .51 < abs(F[q]-f) <= 1.01: n += 1
    return n
isD = lambda X, Z: int(BIO[Z, X]) in DESB; isT = lambda X, Z: int(BIO[Z, X]) in SNOWB; isP = lambda X, Z: not isD(X, Z) and not isT(X, Z)
J = {k: (jumps(FB, f), jumps(FA, f)) for k, f in (('사막', isD), ('툰드라', isT), ('그밖', isP))}
# 새로 뛰어야 하는 자리(전 반칸/평지 → 후 1칸) 표본
newjump = []
for (X, Z), f in FA.items():
    for dx, dz in ((1, 0), (0, 1)):
        q = (X+dx, Z+dz)
        if q in FA and (X, Z) in FB and q in FB and .51 < abs(FA[q]-f) <= 1.01 and abs(FB[q]-FB[(X, Z)]) <= .51:
            newjump.append((X, Z, dx, dz, round(f, 2), round(FA[q], 2), '사막' if isD(X, Z) else '툰드라' if isT(X, Z) else '그밖'))
res = dict(통계=dict(R), 높이차_후=dict(ca), 높이차_전=dict(cb), 새로생긴_1넘는곳=len(newbig), 새1넘는_표본=newbig[:80], 뛰기_전후_지역별=J, 새로뛰기=len(newjump), 새로뛰기_지역=dict(collections.Counter(t[-1] for t in newjump)), 새로뛰기_표본=newjump[:200], 표본={k: v for k, v in S.items()})
json.dump(res, open(HERE/'d2_길검사.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
np.save(HERE/'d2_foot.npy', np.array([(X, Z, FB.get((X, Z), -999), f) for (X, Z), f in FA.items()], np.float32))
print({k: v for k, v in res.items() if '표본' not in k})
