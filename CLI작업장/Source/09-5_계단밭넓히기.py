"""09-5 4번(11/25 사용자 "밀밭을 더 넓게, 주변에 오두막 하나"): 09-4 계단밭을 더 넓게 다시 만들고, 남서 기슭 길 시작 옆에 로비 오두막(bt_lob10_h1_cottage)을 놓는다.
방법: 09-4_계단밭.py 와 같은 설계(등고선 단·둑·물길·밀·굽은 길 둘·허수아비·꼭대기 쉼터)를 09-4 전 백업 지형(계단 만들기 전)에 다시 적용하되
  단 시작 높이를 186 → 178로 낮춰 언덕 아래쪽까지 단을 냄(밭 칸 약 2.2배). 길 두 갈래는 새 기슭까지 늘림.
  지금 세계에 합칠 때: 새 밭 둘레 6칸 안은 새로 만든 것으로 바꾸고, 그 바깥 14칸 안의 09-4 나무(샘플나무)는 통째로 걷음(잘린 나무 방지).
오두막: 밭 둘레 6칸 밖, 길 시작 가까운 평평한 곳(설치 건물 상자·물·밭 피함), 정면(입구)이 밭 쪽 길을 바라보게 돌림. 밑은 돌·흙으로 땅까지 메우고 위는 비움.
  게임 안 설치 기록에는 없음(되돌리기 대상 아님).
실행: python -I Source/09-5_계단밭넓히기.py [plan|write]  → Preview/09-5/계단밭_*.png, QA/09-5/계단밭_통계.json"""
import sys, os, json, time, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'
QA = WS/'QA/09-5'; PV = WS/'Preview/09-5'
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
VC, (X0, Z0) = L.read_box(3168, 2688, 3503, 3071); VC0 = VC.copy()
V, _ = L.read_box(3168, 2688, 3503, 3071, base=WS/'백업/09-4/건축배치_전/region'); V0 = V.copy(); SY, SZ, SX = V.shape
N = io.REG.names
S = lambda n, **p: io.REG.get(n, **p)
class lut:
    def __init__(self, f): self.f = f; self.a = np.zeros(0, bool)
    def __getitem__(self, v):
        if len(self.a) < len(N): self.a = np.array([bool(self.f(n)) for n in N])
        return self.a[v]
OPEN = lut(lambda n: n in ('air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'snow', 'leaf_litter', 'wildflowers', 'firefly_bush', 'dandelion',
                           'poppy', 'cornflower', 'oxeye_daisy', 'azure_bluet', 'pink_petals', 'short_dry_grass', 'tall_dry_grass', 'sweet_berry_bush', 'dead_bush')
                or n.endswith(('_leaves', '_log', '_wood', 'tulip', '_sapling')))
WATER = lut(lambda n: n == 'water')
Y = lambda y: y + 64
solid = ~OPEN[V] & ~WATER[V]
G = (SY - 1 - np.argmax(solid[::-1], 0)) - 64                   # 땅 꼭대기 블록 y
wet = WATER[V].any(0)
# 설치 기록 상자
import gzip
_, root = io.parse(gzip.decompress((L.AW/'data/bt_place/command_storage.dat').read_bytes()))
PROT2 = np.zeros((SZ, SX), bool)
for e in root['data'][1]['contents'][1]['s'][1]['log'][1][1]:
    b = {k: io.gint(e['box'][1], k) for k in ('x1', 'z1', 'x2', 'z2')}
    x1, x2, z1, z2 = max(b['x1']-3, X0), min(b['x2']+3, X0+SX-1), max(b['z1']-3, Z0), min(b['z2']+3, Z0+SZ-1)
    if x1 <= x2 and z1 <= z2: PROT2[z1-Z0:z2-Z0+1, x1-X0:x2-X0+1] = True
rng = np.random.default_rng(95)
def noise(sig, amp=1.0, seed=None):
    r = np.random.default_rng(seed) if seed is not None else rng
    a = nd.gaussian_filter(r.standard_normal((SZ, SX)).astype(np.float32), sig); return a / (a.std()+1e-6) * amp
Hs = nd.gaussian_filter(G.astype(np.float32), 4.0)
BASE, STEP = 178, 2
lvl_f = (Hs + noise(10, 1.1, 1) - BASE) / STEP
FARM = (lvl_f >= 0) & ~PROT2 & ~wet
lab, n = nd.label(FARM); sz = nd.sum(FARM, lab, range(1, n+1)); FARM = lab == (np.argmax(sz)+1)       # 언덕 한 덩어리
FARM = nd.binary_fill_holes(nd.binary_opening(FARM, np.ones((5, 5))))
LV = np.where(FARM, np.floor(np.maximum(lvl_f, 0)).astype(np.int32), -1)
# 작은 조각 단 합치기(최빈값 거르기 2번)
def modefilt(a, m):
    out = a.copy()
    for _ in range(2):
        vals = np.unique(a[m]); best = np.zeros(a.shape, np.float32) - 1; arg = a.copy()
        for v in vals:
            c = nd.uniform_filter((a == v).astype(np.float32), 5)
            better = c > best; best = np.where(better, c, best); arg = np.where(better, v, arg)
        a = np.where(m, arg, a)
    return a
LV = modefilt(LV, FARM)
for v in np.unique(LV[FARM]):
    lb, k = nd.label(LV == v)
    for i in range(1, k+1):
        part = lb == i
        if part.sum() < 50:
            ring = nd.binary_dilation(part) & ~part & FARM
            if ring.any(): LV[part] = np.bincount(LV[ring]).argmax()
T = np.where(FARM, BASE + STEP*LV, G)                                    # 단 윗면 y
TOP_LV = LV.max()
log('단 수', int(TOP_LV)+1, '밭 칸', int(FARM.sum()), '꼭대기 y', int(T[FARM].max()))
# ---------------------------------------------------------------- 둑(위 단 가장자리: 이웃이 더 낮은 칸)
def nb_min(a):
    p = np.pad(a, 1, mode='edge')
    return np.minimum.reduce([p[1:-1, :-2], p[1:-1, 2:], p[:-2, 1:-1], p[2:, 1:-1]])
Tn = np.where(FARM, T, G)
lowN = nb_min(Tn)
EDGE = FARM & (lowN < T)                                                # 둑 윗칸
# ---------------------------------------------------------------- 길 두 갈래(굽은 길, 폭 3)
def path_line(pts, w=1.6):
    m = np.zeros((SZ, SX), bool); p = np.array(pts, float)
    ss = []
    for a, b in zip(p[:-1], p[1:]):
        k = int(np.hypot(*(b-a))*2)+1
        ss += [a + (b-a)*t for t in np.linspace(0, 1, k)]
    ss = np.array(ss)
    zz, xx = np.mgrid[0:SZ, 0:SX]
    for q in ss[::2]:
        m |= np.hypot(xx+X0-q[0], zz+Z0-q[1]) <= w
    return m
TOPC = np.unravel_index(np.argmax(np.where(FARM, Hs, -1)), Hs.shape); TX, TZ = TOPC[1]+X0, TOPC[0]+Z0
PATH = (path_line([(3226, 2994), (3242, 2980), (3262, 2958), (3276, 2950), (3284, 2936), (3280, 2922), (3290, 2910), (3304, 2908), (TX-5, TZ+2)]) |          # 남서 기슭에서 굽이굽이
        path_line([(3460, 2940), (3436, 2934), (3412, 2930), (3396, 2924), (3384, 2912), (3370, 2914), (3356, 2904), (3344, 2908), (TX+5, TZ+3)])) & FARM     # 동쪽 기슭에서
# 꼭대기 쉼터(원, 반지름 7): 밭 없이 풀밭
REST = (np.hypot(*np.meshgrid(np.arange(SX)+X0-TX, np.arange(SZ)+Z0-TZ)) <= 7.5) & FARM & (LV >= TOP_LV-1)
T = np.where(REST, T[TOPC], T); Tn = np.where(FARM, T, G); lowN = nb_min(Tn); EDGE = FARM & (lowN < T) & ~REST
# ---------------------------------------------------------------- 물길: 단 안의 가운데 선(위 둑과 아래 둑 사이), 넓은 단은 9칸마다
WAT = np.zeros((SZ, SX), bool)
INNER = FARM & ~EDGE & ~PATH & ~REST
for v in np.unique(LV[FARM]):
    tier = (LV == v) & FARM & ~REST
    if tier.sum() < 30: continue
    dlo = nd.distance_transform_edt(tier & ~EDGE)                      # 아래쪽 둑에서 거리
    hi_wall = nd.binary_dilation(FARM & (T > BASE + STEP*v)) & tier     # 위 단과 맞닿은 칸
    dhi = nd.distance_transform_edt(~hi_wall) if hi_wall.any() else np.full(tier.shape, 99.)
    wid = dlo + dhi
    mid = (np.abs(dlo - dhi) <= 0.75) & (wid >= 6)
    far = ((dhi >= 99) | ((wid >= 13) & (dhi >= 4))) & (np.abs(dlo % 9 - 5) <= 0.5)      # 넓은 단은 9칸마다 한 줄 더
    WAT |= tier & INNER & (mid | far)
WAT &= ~nd.binary_dilation(PATH, iterations=1)
# 물길은 가는 선만(3×3이 다 물인 굵은 덩어리는 뺌)
_lb, _n = nd.label(WAT, np.ones((3, 3)))
_thick = np.unique(_lb[nd.binary_erosion(WAT, np.ones((3, 3)))]); _thick = _thick[_thick > 0]
WAT &= ~np.isin(_lb, _thick)
# 새지 않는 물만 남기기
def leak_fix(W):
    for _ in range(20):
        ok = W.copy()
        for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            Wn = np.roll(np.roll(W, dz, 0), dx, 1); Tn_ = np.roll(np.roll(T, dz, 0), dx, 1); Fn = np.roll(np.roll(FARM, dz, 0), dx, 1)
            okn = Wn | (Fn & (Tn_ >= T))
            ok &= okn
        if (ok == W).all(): break
        W = ok
    return W
WAT = leak_fix(WAT & FARM)
log('물길 칸', int(WAT.sum()))
# ---------------------------------------------------------------- 블록 놓기
STONE, COB, MCOB, DIRT, GRASS = S('stone'), S('cobblestone'), S('mossy_cobblestone'), S('dirt'), S('grass_block', snowy='false')
FARML = S('farmland', moisture='7'); W7, W6, W5 = S('wheat', age='7'), S('wheat', age='6'), S('wheat', age='5')
WSRC = S('water', level='0'); AIR = S('air'); GRAVEL, CDIRT = S('gravel'), S('coarse_dirt')
POP, DAN, SG = S('poppy'), S('dandelion'), S('short_grass')
FENCE = lambda **p: S('oak_fence', **{k: p.get(k, 'false') for k in ('east', 'north', 'south', 'west', 'waterlogged')})
HAY = S('hay_block', axis='y'); PUMP = lambda f: S('carved_pumpkin', facing=f)
wn = noise(3, 1.0, 7); wn2 = noise(6, 1.0, 8); fl = rng.random((SZ, SX))
st = collections.Counter()
zs, xs = np.nonzero(FARM)
for z, x in zip(zs.tolist(), xs.tolist()):
    g, t = int(G[z, x]), int(T[z, x])
    col = V[:, z, x]
    lo = int(lowN[z, x]) if EDGE[z, x] else t
    # 땅 고치기: t 위는 비우고(나무·풀 포함), 아래는 흙으로 채움
    col[Y(t)+1:Y(max(g, t)+3)+1] = np.where(WATER[col[Y(t)+1:Y(max(g, t)+3)+1]], col[Y(t)+1:Y(max(g, t)+3)+1], AIR)
    if t > g: col[Y(g)+1:Y(t)+1] = DIRT; st['쌓은칸'] += t-g
    elif t < g: st['깎은칸'] += g-t
    col[Y(t)-3:Y(t)+1] = np.where(OPEN[col[Y(t)-3:Y(t)+1]], DIRT, col[Y(t)-3:Y(t)+1])
    # 둑: 아래 이웃 높이+1 .. t 를 돌 무리로 (윗칸은 풀 60%)
    if EDGE[z, x]:
        m = wn[z, x]
        for yv in range(lo+1, t+1):
            r_ = (m + 0.6*np.sin(yv*1.7 + x*0.3))
            col[Y(yv)] = MCOB if r_ > 0.5 else (STONE if r_ < -0.9 else COB)
        if not PATH[z, x] and wn2[z, x] > -0.5:
            col[Y(t)] = GRASS
            if fl[z, x] < 0.10: col[Y(t)+1] = POP
            elif fl[z, x] < 0.18: col[Y(t)+1] = DAN
            elif fl[z, x] < 0.40: col[Y(t)+1] = SG
        st['둑칸'] += 1
    elif REST[z, x]:
        col[Y(t)] = GRASS; col[Y(t)-1] = DIRT
        if fl[z, x] < 0.25: col[Y(t)+1] = SG
        elif fl[z, x] < 0.30: col[Y(t)+1] = DAN
    elif PATH[z, x]:
        col[Y(t)] = COB if wn2[z, x] > 0.3 else (GRAVEL if wn2[z, x] < -0.6 else CDIRT); st['길칸'] += 1
    elif WAT[z, x]:
        col[Y(t)] = WSRC; col[Y(t)-1] = DIRT if not WATER[col[Y(t)-1]] else col[Y(t)-1]; st['물칸'] += 1
    else:
        col[Y(t)] = FARML; col[Y(t)+1] = W7 if fl[z, x] < 0.82 else (W6 if fl[z, x] < 0.95 else W5); st['밀칸'] += 1
    V[:, z, x] = col
# 밭 둘레 바깥 4칸: 땅 높이를 단 가장자리 쪽으로 이어 붙임(급한 턱 줄임)
ring = nd.binary_dilation(FARM, iterations=4) & ~FARM & ~PROT2 & ~wet
dF, (iz, ix_) = nd.distance_transform_edt(~FARM, return_indices=True)
zs, xs = np.nonzero(ring)
for z, x in zip(zs.tolist(), xs.tolist()):
    tt = int(T[iz[z, x], ix_[z, x]]); g = int(G[z, x]); d = dF[z, x]
    want = int(round(g + (tt - g) * max(0, 1 - d/5)))
    if want > g:
        V[Y(g)+1:Y(want)+1, z, x] = DIRT; V[Y(want), z, x] = GRASS; V[Y(g), z, x] = DIRT if N[V[Y(g), z, x]] == 'grass_block' else V[Y(g), z, x]
        st['둘레잇기'] += want-g
# ---------------------------------------------------------------- 길 계단: 길 칸에서 오르막 방향 이웃이 2 높으면 → 이 칸 위(t+1)에 계단, 위 칸 끝(t+2)도 계단
DIRS = {'north': (0, -1), 'south': (0, 1), 'west': (-1, 0), 'east': (1, 0)}
nst = 0
zs, xs = np.nonzero(PATH)
for z, x in zip(zs.tolist(), xs.tolist()):
    t = int(T[z, x])
    for f, (dx, dz) in DIRS.items():
        z2, x2 = z+dz, x+dx
        if not (0 <= z2 < SZ and 0 <= x2 < SX) or not PATH[z2, x2]: continue
        if int(T[z2, x2]) == t + STEP:
            V[Y(t)+1, z, x] = S('cobblestone_stairs', facing=f, half='bottom', shape='straight', waterlogged='false')
            V[Y(t)+2, z, x] = AIR; nst += 1
            break
st['계단'] = nst
# ---------------------------------------------------------------- 허수아비·건초
cand = np.argwhere(INNER & ~WAT & (nd.distance_transform_edt(~WAT) > 1.5) & ~nd.binary_dilation(PATH | EDGE, iterations=2))
rng.shuffle(cand); placed = []
for z, x in cand:
    if len(placed) >= 6: break
    if any(abs(z-a)+abs(x-b) < 30 for a, b in placed): continue
    t = int(T[z, x]); f = ['north', 'south', 'east', 'west'][int(rng.integers(4))]
    V[Y(t), z, x] = DIRT
    V[Y(t)+1, z, x] = FENCE(); V[Y(t)+2, z, x] = FENCE(east='true', west='true') if f in ('north', 'south') else FENCE(north='true', south='true')
    V[Y(t)+3, z, x] = PUMP(f)
    for s_ in (-1, 1):
        if f in ('north', 'south'): V[Y(t)+2, z, x+s_] = FENCE(**{('west' if s_ > 0 else 'east'): 'true'})
        else: V[Y(t)+2, z+s_, x] = FENCE(**{('north' if s_ > 0 else 'south'): 'true'})
    placed.append((z, x))
st['허수아비'] = len(placed)
# 꼭대기 쉼터: 건초 더미 2곳 + 참나무 한 그루(표지)
tz, tx = TOPC; tt = int(T[TOPC])
for (dz, dx, hgt) in ((3, -4, 2), (4, -3, 1), (-4, 3, 1)):
    for k in range(hgt): V[Y(tt)+1+k, tz+dz, tx+dx] = HAY
LOG_ = S('oak_log', axis='y'); LEAF = S('oak_leaves', distance='1', persistent='true', waterlogged='false')
ox, oz = tx+2, tz-2
for k in range(1, 7): V[Y(tt)+k, oz, ox] = LOG_
for dy in range(4, 10):
    rr = {4: 2.5, 5: 3.2, 6: 3.4, 7: 3.0, 8: 2.2, 9: 1.2}[dy]
    for dz in range(-4, 5):
        for dx in range(-4, 5):
            if dx*dx+dz*dz <= rr*rr + rng.normal(0, 0.6) and OPEN[V[Y(tt)+dy, oz+dz, ox+dx]] and not (dx == 0 and dz == 0 and dy < 7):
                V[Y(tt)+dy, oz+dz, ox+dx] = LEAF
st['꼭대기'] = [int(tx+X0), tt, int(tz+Z0)]
D = V != V0
st['바뀐칸'] = int(D.sum()); st['단수'] = int(TOP_LV)+1
st['범위'] = [int(np.nonzero(FARM.any(0))[0].min()+X0), int(np.nonzero(FARM.any(0))[0].max()+X0), int(np.nonzero(FARM.any(1))[0].min()+Z0), int(np.nonzero(FARM.any(1))[0].max()+Z0)]
# 물 새는지 다시 검사(물 칸의 옆·아래가 빈칸이면 샘)
Wm = WATER[V] & ~WATER[V0]
leak = 0
for dy, dz, dx in ((-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
    nbv = np.roll(np.roll(np.roll(V, -dy, 0), -dz, 1), -dx, 2)
    leak += int((Wm & (lut(lambda n: n in ('air', 'cave_air'))[nbv])).sum())
st['물_샐곳'] = leak
log(dict(st))
# ---------------------------------------------------------------- 그림
COL = {'farmland': (120, 80, 50), 'wheat': (215, 190, 80), 'water': (60, 110, 220), 'cobblestone': (125, 125, 125), 'mossy_cobblestone': (100, 125, 90), 'stone': (140, 140, 140),
       'grass_block': (95, 160, 55), 'short_grass': (95, 170, 60), 'poppy': (200, 40, 40), 'dandelion': (240, 220, 40), 'gravel': (135, 130, 128), 'coarse_dirt': (120, 85, 60),
       'dirt': (134, 96, 67), 'oak_leaves': (60, 120, 40), 'hay_block': (200, 170, 40), 'carved_pumpkin': (220, 130, 30), 'oak_fence': (150, 120, 80), 'cobblestone_stairs': (110, 110, 110)}
def topimg(VV):
    s_ = ~lut(lambda n: n in ('air', 'cave_air'))[VV]
    tp = SY-1-np.argmax(s_[::-1], 0); ids = np.take_along_axis(VV, tp[None].astype(np.int64), 0)[0]
    c = np.array([COL.get(N[i], (150, 150, 150)) for i in range(len(N))], np.float32)[ids]
    gy, gx = np.gradient(tp.astype(np.float32)); sh = np.clip(1 + (-gx-gy)*0.10, 0.5, 1.4)
    return Image.fromarray(np.clip(c*sh[..., None], 0, 255).astype(np.uint8)).resize((SX*3, SZ*3), Image.NEAREST)
a, b = topimg(V0), topimg(V)
cv = Image.new('RGB', (a.width*2+10, a.height), (255, 255, 255)); cv.paste(a, (0, 0)); cv.paste(b, (a.width+10, 0))
dr = ImageDraw.Draw(cv)
for x in range(0, SX, 32): dr.text((a.width+10+x*3, 2), str(X0+x), fill=(255, 255, 0))
for z in range(0, SZ, 32): dr.text((a.width+12, z*3), str(Z0+z), fill=(255, 255, 0))
cv.save(PV/f'계단밭_새판_{"" if MODE == "write" else "_시험"}.png')
json.dump(st, open(QA/f'계단밭_통계{"" if MODE == "write" else "_시험"}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
np.save(WS/'Editing/09-5/계단밭_범위.npy', np.stack(np.nonzero(nd.binary_dilation(FARM, iterations=5)), 1) + np.array([Z0, X0]))
exec(open(WS/'Source/09-5_계단밭합치기.py', encoding='utf8').read())
