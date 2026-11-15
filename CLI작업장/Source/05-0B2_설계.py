"""05-0B2 바이옴·지면 전면 적용 설계 — B2 화산 + 북서 해안 + 접한 연결지대(W1·W11). 월드 쓰기 없음. B1(05-0B1_설계.py) 방식을 이어 씀.
출발점 = Editing/05-0B2_전판독(= 백업/05-0B2). 시드 50072.
허용: B2 16리전(r.0–3.0–3) + B1 남긴띠 중 B2 쪽(Z2048 북쪽 가장자리, B1 리전 r.0–3.4 안에서는 이 마스크 안에서만).
바이옴(공통 규칙 1): 05-0A 배정표 출발 +
  - 화산 pale_garden ↔ 둘레 windswept_hills 경계를 흐린 화산 지시(σ14칸) + 굽은 노이즈로 다시 그음(지역 경계 타원과 나란한 바이옴 고리 청소)
  - badlands = 용암 밀도를 크게 흐린 장(σ20칸) + 두 크기 노이즈 덩어리(구멍 메움, 500칸 미만 버림) — 용암 둘레 고리·동그라미가 되지 않게 05-0A 덩어리를 새로 만듦
  - snowy_slopes = 녹이고 남은 눈 바닥 칸만(눈 바닥 ↔ 눈 바이옴), 28×28(784블록) 미만 눈 조각은 녹여 잔디로
  - 해안 평원 띠(해안선과 같은 폭) → 굽은 노이즈로 끊김
  - 곧은 경계·섬·동심 띠·날씨 고침은 B1과 같음. 바다·강·해변 바이옴은 그대로
지면(공통 규칙 2–6): B1 규칙 + 화산
  - 청소: 화산 안 현무암·매끈한 현무암·흑암·응회암(대칭 도장)·거친 흙·회백토·안산암·자갈·모래 → 그 자리 바탕(돌 또는 잔디)으로. 균열(가늘고 긴 흑암·현무암 선)은 남김
          화산 밖(W1·W11·해안) 고리 재질 → 잔디(05-0A3 ① 방식: 화산 경계 현무암 혀 폭 8·exp(0.7·노이즈) ≈ 2–30칸, 바깥 자갈 섞임)
  - 층 1: B1 값 그대로(경사 0.5–0.6 돌·응회암·자갈, 0.6↑ 안산암 포함, 2–16블록 무리). 화산은 화산 팔레트(돌·응회암·현무암·흑암·자갈, 안산암 없음),
          용암 가까운 곳일수록 현무암·흑암 비율이 높아짐(크게 흐린 장이라 고리 없음). 원래 돌 비탈(0.6↑)도 같은 섞임으로
  - 층 2·3: B1과 같음. 화산 pale_garden 풀밭은 마른 풀이 섞인 '재 덮인 풀밭' 묶음(V), windswept 묶음(W)
잠금(공통 규칙 9 + 지시 4): 물가·용암 12 + 굽은 여유, 길 2, 구조물 6, 진입로·동굴 16, 03-1 핵심층(core31 = 화산 분화구 일대·용암호·미니화산 보존),
     랜드마크 반지름 명시(화산 정상, 분화구 가장자리, 미니화산 3·온천 3, 언덕 동굴 4, 주 진입로 입구, 구조물 묶음, 연기 모닥불), 시험 구역(05-0A3 ①), 이웃 묶음 굽은 여유.
출력: Editing/05-0B2_설계.npz·json, Editing/05-0B2_경계.npz. 실행: python -I Source/05-0B2_설계.py"""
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
RS2 = [f'r.{x}.{z}' for x in range(4) for z in range(4)]
RSB1 = [f'r.{x}.4' for x in range(4)]
RS = RS2 + RSB1
assert 'r.9.3' not in RS
WX0, WZ0, WX1, WZ1 = 0, 0, 2128, 2208        # 작업 창(B2 + 남긴띠 + 이웃 여유 80)
HH, WW = WZ1-WZ0, WX1-WX0; HC, WC = HH//4, WW//4
sl = (slice(WZ0, WZ1), slice(WX0, WX1))
rng = np.random.default_rng(50072)
zz_, xx_ = np.mgrid[WZ0:WZ1, WX0:WX1]
REG2 = (xx_ < 2048) & (zz_ < 2048)                     # B2 16리전
REGB1 = (xx_ < 2048) & (zz_ >= 2048) & (zz_ < 2560)    # B1 리전 r.0–3.4(창 안)
# B1 남긴띠: B2 쪽(북쪽 가장자리) / B3 쪽(동쪽 가장자리)
E1 = np.load(ED/'05-0B1_경계.npz'); w1 = E1['창']; assert list(w1[:2]) == [0, 1968]
LEFT = np.zeros((HH, WW), bool); B1ZM = np.zeros((HH, WW), bool)
LEFT[1968:WZ1, 0:2128] = E1['남긴띠'][:WZ1-1968, :2128]; B1ZM[1968:WZ1, 0:2128] = E1['ZM'][:WZ1-1968, :2128]
LEFT &= REGB1; B1ZM &= REGB1
LEFT2 = LEFT & (zz_ - 2048 <= 140) & ((zz_ - 2048) <= (2048 - xx_))
LEFT3 = LEFT & ~LEFT2
ALLOW = REG2 | LEFT2
log('남긴띠', dict(B2쪽=int(LEFT2.sum()), B3쪽=int(LEFT3.sum()), B1칠한칸_창안=int(B1ZM.sum())))
S, names, bnames = load_read('05-0B2_전')
NN = list(names); NI = {n: i for i, n in enumerate(NN)}
def nid(n):
    if n not in NI: NI[n] = len(NN); NN.append(n)
    return NI[n]
g = S['g'][sl].astype(np.int32); GI = S['gid'][sl].astype(np.int32); CV0 = S['cov'][sl].astype(np.int32); FL = S['fl'][sl].astype(np.int32); FLV = S['flv'][sl]
TP = S['top'][sl].astype(np.int32); TI = S['tid'][sl].astype(np.int32); BIOR = S['bio'][sl].astype(np.int32)
del S
for n in ('grass_block', 'stone', 'andesite', 'tuff', 'gravel', 'cobblestone', 'coarse_dirt', 'podzol', 'moss_block', 'mud', 'air', 'basalt', 'blackstone', 'smooth_basalt', 'snow'): nid(n)
def lut(fn):
    return np.array([bool(fn(n)) for n in NN] + [False]*8)
EXCN = lut(lambda n: any(k in n for k in ('planks', 'slab', 'stairs', 'bricks', 'wall', 'glass', 'concrete', 'polished', 'chiseled', 'cut_', 'smooth_stone', 'hay', 'crafting',
                                          'bone_block', 'fence', 'lantern', 'torch', 'door', 'carpet', 'wool', 'bed', 'barrel', 'chest', 'rail', 'sign', 'campfire', 'bell', 'mossy_cobblestone',
                                          'iron_bars', 'chain')) and n != 'moss_carpet')
LOGN = lut(lambda n: '_log' in n or '_wood' in n or n in ('mushroom_stem', 'red_mushroom_block', 'brown_mushroom_block'))
LEAFN = lut(lambda n: 'leaves' in n)
DENSEN = lut(lambda n: 'leaves' in n and any(k in n for k in ('spruce', 'pine', 'dark_oak', 'pale_oak')))
CONIFN = lut(lambda n: 'leaves' in n and ('spruce' in n or 'pine' in n))
PLANTS = set(sum((list(v) for k, v in PLANT_GROUPS.items() if k not in ('눈층', '선인장')), []))
PLANTN = lut(lambda n: n in PLANTS)
FLOWERN = lut(lambda n: n in set(PLANT_GROUPS['꽃']) | {'wildflowers', 'pink_petals', 'sweet_berry_bush', 'bush', 'firefly_bush', 'dead_bush', 'short_dry_grass', 'tall_dry_grass', 'leaf_litter', 'moss_carpet'})
def isn(arr, ns): return np.isin(arr, [NI[n] for n in ns if n in NI])
GRASS = NI['grass_block']; STONE = NI['stone']; AIRI = NI['air']
# ---------------- 기본 장 ----------------
RM = region_map()[0][sl]
VOL = RM == 1
water = FL > g; land = (g > -64) & ~water
lava = water & FLV
dW = ndi.distance_transform_edt(~water); nearw = dW <= 12
path = GI == NI.get('dirt_path', -1); dpath = ndi.distance_transform_edt(~path)
trunk = LOGN[CV0]
struct = EXCN[GI] | EXCN[CV0]; struct6 = ndi.distance_transform_edt(~struct) <= 6
core = np.load(ED/'03-2A_진단.npz')['core31'][sl]
E16 = wind_entry_lock(ED)[0][sl]
log('기본 장')
# ---------------- 눈 녹이기(28×28 미만 조각) ----------------
snowc = (CV0 == NI['snow']) & land
slab_, nsl = ndi.label(snowc, structure=np.ones((3, 3))); ssz = np.bincount(slab_.ravel()); ssz[0] = 0
small_snow = (ssz < 784)[slab_] & snowc
# ---------------- 랜드마크 잠금 ----------------
LMK = np.zeros((HH, WW), bool); LMLIST = {}
def circ(x, z, r, nm): m = np.hypot(xx_-x, zz_-z) <= r; LMLIST[nm] = int(m.sum()); return m
def box(xa, za, xb, zb, nm): m = (xx_ >= xa) & (xx_ <= xb) & (zz_ >= za) & (zz_ <= zb); LMLIST[nm] = int(m.sum()); return m
LMK |= circ(1053, 1204, 40, '화산 정상(1053,1204 Y300) 반지름 40')
# 분화구: 정상에서 가장 가까운 용암 덩어리(중앙 용암호) + 24칸
lab_l, nl_l = ndi.label(lava)
dsum = ndi.distance_transform_edt(~((xx_ == 1053) & (zz_ == 1204)))
szl = np.bincount(lab_l.ravel()); bigl = [j for j in range(1, nl_l+1) if szl[j] > 2000]
mind = ndi.minimum(dsum, lab_l, index=bigl)
jc = bigl[int(np.argmin(mind))]; crater = lab_l == jc
czz, cxx = np.nonzero(crater)
CRATER = dict(중심=(int(cxx.mean()), int(czz.mean())), 용암칸=int(crater.sum()), 상자=(int(cxx.min()), int(czz.min()), int(cxx.max()), int(czz.max())))
crim = ndi.distance_transform_edt(~crater) <= 24; LMK |= crim; LMLIST['분화구 가장자리(중앙 용암호 + 24)'] = int(crim.sum())
for i, (x, z) in enumerate(((1729, 616), (323, 1391), (1665, 1692)), 1): LMK |= circ(x, z, 60, f'미니화산 {i} ({x},{z}) 반지름 60')
for i, (x, z) in enumerate(((1822, 699), (446, 1479), (1791, 1779)), 1): LMK |= circ(x, z, 40, f'온천 {i} ({x},{z}) 반지름 40')
for i, (x, z) in enumerate(((781, 438), (476, 1120), (1737, 1287), (1348, 1729)), 1): LMK |= circ(x, z, 40, f'언덕 동굴 {i} ({x},{z}) 반지름 40')
LMK |= circ(1274, 1935, 16, '화산 주 진입로 입구(1274,1935) 반지름 16')
lab_s, nl_s = ndi.label(ndi.binary_dilation(struct, iterations=8))
for j, s_ in enumerate(ndi.find_objects(lab_s), 1):
    if s_ is None: continue
    zs, xs = s_
    if (lab_s[s_] == j).sum() < 300: continue
    LMK |= box(xs.start+WX0-8, zs.start+WZ0-8, xs.stop+WX0+8, zs.stop+WZ0+8, f'구조물 묶음 X{xs.start+WX0}–{xs.stop+WX0} Z{zs.start+WZ0}–{zs.stop+WZ0} + 8')
fire = isn(CV0, ['campfire']) | isn(GI, ['hay_block'])
if fire.any(): m_ = ndi.distance_transform_edt(~fire) <= 8; LMK |= m_; LMLIST['연기 모닥불·건초 + 8'] = int(m_.sum())
# 시험 구역: 05-0A3 ① 화산서쪽(바꾼 칸·편집 칸 = 사용자 ✔ 결과) + B1 쪽 05-0A2 ②·05-0A3 ③(창 안 일부)
TZ = np.zeros((HH, WW), bool)
for tag, keys in (('05-0A3', ('①화산서쪽', '③엘프숲바닥')), ('05-0A2', ('②숲가장자리',))):
    J_ = json.loads((ED/f'{tag}_지면설계.json').read_text(encoding='utf8')); Z_ = np.load(ED/f'{tag}_지면설계.npz')
    for k in keys:
        zi = J_['구역'][k]; x0, z0 = zi['x0'], zi['z0']
        if k == '①화산서쪽': zm = Z_[f'{k}|EDIT'] | (Z_[f'{k}|NT'] >= 0) | (Z_[f'{k}|NC'] >= 0)
        else: zm = Z_[f'{k}|ZM'] | (Z_[f'{k}|NT'] >= 0) | (Z_[f'{k}|NC'] >= 0)
        h, w = zm.shape; zz0, xx0 = z0-WZ0, x0-WX0
        za, zb = max(zz0, 0), min(zz0+h, HH); xa, xb = max(xx0, 0), min(xx0+w, WW)
        if za < zb and xa < xb: TZ[za:zb, xa:xb] |= zm[za-zz0:zb-zz0, xa-xx0:xb-xx0]
LMLIST['시험구역(05-0A3 ① 등, 창 안)'] = int(TZ.sum())
TZc = TZ.reshape(HC, 4, WC, 4).any((1, 3))
TZc_b = np.zeros_like(TZc)        # 바이옴 잠금: B1 쪽 시험 구역만(① 은 블록만 잠그고 바이옴은 둘레와 이어 칠함 — 05-0A3 보고 남은 문제 5)
TZc_b = (TZ & (zz_ >= 2048)).reshape(HC, 4, WC, 4).any((1, 3))
# ---------------- 묶음 마스크(동쪽 B3 쪽은 굽은 여유, 남쪽 B1 칠한 칸과는 맞닿음) ----------------
FORB = ~ALLOW & ~(REGB1 & ~LEFT3)      # 여유를 만드는 곳: 묶음 밖(B1 칠한 칸 제외), B1 남긴띠 B3 쪽
NW2 = noise((HH, WW), 18.0, rng)
dforb = ndi.distance_transform_edt(~FORB)
zf = dforb - (6 + 12*np.exp(0.8*NW2))
ZM = (zf > 0) & ALLOW
FADE = np.clip(zf/12, 0, 1).astype(np.float32)
hardlk = E16 | core | struct6 | LMK
lock = ~land | nearw | (dpath <= 2) | hardlk | trunk | ~ALLOW | TZ
Nm1 = noise((HH, WW), 7.0, rng); Nm2 = noise((HH, WW), 9.0, rng)
# 물가 굽은 여유: 폭 12–44칸이 고르게 퍼지고 빨리 바뀜(해안 고리 재질의 잠금 쪽 끝이 물가와 같은 거리로 64칸 넘게 나란하지 않게 — B1 식은 해안에서 12칸 근처에 몰림)
softlock = (dW <= 12 + 32*ndtr(1.3*Nm1)) | (ndi.distance_transform_edt(~hardlk) <= 4*np.exp(0.6*Nm2))
EDIT = ZM & ~lock & ~softlock
melt = small_snow & EDIT
CV = np.where(melt, AIRI, CV0)
log('잠금', dict(묶음칸=int(ZM.sum()), 편집가능=int(EDIT.sum()), 시험구역=int(TZ.sum()), 녹일눈=int(melt.sum()), 녹일눈_잠금에남음=int((small_snow & ~EDIT).sum()), 분화구=CRATER))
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
# 화산 열 장(용암 밀도를 크게 흐림, 0–1): 바위 팔레트에서 현무암·흑암 비율, badlands 덩어리에 씀
lavaf = ndi.gaussian_filter(lava.astype(np.float32), 60.0)
hot = np.clip(lavaf/np.quantile(lavaf[VOL & land], 0.97), 0, 1)
volw = np.clip(ndi.gaussian_filter(VOL.astype(np.float32), 24.0) + 0.25*noise((HH, WW), 20.0, rng), 0, 1)     # 화산 팔레트 무게(지역 경계에서 칼같이 바뀌지 않게)
log('지형 장')
# ---------------- 바이옴 ----------------
BZ = np.load(ED/'05-0A_바이옴설계.npz'); BNL = list(BZ['names'])
def bix(n):
    if n not in BNL: BNL.append(n)
    return BNL.index(n)
bmap = np.array([bix(n) for n in bnames], np.int32)
cur = bmap[BIOR[2::4, 2::4]]
T = BZ['new'][WZ0//4:WZ1//4, WX0//4:WX1//4].astype(np.int32).copy()
# B1 이 이미 칠한 곳(창 안 B1 리전)은 지금 바이옴(= B1 결과)을 출발점으로
REGB1c = REGB1[2::4, 2::4]; T[REGB1c] = cur[REGB1c]
RMc = RM[2::4, 2::4]
ALc = ALLOW.reshape(HC, 4, WC, 4).all((1, 3))
ZMc = ZM[2::4, 2::4] & ALc
landc = land.reshape(HC, 4, WC, 4).mean((1, 3)) > 0.3
WATB = {'ocean', 'deep_ocean', 'cold_ocean', 'lukewarm_ocean', 'warm_ocean', 'frozen_ocean', 'river', 'frozen_river', 'beach', 'stony_shore'}
keepb = np.isin(cur, [bix(n) for n in WATB])
CH = ZMc & ~TZc_b & ~keepb
def cnoise(sig): a = ndi.gaussian_filter(rng.standard_normal((HC, WC)), sig); return (a/(a.std()+1e-9)).astype(np.float32)
def cwarp(sig, amp):
    base = cnoise(sig); wx = cnoise(sig*1.4)*amp; wz = cnoise(sig*1.4)*amp
    zz, xx = np.mgrid[0:HC, 0:WC].astype(np.float32)
    return ndi.map_coordinates(base, [np.clip(zz+wz, 0, HC-1), np.clip(xx+wx, 0, WC-1)], order=1, mode='nearest')
B = {n: bix(n) for n in ('forest', 'dark_forest', 'flower_forest', 'swamp', 'meadow', 'plains', 'stony_peaks', 'cherry_grove', 'windswept_hills', 'sunflower_plains',
                        'pale_garden', 'badlands', 'snowy_slopes', 'taiga', 'beach')}
BIONUM = {}
m_ = (T == B['cherry_grove']) & (cur != B['cherry_grove']); T[m_] = B['meadow']; BIONUM['cherry_새로_안넣음칸'] = int((m_ & CH).sum())
# 1) 화산 pale_garden ↔ 둘레 windswept: 흐린 화산 지시 + 굽은 노이즈(지역 경계 타원과 나란한 고리 청소)
volc = (RMc == 1).astype(np.float32)
e = ndi.gaussian_filter(volc, 14.0) + 0.45*cwarp(12.0, 16.0) + 0.15*cwarp(4.0, 5.0)
T[T == B['badlands']] = B['pale_garden']; T[(T == B['snowy_slopes'])] = B['pale_garden']        # badlands·snowy_slopes 는 아래에서 새로 만듦
pw = np.isin(T, [B['pale_garden'], B['windswept_hills']]) & ~REGB1c
dinc = ndi.distance_transform_edt(RMc == 1)       # 화산 안쪽 깊이(칸)
deep = dinc > 22 + 8*cwarp(10.0, 12.0)             # 화산 몸체 안쪽(약 60–130블록↑)은 pale_garden 유지 — windswept 는 가장자리 굽은 혀까지만
newpw = np.where((e > 0.5) | deep, B['pale_garden'], B['windswept_hills'])
BIONUM['화산안쪽_pale고정칸'] = int((deep & pw & CH).sum())
BIONUM['화산둘레'] = dict(pale로=int((pw & (newpw != T) & (newpw == B['pale_garden']) & CH).sum()), windswept로=int((pw & (newpw != T) & (newpw == B['windswept_hills']) & CH).sum()))
T[pw] = newpw[pw]
# 2) 해안 평원 띠: 바다 칸에서 20칸(80블록) 안 plains·beach 아닌 해안 띠 → 굽은 노이즈로 일부만 남김
oceanc = np.isin(cur, [bix(n) for n in WATB if 'ocean' in n])
dOc = ndi.distance_transform_edt(~oceanc)
cp = (T == B['plains']) & (dOc <= 20) & ~REGB1c & landc
if cp.any():
    nonp = ~np.isin(T, [B['plains']] + [bix(n) for n in WATB]) & landc
    _, (iz, ix) = ndi.distance_transform_edt(~nonp, return_indices=True)
    keepP = cwarp(8.0, 10.0) + 0.6*np.clip(1 - dOc/12, 0, 1) > 0.55
    m_ = cp & ~keepP; T[m_] = T[iz[m_], ix[m_]]
    BIONUM['해안평원띠'] = dict(띠칸=int(cp.sum()), 둘레로=int((m_ & CH).sum()))
# 3) badlands: 용암 밀도를 크게 흐린 장 + 두 크기 노이즈 덩어리(용암 둘레 고리 방지)
lavac = lava.reshape(HC, 4, WC, 4).mean((1, 3))
Lf = ndi.gaussian_filter(lavac, 20.0); Lf = Lf/(Lf[(RMc == 1) & landc].max() + 1e-9)
Fb = Lf + 0.30*cwarp(10.0, 14.0) + 0.12*cwarp(3.0, 4.0)
volin = (e > 0.55) & (RMc == 1) & landc
thr = np.quantile(Fb[volin], 1 - 0.14)
bad = volin & (Fb > thr)
bad = ndi.binary_fill_holes(bad)
labb, nb_ = ndi.label(bad); szb = np.bincount(labb.ravel()); szb[0] = 0; bad &= (szb >= 500)[labb]
T[bad & ~REGB1c] = B['badlands']
BIONUM['badlands'] = dict(칸=int((bad & CH).sum()), 덩어리=int(len(np.unique(labb[bad]))), 문턱=round(float(thr), 3))
# 4) 눈 바닥 ↔ 눈 바이옴
snow_left = snowc & ~melt
snowcell = snow_left.reshape(HC, 4, WC, 4).any((1, 3))
T[snowcell & ~REGB1c] = B['snowy_slopes']
BIONUM['눈'] = dict(눈칸=int(snowc.sum()), 녹임=int(melt.sum()), 남은눈=int(snow_left.sum()), 눈바이옴칸=int((snowcell & CH).sum()))
# 5) 날씨: 그 높이에서 눈이 오는 바이옴(눈 바닥 없는 칸) → 비 바이옴, 눈 바닥 칸 → snowy_slopes
gmx = g.reshape(HC, 4, WC, 4).max((1, 3))
def weather_fix(T):
    WL = weather_lut(BNL); n = 0
    sn = WL[T, np.clip(gmx+1, -64, 320)+64]
    bad_ = (sn >= 2) & landc & ~snowcell & CH
    for k in np.unique(T[bad_]):
        m = bad_ & (T == k); nm = BNL[k]
        rep = np.where(gmx >= 150, B['stony_peaks'], B['meadow']) if nm in ('windswept_hills', 'stony_peaks', 'meadow', 'cherry_grove') else \
              (np.full(T.shape, B['pale_garden']) if nm == 'snowy_slopes' and True else np.full(T.shape, bix('forest')))
        if nm == 'snowy_slopes':
            rep = np.where(RMc == 1, B['pale_garden'], B['windswept_hills'])
        elif nm == 'windswept_hills':
            rep = np.where(RMc == 1, B['pale_garden'], rep)        # 화산 안 높은 windswept → pale_garden(meadow 조각 안 만듦)
        T[m] = rep[m]; n += int(m.sum())
    m2 = snowcell & CH & (WL[T, np.clip(gmx+1, -64, 320)+64] != 2)
    T[m2] = B['snowy_slopes']; n += int(m2.sum())
    return n
BIONUM['날씨고침칸'] = weather_fix(T)
# 6) 곧은 경계 굽히기 + 섬 정리(반복) — B1 과 같음
CHB = CH.copy()
CHX = ALc & ~TZc_b & ~keepb & (ndi.distance_transform_edt(ALc) > 2)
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
                if k == B['snowy_slopes'] and snowcell[cm].any(): continue          # 눈 바닥 칸은 눈 바이옴 유지(날씨 우선)
                ring = ndi.binary_dilation(cm) & ~cm; vals = fin[ring]
                vals = vals[~np.isin(vals, [bix(n) for n in WATB])] if (~np.isin(vals, [bix(n) for n in WATB])).any() else vals
                if not len(vals): continue
                if not CHB[cm].all():
                    if CHX[cm].all():
                        CHB[cm] = True; T[cm] = np.bincount(vals).argmax(); n_ += 1; continue
                    rr = ndi.binary_dilation(cm, iterations=6) & ~cm & CHB & (T != cur)
                    if rr.any(): T[rr] = cur[rr]; n_ += 1
                    continue
                T[cm] = np.bincount(vals).argmax(); n_ += 1
        nfix += n_
        if n_ == 0: break
    return nfix
_, _, kc0 = K.biome_lines(cur, ALc, 16, 0); _, _, kc1 = K.biome_lines(cur, ALc, 32, 1)
OLDL = ndi.binary_dilation(kc0 | kc1, iterations=1)          # 원래 있던 곧은 경계(해안선 등)는 굽히는 대상에서 뺌
def bend(maxit):
  BEND = []; prev = None
  for it in range(maxit):
    fin = fin_of(T)
    n0, l0, k0 = K.biome_lines(fin, ALc, 16, 0)
    n1, l1, k1 = K.biome_lines(fin, ALc, 32, 1)
    kk = (k0 | k1) & ndi.binary_dilation(CHB, iterations=2) & ~OLDL
    BEND.append(dict(반복=it, 정확16=n0, 칸32=n1, 고칠수있는것=int(kk.sum())))
    if not kk.any() or prev == (n0, n1, int(kk.sum())): break
    prev = (n0, n1, int(kk.sum()))
    band = ndi.binary_dilation(kk, iterations=5) & (CHB | (CHX if it >= 1 else False))
    T[band & ~CHB] = cur[band & ~CHB]; np.logical_or(CHB, band, out=CHB)
    fin = fin_of(T); ks = np.unique(fin[band])
    F = np.stack([ndi.gaussian_filter((fin == k).astype(np.float32), 2.5) + 0.35*cnoise(3.0) for k in ks])
    T[band] = ks[np.argmax(F, 0)][band]
    m2 = snowcell & band; T[m2] = B['snowy_slopes']
    islands_fix(T)
  return BEND
BIONUM['곧은경계굽힘'] = bend(8)
# 7) 바이옴 동심 띠(지역 경계·물가·용암 거리 등고선과 ±2칸 64블록↑ 나란한 새 경계) → 그 띠 둘레를 굽은 노이즈로 다시 정함
rbdb = np.zeros((HH, WW), bool); rbdb[:, 1:] |= RM[:, 1:] != RM[:, :-1]; rbdb[1:, :] |= RM[1:, :] != RM[:-1, :]
REFB = {'해안·물가': dW, '지역경계': ndi.distance_transform_edt(~rbdb)}
def blk4(c): return np.repeat(np.repeat(c, 4, 0), 4, 1)
CONC = []
for it in range(6):
    fin = fin_of(T)
    hc, hm = MS.concentric(blk4(cur), blk4(fin), land, REFB, masks=True)
    CONC.append(dict(반복=it, 수=len(hc), 위치=[(h['기준'], h['거리'], h['길이'], h['x']+WX0, h['z']+WZ0) for h in hc][:8]))
    if not hc: break
    cells = hm.reshape(HC, 4, WC, 4).any((1, 3))
    band = ndi.binary_dilation(cells, iterations=4) & CHB
    ks = np.unique(fin[band])
    F = np.stack([ndi.gaussian_filter((fin == k).astype(np.float32), 2.5) + 0.5*cwarp(3.0, 4.0) for k in ks])
    T[band] = ks[np.argmax(F, 0)][band]
    m2 = snowcell & band; T[m2] = B['snowy_slopes']
    islands_fix(T)
BIONUM['동심띠고침'] = CONC
BIONUM['섬정리'] = islands_fix(T)
BIONUM['곧은경계굽힘_2'] = bend(6)
hc_, _ = MS.concentric(blk4(cur), blk4(fin_of(T)), land, REFB, masks=True); BIONUM['동심띠_최종'] = [(h['기준'], h['거리'], h['길이'], h['x']+WX0, h['z']+WZ0) for h in hc_]
BIONUM['날씨고침칸_2'] = weather_fix(T)
BIONUM['섬정리_2'] = islands_fix(T)
fin = fin_of(T)
BIO = np.where(CHB & (fin != cur) & ALc, fin, -1).astype(np.int32)
BIONUM['남긴띠에서굽힌칸'] = int((CHB & ~CH).sum())
n0, l0, _ = K.biome_lines(fin, ALc, 16, 0); n1, l1, _ = K.biome_lines(fin, ALc, 32, 1)
BIONUM['최종_곧은경계'] = dict(정확16=n0, 칸32=n1, 목록=[dict(l, x=l['x']*4+WX0, z=l['z']*4+WZ0, x1=l['x1']*4+WX0, z1=l['z1']*4+WZ0) for l in (l0+l1)][:12])
BIONUM['최종_섬'] = [dict(b, 바이옴=BNL[b['바이옴']], x=b['x']+WX0, z=b['z']+WZ0) for b in K.biome_islands(fin, ALc)][:12]
BIONUM['바꿀칸'] = int((BIO >= 0).sum())
WL = weather_lut(BNL); snw = WL[fin, np.clip(gmx+1, -64, 320)+64]
BIONUM['날씨불일치_후'] = dict(눈바닥인데비=int((snowcell & landc & (snw == 1)).sum()), 눈바닥없는데눈=int((~snowcell & landc & (snw == 2) & ALc).sum()))
def comp(arr, m):
    v, c = np.unique(arr[m], return_counts=True); s = c.sum()
    return {BNL[a]: round(100*b/s, 1) for a, b in sorted(zip(v, c), key=lambda q: -q[1]) if b/s > 0.003}
BIONUM['구성'] = {RNAME.get(k, str(k)): dict(전=comp(cur, (RMc == k) & ALc & landc), 후=comp(fin, (RMc == k) & ALc & landc)) for k in (1, 2, 101, 104, 111, 0) if ((RMc == k) & ALc & landc).sum() > 50}
log('바이옴', json.dumps({k: v for k, v in BIONUM.items() if k not in ('구성', '최종_섬', '최종_곧은경계')}, ensure_ascii=False)[:2500])
log('바이옴 곧은경계', BIONUM['최종_곧은경계']['정확16'], BIONUM['최종_곧은경계']['칸32'], '섬', len(BIONUM['최종_섬']))
finb = np.repeat(np.repeat(fin, 4, 0), 4, 1)
GROUP = dict(MS.GROUP); GROUP['pale_garden'] = 'V'; GROUP['windswept_hills'] = 'W'
GK = ['P', 'M', 'F', 'D', 'FF', 'T', 'C', 'Y', 'S', 'V', 'W']; GKI = {k: i for i, k in enumerate(GK)}
glut = np.array([GKI[GROUP.get(n, 'P')] for n in BNL], np.int32)
grpb = glut[finb]
PODB = {'dark_forest', 'pale_garden', 'taiga', 'snowy_taiga', 'old_growth_spruce_taiga', 'old_growth_pine_taiga', 'grove'}
podb = np.isin(finb, [bix(n) for n in PODB])
# ---------------- 0 청소 ----------------
covok = (CV == AIRI) | PLANTN[CV]
VOLC = ['basalt', 'smooth_basalt', 'blackstone', 'tuff']
RESET_OUT = ['dirt', 'coarse_dirt', 'podzol', 'rooted_dirt', 'moss_block', 'andesite', 'gravel', 'sand', 'red_sand', 'mud', 'clay'] + VOLC
isV = isn(GI, ['basalt', 'smooth_basalt', 'blackstone'])
# 균열(가늘고 긴 흑암·현무암 선, 설정집 '균열')은 남김: 최대 반폭 ≤3.2, 길이 60↑
labv, nv_ = ndi.label(isV, structure=np.ones((3, 3))); dtv = ndi.distance_transform_edt(isV)
crack = np.zeros((HH, WW), bool); NCR = []
for j, s_ in enumerate(ndi.find_objects(labv), 1):
    if s_ is None: continue
    bm = labv[s_] == j; ext = max(s_[0].stop-s_[0].start, s_[1].stop-s_[1].start)
    if bm.sum() >= 60 and ext >= 40 and dtv[s_][bm].max() <= 4.2 and bm.sum() <= 10*ext and np.percentile(dtv[s_][bm], 90) <= 3.2:
        crack[s_] |= bm; NCR.append((s_[1].start+WX0, s_[0].start+WZ0, int(bm.sum()), ext))
LMLIST['균열(남김)'] = dict(수=len(NCR), 칸=int(crack.sum()), 목록=NCR[:12])
snowcov = (CV == NI['snow'])           # 남은 눈층 칸: 바닥만 청소(눈층은 그대로, 잔디는 snowy=true)
covok_g = covok | snowcov
reset = EDIT & covok_g & isn(GI, RESET_OUT) & ~crack
# 화산 안: 그 자리 바탕(돌/잔디) — 청소 대상이 아닌 둘레 칸의 돌·잔디 비율(σ8, 없으면 σ32)
resetable = isn(GI, RESET_OUT) & land
base_s = (GI == STONE) & land; base_g = isn(GI, ['grass_block', 'dirt']) & land
def frac(sig):
    a = ndi.gaussian_filter(base_s.astype(np.float32), sig); b = ndi.gaussian_filter(base_g.astype(np.float32), sig); return a, b
s8, g8 = frac(8.0); s32, g32 = frac(32.0)
stone_base = np.where(s8 + g8 > 0.05, s8 > g8, s32 > g32) & VOL
# 화산 밖(W1·W11·해안) 경계 현무암 혀(05-0A3 ① 방식)
dV = ndi.distance_transform_edt(~VOL)
wb = 8*np.exp(0.7*warp_noise((HH, WW), 12.0, 22.0, rng) + 0.55*noise((HH, WW), 4.0, rng))     # 짧은 노이즈를 더해 혀 폭이 64칸 안에서도 크게 바뀜
uk = ndtr(0.5*noise((HH, WW), 1.2, rng) + 0.9*rng.standard_normal((HH, WW))).astype(np.float32)
pb_ = np.clip((wb - dV)/5 + 0.5, 0, 1); pg_ = np.clip((wb + 7 - dV)/5 + 0.5, 0, 1) - pb_
keepB = reset & ~VOL & isV & (uk < pb_)
gravB = reset & ~VOL & ~keepB & (dV <= 40) & (uk < pb_ + 0.55*pg_)
reset &= ~keepB
top = GI.copy()
top[reset] = np.where(stone_base[reset], STONE, GRASS)
top[gravB] = NI['gravel']
log('청소', dict(칸=int(reset.sum()), 돌로=int((reset & stone_base).sum()), 잔디로=int((reset & ~stone_base).sum()), 현무암혀남김=int(keepB.sum()), 혀바깥자갈=int(gravB.sum()), 균열=len(NCR)))
# ---------------- 1 지형 재질 ----------------
u1 = ndtr(0.5*noise((HH, WW), 1.2, rng) + 0.9*rng.standard_normal((HH, WW))).astype(np.float32)
u2 = ndtr(0.5*noise((HH, WW), 1.2, rng) + 0.9*rng.standard_normal((HH, WW))).astype(np.float32)
u3 = ndtr(0.8*noise((HH, WW), 1.6, rng) + 0.6*rng.standard_normal((HH, WW))).astype(np.float32)
soilable = EDIT & covok & np.isin(top, [GRASS, NI['podzol'], NI['moss_block'], NI['coarse_dirt']]) & ~gravB
noflower = ~FLOWERN[CV]
p_rock = np.clip((slope - 0.5)/0.3, 0, 1)
rockc = soilable & noflower & (slope >= 0.5) & (slope15 >= 0.3) & (u2 < p_rock)
remix = EDIT & covok & noflower & (top == STONE) & (slope >= 0.6)        # 원래 돌 비탈(0.6↑)·청소로 돌이 된 비탈도 같은 바위 섞임으로
rockc |= remix
# 바위 팔레트: B1(돌·안산암·응회암·자갈) ↔ 화산(돌·응회암·현무암·흑암·자갈) 을 volw 로 섞고, 화산 안은 열 장(hot)이 클수록 현무암·흑암
mats = ['stone', 'andesite', 'tuff', 'gravel', 'basalt', 'blackstone']
Fm = np.stack([0.7*noise((HH, WW), 2.0, rng) + 0.5*noise((HH, WW), 6.0, rng) for _ in mats])
vw = volw; hv = hot
W_ = np.stack([(1-vw)*.35 + vw*(.42 - .14*hv), (1-vw)*.30 + vw*0.0 + 1e-4, (1-vw)*.15 + vw*.18, (1-vw)*.20 + vw*(.18 - .08*hv),
               vw*(.12 + .12*hv) + 1e-4, vw*(.10 + .10*hv) + 1e-4])
rk = np.argmax(Fm + 1.6*np.log(W_), 0); del Fm, W_
rock_id = np.array([NI[m] for m in mats])[rk]
rock_id = np.where((rock_id == NI['andesite']) & (slope < 0.6), STONE, rock_id)          # 안산암은 경사 0.6↑만
rock_id = np.where((rock_id == NI['gravel']) & (slope15 > 1.2), STONE, rock_id)
top[rockc] = rock_id[rockc]
rid = soilable & ~rockc & ridge & (slope15 >= 0.3) & noflower & (u3 < 0.25)
top[rid] = np.where(N16b[rid] > 0.7, NI['gravel'], NI['coarse_dirt'])
cliff = slope15 >= 1.2
tal = np.zeros((HH, WW), bool)
if cliff.any():
    hmax = ndi.maximum_filter(gf, size=13)
    dcl, (iz, ix) = ndi.distance_transform_edt(~cliff, return_indices=True); drop = hmax[iz, ix] - gf; del iz, ix, hmax
    tl = np.clip(drop*0.5, 0, 9)*(0.75 + 0.25*N16)
    talable = (soilable | (EDIT & covok & (top == STONE) & VOL)) & ~rockc
    tal = talable & noflower & (dcl > 0) & (dcl <= tl) & (drop >= 3) & (slope < 1.0) & (u1 < 0.85*(1 - dcl/np.maximum(tl, 1)))
    tm = np.where(dcl < 0.35*tl + 0.8*N16b, NI['cobblestone'], np.where(dcl < 0.7*tl, NI['gravel'], np.where(VOL, NI['tuff'], NI['coarse_dirt'])))
    top[tal] = tm[tal]; del dcl, drop, tm
wetmud = np.zeros((HH, WW), bool)          # B1 에서 뺀 규칙(매끈한 둥근 진흙 덩어리) — 쓰지 않음
Npth = noise((HH, WW), 8.0, rng); Npth2 = noise((HH, WW), 3.0, rng)
wpath = 2 + 5*np.exp(0.6*Npth + 0.6*Npth2)
cl_ = ndtr(1.6*noise((HH, WW), 2.5, rng)).astype(np.float32)
p_path = np.clip(0.6*(1 - (dpath - 2)/wpath), 0, 0.6)
pathco = soilable & ~rockc & ~rid & noflower & np.isin(GI, [NI['coarse_dirt'], NI.get('dirt', -9)]) & (dpath > 2) & (dpath <= 2 + wpath) & (cl_ < p_path) & ~VOL
top[pathco] = NI['coarse_dirt']
# 분화구·용암 지대(badlands) 평지: 흑암·현무암 굽은 무리(보조 재질, 열 장이 클수록 많게, 최대 약 10%)
bdl = finb == B['badlands']
PF0 = warp_noise((HH, WW), 6.0, 10.0, rng)
lfm = EDIT & covok & bdl & (top == STONE) & (slope15 < 0.5) & (PF0 > 1.75 - 0.5*hot) & ~rockc & ~tal
lfm = ndi.binary_opening(lfm, iterations=1) & lfm
labf, nf_ = ndi.label(lfm); szf = np.bincount(labf.ravel()); szf[0] = 0; lfm &= (szf >= 12)[labf]
top[lfm] = np.where(noise((HH, WW), 10.0, rng)[lfm] > 0.3, NI['blackstone'], NI['basalt'])
log('층1', dict(길둘레=int(pathco.sum()), 바위=int(rockc.sum()), 돌비탈섞음=int(remix.sum()), 능선=int(rid.sum()), 낙석=int(tal.sum()), 용암지대무리=int(lfm.sum())))
# ---------------- 2 숲 바닥 ----------------
podF = ndi.gaussian_filter(podb.astype(np.float32), 8.0) + 0.35*warp_noise((HH, WW), 8.0, 12.0, rng)
pod_area = EDIT & (podF > 0.15) & (ndense > 0.45) & (slope < 0.6)
p_pod = (0.35*np.clip((ndense - 0.45)/0.25, 0, 1)*np.clip((podF - 0.15)/0.6, 0, 1)).astype(np.float32)
Dw = ndi.gaussian_filter((grpb == GKI['D']).astype(np.float32), 8.0)
floorable = pod_area & covok & np.isin(top, [GRASS, NI['podzol'], NI['moss_block']]) & ~rockc & ~tal & ~rid
sel_pod = floorable & (u1 < p_pod)
p_moss = (0.12/0.35)*p_pod*np.clip(Dw*1.5, 0, 1)
sel_moss = floorable & ~sel_pod & (u1 < p_pod + p_moss)
top[floorable] = GRASS; top[sel_pod] = NI['podzol']; top[sel_moss] = NI['moss_block']
del podF, p_moss
log('숲 바닥', dict(회백토섞임구역=int(pod_area.sum()), 회백토=int(sel_pod.sum()), 이끼=int(sel_moss.sum())))
MIX = pod_area | (EDIT & ridge) | (EDIT & tal) | (EDIT & (slope >= 0.45)) | (EDIT & (dpath > 2) & (dpath <= 2 + wpath)) | \
      (EDIT & ~VOL & (dV <= wb + 12))          # 현무암 혀·자갈 섞임 가장자리(05-0A3 ① 섞임 구역)
# ---------------- 검사(설계 단계) → 되돌림 ----------------
PH = phys_lut(NN + ['_']*8)
def phys(t): return PH[t].astype(np.int32)
msk = land & ~path & ZM
rbd = rbdb
REFS = {'해안·물가': dW, '지역경계': ndi.distance_transform_edt(~rbd)}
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
    out = np.zeros(c.shape, bool); n_ = 0
    for k in [k for k in np.unique(c[m]) if k not in (0, 1)]:
        lab, n = ndi.label((c == k) & m, structure=np.ones((3, 3)))
        if n == 0: continue
        sz = np.bincount(lab.ravel()); objs = ndi.find_objects(lab)
        for j in np.nonzero(sz >= 60)[0]:
            if j == 0: continue
            s = objs[j-1]; b = lab[s] == j
            e_ = (b[:, 1:] != b[:, :-1]).sum()+(b[1:, :] != b[:-1, :]).sum()
            if 2*sz[j]/max(e_, 1) >= 4 or max(s[0].stop-s[0].start, s[1].stop-s[1].start) < 40: continue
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
flatopen = (slope15 < 0.3) & (cdS <= 0.12)
def dots_mask(t, m):
    o = np.zeros(t.shape, bool)
    for k in np.unique(t[m]):
        if k == GRASS: continue
        lab, n = ndi.label((t == k) & m)
        if n == 0: continue
        sz = np.bincount(lab.ravel()); sm = sz < 10; sm[0] = False
        o |= (sm[lab] & ~stone_base) if k == STONE else sm[lab]       # 화산 돌 바탕의 돌은 주재질
    return o
for it in range(8):
    ph_a = phys(top); chg = (ph_a != ph_b) & msk
    bad = np.zeros((HH, WW), bool)
    newc = chg & (ph_a != 1)
    dm = dots_mask(top, EDIT & flatopen & land) & EDIT; bad |= dm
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
    KS = sorted(set(np.unique(ph_b[msk]).tolist()) | set(np.unique(ph_a[msk]).tolist()))
    la_ = mixlabel(ph_b, msk, KS); chg_d = ndi.binary_dilation(ph_b != ph_a, iterations=1)
    lb_ = np.where(chg_d, mixlabel(ph_a, msk, KS), la_)
    hc, hm = MS.concentric(la_, lb_, msk, REFS, masks=True)
    concbad = (ndi.binary_dilation(hm, iterations=6) & (ph_a != ph_b) & EDIT) if hc else np.zeros((HH, WW), bool)
    concbad &= ~reset          # 청소 칸을 옛 재질로 되살리면 경계가 바깥으로 옮겨 가며 같은 띠가 다시 생김(1차 실행에서 확인) → 새 재질만 되돌림
    bad |= concbad
    CHK.append(dict(반복=it, 점섞임=int(dm.sum()), 곧은경계=[n0, n1], 곧은경계위치=[(l['x']+WX0, l['z']+WZ0, l['길이']) for l in lst][:6], 도형=nbl, 등고선띠=nbd,
                    동심띠=[(h['기준'], h['거리'], h['길이'], h['x']+WX0, h['z']+WZ0) for h in hc][:10], 되돌림=int(bad.sum())))
    log('검사', CHK[-1])
    if not bad.any(): break
    # 되돌림: 새 재질은 그 자리 바탕(화산 돌 / 그 밖 잔디)으로. 청소로 바뀐 칸 때문에 걸린 곳(2회째부터)은 원래 재질로
    basev = np.where(stone_base, STONE, GRASS)
    nb_ = bad & (top != basev) & (top != GI); top[nb_] = basev[nb_]
    od_ = dm & covok_g & (top == GI) & (GI != basev); top[od_] = basev[od_]; reset |= od_
    if it >= 1:
        rb_ = bad & ~dm & (top == basev) & reset & ~od_; top[rb_] = GI[rb_]; reset &= ~rb_
NUMG = dict(검사=CHK)
# ---------------- 3 지표 식물 ----------------
SOILN = [GRASS, NI['podzol'], NI['coarse_dirt'], NI['moss_block'], NI.get('rooted_dirt', -9), NI['mud']]
soil_after = np.isin(top, SOILN)
stony = np.isin(top, [NI[m] for m in ('stone', 'andesite', 'tuff', 'gravel', 'cobblestone', 'basalt', 'blackstone', 'smooth_basalt')])
can_plant = EDIT & soil_after & (CV == AIRI) & (slope < 0.6) & ~trunk
COVN = ['', 'air']; CI = {'': 0, 'air': 1}
def cid(n):
    if n not in CI: CI[n] = len(COVN); COVN.append(n)
    return CI[n]
newcov = np.zeros((HH, WW), np.int16)
newcov[(top != GI) & stony & PLANTN[CV] & EDIT] = 1
present = [i for i in range(len(GK)) if (grpb[ZM] == i).any()]
Wg = []
for i in present:
    m_ = (grpb == i).astype(np.float32)
    w_ = (0.6*ndi.gaussian_filter(m_, 6.0) + 0.4*ndi.gaussian_filter(m_, 20.0))*np.exp(0.35*noise((HH, WW), 12.0, rng))
    Wg.append(w_.astype(np.float32))
Wg = np.stack(Wg); Wg /= np.maximum(Wg.sum(0), 1e-6)
ug = ndtr(0.7*noise((HH, WW), 3.0, rng) + 0.5*rng.standard_normal((HH, WW)).astype(np.float32)).astype(np.float32)
gsel = np.array(present)[np.minimum((np.cumsum(Wg, 0) < ug[None]).sum(0), len(present)-1)].astype(np.int8)
del Wg, ug
uu = rng.random((HH, WW), dtype=np.float32); uu2 = rng.random((HH, WW), dtype=np.float32)
Nl = noise((HH, WW), 5.0, rng)
p_lit = np.clip((broadS - 0.12)*2.6, 0, 0.93)*np.clip(0.8 + 0.25*Nl, 0.4, 1.1)*FADE
p_lit = p_lit*np.where(gsel == GKI['D'], 0.7, 1.0)
lit = can_plant & ~np.isin(gsel, [GKI['C'], GKI['Y']]) & (uu < p_lit)
seg = np.clip((broadS*5 + 1.2*N16 + 1).astype(int), 1, 4)
for s_ in range(1, 5): newcov[lit & (seg == s_)] = cid(f'leaf_litter#{s_}')
mcz = can_plant & (newcov == 0) & (((gsel == GKI['D']) & (ndense > 0.3) & (uu2 < 0.30*FADE)))
newcov[mcz] = cid('moss_carpet')
del Nl, p_lit
FLP = {'P': (0.20, 0.62, ['dandelion', 'poppy', 'oxeye_daisy', 'azure_bluet', 'cornflower', 'wildflowers']),
       'M': (0.30, 0.55, ['cornflower', 'allium', 'oxeye_daisy', 'dandelion', 'azure_bluet', 'poppy', 'wildflowers']),
       'F': (0.04, 0.42, ['lily_of_the_valley', 'dandelion', 'poppy']),
       'FF': (0.65, 0.75, ['allium', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'lily_of_the_valley', 'red_tulip', 'orange_tulip', 'white_tulip', 'pink_tulip', 'pink_petals']),
       'W': (0.10, 0.45, ['oxeye_daisy', 'cornflower', 'dandelion', 'azure_bluet'])}
PF = warp_noise((HH, WW), 14.0, 30.0, rng)
patch_lab = np.zeros((HH, WW), np.int32); patches = []
open_ = EDIT & land & ~trunk
for gk, (pa, pd, fl_) in FLP.items():
    gm = open_ & (grpb == GKI[gk]) & ((cd3 < 0.3) | (gk == 'FF'))
    if gm.sum() < 2000: continue
    thr_ = np.quantile(PF[gm], 1-pa*1.15)
    pm = ndi.binary_opening(gm & (PF > thr_), iterations=2)
    for rep_ in range(6):
        lab_, n_ = ndi.label(pm); sz_ = np.bincount(lab_.ravel()); dia = 2*np.sqrt(sz_/np.pi)
        big = np.nonzero((dia > 150) & (np.arange(len(sz_)) > 0))[0]
        if not len(big): break
        pm &= ~(np.isin(lab_, big) & (PF < thr_ + 0.12*(rep_+1)))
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
TGT = {'P': 0.60, 'M': 0.70, 'F': 0.55, 'D': 0.58, 'FF': 0.68, 'T': 0.48, 'C': 0.25, 'Y': 0.35, 'S': 0.45, 'V': 0.45, 'W': 0.52}
PAL = {'P': [('short_grass', .49), ('tall_grass', .41), ('fern', .05), ('bush', .05)],
       'M': [('short_grass', .44), ('tall_grass', .52), ('bush', .04)],
       'F': [('short_grass', .45), ('fern', .30), ('tall_grass', .10), ('bush', .08), ('large_fern', .07)],
       'D': [('fern', .40), ('large_fern', .15), ('short_grass', .25), ('bush', .20)],
       'FF': [('short_grass', .60), ('fern', .15), ('tall_grass', .15), ('bush', .10)],
       'T': [('fern', .42), ('large_fern', .18), ('short_grass', .25), ('sweet_berry_bush', .15)],
       'C': [('short_grass', .65), ('fern', .30), ('bush', .05)],
       'Y': [('short_dry_grass', .50), ('tall_dry_grass', .32), ('short_grass', .07), ('dead_bush', .06), ('bush', .05)],
       'S': [('short_grass', .35), ('fern', .35), ('bush', .15), ('large_fern', .10), ('firefly_bush', .05)],
       'V': [('short_grass', .34), ('short_dry_grass', .22), ('fern', .16), ('bush', .14), ('tall_dry_grass', .06), ('dead_bush', .04), ('tall_grass', .04)],
       'W': [('short_grass', .50), ('tall_grass', .20), ('fern', .12), ('bush', .10), ('short_dry_grass', .08)]}
mod = (np.clip(1 + 0.45*N128 + 0.3*N48 + 0.2*N16, 0.2, 1.9)*(1 + 0.3*wet)*(1 - 0.5*np.clip(slope, 0, 1))*FADE).astype(np.float32)
hasP0 = PLANTN[CV]
elig = EDIT & soil_after & ~trunk
vq = 0.65*noise((HH, WW), 5.0, rng) + 0.35*rng.standard_normal((HH, WW)).astype(np.float32); uq = ndtr(vq/np.sqrt(0.65**2+0.35**2)).astype(np.float32); del vq
gsc = {}
for gk, t in TGT.items():
    gi_ = GKI[gk]; gm = elig & (gsel == gi_) & (slope < 0.6)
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
for a, b in (('tall_grass', 'short_grass'), ('large_fern', 'fern'), ('sunflower', 'dandelion'), ('tall_dry_grass', 'short_dry_grass')):
    if a in CI and b in CI: newcov[(newcov == CI[a]) & blocked_up] = CI[b]
    elif a in CI: newcov[(newcov == CI[a]) & blocked_up] = cid(b)
# 녹인 눈 칸: 새 식물이 없으면 공기로(눈층 걷음)
newcov[melt & (newcov == 0)] = 1
log('식물', json.dumps(gsc, ensure_ascii=False))
# ---------------- 키 ----------------
KEYS = []; KI = {}
def key(s):
    if s not in KI: KI[s] = len(KEYS); KEYS.append(s)
    return KI[s]
force_nt = melt & isn(GI, ['grass_block', 'podzol', 'mycelium']) & (top == GI)        # 녹인 칸 잔디·회백토 snowy=false
chg_top = ((top != GI) | force_nt) & EDIT
NT = np.full((HH, WW), -1, np.int32); NC = NT.copy(); NU = NT.copy()
SKEY = {'grass_block': 'minecraft:grass_block[snowy=false]', 'podzol': 'minecraft:podzol[snowy=false]', 'mycelium': 'minecraft:mycelium[snowy=false]', 'basalt': 'minecraft:basalt[axis=y]'}
for t_ in np.unique(top[chg_top]):
    nm = NN[t_]
    NT[chg_top & (top == t_)] = key(SKEY.get(nm, 'minecraft:'+nm))
    if nm in ('grass_block', 'podzol', 'mycelium'): NT[chg_top & (top == t_) & snowcov] = key(f'minecraft:{nm}[snowy=true]')     # 눈층 아래
DOUBLE = {'tall_grass', 'large_fern', 'sunflower', 'lilac', 'peony', 'rose_bush', 'tall_dry_grass'}
DOUBLE.discard('tall_dry_grass')     # tall_dry_grass 는 한 칸 블록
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
assert not ((NT >= 0) & ~EDIT).any() and not ((NC >= 0) & ~EDIT).any() and not ((NT >= 0) & ~ALLOW).any()
assert not (((NT >= 0) | (NC >= 0)) & REGB1 & ~LEFT2).any()
assert not ((BIO >= 0) & REGB1c & ~ALc).any()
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
NUMG.update(바닥바뀐칸=int(chg_top.sum()), 청소칸=int(reset.sum()), 새바닥종류={NN[a]: int(b) for a, b in zip(v_, c_)},
            덮개바뀐칸=int((NC >= 0).sum()), 덮개종류={COVN[a].split('#')[0]: int(((newcov == a) & EDIT).sum()) for a in range(1, len(COVN))},
            세재질_전=three(GI, meas), 세재질_후=three(top, meas), 세재질_후_편집칸=three(top, meas & EDIT), 꽃밭=patches, 풀배율=gsc, 묶음칸=int(ZM.sum()), 편집가능칸=int(EDIT.sum()),
            회백토섞임구역=int(pod_area.sum()), 랜드마크잠금=LMLIST, 분화구=CRATER,
            층1=dict(바위=int((rockc & (top != GRASS)).sum()), 돌비탈섞음=int(remix.sum()), 능선=int(rid.sum()), 낙석=int(tal.sum()), 용암지대무리=int(lfm.sum())),
            눈=dict(녹임=int(melt.sum()), 녹일눈_잠금에남음=int((small_snow & ~EDIT).sum())), 남긴띠=dict(B2쪽=int(LEFT2.sum()), 편집칸=int((EDIT & LEFT2).sum())))
np.savez_compressed(ED/'05-0B2_설계.npz', NT=NT, NC=NC, NU=NU, BIO=BIO, ZM=ZM, EDIT=EDIT, LOCK=lock | softlock, TZ=TZ, MIX=MIX, PATCH=patch_lab, LMK=LMK,
                    GSEL=gsel, FIN=fin.astype(np.int16), CUR=cur.astype(np.int16), PODAREA=pod_area, ROCK=rockc, TALUS=tal, RIDGE=rid, ALLOW=ALLOW, LEFT2=LEFT2,
                    CRACK=crack, MELT=melt, KEEPB=keepB, LFM=lfm, RESET=reset)
(ED/'05-0B2_설계.json').write_text(json.dumps(dict(KEYS=KEYS, BIONAMES=BNL, 창=dict(x0=WX0, z0=WZ0, x1=WX1, z1=WZ1), 리전=RS, B2리전=RS2, B1남긴띠리전=RSB1, 바이옴=BIONUM, 지면=NUMG),
                                         ensure_ascii=False, indent=1, default=str), encoding='utf8')
np.savez_compressed(ED/'05-0B2_경계.npz', 창=np.array([WX0, WZ0, WX1, WZ1]), ZM=ZM, zf=zf.astype(np.float32), 남긴띠=ALLOW & ~ZM & land & REG2, 묶음리전=REG2,
                    바이옴칸=fin.astype(np.int16), 바이옴이름=np.array(BNL), 식물묶음=gsel, 시험구역=TZ)
log('끝', json.dumps({k: v for k, v in NUMG.items() if k not in ('꽃밭', '검사')}, ensure_ascii=False, default=str)[:3000])
