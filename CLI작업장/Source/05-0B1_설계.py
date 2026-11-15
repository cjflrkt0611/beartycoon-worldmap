"""05-0B1 바이옴·지면 전면 적용 설계 — B1 서남(엘프·쌍둥이산·늪 + 접한 연결지대). 월드 쓰기 없음.
출발점 = Editing/05-0B1_전판독(= 백업/05-0B1). 시드 50071.
바이옴(공통 규칙 1): 05-0A 배정표(05-0A_바이옴설계.npz) +
  - 엘프: 05-0A의 '가장자리 56블록 forest 띠'(지역 경계와 나란한 띠)를 쓰지 않고 05-0A2 ② 방식(수관 σ8 짙은 곳 dark_forest, 그 밖 forest, 수관 빈터 flower_forest).
    엘프 지역 지시값을 흐리고 굽은 노이즈로 흔들어 지역 경계에서 칼같이 끊기지 않게 함.
  - 늪: swamp ↔ 숲 경계를 흐린 늪 지시 + 진흙 밀도 + 굽은 노이즈로 다시 그음(투어 서7 곧은 변·전환 없음).
  - cherry_grove 새로 넣지 않음(지금 있는 칸은 그대로), 28×28 미만 섬 0, 64블록↑ 곧은 경계는 띠 안에서 굽은 노이즈로 다시 정함(쌍둥이산 사각 판 포함).
  - 날씨: 그 높이에서 눈이 오는 바이옴(windswept_hills Y120↑ 등) → meadow/stony_peaks.
지면(공통 규칙 2–6): 05-0A2·05-0A3 규칙
  - 청소: 편집 칸의 흙·거친 흙·회백토·뿌리 흙·이끼 블록·안산암·자갈·모래·이유 없는 진흙을 잔디로 되돌린 뒤 지형 규칙으로 다시 칠함(옛 무늬 전부)
  - 층 1: 경사 0.5↑ 바위 섞임(돌·안산암(0.6↑만)·응회암·자갈), 능선 거친 흙·자갈 섞임 ≤25%, 절벽 밑 낙석(조약돌→자갈→거친 흙, 낙차에 따라 폭)
  - 층 2: 짙은 수관(dark_oak·spruce σ3 0.45↑, dark_forest·taiga류) 아래 회백토 ≤35% + 이끼 ≤12% 블록 섞임, 활엽 수관 아래 낙엽 깔개, 늪 젖은 골 진흙
  - 층 3: 묶음별 덮개 목표, 식물 종류는 바이옴 칸과 따로(묶음 비율을 σ6·σ20으로 흐려 섞음 → 경계 ±8칸 섞임 + 지역 변화 예고 그라디언트), 꽃밭 덩어리
잠금(공통 규칙 9): 물가 12+굽은 여유, 길 2, 구조물 6+굽은 여유, 진입로·동굴 16, 03-1 핵심층, 랜드마크(엘프 고목, 마술학원 부지·석교, 두 정상 9×9, 사토리 선반, 서봉 동굴 분기, 보스 공간),
     05-0A2·05-0A3 시험 구역(바이옴·지면 모두), 묶음 밖 리전, 이웃 묶음 쪽 굽은 여유. 지형·유체·나무 0.
출력: Editing/05-0B1_설계.npz·json, Editing/05-0B1_경계.npz. 실행: python -I Source/05-0B1_설계.py"""
import sys, json, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy import ndimage as ndi
from scipy.special import ndtr
from b50_공통 import *
import b50_검사 as K
import b5a2_측정 as MS
from b23_접경 import wind_entry_lock
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
def warp_noise(shape, sig, amp, rng):
    h, w = shape; base = noise(shape, sig, rng); wx = noise(shape, sig*1.4, rng)*amp; wz = noise(shape, sig*1.4, rng)*amp
    zz, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r = ndi.map_coordinates(base, [np.clip(zz+wz, 0, h-1), np.clip(xx+wx, 0, w-1)], order=1, mode='nearest'); del zz, xx, wx, wz
    return r.astype(np.float32)
def solve_scale(mod, need, cap=0.95):
    if need <= 0 or mod.sum() == 0: return 0.0
    lo, hi = 0.0, 50.0
    for _ in range(50):
        s = (lo+hi)/2
        if np.clip(s*mod, 0, cap).sum() < need: lo = s
        else: hi = s
    return (lo+hi)/2
RS =[f'r.0.{z}' for z in range(4, 8)] + [f'r.1.{z}' for z in range(4, 9)] + [f'r.2.{z}' for z in range(4, 10)] + [f'r.3.{z}' for z in range(4, 10)]
assert 'r.9.3' not in RS
WX0, WZ0, WX1, WZ1 = 0, 1968, 2128, 5200        # 작업 창(묶음 + 이웃 여유 80)
HH, WW = WZ1-WZ0, WX1-WX0; HC, WC = HH//4, WW//4
sl = (slice(WZ0, WZ1), slice(WX0, WX1))
rng = np.random.default_rng(50071)
ALf = np.zeros((6000, 6000), bool)
for r_ in RS:
    rx, rz = map(int, r_.split('.')[1:3]); ALf[rz*512:rz*512+512, rx*512:rx*512+512] = True
AL = ALf[sl]
S, names, bnames = load_read('05-0B1_전')
NN = list(names); NI = {n: i for i, n in enumerate(NN)}
def nid(n):
    if n not in NI: NI[n] = len(NN); NN.append(n)
    return NI[n]
g = S['g'][sl].astype(np.int32); GI = S['gid'][sl].astype(np.int32); CV = S['cov'][sl].astype(np.int32); FL = S['fl'][sl].astype(np.int32)
TP = S['top'][sl].astype(np.int32); TI = S['tid'][sl].astype(np.int32); BIOR = S['bio'][sl].astype(np.int32)
del S
for n in ('grass_block', 'stone', 'andesite', 'tuff', 'gravel', 'cobblestone', 'coarse_dirt', 'podzol', 'moss_block', 'mud', 'air'): nid(n)
NNa = np.array(NN, dtype=object)
def lut(fn):
    return np.array([bool(fn(n)) for n in NN] + [False]*8)
EXCN = lut(lambda n: any(k in n for k in ('planks', 'slab', 'stairs', 'bricks', 'wall', 'glass', 'concrete', 'polished', 'chiseled', 'cut_', 'smooth_stone', 'hay', 'crafting',
                                          'bone_block', 'fence', 'lantern', 'torch', 'door', 'carpet', 'wool', 'bed', 'barrel', 'chest', 'rail', 'sign', 'campfire', 'bell', 'mossy_cobblestone')) and n != 'moss_carpet')
LOGN = lut(lambda n: '_log' in n or '_wood' in n or n in ('mushroom_stem', 'red_mushroom_block', 'brown_mushroom_block'))
LEAFN = lut(lambda n: 'leaves' in n)
DENSEN = lut(lambda n: 'leaves' in n and any(k in n for k in ('spruce', 'pine', 'dark_oak', 'pale_oak')))
CONIFN = lut(lambda n: 'leaves' in n and ('spruce' in n or 'pine' in n))
PLANTS = set(sum((list(v) for k, v in PLANT_GROUPS.items() if k not in ('눈층', '선인장')), []))
PLANTN = lut(lambda n: n in PLANTS)
FLOWERN = lut(lambda n: n in set(PLANT_GROUPS['꽃']) | {'wildflowers', 'pink_petals', 'sweet_berry_bush', 'bush', 'firefly_bush', 'dead_bush', 'short_dry_grass', 'tall_dry_grass', 'leaf_litter', 'moss_carpet'})
def isn(arr, ns): return np.isin(arr, [NI[n] for n in ns if n in NI])
GRASS = NI['grass_block']
# ---------------- 기본 장 ----------------
RM = region_map()[0][sl]
water = FL > g; land = (g > -64) & ~water
dW = ndi.distance_transform_edt(~water); nearw = dW <= 12
path = GI == NI.get('dirt_path', -1); dpath = ndi.distance_transform_edt(~path)
trunk = LOGN[CV]
struct = EXCN[GI] | EXCN[CV]; struct6 = ndi.distance_transform_edt(~struct) <= 6
core = np.load(ED/'03-2A_진단.npz')['core31'][sl]
E16 = wind_entry_lock(ED)[0][sl]
log('기본 장')
# 랜드마크 잠금
zz_, xx_ = np.mgrid[WZ0:WZ1, WX0:WX1]
LMK = np.zeros((HH, WW), bool); LMLIST = {}
def circ(x, z, r, nm): m = np.hypot(xx_-x, zz_-z) <= r; LMLIST[nm] = int(m.sum()); return m
def box(xa, za, xb, zb, nm): m = (xx_ >= xa) & (xx_ <= xb) & (zz_ >= za) & (zz_ <= zb); LMLIST[nm] = int(m.sum()); return m
LMK |= circ(1125, 2745, 48, '엘프 고목(반지름 48)')
LMK |= box(1751-6, 4372-6, 1850+6, 4471+6, '마술학원 부지 100×100 + 6')
LMK |= box(1882-6, 4424-6, 1949+6, 4436+6, '학원 석교 + 6')
LMK |= box(1749-8, 3775-8, 1749+8, 3775+8, '서봉 정상 9×9 + 4')
LMK |= box(1838-8, 3787-8, 1838+8, 3787+8, '동봉 정상 9×9 + 4')
LMK |= box(1836-4, 3828-4, 1952+4, 3906+4, '사토리 선반(벚꽃 연못) + 4')
LMK |= circ(1707, 3718, 12, '서봉 동굴 분기 ①') | circ(1683, 3872, 12, '서봉 동굴 분기 ②')
LMK |= circ(1785, 3800, 40, '보스 공간(분지 중심 40)')
del zz_, xx_
# 시험 구역(05-0A2 ①②, 05-0A3 ③): 바이옴·지면 그대로
TZf = np.zeros((6000, 6000), bool); TZBf = np.zeros((1500, 1500), bool)
for tag, keys in (('05-0A2', ('①평지초원', '②숲가장자리')), ('05-0A3', ('③엘프숲바닥',))):
    J_ = json.loads((ED/f'{tag}_지면설계.json').read_text(encoding='utf8')); Z_ = np.load(ED/f'{tag}_지면설계.npz')
    for k in keys:
        zi = J_['구역'][k]; x0, z0 = zi['x0'], zi['z0']; zm = Z_[f'{k}|ZM'] | (Z_[f'{k}|NT'] >= 0) | (Z_[f'{k}|NC'] >= 0); h, w = zm.shape
        TZf[z0:z0+h, x0:x0+w] |= zm
        if f'{k}|BIO' in Z_.files:
            bt = Z_[f'{k}|BIO'] >= 0; bh, bw = bt.shape; TZBf[z0//4:z0//4+bh, x0//4:x0//4+bw] |= bt
TZ = TZf[sl]
TZc = TZ.reshape(HC, 4, WC, 4).any((1, 3)) | TZBf[WZ0//4:WZ1//4, WX0//4:WX1//4]
del TZf, TZBf
# 묶음 마스크: 이웃 묶음·묶음 밖 리전 쪽은 안쪽으로 굽은 여유(지수형, 곧은 변 없음)
NW2 = noise((HH, WW), 18.0, rng)
dforb = ndi.distance_transform_edt(AL)
zf = dforb - (6 + 12*np.exp(0.8*NW2))       # 여유 약 9–80칸(보통 12–40), 4칸 바이옴 칸으로도 ±6칸 넘게 흔들림
ZM = zf > 0
FADE = np.clip(zf/12, 0, 1).astype(np.float32)
hardlk = E16 | core | struct6 | LMK
lock = ~land | nearw | (dpath <= 2) | hardlk | trunk | ~AL | TZ
Nm1 = noise((HH, WW), 7.0, rng); Nm2 = noise((HH, WW), 9.0, rng)
# 물가 굽은 여유: 폭이 1–30칸으로 크게·빠르게 바뀜(물가와 같은 거리로 64칸 넘게 나란한 경계가 생기지 않게)
softlock = (dW <= 12 + 4*np.exp(0.9*Nm1)) | (ndi.distance_transform_edt(~hardlk) <= 4*np.exp(0.6*Nm2))
EDIT = ZM & ~lock & ~softlock
log('잠금', dict(묶음칸=int(ZM.sum()), 편집가능=int(EDIT.sum()), 시험구역=int(TZ.sum()), 랜드마크=LMLIST))
# ---------------- 지형·수관 장 ----------------
gf = g.astype(np.float32); gf[~land] = np.where(water, FL, gf)[~land].astype(np.float32)
gs = ndi.gaussian_filter(gf, 1.5); a_, b_ = np.gradient(gs); slope15 = np.hypot(a_, b_)
a_, b_ = np.gradient(ndi.gaussian_filter(gf, 3.0)); slope = np.hypot(a_, b_)
curv = gf - ndi.gaussian_filter(gf, 4.0)
N16 = noise((HH, WW), 4.0, rng); N16b = noise((HH, WW), 4.0, rng); N48 = noise((HH, WW), 12.0, rng); N128 = noise((HH, WW), 32.0, rng)
ridge = (curv + 0.4*N16 > 1.3) & (slope > 0.25) & (slope < 1.0)
canopy = LEAFN[TI] & (TP > g+2); dense = DENSEN[TI] & (TP > g+2); conif = CONIFN[TI] & (TP > g+2)
cd3 = ndi.gaussian_filter(canopy.astype(np.float32), 3.0)
ndense = ndi.gaussian_filter(dense.astype(np.float32), 3.0)
broadS = ndi.gaussian_filter((canopy & ~conif).astype(np.float32), 4.0)
cdS = ndi.gaussian_filter(canopy.astype(np.float32), 7.0)
can8c = ndi.gaussian_filter(canopy.astype(np.float32), 8.0)[2::4, 2::4]
def flow_acc(h):
    hh, ww = h.shape; n = h.size
    hp = np.pad(h, 1, mode='edge'); idx = np.arange(n).reshape(h.shape); ip = np.pad(idx, 1, mode='edge')
    best = np.full(h.shape, -1, np.int64); bestv = h.copy()
    for dz in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dz == 0 and dx == 0: continue
            nb = hp[1+dz:1+dz+hh, 1+dx:1+dx+ww]; ni = ip[1+dz:1+dz+hh, 1+dx:1+dx+ww]
            m = nb < bestv - 1e-6; bestv = np.where(m, nb, bestv); best = np.where(m, ni, best)
    order = np.argsort(-h.ravel(), kind='stable').tolist(); bf = best.ravel().tolist(); acc = [1.0]*n
    for i in order:
        j = bf[i]
        if j >= 0: acc[j] += acc[i]
    return np.array(acc, np.float32).reshape(h.shape)
acc = flow_acc(ndi.gaussian_filter(gf, 2.0))
wet = ndi.gaussian_filter(np.clip((np.log1p(acc)-2.5)/3.0, 0, 1)*(slope < 0.35), 1.5)
del acc
log('지형 장')
# ---------------- 바이옴 ----------------
BZ = np.load(ED/'05-0A_바이옴설계.npz'); BNL = list(BZ['names'])
def bix(n):
    if n not in BNL: BNL.append(n)
    return BNL.index(n)
bmap = np.array([bix(n) for n in bnames], np.int32)
cur = bmap[BIOR[2::4, 2::4]]                          # 지금 바이옴(칸 가운데 지면)
T = BZ['new'][WZ0//4:WZ1//4, WX0//4:WX1//4].astype(np.int32).copy()
BCUR0 = BZ['cur'][WZ0//4:WZ1//4, WX0//4:WX1//4]
RMc = RM[2::4, 2::4]; ZMc = ZM[2::4, 2::4]; ALc = AL[2::4, 2::4]
landc = land.reshape(HC, 4, WC, 4).mean((1, 3)) > 0.3
CH = ZMc & ~TZc                                        # 바이옴을 바꿀 수 있는 칸
def cnoise(sig): a = ndi.gaussian_filter(rng.standard_normal((HC, WC)), sig); return (a/(a.std()+1e-9)).astype(np.float32)
def cwarp(sig, amp):
    base = cnoise(sig); wx = cnoise(sig*1.4)*amp; wz = cnoise(sig*1.4)*amp
    zz, xx = np.mgrid[0:HC, 0:WC].astype(np.float32)
    return ndi.map_coordinates(base, [np.clip(zz+wz, 0, HC-1), np.clip(xx+wx, 0, WC-1)], order=1, mode='nearest')
B = {n: bix(n) for n in ('forest', 'dark_forest', 'flower_forest', 'swamp', 'meadow', 'plains', 'stony_peaks', 'cherry_grove', 'windswept_hills', 'sunflower_plains')}
BIONUM = {}
# 1) cherry_grove 새로 넣지 않음
m_ = (T == B['cherry_grove']) & (cur != B['cherry_grove']); T[m_] = B['meadow']; BIONUM['cherry_새로_안넣음칸'] = int((m_ & CH).sum())
m_ = (cur == B['cherry_grove']); T[m_] = B['cherry_grove']; BIONUM['cherry_지금칸유지'] = int((m_ & CH).sum())
# 2) 엘프: 흐린 지역 지시 + 수관
elfR = (RMc == 2).astype(np.float32)
e = ndi.gaussian_filter(elfR, 14.0) + 0.45*cwarp(12.0, 16.0)       # 큰 축척에서도 짙은 숲 경계가 지역 경계를 따라 길게 곧아 보이지 않게(±60블록 출렁임)          # 노이즈를 세게: 경계가 지역 경계와 64블록 넘게 나란히 가지 않게
FOR3 = np.isin(T, [B['forest'], B['dark_forest'], B['flower_forest']])
elfz = FOR3 & np.isin(RMc, [2, 101, 104, 107, 111]) & (e > 0.2)
Nc = cwarp(4.0, 6.0)
dk = elfz & (can8c + 0.10*Nc + 0.20*np.clip(e - 0.5, -1, 0.5) > 0.26)
ff = elfz & (T == B['flower_forest']) & (e > 0.6)
newF = np.where(dk, B['dark_forest'], B['forest'])
T[elfz] = newF[elfz]; T[ff] = B['flower_forest']
BIONUM['엘프'] = dict(dark=int((dk & CH).sum()), forest=int((elfz & ~dk & ~ff & CH).sum()), flower=int((ff & CH).sum()))
# 3) 늪 ↔ 숲 경계 다시 긋기
isS = (T == B['swamp'])
mudc = (GI == NI.get('mud', -1)).reshape(HC, 4, WC, 4).mean((1, 3))
edgeS = ndi.binary_dilation(isS, iterations=1) ^ ndi.binary_erosion(isS, iterations=1)
nearS = ndi.distance_transform_edt(~edgeS) <= 40
swz = nearS & np.isin(T, [B['swamp'], B['forest'], B['dark_forest']]) & CH
Sx = ndi.gaussian_filter(isS.astype(np.float32), 4.0) + 0.10*ndi.gaussian_filter(mudc, 4.0) + 0.40*cwarp(6.0, 8.0)
newS = Sx > 0.5
T_before_sw = T.copy()
T[swz & newS] = B['swamp']
fb = swz & ~newS & isS
# 늪이 줄어든 칸은 둘레 숲 종류(dark/forest) 중 가까운 것으로
if fb.any():
    nonS = np.isin(T, [B['forest'], B['dark_forest']]) & ~fb
    _, (iz, ix) = ndi.distance_transform_edt(~nonS, return_indices=True)
    T[fb] = T[iz[fb], ix[fb]]
BIONUM['늪경계'] = dict(늪으로=int((swz & newS & ~isS).sum()), 숲으로=int(fb.sum()))
# 4) 날씨: 그 높이에서 눈이 오는 바이옴 → 비 바이옴(B1에는 눈 바닥 없음)
gmx = g.reshape(HC, 4, WC, 4).max((1, 3)); snowg = np.zeros((HC, WC), bool)
def weather_fix(T):
    WL = weather_lut(BNL); n = 0
    sn = WL[T, np.clip(gmx+1, -64, 320)+64]
    bad = (sn >= 2) & landc & ~snowg & CH
    for k in np.unique(T[bad]):
        m = bad & (T == k); nm = BNL[k]
        rep = np.where(gmx >= 150, B['stony_peaks'], B['meadow']) if nm in ('windswept_hills', 'stony_peaks', 'meadow', 'cherry_grove') else np.full(T.shape, bix('forest'))
        T[m] = rep[m]; n += int(m.sum())
    return n
BIONUM['날씨고침칸'] = weather_fix(T)
# 5) 곧은 경계 굽히기 + 섬 정리(반복)
CHB = CH.copy()          # 바이옴을 바꿀 칸(곧은 경계를 굽힐 때만 묶음 리전 안 남긴 띠로 넓힘)
CHX = ALc & ~TZc & (ndi.distance_transform_edt(ALc) > 2)      # 넓힐 수 있는 끝: 묶음 리전 안, 리전 경계에서 8블록↑
def fin_of(T): return np.where(CHB, T, cur)
def islands_fix(T, it=30):
    nfix = 0
    for _ in range(it):
        fin = fin_of(T); n_ = 0
        for k in np.unique(fin[ALc]):
            lab, nl = ndi.label(fin == k)
            if nl == 0: continue
            sz = np.bincount(lab.ravel())
            for j in np.nonzero(sz < 49)[0]:
                if j == 0: continue
                cm = lab == j
                if not (CHB & ndi.binary_dilation(cm)).any(): continue
                if cm[0].any() or cm[-1].any() or cm[:, 0].any() or cm[:, -1].any(): continue
                ring = ndi.binary_dilation(cm) & ~cm; vals = fin[ring]
                if not len(vals): continue
                if not CHB[cm].all():
                    if CHX[cm].all():
                        # 남긴 띠에 걸친 섬(지금 바이옴): 띠 칸까지 바꿀 칸으로 넣고 둘레 최빈 바이옴으로
                        CHB[cm] = True; T[cm] = np.bincount(vals).argmax(); n_ += 1; continue
                    # 시험 구역에 걸친 섬: 둘레 6칸 안의 바꾼 칸을 지금 바이옴으로 되돌림(바꾸기 전엔 섬이 아니었음)
                    rr = ndi.binary_dilation(cm, iterations=6) & ~cm & CHB & (T != cur)
                    if rr.any(): T[rr] = cur[rr]; n_ += 1
                    continue
                T[cm] = np.bincount(vals).argmax(); n_ += 1
        nfix += n_
        if n_ == 0: break
    return nfix
def bend(maxit):
  BEND = []
  for it in range(maxit):
    fin = fin_of(T)
    n0, l0, k0 = K.biome_lines(fin, ALc & landc | ALc, 16, 0)
    n1, l1, k1 = K.biome_lines(fin, ALc & landc | ALc, 32, 1)
    kk = (k0 | k1) & ndi.binary_dilation(CHB, iterations=2)
    BEND.append(dict(반복=it, 정확16=n0, 칸32=n1, 고칠수있는것=int(kk.sum())))
    if not kk.any(): break
    band = ndi.binary_dilation(kk, iterations=5) & (CHB | (CHX if it >= 1 else False))
    T[band & ~CHB] = cur[band & ~CHB]; np.logical_or(CHB, band, out=CHB)
    fin = fin_of(T); ks = np.unique(fin[band])
    F = np.stack([ndi.gaussian_filter((fin == k).astype(np.float32), 2.5) + 0.35*cnoise(3.0) for k in ks])
    T[band] = ks[np.argmax(F, 0)][band]
    islands_fix(T)
  return BEND
BIONUM['곧은경계굽힘'] = bend(8)
# 6) 바이옴 동심 띠(지역 경계·물가 거리 등고선과 ±2칸 64블록↑ 나란한 새 경계) → 그 띠 둘레를 굽은 노이즈로 다시 정함
water_c = water; dWb = dW
rbdb = np.zeros((HH, WW), bool); rbdb[:, 1:] |= RM[:, 1:] != RM[:, :-1]; rbdb[1:, :] |= RM[1:, :] != RM[:-1, :]
REFB = {'해안·물가': dWb, '지역경계': ndi.distance_transform_edt(~rbdb)}
def blk4(c): return np.repeat(np.repeat(c, 4, 0), 4, 1)
CONC = []
for it in range(6):
    fin = fin_of(T)
    hc, hm = MS.concentric(blk4(cur), blk4(fin), land, REFB, masks=True)
    CONC.append(dict(반복=it, 수=len(hc)))
    if not hc: break
    cells = hm.reshape(HC, 4, WC, 4).any((1, 3))
    band = ndi.binary_dilation(cells, iterations=4) & CHB
    ks = np.unique(fin[band])
    F = np.stack([ndi.gaussian_filter((fin == k).astype(np.float32), 2.5) + 0.5*cwarp(3.0, 4.0) for k in ks])
    T[band] = ks[np.argmax(F, 0)][band]
    islands_fix(T)
BIONUM['동심띠고침'] = CONC
# cherry_grove 는 지금 칸에만
m_ = (T == B['cherry_grove']) & (cur != B['cherry_grove'])
if m_.any():
    nonc = (fin_of(T) != B['cherry_grove'])
    _, (iz, ix) = ndi.distance_transform_edt(~nonc, return_indices=True); T[m_] = fin_of(T)[iz[m_], ix[m_]]
BIONUM['섬정리'] = islands_fix(T)
BIONUM['곧은경계굽힘_2'] = bend(6)
hc_, _ = MS.concentric(blk4(cur), blk4(fin_of(T)), land, REFB, masks=True); BIONUM['동심띠_최종'] = len(hc_)
BIONUM['날씨고침칸_2'] = weather_fix(T)
BIONUM['섬정리_2'] = islands_fix(T)
fin = fin_of(T)
BIO = np.where(CHB & (fin != cur) & ALc, fin, -1).astype(np.int32)
BIONUM['남긴띠에서굽힌칸'] = int((CHB & ~CH).sum())
n0, l0, _ = K.biome_lines(fin, ALc, 16, 0); n1, l1, _ = K.biome_lines(fin, ALc, 32, 1)
BIONUM['최종_곧은경계'] = dict(정확16=n0, 칸32=n1, 목록=[dict(l, x=l['x']*4+WX0, z=l['z']*4+WZ0, x1=l['x1']*4+WX0, z1=l['z1']*4+WZ0) for l in (l0+l1)][:12])
BIONUM['최종_섬'] = [dict(b, 바이옴=BNL[b['바이옴']], x=b['x']+WX0, z=b['z']+WZ0) for b in K.biome_islands(fin, ALc) if CH[(b['z'])//4, (b['x'])//4] or True][:12]
BIONUM['바꿀칸'] = int((BIO >= 0).sum())
def comp(arr, m):
    v, c = np.unique(arr[m], return_counts=True); s = c.sum()
    return {BNL[a]: round(100*b/s, 1) for a, b in sorted(zip(v, c), key=lambda q: -q[1]) if b/s > 0.003}
BIONUM['구성'] = {RNAME.get(k, str(k)): dict(전=comp(cur, (RMc == k) & ALc & landc), 후=comp(fin, (RMc == k) & ALc & landc)) for k in (2, 12, 13, 101, 104, 107, 110, 111) if ((RMc == k) & ALc).any()}
log('바이옴', json.dumps({k: v for k, v in BIONUM.items() if k not in ('구성', '최종_섬', '최종_곧은경계')}, ensure_ascii=False)[:1500])
log('바이옴 곧은경계', BIONUM['최종_곧은경계']['정확16'], BIONUM['최종_곧은경계']['칸32'], '섬', len(BIONUM['최종_섬']))
# 블록 단위 바이옴·묶음
finb = np.repeat(np.repeat(fin, 4, 0), 4, 1)
GROUP = dict(MS.GROUP)
GK = ['P', 'M', 'F', 'D', 'FF', 'T', 'C', 'Y', 'S']; GKI = {k: i for i, k in enumerate(GK)}
glut = np.array([GKI[GROUP.get(n, 'P')] for n in BNL], np.int32)
grpb = glut[finb]                                     # 블록의 바이옴 묶음(4칸 칸)
PODB = {'dark_forest', 'pale_garden', 'taiga', 'snowy_taiga', 'old_growth_spruce_taiga', 'old_growth_pine_taiga', 'grove'}
podb = np.isin(finb, [bix(n) for n in PODB])
# ---------------- 0 청소: 다시 칠할 재질을 잔디로 ----------------
covok = (CV == NI['air']) | PLANTN[CV]
RESET = ['dirt', 'coarse_dirt', 'podzol', 'rooted_dirt', 'moss_block', 'andesite', 'gravel', 'sand', 'red_sand', 'mud', 'clay']
isMud = GI == NI['mud']
swampW = ndi.gaussian_filter((grpb == GKI['S']).astype(np.float32), 6.0)
# 진흙은 늪 묶음에서 물높이(Y66) 바로 위 낮은 땅(높이 + 굽은 노이즈, 등고선을 그대로 따르지 않게)과 물이 모이는 골에만 남김. 마른 둔덕의 옛 진흙 판은 잔디로(팔레트 제한)
mud_reason = isMud & (swampW > 0.5) & ((gf + 0.9*N16 <= 67.6) | (wet > 0.45))
reset = EDIT & covok & isn(GI, RESET) & ~mud_reason
top = GI.copy(); top[reset] = GRASS
log('청소', int(reset.sum()), '진흙 남김(늪·낮은 곳)', int((EDIT & mud_reason).sum()))
# ---------------- 1 지형 재질 ----------------
u1 = ndtr(0.5*noise((HH, WW), 1.2, rng) + 0.9*rng.standard_normal((HH, WW))).astype(np.float32)
u2 = ndtr(0.5*noise((HH, WW), 1.2, rng) + 0.9*rng.standard_normal((HH, WW))).astype(np.float32)
u3 = ndtr(0.8*noise((HH, WW), 1.6, rng) + 0.6*rng.standard_normal((HH, WW))).astype(np.float32)
soilable = EDIT & covok & np.isin(top, [GRASS, NI['podzol'], NI['moss_block'], NI['coarse_dirt']])
noflower = ~FLOWERN[CV]
p_rock = np.clip((slope - 0.5)/0.3, 0, 1)
rockc = soilable & noflower & (slope >= 0.5) & (slope15 >= 0.3) & (u2 < p_rock)
remix = EDIT & covok & noflower & (GI == NI['stone']) & (slope >= 0.6)        # 원래 돌 비탈(0.6↑)도 같은 바위 섞임으로(산록 층 1)
rockc |= remix
mats = ['stone', 'andesite', 'tuff', 'gravel']; wts = np.array([.35, .30, .15, .20])
Fm = np.stack([0.7*noise((HH, WW), 2.0, rng) + 0.5*noise((HH, WW), 6.0, rng) for _ in mats])
rk = np.argmax(Fm + 1.6*np.log(wts)[:, None, None], 0); del Fm
rock_id = np.array([NI[m] for m in mats])[rk]
rock_id = np.where((rock_id == NI['andesite']) & (slope < 0.6), NI['stone'], rock_id)          # 안산암은 경사 0.6↑만
rock_id = np.where((rock_id == NI['gravel']) & (slope15 > 1.2), NI['stone'], rock_id)          # 아주 가파른 면에는 자갈 대신 돌
top[rockc] = rock_id[rockc]
# 능선: 거친 흙·자갈 섞임 ≤25%
rid = soilable & ~rockc & ridge & (slope15 >= 0.3) & noflower & (u3 < 0.25)       # 평지(σ1.5 경사<0.3)에는 점 섞임을 두지 않음
top[rid] = np.where(N16b[rid] > 0.7, NI['gravel'], NI['coarse_dirt'])
# 절벽 밑 낙석 비탈: 낙차에 따라 폭, 가까운 쪽 조약돌 → 자갈 → 거친 흙, 바깥으로 갈수록 성기게
cliff = slope15 >= 1.2
tal = np.zeros((HH, WW), bool)
if cliff.any():
    hmax = ndi.maximum_filter(gf, size=13)              # 절벽 칸 둘레 6칸 안의 가장 높은 곳 = 절벽 위
    dcl, (iz, ix) = ndi.distance_transform_edt(~cliff, return_indices=True); drop = hmax[iz, ix] - gf; del iz, ix, hmax
    tl = np.clip(drop*0.5, 0, 9)*(0.75 + 0.25*N16)
    tal = soilable & ~rockc & noflower & (dcl > 0) & (dcl <= tl) & (drop >= 3) & (slope < 1.0) & (u1 < 0.85*(1 - dcl/np.maximum(tl, 1)))
    tm = np.where(dcl < 0.35*tl + 0.8*N16b, NI['cobblestone'], np.where(dcl < 0.7*tl, NI['gravel'], NI['coarse_dirt']))
    top[tal] = tm[tal]; del dcl, drop, tm
# 늪 젖은 골: 진흙(늪 묶음 지시 0.5↑, 흐름 누적)
wetmud = soilable & ~rockc & ~tal & (swampW > 0.5) & (wet + 0.32*N16 + 0.18*noise((HH, WW), 1.5, rng) > 0.66) & noflower     # 굽은 노이즈로 가장자리를 흔듦(매끈한 반원·대칭 방지)
wetmud = ndi.binary_opening(wetmud, iterations=1) & wetmud           # 낱개 점이 아닌 무리로
# 시험 결과: 흐름 누적 골이 풀밭 가운데 매끈한 둥근 진흙 덩어리(거울 대칭·팔레트 미달)가 되어 새로 칠하지 않음. 젖은 곳은 식물 밀도(×(1+0.3·물기))로만 드러냄
wetmud[:] = False
top[wetmud] = NI['mud']
# 길 둘레 밟힌 땅: 원래 거친 흙·흙이던 칸만, 폭 약 3–14칸(굽은 노이즈), 길에서 멀수록 성기게, 10칸↑ 무리
Npth = noise((HH, WW), 8.0, rng); Npth2 = noise((HH, WW), 3.0, rng)
wpath = 2 + 5*np.exp(0.6*Npth + 0.6*Npth2)          # 짧은 노이즈를 섞어 길 양쪽 폭이 서로 다르게(길을 축으로 한 대칭 방지)
cl_ = ndtr(1.6*noise((HH, WW), 2.5, rng)).astype(np.float32)        # 무리 지는 균등값(σ2.5)
p_path = np.clip(0.6*(1 - (dpath - 2)/wpath), 0, 0.6)
pathco = soilable & ~rockc & ~rid & noflower & np.isin(GI, [NI['coarse_dirt'], NI.get('dirt', -9)]) & (dpath > 2) & (dpath <= 2 + wpath) & (cl_ < p_path)
top[pathco] = NI['coarse_dirt']
log('층1', dict(길둘레=int(pathco.sum()),바위=int(rockc.sum()), 능선=int(rid.sum()), 낙석=int(tal.sum()), 젖은골진흙=int(wetmud.sum())))
# ---------------- 2 숲 바닥(짙은 수관 아래 회백토·이끼 섞임) ----------------
podF = ndi.gaussian_filter(podb.astype(np.float32), 8.0) + 0.35*warp_noise((HH, WW), 8.0, 12.0, rng)
pod_area = EDIT & (podF > 0.15) & (ndense > 0.45) & (slope < 0.6)
p_pod = (0.35*np.clip((ndense - 0.45)/0.25, 0, 1)*np.clip((podF - 0.15)/0.6, 0, 1)).astype(np.float32)
Dw = ndi.gaussian_filter((grpb == GKI['D']).astype(np.float32), 8.0)
floorable = pod_area & covok & np.isin(top, [GRASS, NI['podzol'], NI['moss_block']]) & ~rockc & ~tal & ~wetmud & ~rid
sel_pod = floorable & (u1 < p_pod)
p_moss = (0.12/0.35)*p_pod*np.clip(Dw*1.5, 0, 1)
sel_moss = floorable & ~sel_pod & (u1 < p_pod + p_moss)
top[floorable] = GRASS; top[sel_pod] = NI['podzol']; top[sel_moss] = NI['moss_block']
del podF, p_moss
log('숲 바닥', dict(회백토섞임구역=int(pod_area.sum()), 회백토=int(sel_pod.sum()), 이끼=int(sel_moss.sum())))
MIX = pod_area | (EDIT & ridge) | (EDIT & tal) | (EDIT & (slope >= 0.45)) | wetmud | (EDIT & mud_reason) | (EDIT & (dpath > 2) & (dpath <= 2 + wpath))
# ---------------- 검사(설계 단계): 곧은 경계·도형·등고선 띠·동심 띠 → 되돌림 ----------------
PH = phys_lut(NN + ['_']*8)
def phys(t): return PH[t].astype(np.int32)
msk = land & ~path & ZM
rbd = np.zeros((HH, WW), bool); rbd[:, 1:] |= RM[:, 1:] != RM[:, :-1]; rbd[1:, :] |= RM[1:, :] != RM[:-1, :]
REFS = {'해안·물가': dW, '지역경계': ndi.distance_transform_edt(~rbd)}
KS_ALL = None
def mixlabel(c, m, KS):
    den = np.maximum(ndi.gaussian_filter(m.astype(np.float32), 3.0), 1e-3)
    best1 = np.full(c.shape, -1.0, np.float32); best2 = best1.copy(); d1 = np.zeros(c.shape, np.int32); d2 = d1.copy()
    for k in KS:
        f = ndi.gaussian_filter(((c == k) & m).astype(np.float32), 3.0)/den
        up1 = f > best1
        best2 = np.where(up1, best1, np.where(f > best2, f, best2)); d2 = np.where(up1, d1, np.where(f > best2, k, d2))
        best1 = np.where(up1, f, best1); d1 = np.where(up1, k, d1)
    return (d1*100 + np.where(best2 >= 0.07, d2, 0)).astype(np.int32)
CHK = []
ph_b = phys(GI)
def bands_mask(c, gg, m):
    """K.bands 와 같은 판정(폭<4, 길이 40↑, 높이 표준편차<1.5)을 덩어리 마스크로 돌려줌"""
    out = np.zeros(c.shape, bool); n_ = 0
    for k in [k for k in np.unique(c[m]) if k not in (0, 1)]:
        lab, n = ndi.label((c == k) & m, structure=np.ones((3, 3)))
        if n == 0: continue
        sz = np.bincount(lab.ravel()); objs = ndi.find_objects(lab)
        for j in np.nonzero(sz >= 60)[0]:
            if j == 0: continue
            s = objs[j-1]; b = lab[s] == j
            e = (b[:, 1:] != b[:, :-1]).sum()+(b[1:, :] != b[:-1, :]).sum()
            if 2*sz[j]/max(e, 1) >= 4 or max(s[0].stop-s[0].start, s[1].stop-s[1].start) < 40: continue
            if gg[s][b].std() >= 1.5: continue
            out[s] |= b; n_ += 1
    return n_, out
def blobs_mask(c, m):
    out = np.zeros(c.shape, bool); bl = K.blobs(c, m)
    for b_ in bl:
        k = [k for k, v in K.GRPN.items() if v == b_['재질']][0]; lab, _ = ndi.label((c == k) & m)
        objs = ndi.find_objects(lab); sz = np.bincount(lab.ravel())
        for j in np.nonzero(sz == b_['면적'])[0]:
            if j: out[objs[j-1]] |= lab[objs[j-1]] == j
    return len(bl), out
flatopen = (slope15 < 0.3) & (cdS <= 0.12)          # 팔레트 제한 평지(수관 밖): 블록 단위 점 섞임 금지
def dots_mask(t, m):
    """편집 칸·평지 수관 밖에서 잔디가 아닌 재질의 10칸 미만 덩어리(점 섞임) → 마스크"""
    o = np.zeros(t.shape, bool)
    for k in np.unique(t[m]):
        if k == GRASS: continue
        lab, n = ndi.label((t == k) & m)
        if n == 0: continue
        sz = np.bincount(lab.ravel()); sm = sz < 10; sm[0] = False; o |= sm[lab]
    return o
for it in range(8):
    ph_a = phys(top); chg = (ph_a != ph_b) & msk
    bad = np.zeros((HH, WW), bool)
    newc = chg & (ph_a != 1)
    dm = dots_mask(top, EDIT & flatopen & land) & EDIT; bad |= dm
    # 새 재질 반점(50칸 미만, 섞임 칸 밖)
    for k in np.unique(ph_a[newc]):
        lab, nl = ndi.label((ph_a == k) & msk)
        sz = np.bincount(lab.ravel()); nn_ = np.bincount(lab.ravel(), weights=(newc & (ph_a == k)).ravel().astype(float), minlength=nl+1)
        mxk = np.bincount(lab.ravel(), weights=((ph_a == k) & MIX).ravel().astype(float), minlength=nl+1)
        badj = (nn_ > 0) & (mxk < 0.5*sz) & ((sz < 50) | ((sz < 600) & (nn_ > 0.7*sz))); badj[0] = False
        bad |= badj[lab] & EDIT
    mx_ = msk & ~ndi.binary_dilation(MIX & newc, iterations=1)
    n0, n1, lst, lk = K.lines_all(ph_a, mx_, c0=ph_b)
    if n0 + n1: bad |= ndi.binary_dilation(lk, iterations=2) & chg
    nbl, bm_ = blobs_mask(np.where(chg, ph_a, 0), msk & chg); bad |= bm_
    nbd, bdm = bands_mask(np.where(chg, ph_a, 0), g, msk & chg); bad |= bdm
    bl = [0]*nbl; bd = [0]*nbd
    KS = sorted(set(np.unique(ph_b[msk]).tolist()) | set(np.unique(ph_a[msk]).tolist()))
    la_ = mixlabel(ph_b, msk, KS); chg_d = ndi.binary_dilation(ph_b != ph_a, iterations=1)
    lb_ = np.where(chg_d, mixlabel(ph_a, msk, KS), la_)
    hc, hm = MS.concentric(la_, lb_, msk, REFS, masks=True)
    if hc: bad |= ndi.binary_dilation(hm, iterations=6) & (ph_a != ph_b) & EDIT
    CHK.append(dict(반복=it, 점섞임=int(dm.sum()), 곧은경계=[n0, n1], 곧은경계위치=[(l['x']+WX0, l['z']+WZ0, l['길이']) for l in lst][:6], 도형=len(bl), 등고선띠=len(bd), 동심띠=[(h['기준'], h['거리'], h['길이'], h['x']+WX0, h['z']+WZ0) for h in hc][:10], 되돌림=int(bad.sum())))
    log('검사', CHK[-1])
    if not bad.any(): break
    # 되돌림: 새 재질은 잔디로(옛 무늬는 다시 살리지 않음). 청소로 잔디가 된 칸 때문에 걸린 곳(2회째부터)은 원래 재질로
    nb_ = bad & (top != GRASS) & (top != GI); top[nb_] = GRASS
    od_ = dm & covok & (top == GI); top[od_] = GRASS; reset |= od_          # 남긴 옛 재질의 점(진흙 등)도 잔디로
    if it >= 1:
        rb_ = bad & ~dm & (top == GRASS) & reset & ~od_; top[rb_] = GI[rb_]; reset &= ~rb_
NUMG = dict(검사=CHK)
# ---------------- 3 지표 식물 ----------------
SOILN = [GRASS, NI['podzol'], NI['coarse_dirt'], NI['moss_block'], NI.get('rooted_dirt', -9), NI['mud']]
soil_after = np.isin(top, SOILN)
stony = np.isin(top, [NI[m] for m in ('stone', 'andesite', 'tuff', 'gravel', 'cobblestone')])
can_plant = EDIT & soil_after & (CV == NI['air']) & (slope < 0.6) & ~trunk
COVN = ['', 'air']; CI = {'': 0, 'air': 1}
def cid(n):
    if n not in CI: CI[n] = len(COVN); COVN.append(n)
    return CI[n]
newcov = np.zeros((HH, WW), np.int16)
newcov[(top != GI) & stony & PLANTN[CV] & EDIT] = 1          # 바위가 된 칸 위 풀 걷음
# 식물 종류 묶음: 바이옴 묶음 비율을 σ6(경계 ±8칸 섞임) + σ20(지역 변화 예고 그라디언트)으로 흐리고 굽은 노이즈로 흔든 무게에서 블록마다 뽑음
present = [i for i in range(len(GK)) if (grpb[ZM] == i).any()]
Wg = []
for i in present:
    m_ = (grpb == i).astype(np.float32)
    w_ = (0.6*ndi.gaussian_filter(m_, 6.0) + 0.4*ndi.gaussian_filter(m_, 20.0))*np.exp(0.35*noise((HH, WW), 12.0, rng))
    Wg.append(w_.astype(np.float32))
Wg = np.stack(Wg); Wg /= np.maximum(Wg.sum(0), 1e-6)
ug = ndtr(0.7*noise((HH, WW), 3.0, rng) + 0.5*rng.standard_normal((HH, WW)).astype(np.float32)/1.0).astype(np.float32)
gsel = np.array(present)[np.minimum((np.cumsum(Wg, 0) < ug[None]).sum(0), len(present)-1)].astype(np.int8)
del Wg, ug
uu = rng.random((HH, WW), dtype=np.float32); uu2 = rng.random((HH, WW), dtype=np.float32)
# 낙엽 깔개(활엽 수관 아래), 이끼 깔개(짙은 숲·늪 젖은 곳)
Nl = noise((HH, WW), 5.0, rng)
p_lit = np.clip((broadS - 0.12)*2.6, 0, 0.93)*np.clip(0.8 + 0.25*Nl, 0.4, 1.1)*FADE
p_lit = p_lit*np.where(gsel == GKI['D'], 0.7, 1.0)          # 짙은 숲은 깔개를 조금 줄여 고사리·덤불이 들어갈 자리를 남김
lit = can_plant & (gsel != GKI['C']) & (uu < p_lit)
seg = np.clip((broadS*5 + 1.2*N16 + 1).astype(int), 1, 4)
for s_ in range(1, 5): newcov[lit & (seg == s_)] = cid(f'leaf_litter#{s_}')
mcz = can_plant & (newcov == 0) & (((gsel == GKI['D']) & (ndense > 0.3) & (uu2 < 0.30*FADE)) | ((gsel == GKI['S']) & (wet > 0.35) & (uu2 < 0.15*FADE)))
newcov[mcz] = cid('moss_carpet')
del Nl, p_lit
# 꽃밭 덩어리(지름 30–150, 1–2종, 고리·길쭉한 띠·가장자리에서 잘린 것 버림)
FLP = {'P': (0.20, 0.62, ['dandelion', 'poppy', 'oxeye_daisy', 'azure_bluet', 'cornflower', 'wildflowers']),
       'M': (0.30, 0.55, ['cornflower', 'allium', 'oxeye_daisy', 'dandelion', 'azure_bluet', 'poppy', 'wildflowers']),
       'F': (0.04, 0.42, ['lily_of_the_valley', 'dandelion', 'poppy']),
       'FF': (0.65, 0.75, ['allium', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'lily_of_the_valley', 'red_tulip', 'orange_tulip', 'white_tulip', 'pink_tulip', 'pink_petals']),
       'S': (0.06, 0.45, ['blue_orchid'])}
PF = warp_noise((HH, WW), 14.0, 30.0, rng)
patch_lab = np.zeros((HH, WW), np.int32); patches = []
open_ = EDIT & land & ~trunk
for gk, (pa, pd, fl_) in FLP.items():
    gm = open_ & (grpb == GKI[gk]) & ((cd3 < 0.3) | (gk == 'FF'))
    if gm.sum() < 2000: continue
    thr = np.quantile(PF[gm], 1-pa*1.15)
    pm = ndi.binary_opening(gm & (PF > thr), iterations=2)
    for rep_ in range(6):
        lab_, n_ = ndi.label(pm); sz_ = np.bincount(lab_.ravel()); dia = 2*np.sqrt(sz_/np.pi)
        big = np.nonzero((dia > 150) & (np.arange(len(sz_)) > 0))[0]
        if not len(big): break
        pm &= ~(np.isin(lab_, big) & (PF < thr + 0.12*(rep_+1)))
    lab_, n_ = ndi.label(pm); sz_ = np.bincount(lab_.ravel()); dia = 2*np.sqrt(sz_/np.pi); objs = ndi.find_objects(lab_)
    for j in range(1, n_+1):
        if dia[j] < 30 or dia[j] > 150: continue
        s0 = objs[j-1]; s1 = (slice(max(s0[0].start-2, 0), s0[0].stop+2), slice(max(s0[1].start-2, 0), s0[1].stop+2))
        m_ = lab_[s1] == j
        if (ndi.binary_fill_holes(m_).sum() - sz_[j]) > 0.05*sz_[j]: continue
        zz2, xx2 = np.nonzero(m_); ev = np.linalg.eigvalsh(np.cov(np.stack([zz2, xx2]).astype(float)))
        if np.sqrt(ev[1]/max(ev[0], 1e-6)) > 2.5: continue
        bd_ = m_ & ~ndi.binary_erosion(m_)
        if (bd_ & (FADE[s1] < 0.8)).sum() > 0.25*bd_.sum(): continue
        pid = len(patches)+1; patch_lab[s1][m_] = pid
        k1 = int(rng.integers(len(fl_))); k2 = (k1 + 1 + int(rng.integers(max(len(fl_)-1, 1)))) % len(fl_)
        sunf = (finb[s1][m_] == B['sunflower_plains']).mean() > 0.5
        sp = ['sunflower', fl_[k1]] if sunf else [fl_[k1], fl_[k2]]
        patches.append(dict(id=pid, 묶음=gk, 지름=round(float(dia[j])), 종류=sp, x=int(xx2.mean())+s1[1].start+WX0, z=int(zz2.mean())+s1[0].start+WZ0))
del PF
din = ndi.distance_transform_edt(patch_lab > 0)
pdens = np.zeros((HH, WW), np.float32)
for gk, (pa, pd, fl_) in FLP.items(): pdens[grpb == GKI[gk]] = pd
pf_p = pdens*np.clip(din/3.0, 0, 1)**0.7*(0.85 + 0.25*N16)*FADE
flm = can_plant & (newcov == 0) & (patch_lab > 0) & (uu2 < pf_p)
Nsp = noise((HH, WW), 4.0, rng)
pids = patch_lab[flm]
spA = np.array([''] + [p['종류'][0] for p in patches], dtype=object); spB = np.array([''] + [p['종류'][1] for p in patches], dtype=object)
chA = Nsp[flm] > -0.67
fl_names = np.where(chA, spA[pids], spB[pids])
fz, fx = np.nonzero(flm)
for nm in np.unique(fl_names):
    mm = fl_names == nm; newcov[fz[mm], fx[mm]] = cid(nm)
del din, pdens, pf_p, Nsp, fz, fx
log('꽃밭', len(patches))
# 풀: 묶음별 덮개 목표(편집 가능 흙 칸 기준, 있던 식물·깔개·꽃 포함)
TGT = {'P': 0.60, 'M': 0.70, 'F': 0.55, 'D': 0.58, 'FF': 0.68, 'T': 0.48, 'C': 0.25, 'Y': 0.35, 'S': 0.45}
PAL = {'P': [('short_grass', .49), ('tall_grass', .41), ('fern', .05), ('bush', .05)],
       'M': [('short_grass', .44), ('tall_grass', .52), ('bush', .04)],
       'F': [('short_grass', .45), ('fern', .30), ('tall_grass', .10), ('bush', .08), ('large_fern', .07)],
       'D': [('fern', .40), ('large_fern', .15), ('short_grass', .25), ('bush', .20)],
       'FF': [('short_grass', .60), ('fern', .15), ('tall_grass', .15), ('bush', .10)],
       'T': [('fern', .42), ('large_fern', .18), ('short_grass', .25), ('sweet_berry_bush', .15)],
       'C': [('short_grass', .65), ('fern', .30), ('bush', .05)],
       'Y': [('short_dry_grass', .50), ('tall_dry_grass', .32), ('short_grass', .07), ('dead_bush', .06), ('bush', .05)],
       'S': [('short_grass', .35), ('fern', .35), ('bush', .15), ('large_fern', .10), ('firefly_bush', .05)]}
mod = (np.clip(1 + 0.45*N128 + 0.3*N48 + 0.2*N16, 0.2, 1.9)*(1 + 0.3*wet)*(1 - 0.5*np.clip(slope, 0, 1))*FADE).astype(np.float32)
hasP0 = PLANTN[CV]
elig = EDIT & soil_after & ~trunk
vq = 0.65*noise((HH, WW), 5.0, rng) + 0.35*rng.standard_normal((HH, WW)).astype(np.float32); uq = ndtr(vq/np.sqrt(0.65**2+0.35**2)).astype(np.float32); del vq
gsc = {}
for gk, t in TGT.items():
    gi_ = GKI[gk]; gm = elig & (gsel == gi_) & (slope < 0.6)        # 목표는 심을 수 있는 땅(경사 0.6 미만) 기준
    if gm.sum() < 300: continue
    have = int((gm & ((hasP0 & (newcov != 1)) | (newcov > 1))).sum())
    need = t*gm.sum() - have
    pc = can_plant & (newcov == 0) & (gsel == gi_)
    s = solve_scale(mod[pc], need)
    gsc[gk] = dict(칸=int(gm.sum()), 있던것=have, 필요=int(need), 심을수있는칸=int(pc.sum()), 배율=round(s, 3))
    pg = pc & (uu < np.clip(s*mod, 0, 0.95))
    nm_ = [a for a, _ in PAL[gk]]; w_ = np.array([b for _, b in PAL[gk]], np.float64)
    selq = np.searchsorted(np.cumsum(w_/w_.sum()), uq)
    for i, nm in enumerate(nm_):
        mm = pg & (selq == min(i, len(nm_)-1))
        if nm == 'firefly_bush':
            newcov[mm & (dW <= 24)] = cid('firefly_bush'); newcov[mm & (dW > 24)] = cid('bush')
        else: newcov[mm] = cid(nm)
del mod, uq
blocked_up = (TP == g+2) | (TP == g+1)
for a, b in (('tall_grass', 'short_grass'), ('large_fern', 'fern'), ('sunflower', 'dandelion')):
    if a in CI: newcov[(newcov == CI[a]) & blocked_up] = cid(b)
log('식물', json.dumps(gsc, ensure_ascii=False))
# ---------------- 키 ----------------
KEYS = []; KI = {}
def key(s):
    if s not in KI: KI[s] = len(KEYS); KEYS.append(s)
    return KI[s]
chg_top = (top != GI) & EDIT
NT = np.full((HH, WW), -1, np.int32); NC = NT.copy(); NU = NT.copy()
for t_ in np.unique(top[chg_top]):
    nm = NN[t_]
    k = {'grass_block': 'minecraft:grass_block[snowy=false]', 'podzol': 'minecraft:podzol[snowy=false]'}.get(nm, 'minecraft:'+nm)
    NT[chg_top & (top == t_)] = key(k)
DOUBLE = {'tall_grass', 'large_fern', 'sunflower', 'lilac', 'peony', 'rose_bush'}
rot = rng.integers(0, 4, (HH, WW)).astype(np.int8); FACE = ['north', 'east', 'south', 'west']; amt = rng.integers(1, 5, (HH, WW)).astype(np.int8)
for c_ in range(1, len(COVN)):
    m_ = (newcov == c_) & EDIT
    if not m_.any(): continue
    nm = COVN[c_]
    if nm.startswith('leaf_litter#'):
        for r_ in range(4):
            NC[m_ & (rot == r_)] = key(f"minecraft:leaf_litter[facing={FACE[r_]},segment_amount={nm.split('#')[1]}]")
    elif nm in ('wildflowers', 'pink_petals'):
        for r_ in range(4):
            for a_ in range(1, 5): NC[m_ & (rot == r_) & (amt == a_)] = key(f'minecraft:{nm}[facing={FACE[r_]},flower_amount={a_}]')
    elif nm == 'sweet_berry_bush': NC[m_] = key('minecraft:sweet_berry_bush[age=2]')
    elif nm in DOUBLE:
        NC[m_] = key(f'minecraft:{nm}[half=lower]'); NU[m_] = key(f'minecraft:{nm}[half=upper]')
    else: NC[m_] = key('minecraft:'+nm)
assert not ((NT >= 0) & ~EDIT).any() and not ((NC >= 0) & ~EDIT).any() and not ((NT >= 0) & ~AL).any()
# ---------------- 수치·저장 ----------------
def three(t, m):
    r = {}
    for nm in ('andesite', 'podzol', 'coarse_dirt'):
        mm = (t == NI[nm]) & m; fl_ = mm & (slope15 < 0.3)
        lab, n = ndi.label(fl_); sz = np.bincount(lab.ravel())[1:] if n else np.zeros(0, int)
        r[nm] = dict(칸=int(mm.sum()), 평지비율=round(float(fl_.sum())/max(mm.sum(), 1), 3), 평지600덩어리=int((sz >= 600).sum()), 평지최대=int(sz.max()) if len(sz) else 0)
    return r
meas = ZM & land
v_, c_ = np.unique(top[chg_top], return_counts=True)
NUMG.update(바닥바뀐칸=int(chg_top.sum()), 청소칸=int((reset & (top == GRASS)).sum()), 새바닥종류={NN[a]: int(b) for a, b in zip(v_, c_)},
            덮개바뀐칸=int((NC >= 0).sum()), 덮개종류={COVN[a].split('#')[0]: int(((newcov == a) & EDIT).sum()) for a in range(1, len(COVN))},
            세재질_전=three(GI, meas), 세재질_후=three(top, meas), 세재질_후_편집칸=three(top, meas & EDIT), 꽃밭=patches, 풀배율=gsc, 묶음칸=int(ZM.sum()), 편집가능칸=int(EDIT.sum()),
            회백토섞임구역=int(pod_area.sum()), 랜드마크잠금=LMLIST, 층1=dict(바위=int((rockc & (top != GRASS)).sum()), 능선=int(rid.sum()), 낙석=int(tal.sum()), 젖은골진흙=int(wetmud.sum())))
np.savez_compressed(ED/'05-0B1_설계.npz', NT=NT, NC=NC, NU=NU, BIO=BIO, ZM=ZM, EDIT=EDIT, LOCK=lock | softlock, TZ=TZ, MIX=MIX, PATCH=patch_lab, LMK=LMK,
                    GSEL=gsel, FIN=fin.astype(np.int16), CUR=cur.astype(np.int16), PODAREA=pod_area, ROCK=rockc, TALUS=tal, RIDGE=rid)
(ED/'05-0B1_설계.json').write_text(json.dumps(dict(KEYS=KEYS, BIONAMES=BNL, 창=dict(x0=WX0, z0=WZ0, x1=WX1, z1=WZ1), 리전=RS, 바이옴=BIONUM, 지면=NUMG),
                                         ensure_ascii=False, indent=1, default=str), encoding='utf8')
# 경계 정보(다음 묶음이 이어 칠할 때): 묶음 마스크, 마스크 장(zf), 남긴 띠(묶음 리전 안이지만 칠하지 않은 칸), 최종 바이옴 칸
np.savez_compressed(ED/'05-0B1_경계.npz', 창=np.array([WX0, WZ0, WX1, WZ1]), ZM=ZM, zf=zf.astype(np.float32), 남긴띠=AL & ~ZM & land, 묶음리전=AL,
                    바이옴칸=fin.astype(np.int16), 바이옴이름=np.array(BNL), 식물묶음=gsel, 시험구역=TZ)
log('끝', json.dumps({k: v for k, v in NUMG.items() if k not in ('꽃밭', '검사')}, ensure_ascii=False)[:2500])
