"""19-6 동쪽 해안선 깨기 설계(정본 읽기만). 만 3곳(북 작은 만·가운데 큰 만·남 작은 후미), 곶 2곳(활 꼭대기 바위 곶·남쪽 자갈 곶).
판독 판독_동해안.npz(e0) → 2D 설계(바다/땅, 새 높이, 윗면 재질) → 정본 볼륨을 다시 읽어 칸마다 전/후 → 동해안_칸.json
물 높이: 바다 물 맨 위 Y62. 만 물은 Y62까지(바다와 같은 높이·이어짐), 새 땅·낮춘 모래사장 맨 위는 Y62 이상.
python c1_동해안설계.py"""
import sys, json, math, collections
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import numpy as np, b94_lib as L, b31_io as io
from scipy import ndimage as nd
from pathlib import Path
HERE = Path(__file__).parent
SEA = 62
d = np.load(HERE/'판독_동해안.npz'); H0 = d['H'].astype(int); WT = d['WT'].astype(int); XA, ZA = [int(v) for v in d['origin']]
NZ, NX = H0.shape
rng = np.random.default_rng(16061)
def noise(sig, amp=1.0):
    n = nd.gaussian_filter(rng.standard_normal((NZ, NX)), sig, mode='nearest'); return n/n.std()*amp
ZZ, XX = np.mgrid[0:NZ, 0:NX]; WX = XX+XA; WZ = ZZ+ZA
water0 = (WT == SEA) & (WT >= H0)
lab, _ = nd.label(water0); ocean0 = np.isin(lab, np.unique(lab[:, -1])[np.unique(lab[:, -1]) > 0])
land0 = ~ocean0
def coast_x(z):
    r = ocean0[z-ZA]; return int(np.nonzero(r)[0].min()+XA)
# 땅 가장자리 들쭉날쭉(두 크기 섞음)
WU, WV = noise(20, 11.0)+noise(8, 5.0)+noise(3, 1.5), noise(20, 11.0)+noise(8, 5.0)+noise(3, 1.5)
def blob(cx, cz, ang, a, b, taper, wk=1.0):
    """축 방향 ang(도, 동=0 남=90)으로 길이 반지름 a, 폭 반지름 b. taper>0 이면 축 +쪽으로 폭이 넓어짐(만 안쪽), <0 이면 좁아짐(곶 끝)."""
    t = math.radians(ang); ux, uz = math.cos(t), math.sin(t)
    dx = WX-cx+WU*wk; dz = WZ-cz+WV*wk
    u = dx*ux+dz*uz; v = -dx*uz+dz*ux
    bb = b*np.clip(1+taper*(u/a), 0.25, 2.0)
    return (u/a)**2+(v/bb)**2 < 1
F = []   # (이름, 종류, 중심 z, 마스크)
# 만 A 북쪽 작은 만: 중심 z1385, 서북서로 파고듦(축 196°), 입구 좁고 안이 조금 넓음
cA = coast_x(1385); F.append(('만A', '만', 1385, blob(cA-26, 1392, 205, 52, 22, 0.35) | blob(cA-48, 1404, 150, 24, 15, 0.2) | blob(cA-6, 1380, 180, 22, 26, 0.0)))
# 곶 A 활 꼭대기 바위 곶: z1795 근처, 동남동으로 내밂(축 12°), 끝으로 갈수록 좁아짐
cB = coast_x(1795); F.append(('곶A', '곶', 1795, blob(cB+14, 1792, 12, 46, 21, -0.55)))
# 만 B 가운데 큰 만: z2045, 서쪽으로 깊게(축 172°), 남쪽 기슭이 더 완만(비대칭)
cC = coast_x(2045); F.append(('만B', '만', 2045, blob(cC-40, 2030, 193, 70, 30, 0.30) | blob(cC-70, 2078, 128, 38, 20, 0.25) | blob(cC-10, 2050, 175, 30, 42, 0.0)))
# 곶 B 남쪽 자갈 곶: z2385 기존 볼록한 곳을 남동으로 늘림(축 38°), 가늘고 굽음
cD = coast_x(2385); F.append(('곶B', '곶', 2385, blob(cD+10, 2392, 38, 38, 13, -0.45, wk=0.6)))
# 만 C 남쪽 작은 후미: z2548, 서남서로(축 168°), 얕음
cE = coast_x(2548); F.append(('만C', '만', 2548, blob(cE-16, 2556, 152, 34, 15, 0.4) | blob(cE-4, 2544, 180, 16, 20, 0.0)))
BAY = np.zeros_like(land0); CAPE = np.zeros_like(land0)
for nm_, k, z, m in F:
    if k == '만': BAY |= m & land0
    else: CAPE |= m & ocean0
# 새 바다/땅
water1 = (ocean0 & ~CAPE) | BAY
lab, _ = nd.label(water1); keep = np.unique(lab[:, -1]); keep = keep[keep > 0]
water1 = np.isin(lab, keep)                       # 바다와 이어지지 않는 물 웅덩이 → 땅
land1 = ~water1
labl, nl = nd.label(land1); sizes = nd.sum(land1, labl, range(1, nl+1))
for i, s in enumerate(sizes, 1):                  # 작은 외딴 땅 조각(곶 끝이 끊긴 것) → 바다
    if s < 25: land1[labl == i] = False; water1[labl == i] = True
BAY = water1 & land0; CAPE = land1 & ocean0
dW = nd.distance_transform_edt(land1)             # 땅 칸: 가장 가까운 물까지
dL = nd.distance_transform_edt(water1)            # 물 칸: 가장 가까운 땅까지
dBay = nd.distance_transform_edt(~BAY)            # 새 만 물까지
dCape = nd.distance_transform_edt(~CAPE)
N1, N2, N3 = noise(6, 1.0), noise(14, 1.0), noise(4, 1.0)
H1 = H0.copy(); FLOOR = np.full_like(H0, -999); TOPM = np.full(H0.shape, '', object)
# 1) 만: 새 물 바닥
fl = np.clip(np.round(SEA-1-dL/2.4+N1*0.8), 54, SEA-1).astype(int)
FLOOR[BAY] = fl[BAY]
# 2) 만 둘레 낮춤(모래사장): 새 만 물에서 24칸 안 땅
SLOPE = np.clip(0.55+noise(16, 0.28), 0.3, 1.1)   # 기슭 기울기: 완만한 모래사장 ~ 낮은 둔덕
T = SEA+(dW-1)*SLOPE+N2*1.1+noise(3, 0.5); T = np.maximum(T, SEA)
R0 = np.clip(10+noise(10, 3.0), 4, 18); R1 = R0+np.clip(18+noise(12, 5.0), 10, 30)   # 다 낮춤 → 원래 땅으로 서서히(끊긴 벼랑·고리 없게)
wl = np.clip((R1-dBay)/(R1-R0), 0, 1); wl = wl*wl*(3-2*wl)
Hl = np.floor(H0-np.maximum(H0-T, 0)*wl+0.5).astype(int)
lowz = land1 & (Hl < H0)
H1[lowz] = Hl[lowz]
# 낮춘 땅 한 칸 구덩이·혹 고르기(물 칸 이웃은 땅 높이로 안 봄)
for _ in range(4):
    Hp = np.pad(np.where(land1, H1, 9999), 1, constant_values=9999)
    n4 = np.stack([Hp[2:, 1:-1], Hp[:-2, 1:-1], Hp[1:-1, 2:], Hp[1:-1, :-2]])
    allland = (n4 < 9999).all(0)
    mn = n4.min(0); mx = np.where(n4 < 9999, n4, -9999).max(0)
    pit = lowz & allland & (mn > H1); H1[pit] = np.minimum(mn, H0)[pit]
    bump = lowz & allland & (mx < H1); H1[bump] = mx[bump]
    if not pit.any() and not bump.any(): break
# 1-2) 만 입구 앞 바다 바닥: 만 바닥과 이어지게 30칸 안에서 서서히 깊게(높이지 않음)
tgt = np.clip(np.round(SEA-1-dL/2.4+N1*0.8), 54, SEA-1)
ws = np.clip(1-dBay/30.0, 0, 1); ws = ws*ws*(3-2*ws)
newsea = np.floor(H0-np.maximum(H0-tgt, 0)*ws+0.5).astype(int)
SEAD = ocean0 & ~CAPE & (newsea < H0) & water1
FLOOR[SEAD] = newsea[SEAD]
# 3) 곶: 새 땅 높이(가장자리 Y62, 등줄기 Y64–66)
cap_h = np.floor(SEA+np.minimum(dW*0.38, 3.6)+N1*0.6).astype(int); cap_h = np.maximum(cap_h, SEA)
H1[CAPE] = cap_h[CAPE]
# 곶 뿌리: 곶과 맞닿은 기존 모래사장이 곶보다 낮으면 그대로(기존 땅은 높이 올리지 않음)
# 윗면 재질
TB0 = d['TB']; J = json.load(open(HERE/'판독_동해안_이름.json', encoding='utf8'))['names']
NMJ = np.array([k.split('[')[0].replace('minecraft:', '') for k in J])
oldtop = NMJ[TB0]
beachW = np.clip(4+noise(13, 3.5)+N3, 1, 12)
sandz = land1 & (dBay <= 14) & (dW <= beachW) & ~CAPE   # 낮추지 않는 낮은 땅도 물가는 모래(폭 1–12칸, 들쭉날쭉)
lowz = lowz | sandz
for m, kind in ((lowz, '낮춤'),):
    sand = m & ((dW <= beachW) | (oldtop == 'sand'))
    TOPM[sand] = 'sand'; TOPM[m & ~sand] = 'keep'
# 곶 A(바위): 돌·안산암·자갈·모래 / 곶 B(자갈): 자갈·모래
mA = F[1][3] & CAPE; mB = F[3][3] & CAPE
r1 = noise(3, 1.0)
TOPM[CAPE] = 'sand'
TOPM[mA & (dW > 2+N3) & (r1 > -0.2)] = 'gravel'
TOPM[mA & (dW > 3) & (r1 > 0.55)] = 'stone'
TOPM[mA & (dW > 3) & (r1 < -1.0)] = 'andesite'
TOPM[mB & (dW > 1.5+N3*0.7) & (r1 > -0.6)] = 'gravel'
TOPM[mB & (dW > 3) & (r1 > 1.1)] = 'stone'
# 만 바닥 재질
fm = np.where(r1 > 0.9, 'gravel', np.where(r1 < -1.2, 'clay', 'sand'))
# 4) 낮은 바위(곶 위) · 바다 바위(곶 끝 앞)
ROCK = {}    # (x,z) -> 위로 쌓을 칸 수, 재질
def pick(mask, n, mind):
    ys, xs = np.nonzero(mask); order = rng.permutation(len(ys)); out = []
    for i in order:
        p = (int(xs[i]+XA), int(ys[i]+ZA))
        if all(math.hypot(p[0]-q[0], p[1]-q[1]) >= mind for q in out): out.append(p)
        if len(out) >= n: break
    return out
RM = ['stone', 'andesite', 'cobblestone', 'mossy_cobblestone', 'stone', 'andesite']
rocks = pick(mA & (dW >= 3), 5, 9)+pick(mB & (dW >= 2), 2, 12)
for (x, z) in rocks:
    k = int(rng.integers(2, 5))
    for j in range(k):
        dx, dz = int(rng.integers(-1, 2)), int(rng.integers(-1, 2))
        zz, xx = z+dz-ZA, x+dx-XA
        if land1[zz, xx] and CAPE[zz, xx]: ROCK[(x+dx, z+dz)] = (int(rng.integers(1, 3)) if j else 2, RM[int(rng.integers(0, len(RM)))])
# 바다 바위: 곶 A 끝 앞 물 3–7칸 거리에 3무리, 곶 B 앞 1무리
tipA = water1 & (nd.distance_transform_edt(~mA) >= 3) & (nd.distance_transform_edt(~mA) <= 8) & (WX > cB+30)
tipB = water1 & (nd.distance_transform_edt(~mB) >= 3) & (nd.distance_transform_edt(~mB) <= 7) & (WZ > 2400)
STACK = {}
for (x, z) in pick(tipA, 3, 10)+pick(tipB, 1, 10):
    for j in range(int(rng.integers(2, 6))):
        dx, dz = int(rng.integers(-1, 2)), int(rng.integers(-1, 2))
        if water1[z+dz-ZA, x+dx-XA]: STACK[(x+dx, z+dz)] = (SEA+int(rng.integers(0, 3)) if j else SEA+2, RM[int(rng.integers(0, len(RM)))])
# ------------------------------------------------ 바꿀 열
np.savez_compressed(HERE/'설계_동해안.npz', H0=H0, H1=H1, water0=ocean0, water1=water1, BAY=BAY, CAPE=CAPE, lowz=lowz, SEAD=SEAD, FLOOR=FLOOR, TOPM=TOPM.astype(str), origin=np.array([XA, ZA]))
if len(sys.argv) > 1 and sys.argv[1] == '2d': sys.exit(0)
CH = BAY | lowz | CAPE | SEAD
for (x, z) in list(ROCK)+list(STACK): CH[z-ZA, x-XA] = True
cols = np.argwhere(CH)
print('열', len(cols), '만', int(BAY.sum()), '곶', int(CAPE.sum()), '낮춤', int(lowz.sum()), '바위', len(ROCK), '바다바위', len(STACK), flush=True)
def PS(k):
    if '[' in k:
        nm, pr = k[:-1].split('[', 1); return io.REG.get(nm, **dict(kv.split('=') for kv in pr.split(',') if kv))
    return io.REG.get(k)
K = lambda n, **p: io.REG.keys[io.REG.get('minecraft:'+n, **p)]
WATER = K('water', level='0'); AIRK = 'minecraft:air'
GRASS = K('grass_block', snowy='false'); DIRT = 'minecraft:dirt'
cells = []; st = collections.Counter(); prob = collections.Counter(); probs = []
tiles = collections.defaultdict(list)
for zz, xx in cols: tiles[((xx+XA)//128, (zz+ZA)//128)].append((zz, xx))
PL = lambda n: n in ('short_grass', 'tall_grass', 'fern', 'large_fern', 'leaf_litter', 'bush', 'firefly_bush', 'short_dry_grass', 'tall_dry_grass', 'dead_bush', 'snow', 'sweet_berry_bush', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant', 'sea_pickle', 'dandelion', 'poppy', 'cornflower', 'oxeye_daisy', 'azure_bluet', 'allium', 'wildflowers', 'pink_petals', 'lily_pad') or n.endswith('tulip')
for (tx, tz), lst in sorted(tiles.items()):
    V, (X0, Z0) = L.read_box(tx*128, tz*128, tx*128+127, tz*128+127)
    V2 = V.copy()
    names = io.REG.names
    def nmv(i): return io.REG.names[i]
    for zz, xx in lst:
        x, z = xx+XA, zz+ZA; a, b = x-X0, z-Z0
        col = V2[:, b, a]
        solid = np.array([not (nmv(i) in ('air', 'cave_air', 'water', 'bubble_column') or PL(nmv(i))) for i in col])
        g = int(383-np.argmax(solid[::-1]))-64     # 지금 맨 위 고체
        topy = int(383-np.argmax((col != io.AIR)[::-1]))-64
        def put(y, k): col[y+64] = PS(k)
        if BAY[zz, xx] or SEAD[zz, xx]:
            f = int(FLOOR[zz, xx]); f = min(f, g)  # 원래 땅보다 높여 쌓지 않음
            for y in range(f+1, max(topy, SEA)+1): put(y, WATER if y <= SEA else AIRK)
            put(f, 'minecraft:'+str(fm[zz, xx]))
            if str(fm[zz, xx]) in ('sand', 'gravel'):
                below = nmv(col[f-1+64])
                if below in ('air', 'cave_air', 'water'): put(f-1, 'minecraft:dirt')
            nb = nmv(col[f-1+64])
            if nb == 'grass_block': put(f-1, DIRT)
            st['만열' if BAY[zz, xx] else '만입구바다깊게열'] += 1
        elif CAPE[zz, xx] or (x, z) in STACK:
            if (x, z) in STACK and not CAPE[zz, xx]:
                h, mat = STACK[(x, z)]
                for y in range(g+1, h+1): put(y, 'minecraft:'+mat)
                st['바다바위열'] += 1
                # 물 위로 나온 칸 위는 공기(원래 공기), 물 아래는 바위로 채움 → 둘레 물 그대로
            else:
                h = int(H1[zz, xx]); m = str(TOPM[zz, xx]) or 'sand'
                for y in range(g+1, h): put(y, 'minecraft:stone')
                put(h, 'minecraft:'+m)
                if m in ('sand', 'gravel') and h-1 > g: put(h-1, 'minecraft:'+('sandstone' if m == 'sand' else 'stone'))
                for y in range(h+1, max(topy, SEA)+1): put(y, AIRK)
                if (x, z) in ROCK:
                    k, mat = ROCK[(x, z)]
                    for y in range(h+1, h+1+k): put(y, 'minecraft:'+mat)
                st['곶열'] += 1
        elif lowz[zz, xx]:
            h = int(H1[zz, xx]); m = str(TOPM[zz, xx])
            if h >= g and m != 'sand': continue
            h = min(h, g)
            oldk = io.REG.keys[col[g+64]]
            for y in range(h+1, topy+1): put(y, AIRK)
            if m == 'sand':
                put(h, 'minecraft:sand')
                if nmv(col[h-1+64]) not in ('sand', 'sandstone', 'stone', 'andesite', 'gravel'): put(h-1, 'minecraft:sand')
                if nmv(col[h-2+64]) in ('air', 'cave_air', 'water'): put(h-2, 'minecraft:sandstone')
            else:
                tk = oldk if nmv(col[g+64]) in ('grass_block', 'podzol', 'coarse_dirt', 'snow_block', 'gravel') else GRASS
                if tk.startswith('minecraft:grass_block'): tk = GRASS
                put(h, tk)
            st['낮춤열'] += 1
        V2[:, b, a] = col
    D = np.argwhere(V2 != V)
    for y, b, a in D:
        cells.append(dict(x=int(a+X0), y=int(y-64), z=int(b+Z0), 전=io.REG.keys[V[y, b, a]], 후=io.REG.keys[V2[y, b, a]]))
    # ---- 자기 검사(타일 안): 물 샘, 뜬 블록, 모래·자갈 밑 빈칸
    names = io.REG.names
    isw = np.array([n in ('water', 'bubble_column') for n in names]); isair = np.array([n in ('air', 'cave_air') for n in names])
    grav = np.array([n in ('sand', 'gravel', 'red_sand') for n in names])
    W2 = isw[V2]; A2 = isair[V2]
    chg = (V2 != V)
    near = nd.binary_dilation(chg.any(0), iterations=2)
    for (dz_, dx_) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        sh = np.zeros_like(A2);
        sz = slice(max(0, dz_), A2.shape[1]+min(0, dz_)); sz2 = slice(max(0, -dz_), A2.shape[1]+min(0, -dz_))
        sx = slice(max(0, dx_), A2.shape[2]+min(0, dx_)); sx2 = slice(max(0, -dx_), A2.shape[2]+min(0, -dx_))
        leak = W2[:, sz2, sx2] & A2[:, sz, sx] & near[None, sz2, sx2]
        leak[SEA+64+1:] = False
        n_ = int(leak.sum()); prob['물샘_옆'] += n_
        if n_: probs += [(int(a+X0+0), int(y-64), int(b+Z0)) for y, b, a in np.argwhere(leak)[:5]]
    lk = W2[1:] & A2[:-1] & near[None]; prob['물샘_아래'] += int(lk.sum())
    fallc = grav[V2[1:]] & (A2[:-1] | W2[:-1]) & chg[1:]; prob['모래자갈_밑빈칸'] += int(fallc.sum())
    sol = ~(A2 | W2 | np.array([PL(n) for n in names])[V2])
    # 뜬 블록: 바뀐 열(둘레 1칸 포함)에서 아래가 공기·물인 고체(바위·풀 제외 지면) 수
    for b, a in np.argwhere(nd.binary_dilation(chg.any(0))):
        c = sol[:, b, a]
        for y in range(SEA+64-8, SEA+64+16):
            if c[y] and not c[y-1] and chg[y, b, a]: prob['뜬블록'] += 1
    print('타일', tx, tz, len(lst), flush=True)
st.update(prob); st['칸'] = len(cells); st['물샘_자리'] = probs[:20]
# 칸 겹침 없는지
keys = collections.Counter((c['x'], c['y'], c['z']) for c in cells); assert max(keys.values()) == 1
# 2D 결과도 저장(그림·검사용)
json.dump(dict(칸=cells), open(HERE/'동해안_칸.json', 'w', encoding='utf8'), ensure_ascii=False)
feat = {n: dict(종류=k, 중심z=z, 칸=int((m & (BAY if k == '만' else CAPE)).sum()), x범위=[int(WX[m].min()), int(WX[m].max())], z범위=[int(WZ[m].min()), int(WZ[m].max())]) for n, k, z, m in F}
json.dump(dict(st, 지형=feat, 바위=[list(k)+list(v) for k, v in ROCK.items()], 바다바위=[list(k)+list(v) for k, v in STACK.items()]), open(HERE/'동해안_수치.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in st.items()}, ensure_ascii=False)); print(json.dumps(feat, ensure_ascii=False))
