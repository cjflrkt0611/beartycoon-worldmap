"""05-0B4 바이옴·지면 전면 적용 설계 — B4 북동(툰드라·바람 + 북쪽 바다). 월드 쓰기 없음. B1·B2·B3(05-0B3_설계.py) 방식을 이어 씀.
출발점 = Editing/05-0B4_전판독(= 백업/05-0B4, 맵 전체 다시 읽음), 3차원 바이옴 Editing/05-0B4_3D바이옴_전. 시드 50074.
허용: B4 22리전(r.6.0, r.7.0–7.2, r.8.0–8.4, r.9.0–9.4, r.10.1–10.4, r.11.1–11.4, r.9.3 포함 — C 다리·다리·쉼터 블록 0)
      + B3 남긴띠 5리전(r.6.1–6.3, r.7.3, r.7.4)은 Editing/05-0B3_경계.npz 남긴띠 안만(B3 칠한 칸과 여유 0).
03-1 북부 설산(9차 범위 ch31 + 8): 블록 0, 눈 바이옴 칸 바이옴 0(03-1·03-2B1 결과 그대로), 그 밖 바이옴 칸은 날씨 규칙으로만 이어 칠함.
바이옴(공통 규칙 1):
  - 출발 = 05-0A 배정(툰드라 snowy_plains/snowy_taiga/snowy_slopes/frozen_peaks, 바람 고원 정상 meadow·저지대 forest, 동쪽 저지대 snowy_taiga 없앰), 끝난 묶음 칸은 지금 바이옴
  - 북쪽 바다: ocean·frozen_ocean·바다 위 눈 바이옴 → cold_ocean(깊은 곳 deep_cold_ocean). 남쪽 끝은 굽은 노이즈 선(Z≈1300–1700)
  - 눈 바닥(눈층·눈 블록·얼음, 수관 위 눈 포함) ↔ 눈 바이옴: 28×28 미만 눈 조각 녹임, 눈밭(σ24블록 눈 비율 0.45↑) 안 눈 없는 칸은 눈층을 덮어 툰드라로(편집 칸만),
    눈밭 밖 눈 없는 칸은 따뜻한 바이옴(비틀린 최근접)
  - 높이 따라 오는 눈 금지: 눈 바닥 없는 칸(3차원, 표면–Y319)에 기온 0.3 이하 바이옴 두지 않음
  - 곧은 경계(물가 해안선 제외)·28×28 미만 섬·동심 띠
지면(공통 규칙 2–6): B1–B3 규칙. 청소: 해안 나란한 띠, 수관 구멍 흙, 반점, 단색 판, 안산암 고리 → 잔디(지형 규칙만 다시 얹음)
잠금(공통 규칙 9): 물가 12 + 굽은 여유, 길 2, 구조물 6 + 묶음 상자 8, 진입로·동굴 16, 03-1 핵심층·9차 범위, 랜드마크(반지름 명시).
출력: Editing/05-0B4_설계.npz·json, Editing/05-0B4_경계.npz. 실행: python -I Source/05-0B4_설계.py"""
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
RSB4 = ['r.6.0'] + [f'r.7.{z}' for z in range(0, 3)] + [f'r.8.{z}' for z in range(0, 5)] + [f'r.9.{z}' for z in range(0, 5)] \
       + [f'r.10.{z}' for z in range(1, 5)] + [f'r.11.{z}' for z in range(1, 5)]
RSM = ['r.6.1', 'r.6.2', 'r.6.3', 'r.7.3', 'r.7.4']
RS = RSB4 + RSM
WX0, WZ0, WX1, WZ1 = 2992, 0, 6000, 2640        # 작업 창(B4 + B3 남긴띠 리전 + 이웃 여유 80)
HH, WW = WZ1-WZ0, WX1-WX0; HC, WC = HH//4, WW//4
sl = (slice(WZ0, WZ1), slice(WX0, WX1))
rng = np.random.default_rng(50074)
zz_, xx_ = np.mgrid[WZ0:WZ1, WX0:WX1].astype(np.int32)
def regmask(rs):
    m = np.zeros((HH, WW), bool)
    for r in rs:
        rx, rz = map(int, r.split('.')[1:3]); m[(xx_ >= rx*512) & (xx_ < rx*512+512) & (zz_ >= rz*512) & (zz_ < rz*512+512)] = True
    return m
REG4 = regmask(RSB4); REGM = regmask(RSM)
# B3 남긴띠·칠한 칸
LEFTB3 = np.zeros((HH, WW), bool); PAINTB3 = np.zeros((HH, WW), bool)
def paste(dst, src, win):
    x0, z0, x1, z1 = map(int, win)
    xa, za, xb, zb = max(x0, WX0), max(z0, WZ0), min(x1, WX1), min(z1, WZ1)
    if xa < xb and za < zb: dst[za-WZ0:zb-WZ0, xa-WX0:xb-WX0] |= src[za-z0:zb-z0, xa-x0:xb-x0]
E3 = np.load(ED/'05-0B3_경계.npz')
paste(LEFTB3, E3['남긴띠'], E3['창']); paste(PAINTB3, E3['ZM'], E3['창'])
B3REG = np.zeros((HH, WW), bool); paste(B3REG, E3['묶음리전'], E3['창'])
del E3
M4 = LEFTB3 & REGM & ~PAINTB3
S, names, bnames = load_read('05-0B4_전')
RM = region_map()[0][sl]
ALLOW = REG4 | M4
DONE = (B3REG & ~M4) | PAINTB3                # 끝난 묶음 칸(B3): 여유 없이 맞닿음
DONE &= ~ALLOW
# 03-1 북부 설산 9차 범위(블록 0, 눈 바이옴 칸 바이옴 0)
cur31 = np.load(ED/'03-1A_현황.npz')['ground']; d9 = np.load(ED/'03-1A_설계높이_9차.npy')
CH31 = np.zeros((HH, WW), bool); CH31[:2048, :] = (d9.astype(np.int32) != cur31.astype(np.int32))[:2048, WX0:WX1]
del cur31, d9
CH31 = ndi.binary_dilation(CH31, iterations=8)
log('마스크', dict(B4리전칸=int(REG4.sum()), B3남긴띠마스크=int(M4.sum()), 끝난B3칸=int(DONE.sum()), 허용=int(ALLOW.sum()), 설산9차_8=int((CH31 & ALLOW).sum())))
NN = list(names); NI = {n: i for i, n in enumerate(NN)}
def nid(n):
    if n not in NI: NI[n] = len(NN); NN.append(n)
    return NI[n]
g = S['g'][sl].astype(np.int32); GI = S['gid'][sl].astype(np.int32); CV0 = S['cov'][sl].astype(np.int32); FL = S['fl'][sl].astype(np.int32); FLV = S['flv'][sl]
TP = S['top'][sl].astype(np.int32); TI = S['tid'][sl].astype(np.int32); BIOR = S['bio'][sl].astype(np.int32)
del S
for n in ('grass_block', 'stone', 'andesite', 'tuff', 'gravel', 'cobblestone', 'coarse_dirt', 'podzol', 'moss_block', 'mud', 'air', 'snow', 'sand', 'dirt'): nid(n)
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
water = FL > g; land = (g > -64) & ~water
dW = ndi.distance_transform_edt(~water); nearw = dW <= 12
path = GI == NI.get('dirt_path', -1); dpath = ndi.distance_transform_edt(~path)
trunk = LOGN[CV0]
struct = EXCN[GI] | EXCN[CV0]; struct6 = ndi.distance_transform_edt(~struct) <= 6
core = np.load(ED/'03-2A_진단.npz')['core31'][sl]
E16 = wind_entry_lock(ED)[0][sl]
log('기본 장', dict(핵심층칸=int((core & ALLOW).sum()), 진입로16=int((E16 & ALLOW).sum()), 설산9차=int((CH31 & ALLOW).sum())))
# ---------------- 눈 ----------------
snowc = ((CV0 == NI['snow']) | isn(GI, ['snow_block', 'powder_snow'])) & land
slab_, nsl = ndi.label(snowc, structure=np.ones((3, 3))); ssz = np.bincount(slab_.ravel()); ssz[0] = 0
small_snow = (ssz < 784)[slab_] & snowc & (CV0 == NI['snow'])
icec = isn(GI, ['ice', 'packed_ice', 'blue_ice']) & land
topsnow = isn(TI, ['snow', 'snow_block', 'powder_snow']) & land & (TP > g)
# ---------------- 랜드마크 잠금(블록 잠금, 바이옴은 이어 칠함) ----------------
LMK = np.zeros((HH, WW), bool); LMLIST = {}
def circ(x, z, r, nm): m = np.hypot(xx_-x, zz_-z) <= r; LMLIST[nm] = int(m.sum()); return m
def box(xa, za, xb, zb, nm): m = (xx_ >= xa) & (xx_ <= xb) & (zz_ >= za) & (zz_ <= zb); LMLIST[nm] = int(m.sum()); return m
# 바람 정상 부지(04-1C SITES), W 위성 부지 48²(X4465–4513 Z1920–1968)를 덮는 반지름 40
for nm, (x, z) in (('사원', (5039, 1749)), ('광장', (5039, 1864)), ('서쪽 주거 부지', (4919, 1784)), ('동쪽 주거 부지', (5154, 1809)),
                   ('W 위성 부지', (4489, 1944)), ('SE 위성 부지', (5429, 2129))):
    LMK |= circ(x, z, 40, f'바람 정상 {nm}({x},{z}) 반지름 40')
# 폭포 동굴(04-1E) 입구·채광 구멍
for nm, (x, z, r) in (('동굴① 입구 M1', (4314, 1977, 16)), ('동굴① 정상 균열', (4420, 1958, 24)), ('동굴② 입구 M2', (5344, 2258, 16)), ('동굴② 운석 구멍', (5436, 2216, 16))):
    LMK |= circ(x, z, r, f'{nm}({x},{z}) 반지름 {r}')
LMK |= box(4687-4, 1932-4, 4725+4, 1938+4, 'C 다리 X4687–4725 Z1932–1938 + 4')
LMK |= box(4330-6, 540-6, 4520+6, 650+6, '툰드라 성채 X4330–4520 Z540–650 + 6')
# 06-3 고정 잠금: 툰드라 구조물(성채·얼음 조각 막대·다리)+6, 처마(동굴 입구·얼음 조각 아래 빈 곳)+8
L63 = np.load(ED/'06-3_고정잠금.npz')
for k, nm in (('STRUCT', '06-3 툰드라 구조물(성채·얼음 조각·돌벽돌 다리) + 6'), ('OHK', '06-3 처마(아래가 빈 지형: 동굴 입구·얼음 조각) + 8')):
    m_ = np.zeros((HH, WW), bool); paste(m_, L63[k], (3072, 0, 3072+L63[k].shape[1], L63[k].shape[0])); LMK |= m_; LMLIST[nm] = int(m_.sum())
del L63
# 구조물 묶음(다리 1–6·쉼터·폐허 포함) 상자 + 8
lab_s, nl_s = ndi.label(ndi.binary_dilation(struct, iterations=8))
for j, s_ in enumerate(ndi.find_objects(lab_s), 1):
    if s_ is None: continue
    zs, xs = s_
    if ((lab_s[s_] == j) & struct[s_]).sum() < 30: continue
    LMK |= box(xs.start+WX0-8, zs.start+WZ0-8, xs.stop+WX0+8, zs.stop+WZ0+8, f'구조물 묶음 X{xs.start+WX0}–{xs.stop+WX0} Z{zs.start+WZ0}–{zs.stop+WZ0} + 8')
fire = isn(CV0, ['campfire']) | isn(GI, ['hay_block'])
if fire.any(): m_ = ndi.distance_transform_edt(~fire) <= 8; LMK |= m_; LMLIST['모닥불·건초 + 8'] = int(m_.sum())
# 시험 구역(블록 잠금, 바이옴은 이어 칠함)
TZ = np.zeros((HH, WW), bool)
for tag in ('05-0A2', '05-0A3'):
    J_ = json.loads((ED/f'{tag}_지면설계.json').read_text(encoding='utf8')); Z_ = np.load(ED/f'{tag}_지면설계.npz')
    for k, zi in J_['구역'].items():
        if f'{k}|ZM' not in Z_.files: continue
        x0, z0 = zi['x0'], zi['z0']
        zm = Z_[f'{k}|ZM'] | (Z_[f'{k}|NT'] >= 0) | (Z_[f'{k}|NC'] >= 0)
        if f'{k}|EDIT' in Z_.files: zm |= Z_[f'{k}|EDIT']
        h, w = zm.shape; zz0, xx0 = z0-WZ0, x0-WX0
        za, zb = max(zz0, 0), min(zz0+h, HH); xa, xb = max(xx0, 0), min(xx0+w, WW)
        if za < zb and xa < xb:
            TZ[za:zb, xa:xb] |= zm[za-zz0:zb-zz0, xa-xx0:xb-xx0]; LMLIST[f'시험구역 {tag} {k}(창 안)'] = int(zm[za-zz0:zb-zz0, xa-xx0:xb-xx0].sum())
# ---------------- 묶음 마스크(끝난 묶음과 맞닿음, B4·B5·미지정 쪽 굽은 여유) ----------------
FORB = ~ALLOW & ~DONE
NW2 = noise((HH, WW), 18.0, rng)
dforb = ndi.distance_transform_edt(~FORB)
# 여유 폭 8–44블록 + 짧은 노이즈(B1·B2 식 6+12·exp 는 노이즈가 낮은 구간에서 6칸 바닥에 붙어 곧게 이어짐 — 1차 실행 X3568에서 확인)
zf = dforb - np.maximum(6, 8 + 36*ndtr(1.4*NW2) + 4*noise((HH, WW), 3.0, rng))
ZM = (zf > 0) & ALLOW
FADE = np.clip(zf/12, 0, 1).astype(np.float32)
hardlk = E16 | core | struct6 | LMK | CH31
lock = ~land | nearw | (dpath <= 2) | hardlk | trunk | ~ALLOW | TZ
Nm1 = noise((HH, WW), 7.0, rng); Nm2 = noise((HH, WW), 9.0, rng)
softlock = (dW <= 12 + 32*ndtr(1.3*Nm1)) | (ndi.distance_transform_edt(~hardlk) <= 4*np.exp(0.6*Nm2))
EDIT = ZM & ~lock & ~softlock
melt = small_snow & EDIT
log('잠금', dict(묶음칸=int(ZM.sum()), 편집가능=int(EDIT.sum()), 시험구역=int(TZ.sum()), 녹일눈=int(melt.sum()), 녹일눈_잠금에남음=int((small_snow & ~EDIT & ZM).sum())))
# ---------------- 지형·수관 장 ----------------
gf = g.astype(np.float32); gf[~land] = np.where(water, FL, gf)[~land].astype(np.float32)
gs = ndi.gaussian_filter(gf, 1.5); a_, b_ = np.gradient(gs); slope15 = np.hypot(a_, b_)
a_, b_ = np.gradient(ndi.gaussian_filter(gf, 3.0)); slope = np.hypot(a_, b_)
curv = gf - ndi.gaussian_filter(gf, 4.0)
del a_, b_, gs
N16 = noise((HH, WW), 4.0, rng); N16b = noise((HH, WW), 4.0, rng); N48 = noise((HH, WW), 12.0, rng); N128 = noise((HH, WW), 32.0, rng)
ridge = (curv + 0.4*N16 > 1.3) & (slope > 0.25) & (slope < 1.0)
canopy = LEAFN[TI] & (TP > g+2); dense = DENSEN[TI] & (TP > g+2); conif = CONIFN[TI] & (TP > g+2)
cd3 = ndi.gaussian_filter(canopy.astype(np.float32), 3.0)
ndense = ndi.gaussian_filter(dense.astype(np.float32), 3.0)
broadS = ndi.gaussian_filter((canopy & ~conif).astype(np.float32), 4.0)
cdS = ndi.gaussian_filter(canopy.astype(np.float32), 7.0)
def flow_acc(h):
    hh, ww = h.shape; n = h.size
    hp = np.pad(h, 1, mode='edge'); idx = np.arange(n, dtype=np.int64).reshape(h.shape); ip = np.pad(idx, 1, mode='edge')
    best = np.full(h.shape, -1, np.int64); bestv = h.copy()
    for dz in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dz == 0 and dx == 0: continue
            nb = hp[1+dz:1+dz+hh, 1+dx:1+dx+ww]; ni = ip[1+dz:1+dz+hh, 1+dx:1+dx+ww]
            m = nb < bestv - 1e-6; bestv = np.where(m, nb, bestv); best = np.where(m, ni, best)
    del hp, ip, idx, bestv
    order = np.argsort(-h.ravel(), kind='stable'); bf = best.ravel(); del best
    acc = np.ones(n, np.float64)
    # 높은 곳부터 아래로 누적(순서 의존 → 파이썬 반복, 배열 원소 접근)
    accl = acc.tolist(); bfl = bf.tolist()
    for i in order.tolist():
        j = bfl[i]
        if j >= 0: accl[j] += accl[i]
    return np.array(accl, np.float32).reshape(h.shape)
acc = flow_acc(ndi.gaussian_filter(gf, 2.0))
wet = ndi.gaussian_filter(np.clip((np.log1p(acc)-2.5)/3.0, 0, 1)*(slope < 0.35), 1.5).astype(np.float32)
del acc
log('지형 장')
# ---------------- 바이옴 ----------------
BZ = np.load(ED/'05-0A_바이옴설계.npz'); BNL = list(BZ['names'])
def bix(n):
    if n not in BNL: BNL.append(n)
    return BNL.index(n)
bmap = np.array([bix(n.split(':')[-1]) for n in bnames], np.int32)
cur = bmap[BIOR[2::4, 2::4]]
T = BZ['new'][WZ0//4:WZ1//4, WX0//4:WX1//4].astype(np.int32).copy()
DONEc = DONE[2::4, 2::4]; T[DONEc] = cur[DONEc]
RMc = RM[2::4, 2::4]
ALc = ALLOW[2::4, 2::4].copy()                 # 가운데 칸 기준(B3도 가운데 칸으로 칠함 → B3 칠한 칸과 4칸 칸 단위로 빈틈 없이 맞댐)
ZMc = ZM[2::4, 2::4] & ALc
zfc = zf[2::4, 2::4]
landc = land.reshape(HC, 4, WC, 4).mean((1, 3)) > 0.3
WATB = {'ocean', 'deep_ocean', 'cold_ocean', 'deep_cold_ocean', 'lukewarm_ocean', 'warm_ocean', 'frozen_ocean', 'deep_frozen_ocean', 'river', 'frozen_river', 'beach', 'stony_shore', 'snowy_beach'}
WATI = [bix(n) for n in WATB]
SNOWBN = ('snowy_plains', 'snowy_taiga', 'snowy_slopes', 'frozen_peaks', 'jagged_peaks', 'grove', 'ice_spikes', 'frozen_river', 'frozen_ocean', 'deep_frozen_ocean', 'snowy_beach')
SNOWBI = [bix(n) for n in SNOWBN]
C31c = CH31[2::4, 2::4]
BIOFIX = C31c & np.isin(cur, SNOWBI)          # 03-1 설산 9차 범위의 눈 바이옴 칸: 03-1·03-2B1 결과 그대로
keepb = np.isin(cur, WATI)
CH = ZMc & ~keepb & ~BIOFIX
T[~CH & ~DONEc] = cur[~CH & ~DONEc]        # 바꿀 수 없는 칸은 지금 그대로(05-0A 설계가 여유 띠에 남긴 값 무시)
def cnoise(sig): a = ndi.gaussian_filter(rng.standard_normal((HC, WC)), sig); return (a/(a.std()+1e-9)).astype(np.float32)
def cwarp(sig, amp):
    base = cnoise(sig); wx = cnoise(sig*1.4)*amp; wz = cnoise(sig*1.4)*amp
    zz, xx = np.mgrid[0:HC, 0:WC].astype(np.float32)
    return ndi.map_coordinates(base, [np.clip(zz+wz, 0, HC-1), np.clip(xx+wx, 0, WC-1)], order=1, mode='nearest')
B = {n: bix(n) for n in ('forest', 'meadow', 'plains', 'sunflower_plains', 'cherry_grove', 'windswept_hills', 'taiga', 'snowy_taiga', 'snowy_plains', 'swamp', 'desert', 'savanna',
                        'beach', 'stony_peaks', 'frozen_peaks', 'snowy_slopes', 'grove', 'cold_ocean', 'deep_cold_ocean', 'ocean', 'deep_ocean', 'stony_shore')}
TWIX = [bix(n) for n in TWI6]
def coldlist(): return [i for i, n in enumerate(BNL) if (lambda b: b is not None and b['기온'] <= 0.3 and bool(b['강수']))(BINFO.get(n))]
BIONUM = {}
m_ = (T == B['cherry_grove']) & (cur != B['cherry_grove']); T[m_] = B['meadow']; BIONUM['cherry_새로_안넣음칸'] = int((m_ & CH).sum())
# 1) 북쪽 바다: 큰 바다와 이어진 물 칸(4칸 칸 물 70%↑) 중 북쪽(굽은 선 Z≈1300–1700 위) → cold_ocean / deep_cold_ocean
labw_, nw__ = ndi.label(water); szw_ = np.bincount(labw_.ravel()); szw_[0] = 0
ocean_b = np.isin(labw_, np.nonzero(szw_ > 200000)[0])
del labw_
oceanc = ocean_b.reshape(HC, 4, WC, 4).mean((1, 3)) > 0.7
oceanh = ocean_b.reshape(HC, 4, WC, 4).mean((1, 3)) > 0.5          # 바다 물이 반 넘는 칸(해안 얕은 물·얼음 위 눈 바이옴 포함)
depthc = (np.where(water, FL - g, 0)).reshape(HC, 4, WC, 4).max((1, 3))
zcc = zz_[2::4, 2::4]
northc = zcc < 1500 + 160*cwarp(30.0, 40.0) + 30*cwarp(8.0, 10.0)
FORBc = ~ALc & ~DONEc
dforbc = ndi.distance_transform_edt(~FORBc)
seaish = np.isin(cur, [bix(n) for n in ('ocean', 'deep_ocean', 'frozen_ocean', 'deep_frozen_ocean', 'cold_ocean', 'deep_cold_ocean')]) | (oceanh & ~np.isin(cur, [bix(n) for n in ('river', 'frozen_river', 'beach', 'stony_shore', 'snowy_beach')]))
SEAc = ALc & ~DONEc & seaish & northc & (dforbc > np.maximum(2, 8 + 4*cwarp(12.0, 16.0) + 2.5*cwarp(2.5, 3.0) + 1.2*cnoise(1.0)))
SEAV = np.full((HC, WC), B['cold_ocean'], np.int32)            # 깊은 곳도 cold_ocean(깊이 경계가 해안과 나란한 띠가 되어서 하나로)
BIONUM['북쪽바다'] = dict(칸=int(SEAc.sum()), 전=dict(zip(*[[BNL[a] for a in np.unique(cur[SEAc])], [int((cur[SEAc] == a).sum()) for a in np.unique(cur[SEAc])]])),
                      깊은칸=int((SEAc & (depthc >= 30)).sum()))
log('북쪽 바다', BIONUM['북쪽바다'])
CH &= ~SEAc; T[SEAc] = cur[SEAc]
# 2) 눈 바닥: 곧은 눈 경계 굽히기(녹임) → 눈 칸 = 눈 바이옴
snow_left = snowc & ~melt
MELTB = np.zeros((HH, WW), bool)          # 눈 블록 바닥을 잔디로 녹인 칸
FROZ = (icec | topsnow)                      # 얼음 바닥·수관 위 눈도 눈 바닥으로 셈(날씨 판정)
def snowcells(sl_): return (sl_ | FROZ).reshape(HC, 4, WC, 4).any((1, 3))
SNOWB = []
SNOWABLE = ['grass_block', 'dirt', 'coarse_dirt', 'podzol', 'rooted_dirt', 'mycelium', 'stone', 'andesite', 'diorite', 'granite', 'tuff', 'calcite', 'gravel', 'cobblestone',
            'moss_block', 'sand', 'snow_block', 'deepslate']
sky0 = (TP <= g + 2) & ~LEAFN[TI]
EDGEADD = np.zeros((HH, WW), bool)          # 곧은 눈 경계를 굽히려고 새로 덮는 눈층
uS = ndtr(0.8*noise((HH, WW), 3.0, rng) + 0.6*rng.standard_normal((HH, WW)).astype(np.float32)).astype(np.float32)
for it in range(6):
    sc = snowcells(snow_left)
    n0, l0, k0 = K.biome_lines(sc.astype(np.int32), ALc & landc, 16, 0); n1, l1, k1 = K.biome_lines(sc.astype(np.int32), ALc & landc, 32, 1)
    kk = k0 | k1
    SNOWB.append(dict(반복=it, 정확16=n0, 칸32=n1, 위치=[(l['x']*4+WX0, l['z']*4+WZ0, l['x1']*4+WX0, l['z1']*4+WZ0) for l in (l0+l1)][:6]))
    if not kk.any(): break
    kb = np.repeat(np.repeat(ndi.binary_dilation(kk, iterations=1), 4, 0), 4, 1)
    dline = ndi.distance_transform_edt(~kb)
    # 곧은 눈 경계를 물결 모양 새 경계로: 눈 쪽(+)/맨땅 쪽(−) 부호 거리와 굽은 오프셋(±약 24블록)을 비교해 눈을 녹이고(눈 쪽) 덮는다(맨땅 쪽). 편집 칸만
    side = ndi.gaussian_filter((snow_left | FROZ).astype(np.float32), 3.0) > 0.5
    sd = np.where(side, dline, -dline)
    off = 16*noise((HH, WW), 9.0, rng) + 6*noise((HH, WW), 3.0, rng)
    band = dline <= 48
    target = sd > off
    mm = band & ~target & snow_left & ((CV0 == NI['snow']) | isn(GI, ['snow_block', 'powder_snow'])) & EDIT
    aa = band & target & ~snow_left & ~FROZ & EDIT & ((CV0 == AIRI) | isn(CV0, ['short_grass', 'fern', 'short_dry_grass', 'bush'])) & sky0 & ~trunk & isn(GI, SNOWABLE) & land
    MELTB |= mm & isn(GI, ['snow_block', 'powder_snow']) & (CV0 != NI['snow'])
    if not (mm.any() or aa.any()): break
    melt |= mm; snow_left &= ~mm; EDGEADD |= aa; snow_left |= aa
    slab2, _ = ndi.label(snow_left, structure=np.ones((3, 3))); ssz2 = np.bincount(slab2.ravel()); ssz2[0] = 0
    sm2 = (ssz2 < 784)[slab2] & snow_left & EDIT & ((CV0 == NI['snow']) | EDGEADD); melt |= sm2 & ~EDGEADD; EDGEADD &= ~sm2; snow_left &= ~sm2
BIONUM['눈경계굽힘'] = SNOWB
log('눈경계', SNOWB)
snowc2 = snow_left
slab2, _ = ndi.label(snowc2, structure=np.ones((3, 3))); ssz2 = np.bincount(slab2.ravel()); ssz2[0] = 0
sm2 = (ssz2 < 784)[slab2] & snowc2 & EDIT & ((CV0 == NI['snow']) | EDGEADD); melt |= sm2 & ~EDGEADD; EDGEADD &= ~sm2; snow_left &= ~sm2
snowcell = snowcells(snow_left)
# 2b) 툰드라 눈밭 안 눈 없는 칸(σ24블록 눈 비율 0.45↑, 또는 눈 칸에 둘러싸인 49칸 미만 구멍): 편집 칸 윗면에 눈층 → 툰드라
SNOWABLE = ['grass_block', 'dirt', 'coarse_dirt', 'podzol', 'rooted_dirt', 'mycelium', 'stone', 'andesite', 'diorite', 'granite', 'tuff', 'calcite', 'gravel', 'cobblestone',
            'moss_block', 'sand', 'snow_block', 'deepslate']
sfrac = ndi.gaussian_filter((snowcell & landc).astype(np.float32), 6.0)/np.maximum(ndi.gaussian_filter(landc.astype(np.float32), 6.0), 1e-3)     # 땅 칸만으로(해안 띠도 눈밭으로)
labn, _ = ndi.label(~snowcell & landc); szn_ = np.bincount(labn.ravel()); szn_[0] = 0
encl = (szn_ < 49)[labn] & ~snowcell & landc & ndi.binary_dilation(snowcell, iterations=2)
DOMc = ((sfrac >= 0.45) | encl) & landc & CH & ~snowcell
sky = (TP <= g + 2) & ~LEAFN[TI]
def smooth_px(c, thr=0.5):        # 4칸 칸 마스크 → 블록 단위 매끈한 마스크(4칸 격자 무늬 없음)
    f = ndi.zoom(c.astype(np.float32), 4, order=1)[:HH, :WW]
    m = ndi.gaussian_filter(f, 2.0) + 0.12*noise((HH, WW), 3.0, rng) > thr
    m &= np.repeat(np.repeat(ndi.binary_dilation(c, iterations=1), 4, 0), 4, 1)      # 칸 둘레 1칸 밖으로는 안 번짐(외딴 눈 조각 없음)
    lab, n = ndi.label(m); sz = np.bincount(lab.ravel()); sz[0] = 0
    return m & (sz >= 48)[lab]
DOMpx = smooth_px(DOMc)
ADDSNOW = EDGEADD | DOMpx & EDIT & ((CV0 == AIRI) | isn(CV0, ['short_grass', 'tall_grass', 'fern', 'large_fern', 'short_dry_grass', 'tall_dry_grass', 'dead_bush', 'bush'])) & sky & ~trunk & isn(GI, SNOWABLE) & land
snowcell = snowcell | ADDSNOW.reshape(HC, 4, WC, 4).any((1, 3))
DOMK = ((ndi.gaussian_filter((snowcell & landc).astype(np.float32), 6.0)/np.maximum(ndi.gaussian_filter(landc.astype(np.float32), 6.0), 1e-3) >= 0.45) | encl) & landc & ~snowcell     # 눈밭 안 눈 없는 잠금 칸(길·물가 12·구조물): 눈 바이옴 유지
sf_ = ndi.gaussian_filter((snowcell & landc).astype(np.float32), 6.0)/np.maximum(ndi.gaussian_filter(landc.astype(np.float32), 6.0), 1e-3)
WLKc = (dW <= 12 + 32*ndtr(1.3*Nm1)).reshape(HC, 4, WC, 4).any((1, 3)) & ~EDIT.reshape(HC, 4, WC, 4).any((1, 3))
DOMK |= landc & ~snowcell & WLKc & (sf_ >= 0.2)       # 눈밭 해안·물가 잠금 띠: 눈 바이옴 유지(해안 나란한 따뜻한 띠를 만들지 않음)
snowok = snowcell | DOMK
BIONUM['툰드라눈층'] = dict(눈밭안눈없는칸4=int(DOMc.sum()), 눈층블록=int(ADDSNOW.sum()), 덮은칸4=int((DOMc & ADDSNOW.reshape(HC, 4, WC, 4).any((1, 3))).sum()))
log('툰드라 눈층', BIONUM['툰드라눈층'])
conifc = ndi.gaussian_filter(conif.astype(np.float32), 6.0)[2::4, 2::4]
gmx = g.reshape(HC, 4, WC, 4).max((1, 3))
def snowy_for(m):
    return np.where(conifc > 0.12, B['snowy_taiga'], B['snowy_plains'])
WL = weather_lut(BNL)
need_snow = snowok & CH & (WL[T, np.clip(gmx+1, -64, 320)+64] != 2)
keep_t = np.isin(T, [B['frozen_peaks'], B['snowy_slopes'], B['grove']]) | (RMc == 4)
T[need_snow & ~keep_t] = snowy_for(need_snow)[need_snow & ~keep_t]
T[need_snow & keep_t & (WL[T, np.clip(gmx+1, -64, 320)+64] != 2)] = B['snowy_plains']
BIONUM['눈'] = dict(눈칸=int(snowc.sum()), 얼음·수관눈=int(FROZ.sum()), 녹임=int(melt.sum()), 남은눈=int(snow_left.sum()), 눈칸4=int((snowcell & CH).sum()), 눈바이옴으로=int(need_snow.sum()))
# 3) 높이 따라 오는 눈 금지: 눈 바닥 없는 칸의 추운 바이옴 → 가까운 따뜻한 바이옴(비틀린 최근접)
D3 = np.load(ED/'05-0B4_3D바이옴_전.npz'); cold3 = D3['cold'][WZ0//4:WZ1//4, WX0//4:WX1//4]
def warm_fill(T, fixm):
    if not fixm.any(): return 0
    CL = coldlist()
    src = ~np.isin(T, CL) & landc & ~np.isin(T, WATI) & ~fixm
    if not src.any(): return 0
    _, (iz, ix) = ndi.distance_transform_edt(~src, return_indices=True)
    wz = cwarp(5.0, 6.0)*5; wx = cwarp(5.0, 6.0)*5
    zz, xx = np.mgrid[0:HC, 0:WC]
    z2 = np.clip(np.round(zz + wz), 0, HC-1).astype(int); x2 = np.clip(np.round(xx + wx), 0, WC-1).astype(int)
    v = T[iz[z2, x2], ix[z2, x2]]
    v = np.where(np.isin(v, CL), T[iz, ix], v)
    T[fixm] = v[fixm]; return int(fixm.sum())
def cold_fix(T, M):
    CL = coldlist()
    fixm = np.isin(T, CL) & ~snowok & M & landc
    return warm_fill(T, fixm)
BIONUM['추운바이옴_3D전'] = dict(묶음칸중=int((cold3 & CH & ~snowcell).sum()), 눈칸=int((cold3 & CH & snowcell).sum()))
BIONUM['높이눈고침'] = cold_fix(T, CH)
log('눈·높이눈', BIONUM['눈'], BIONUM['추운바이옴_3D전'], BIONUM['높이눈고침'])
# 4) 곧은 경계 굽히기(기존 다각형 변 포함, 물 바이옴과 맞닿은 해안선은 뺌) + 05-0B1b 짧은 곧은 경계 3곳 + 섬 정리
CHB = CH.copy()
CHX = ALc & ~keepb & (zfc > 0) & (ndi.distance_transform_edt(ALc) > 2) & ~BIOFIX & ~SEAc
MARGX = ALc & ~keepb & landc & ~BIOFIX & ~SEAc          # 여유 띠 안 작은 섬도 둘레 바이옴으로(바이옴만)
def fin_of(T): return np.where(CHB, T, cur)
watc = np.isin(cur, WATI) | ~landc
OLDW = ndi.binary_dilation(watc, iterations=2)
SNOWBI = None
def islands_fix(T, it=30):
    """28×28 미만(49칸) 섬 정리. 섬마다 둘레 8칸만 잘라 계산(전체 지도 팽창 반복 없음)."""
    nfix = 0; CL = coldlist()
    snowk = [B['snowy_taiga'], B['snowy_plains'], B['snowy_slopes'], B['frozen_peaks'], B['grove']]
    for _ in range(it):
        fin = fin_of(T); n_ = 0
        for k in np.unique(fin[ALc]):
            lab, nl = ndi.label(fin == k)
            if nl == 0: continue
            sz = np.bincount(lab.ravel()); objs = ndi.find_objects(lab)
            for j in np.nonzero(sz < 49)[0]:
                if j == 0: continue
                s0 = objs[j-1]
                if s0[0].start == 0 or s0[1].start == 0 or s0[0].stop == HC or s0[1].stop == WC: continue
                s = (slice(max(s0[0].start-8, 0), min(s0[0].stop+8, HC)), slice(max(s0[1].start-8, 0), min(s0[1].stop+8, WC)))
                cm = lab[s] == j
                chb = CHB[s]
                if not (chb & ndi.binary_dilation(cm)).any(): continue
                if snowok[s][cm].any() and k in snowk: continue
                ring = ndi.binary_dilation(cm) & ~cm; vals = fin[s][ring]
                vals = vals[~np.isin(vals, WATI)] if (~np.isin(vals, WATI)).any() else vals
                if not snowok[s][cm].any(): vals = vals[~np.isin(vals, CL)] if (~np.isin(vals, CL)).any() else vals
                if not len(vals): continue
                Ts = T[s]
                if not chb[cm].all():
                    if (CHX[s] | MARGX[s])[cm].all():
                        chb[cm] = True; Ts[cm] = np.bincount(vals).argmax(); n_ += 1; continue
                    rr = ndi.binary_dilation(cm, iterations=6) & ~cm & chb & (Ts != cur[s]) & ~(np.isin(cur[s], CL) & ~snowok[s])    # 추운 옛 바이옴으로는 되돌리지 않음
                    if rr.any(): Ts[rr] = cur[s][rr]; n_ += 1
                    continue
                Ts[cm] = np.bincount(vals).argmax(); n_ += 1
        nfix += n_
        if n_ == 0: break
    return nfix
def smooth_assign(band, amp=0.35, sig=2.5, warp=False):
    fin = fin_of(T); ks = np.unique(fin[band])
    if len(ks) < 2: return
    F = np.stack([ndi.gaussian_filter((fin == k).astype(np.float32), sig) + amp*(cwarp(2.5, 3.0) if warp else cnoise(3.0)) for k in ks])
    T[band] = ks[np.argmax(F, 0)][band]
    # 눈 칸은 눈 바이옴, 눈 없는 칸은 추운 바이옴 금지
    m2 = snowok & band & (WL[T, np.clip(gmx+1, -64, 320)+64] != 2); T[m2] = snowy_for(m2)[m2]
def bend(maxit):
  BEND = []; prev = None; nst = 0
  for it in range(maxit):
    fin = fin_of(T)
    n0, l0, k0 = K.biome_lines(fin, ALc, 16, 0)
    n1, l1, k1 = K.biome_lines(fin, ALc, 32, 1)
    kk = (k0 | k1) & ndi.binary_dilation(CHB | CHX, iterations=2) & ~OLDW
    BEND.append(dict(반복=it, 정확16=n0, 칸32=n1, 고칠수있는것=int(kk.sum())))
    if not kk.any(): break
    stuck = prev == (n0, n1, int(kk.sum())); prev = (n0, n1, int(kk.sum()))
    nst = nst + 1 if stuck else 0
    if nst > 3: break
    band = ndi.binary_dilation(kk, iterations=5) & (CHB | CHX)
    T[band & ~CHB] = cur[band & ~CHB]; np.logical_or(CHB, band, out=CHB)
    smooth_assign(band, amp=0.35 + 0.2*nst, warp=nst > 0)        # 같은 선이 남으면 더 센 비틀린 노이즈로(큰 단일 바이옴 사이 선은 약한 노이즈로 안 굽음)
    islands_fix(T)
  return BEND
BIONUM['섬정리_0'] = islands_fix(T); log('섬정리', BIONUM['섬정리_0'])
BIONUM['곧은경계굽힘'] = bend(10); log('굽힘', BIONUM['곧은경계굽힘'])
# 5) 바이옴 동심 띠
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
    smooth_assign(band, amp=0.5)
    islands_fix(T)
BIONUM['동심띠고침'] = CONC; log('동심띠', CONC)
BIONUM['섬정리'] = islands_fix(T)
BIONUM['높이눈고침_2'] = cold_fix(T, CHB)
BIONUM['곧은경계굽힘_2'] = bend(6)
BIONUM['높이눈고침_3'] = cold_fix(T, CHB)
BIONUM['섬정리_2'] = islands_fix(T)
for rep in range(4):
    nc_ = cold_fix(T, CHB); ni_ = islands_fix(T)
    BIONUM[f'마무리_{rep}'] = dict(높이눈=nc_, 섬=ni_)
    if nc_ == 0 and ni_ == 0: break
# 작은 눈 바이옴 섬(눈 칸 묶음이 4칸 칸 49개 미만): 편집 칸 눈층을 녹여 둘레 바이옴으로(8차 검수 새 섬 323 중 눈 바이옴 약 190)
SNI = {}
for rep in range(3):
    lab_sn, nsn = ndi.label(snowcell & ALc); szn = np.bincount(lab_sn.ravel()); szn[0] = 0
    small_sc = (szn < 49)[lab_sn] & snowcell & CHB
    smb = np.repeat(np.repeat(small_sc, 4, 0), 4, 1) & snow_left & EDIT & (CV0 == NI['snow'])
    if not smb.any(): break
    melt |= smb; snow_left &= ~smb
    snowcell = snowcells(snow_left) | ADDSNOW.reshape(HC, 4, WC, 4).any((1, 3)); snowok = snowcell | DOMK
    nc_ = cold_fix(T, CHB); ni_ = islands_fix(T)
    SNI[rep] = dict(녹인블록=int(smb.sum()), 높이눈=nc_, 섬=ni_)
BIONUM['작은눈섬_녹임'] = SNI
# 눈밭 안 작은 구멍(눈 바닥 없는 4칸 칸이 눈 바이옴으로 둘러싸임): 편집 칸 흙 위에 눈층을 덮어 둘레 눈밭과 이음
CL = coldlist()
gap = np.isin(T, CL) & ~snowcell & ~DOMK & CHB & landc
labg, ngp = ndi.label(gap); szg = np.bincount(labg.ravel()); szg[0] = 0
ringsnow = ndi.binary_dilation(snowcell, iterations=2)
gap &= (szg < 49)[labg] & ringsnow
gapb = smooth_px(gap)
ADDSNOW = ADDSNOW | gapb & EDIT & (CV0 == AIRI) & isn(GI, ['grass_block', 'podzol', 'dirt', 'coarse_dirt', 'stone', 'gravel']) & ~trunk
snowcell |= ADDSNOW.reshape(HC, 4, WC, 4).any((1, 3)); snowok = snowcell | DOMK
BIONUM['눈구멍_눈층덮음'] = dict(칸4=int(gap.sum()), 블록=int(ADDSNOW.sum()))
# 남은 곧은 경계 끊기: 선 둘레 띠(±7칸)를 두 바이옴 중 하나로, 부호 거리 + 굽은 오프셋으로 다시 나눔(날씨: 눈 없는 칸 추운 바이옴 금지, 눈 칸은 눈 오는 쪽)
NZ1 = cwarp(3.0, 4.0); NZ2 = cnoise(1.2)
def break_lines(T, maxit=5):
    rec = []
    for it in range(maxit):
        fin = fin_of(T)
        n0, l0, k0 = K.biome_lines(fin, ALc, 16, 0); n1, l1, k1 = K.biome_lines(fin, ALc, 32, 1)
        kk = (k0 | k1) & ~OLDW & ~BIOFIX & ~DONEc
        rec.append(dict(반복=it, 정확16=n0, 칸32=n1, 고칠칸=int(kk.sum())))
        if not kk.any(): break
        CL = coldlist(); WLn = weather_lut(BNL)
        lab, nl = ndi.label(ndi.binary_dilation(kk, iterations=1))
        for j, s0 in enumerate(ndi.find_objects(lab), 1):
            if s0 is None: continue
            s = (slice(max(s0[0].start-10, 0), min(s0[0].stop+10, HC)), slice(max(s0[1].start-10, 0), min(s0[1].stop+10, WC)))
            line = lab[s] == j
            f = fin[s]
            vals, cnts = np.unique(f[ndi.binary_dilation(line, iterations=2)], return_counts=True)
            if len(vals) < 2: continue
            a, b = vals[np.argsort(-cnts)[:2]]
            band = ndi.binary_dilation(line, iterations=7) & (CHB | CHX)[s] & landc[s] & ~BIOFIX[s] & ~SEAc[s] & ~DONEc[s] & np.isin(f, [a, b])
            if band.sum() < 8: continue
            da = ndi.distance_transform_edt(f != a); db = ndi.distance_transform_edt(f != b)
            newv = np.where(da - db > 2.6*NZ1[s] + 1.2*NZ2[s], b, a)
            yy = np.clip(gmx[s]+1, -64, 320)+64
            def okv(v): return np.where(snowok[s], WLn[v, yy] == 2, ~np.isin(v, CL))
            ok_n = okv(newv); alt = np.where(newv == a, b, a); ok_a = okv(alt)
            newv = np.where(~ok_n & ok_a, alt, newv)
            m = band & okv(newv)
            Ts = T[s]; Ts[m] = newv[m]; T[s] = Ts
            cb = CHB[s]; cb |= m; CHB[s] = cb
        islands_fix(T, it=3)
    return rec
BIONUM['곧은경계끊기'] = break_lines(T)
log('곧은경계끊기', BIONUM['곧은경계끊기'])
MARGF = ALc & ~ZMc & ~BIOFIX & landc & ~DONEc & ~SEAc & ~CHB
fm_ = np.isin(T, coldlist()) & ~snowok & MARGF
BIONUM['여유띠_높이눈고침'] = warm_fill(T, fm_); np.logical_or(CHB, fm_, out=CHB)
for rep_ in range(3):
    nc_ = cold_fix(T, CHB); ni_ = islands_fix(T)
    if nc_ == 0 and ni_ == 0: break
hc_, _ = MS.concentric(blk4(cur), blk4(fin_of(T)), land, REFB, masks=True); BIONUM['동심띠_최종'] = [(h['기준'], h['거리'], h['길이'], h['x']+WX0, h['z']+WZ0) for h in hc_]
fin = fin_of(T)
# 높이 눈: 3차원 추운 칸(눈 바닥 없음) 중 바이옴이 그대로인 칸도 다시 씀(기둥 전체를 따뜻한 바이옴으로)
CL = coldlist()
m2_ = snowcell & CHB & landc & (WL[T, np.clip(gmx+1, -64, 320)+64] == 1); T[m2_] = snowy_for(m2_)[m2_]; BIONUM['마지막_눈칸비고침'] = int(m2_.sum()); fin = fin_of(T)
rewrite = cold3 & CHB & ~snowok & ~np.isin(fin, CL) & (fin == cur)
T[SEAc] = SEAV[SEAc]; np.logical_or(CHB, SEAc, out=CHB); CHB &= ~BIOFIX; fin = fin_of(T)
CAVEY = np.load(ED/'05-0B4_동굴발자국.npz')['CAVEY'][sl]
CAVEc = (CAVEY < 999).reshape(HC, 4, WC, 4).any((1, 3))
rewrite |= CAVEc & ALc & ~BIOFIX & landc          # 폭포 동굴 발자국: 동굴 안도 지표 바이옴과 같게(적용에서 동굴 바닥부터 칠함)
np.logical_or(CHB, CAVEc & ALc & ~BIOFIX & landc, out=CHB)
BALc = ALc & ~BIOFIX
CHF = np.zeros_like(ALc)
BIO = np.where(CHB & ((fin != cur) | rewrite) & BALc, fin, -1).astype(np.int32)
BIONUM['3D추운칸_다시씀'] = int(rewrite.sum()); BIONUM['동굴발자국칸4'] = int((CAVEc & ALc).sum())
n0, l0, _ = K.biome_lines(fin, ALc, 16, 0); n1, l1, _ = K.biome_lines(fin, ALc, 32, 1)
BIONUM['최종_곧은경계'] = dict(정확16=n0, 칸32=n1, 목록=[dict(l, x=l['x']*4+WX0, z=l['z']*4+WZ0, x1=l['x1']*4+WX0, z1=l['z1']*4+WZ0) for l in (l0+l1)][:16])
BIONUM['최종_섬'] = [dict(b, 바이옴=BNL[b['바이옴']], x=b['x']+WX0, z=b['z']+WZ0) for b in K.biome_islands(fin, ALc)][:16]
BIONUM['바꿀칸'] = int((BIO >= 0).sum()); BIONUM['바다칸'] = int(((BIO >= 0) & SEAc).sum())
WL = weather_lut(BNL); snw = WL[fin, np.clip(gmx+1, -64, 320)+64]
BIONUM['날씨불일치_후'] = dict(눈바닥인데비=int((snowcell & landc & (snw == 1) & ALc).sum()), 눈바닥없는데눈=int((~snowcell & landc & (snw == 2) & ALc).sum()),
                         그중_눈밭안잠금칸=int((DOMK & landc & (snw == 2) & ALc).sum()), 그중_설산031=int((~snowcell & landc & (snw == 2) & BIOFIX).sum()),
                         눈바닥없는데추운바이옴_묶음칸=int((~snowcell & landc & np.isin(fin, CL) & CHB).sum()),
                         눈바닥없는데추운바이옴_여유띠=int((~snowcell & landc & np.isin(fin, CL) & ALc & ~CHB).sum()))
def comp(arr, m):
    v, c = np.unique(arr[m], return_counts=True); s = c.sum()
    return {BNL[a]: round(100*b/s, 1) for a, b in sorted(zip(v, c), key=lambda q: -q[1]) if b/s > 0.003}
BIONUM['구성'] = {RNAME.get(k, str(k)): dict(전=comp(cur, (RMc == k) & ALc & landc), 후=comp(fin, (RMc == k) & ALc & landc)) for k in (4, 5, 0, 102, 103, 105, 108, 111, 3)
                 if ((RMc == k) & ALc & landc).sum() > 50}
log('바이옴', json.dumps({k: v for k, v in BIONUM.items() if k not in ('구성', '최종_섬', '최종_곧은경계')}, ensure_ascii=False)[:3000])
log('바이옴 곧은경계', BIONUM['최종_곧은경계']['정확16'], BIONUM['최종_곧은경계']['칸32'], '섬', len(BIONUM['최종_섬']), BIONUM['날씨불일치_후'])
finb = np.repeat(np.repeat(fin, 4, 0), 4, 1)
GROUP = dict(MS.GROUP)
GK = ['P', 'M', 'F', 'D', 'FF', 'T', 'C', 'Y', 'S']; GKI = {k: i for i, k in enumerate(GK)}
glut = np.array([GKI[GROUP.get(n, 'P')] for n in BNL], np.int32)
grpb = glut[finb]
PODB = {'dark_forest', 'pale_garden', 'taiga', 'snowy_taiga', 'old_growth_spruce_taiga', 'old_growth_pine_taiga', 'grove'}
podb = np.isin(finb, [bix(n) for n in PODB])
del D3
# ---------------- 0 청소 ----------------
covok = (CV0 == AIRI) | PLANTN[CV0] | melt
snowcov = (CV0 == NI['snow']) & ~melt
covok_g = covok | snowcov
RESET_OUT = ['dirt', 'coarse_dirt', 'podzol', 'rooted_dirt', 'moss_block', 'andesite', 'gravel', 'sand', 'red_sand', 'mud', 'clay', 'diorite', 'granite']
sandy = isn(GI, ['sand', 'red_sand'])
sandfrac = ndi.gaussian_filter(sandy.astype(np.float32), 8.0)
dryb = np.isin(finb, [B['desert'], B['savanna'], B['beach'], bix('badlands'), bix('wooded_badlands'), bix('eroded_badlands')])
keep_s = sandy & (dryb | (sandfrac > 0.35))           # 사막·해변·악지 모래와 모래가 주재질인 곳은 그대로
keep_m = isn(GI, ['mud']) & (finb == B['swamp'])     # 늪 진흙(늪 바이옴 안 예외)
reset = EDIT & covok_g & isn(GI, RESET_OUT) & ~keep_s & ~keep_m
top = GI.copy()
top[reset] = GRASS
top[MELTB & EDIT] = GRASS                  # 곧은 눈 경계를 굽히려고 녹인 눈 블록 바닥
log('청소', dict(칸=int(reset.sum()), 모래그대로=int((EDIT & keep_s).sum()), 늪진흙그대로=int((EDIT & keep_m).sum())))
# ---------------- 1 지형 재질 ----------------
u1 = ndtr(0.5*noise((HH, WW), 1.2, rng) + 0.9*rng.standard_normal((HH, WW))).astype(np.float32)
u2 = ndtr(0.5*noise((HH, WW), 1.2, rng) + 0.9*rng.standard_normal((HH, WW))).astype(np.float32)
u3 = ndtr(0.8*noise((HH, WW), 1.6, rng) + 0.6*rng.standard_normal((HH, WW))).astype(np.float32)
soilable = EDIT & covok & np.isin(top, [GRASS, NI['podzol'], NI['moss_block'], NI['coarse_dirt']])
noflower = ~FLOWERN[CV0]
p_rock = np.clip((slope - 0.5)/0.3, 0, 1)
rockc = soilable & noflower & (slope >= 0.5) & (slope15 >= 0.3) & (u2 < p_rock)
remix = EDIT & covok & noflower & (top == STONE) & (slope >= 0.6)
rockc |= remix
mats = ['stone', 'andesite', 'tuff', 'gravel']
Fm = np.stack([0.7*noise((HH, WW), 2.0, rng) + 0.5*noise((HH, WW), 6.0, rng) for _ in mats])
W_ = np.array([.35, .30, .15, .20], np.float32)[:, None, None]
rk = np.argmax(Fm + 1.6*np.log(W_), 0).astype(np.int8); del Fm
rock_id = np.array([NI[m] for m in mats], np.int32)[rk]; del rk
rock_id = np.where((rock_id == NI['andesite']) & (slope < 0.6), STONE, rock_id)
rock_id = np.where((rock_id == NI['gravel']) & (slope15 > 1.2), STONE, rock_id)
top[rockc] = rock_id[rockc]; del rock_id
rid = soilable & ~rockc & ridge & (slope15 >= 0.3) & noflower & (u3 < 0.25)
top[rid] = np.where(N16b[rid] > 0.7, NI['gravel'], NI['coarse_dirt'])
cliff = slope15 >= 1.2
tal = np.zeros((HH, WW), bool)
if cliff.any():
    hmax = ndi.maximum_filter(gf, size=13)
    dcl, (iz, ix) = ndi.distance_transform_edt(~cliff, return_indices=True); drop = hmax[iz, ix] - gf; del iz, ix, hmax
    tl = np.clip(drop*0.5, 0, 9)*(0.75 + 0.25*N16)
    talable = soilable & ~rockc
    tal = talable & noflower & (dcl > 0) & (dcl <= tl) & (drop >= 3) & (slope < 1.0) & (u1 < 0.85*(1 - dcl/np.maximum(tl, 1)))
    tm = np.where(dcl < 0.35*tl + 0.8*N16b, NI['cobblestone'], np.where(dcl < 0.7*tl, NI['gravel'], NI['coarse_dirt']))
    top[tal] = tm[tal]; del dcl, drop, tm, tl
Npth = noise((HH, WW), 8.0, rng); Npth2 = noise((HH, WW), 3.0, rng)
wpath = 2 + 5*np.exp(0.6*Npth + 0.6*Npth2); del Npth, Npth2
cl_ = ndtr(1.6*noise((HH, WW), 2.5, rng)).astype(np.float32)
p_path = np.clip(0.6*(1 - (dpath - 2)/wpath), 0, 0.6)
pathco = soilable & ~rockc & ~rid & noflower & np.isin(GI, [NI['coarse_dirt'], NI['dirt']]) & (dpath > 2) & (dpath <= 2 + wpath) & (cl_ < p_path)
top[pathco] = NI['coarse_dirt']; del cl_, p_path
log('층1', dict(길둘레=int(pathco.sum()), 바위=int(rockc.sum()), 돌비탈섞음=int(remix.sum()), 능선=int(rid.sum()), 낙석=int(tal.sum())))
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
del podF, p_moss, p_pod, Dw
log('숲 바닥', dict(회백토섞임구역=int(pod_area.sum()), 회백토=int(sel_pod.sum()), 이끼=int(sel_moss.sum())))
MIX = pod_area | (EDIT & ridge) | (EDIT & tal) | (EDIT & (slope >= 0.45)) | (EDIT & (dpath > 2) & (dpath <= 2 + wpath))
# ---------------- 검사(설계 단계) → 되돌림 ----------------
PH = phys_lut(NN + ['_']*8)
def phys(t): return PH[t].astype(np.int32)
msk = land & ~path & ZM
REFS = {'해안·물가': dW, '지역경계': ndi.distance_transform_edt(~rbdb)}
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
        o |= sm[lab]
    return o
for it in range(8):
    ph_a = phys(top); chg = (ph_a != ph_b) & msk
    bad = np.zeros((HH, WW), bool)
    newc = chg & (ph_a != 1)
    dm = dots_mask(top, EDIT & flatopen & land) & EDIT & ~keep_s & ~keep_m; bad |= dm
    for k in np.unique(ph_a[newc]):
        lab, nl = ndi.label((ph_a == k) & msk)
        sz = np.bincount(lab.ravel()); nn_ = np.bincount(lab.ravel(), weights=(newc & (ph_a == k)).ravel().astype(float), minlength=nl+1)
        mxk = np.bincount(lab.ravel(), weights=((ph_a == k) & MIX).ravel().astype(float), minlength=nl+1)
        badj = (nn_ > 0) & (mxk < 0.5*sz) & ((sz < 50) | ((sz < 600) & (nn_ > 0.7*sz))); badj[0] = False
        bad |= badj[lab] & EDIT
        del lab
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
    concbad &= ~reset
    bad |= concbad
    del la_, lb_
    CHK.append(dict(반복=it, 점섞임=int(dm.sum()), 곧은경계=[n0, n1], 곧은경계위치=[(l['x']+WX0, l['z']+WZ0, l['길이']) for l in lst][:6], 도형=nbl, 등고선띠=nbd,
                    동심띠=[(h['기준'], h['거리'], h['길이'], h['x']+WX0, h['z']+WZ0) for h in hc][:10], 되돌림=int(bad.sum())))
    log('검사', CHK[-1])
    if not bad.any(): break
    nb_ = bad & (top != GRASS) & (top != GI); top[nb_] = GRASS
    od_ = dm & covok_g & (top == GI) & (GI != GRASS); top[od_] = GRASS; reset |= od_
    if it >= 1:
        rb_ = bad & ~dm & (top == GRASS) & reset & ~od_; top[rb_] = GI[rb_]; reset &= ~rb_
NUMG = dict(검사=CHK)
# ---------------- 3 지표 식물 ----------------
SOILN = [GRASS, NI['podzol'], NI['coarse_dirt'], NI['moss_block'], NI.get('rooted_dirt', -9), NI['mud']]
soil_after = np.isin(top, SOILN)
stony = np.isin(top, [NI[m] for m in ('stone', 'andesite', 'tuff', 'gravel', 'cobblestone')])
CV = np.where(melt, AIRI, CV0)
can_plant = EDIT & soil_after & (CV == AIRI) & (slope < 0.6) & ~trunk & ~ADDSNOW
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
del Nl, p_lit, seg
FLP = {'P': (0.20, 0.62, ['dandelion', 'poppy', 'oxeye_daisy', 'azure_bluet', 'cornflower', 'wildflowers']),
       'M': (0.30, 0.55, ['cornflower', 'allium', 'oxeye_daisy', 'dandelion', 'azure_bluet', 'poppy', 'wildflowers']),
       'F': (0.04, 0.42, ['lily_of_the_valley', 'dandelion', 'poppy']),
       'FF': (0.65, 0.75, ['allium', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'lily_of_the_valley', 'red_tulip', 'orange_tulip', 'white_tulip', 'pink_tulip', 'pink_petals'])}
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
    del lab_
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
elig = EDIT & soil_after & ~trunk & ~ADDSNOW
vq = 0.65*noise((HH, WW), 5.0, rng) + 0.35*rng.standard_normal((HH, WW)).astype(np.float32); uq = ndtr(vq/np.sqrt(0.65**2+0.35**2)).astype(np.float32); del vq
gscl = {}
for gk, t in TGT.items():
    gi_ = GKI[gk]; gm = elig & (gsel == gi_) & (slope < 0.6)
    if gm.sum() < 300: continue
    have = int((gm & ((hasP0 & (newcov != 1)) | (newcov > 1))).sum())
    need = t*gm.sum() - have
    pc = can_plant & (newcov == 0) & (gsel == gi_)
    s = solve_scale(mod[pc], need)
    gscl[gk] = dict(칸=int(gm.sum()), 있던것=have, 필요=int(need), 심을수있는칸=int(pc.sum()), 배율=round(s, 3))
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
newcov[melt & (newcov == 0)] = 1
newcov[ADDSNOW] = cid('snow')            # 눈밭 구멍 눈층
snowcov = snowcov | ADDSNOW
log('식물', json.dumps(gscl, ensure_ascii=False))
# ---------------- 키 ----------------
KEYS = []; KI = {}
def key(s):
    if s not in KI: KI[s] = len(KEYS); KEYS.append(s)
    return KI[s]
force_nt = melt & isn(GI, ['grass_block', 'podzol', 'mycelium']) & (top == GI)
force_sn = ADDSNOW & isn(top, ['grass_block', 'podzol'])
chg_top = ((top != GI) | force_nt | force_sn) & EDIT
NT = np.full((HH, WW), -1, np.int32); NC = NT.copy(); NU = NT.copy()
SKEY = {'grass_block': 'minecraft:grass_block[snowy=false]', 'podzol': 'minecraft:podzol[snowy=false]', 'mycelium': 'minecraft:mycelium[snowy=false]'}
for t_ in np.unique(top[chg_top]):
    nm = NN[t_]
    NT[chg_top & (top == t_)] = key(SKEY.get(nm, 'minecraft:'+nm))
    if nm in ('grass_block', 'podzol', 'mycelium'): NT[chg_top & (top == t_) & snowcov] = key(f'minecraft:{nm}[snowy=true]')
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
assert not ((NT >= 0) & ~EDIT).any() and not ((NC >= 0) & ~EDIT).any() and not ((NT >= 0) & ~ALLOW).any()
assert not (((NT >= 0) | (NC >= 0)) & (CH31 | core | DONE)).any()
assert not ((BIO >= 0) & ~BALc).any()
assert not ((BIO >= 0) & (BIOFIX | DONEc)).any()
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
            세재질_전=three(GI, meas), 세재질_후=three(top, meas), 세재질_후_편집칸=three(top, meas & EDIT), 꽃밭=patches, 풀배율=gscl, 묶음칸=int(ZM.sum()), 편집가능칸=int(EDIT.sum()),
            회백토섞임구역=int(pod_area.sum()), 랜드마크잠금=LMLIST,
            층1=dict(바위=int((rockc & (top != GRASS)).sum()), 돌비탈섞음=int(remix.sum()), 능선=int(rid.sum()), 낙석=int(tal.sum())),
            눈=dict(녹임=int(melt.sum()), 녹일눈_잠금에남음=int((small_snow & ~EDIT & ZM).sum())), B3남긴띠=dict(칸=int(M4.sum()), 묶음칸=int((ZM & M4).sum()), 편집칸=int((EDIT & M4).sum())), 툰드라눈층=int(ADDSNOW.sum()))
np.savez_compressed(ED/'05-0B4_설계.npz', NT=NT, NC=NC, NU=NU, BIO=BIO, ZM=ZM, EDIT=EDIT, LOCK=lock | softlock, TZ=TZ, MIX=MIX, PATCH=patch_lab, LMK=LMK,
                    GSEL=gsel, FIN=fin.astype(np.int16), CUR=cur.astype(np.int16), PODAREA=pod_area, ROCK=rockc, TALUS=tal, RIDGE=rid, ALLOW=ALLOW, M4=M4, DONE=DONE, CH31=CH31, BIOFIX=BIOFIX, SEAc=SEAc, CAVEc=CAVEc, ADDSNOW=ADDSNOW,
                    MELT=melt, RESET=reset, CHF=CHF, BALc=BALc, CHB=CHB, SNOWCELL=snowcell, COLD3=cold3, DOMK=DOMK, MELTB=MELTB)
(ED/'05-0B4_설계.json').write_text(json.dumps(dict(KEYS=KEYS, BIONAMES=BNL, 창=dict(x0=WX0, z0=WZ0, x1=WX1, z1=WZ1), 리전=RS, B4리전=RSB4, 남긴띠리전=RSM, 바이옴=BIONUM, 지면=NUMG),
                                         ensure_ascii=False, indent=1, default=str), encoding='utf8')
np.savez_compressed(ED/'05-0B4_경계.npz', 창=np.array([WX0, WZ0, WX1, WZ1]), ZM=ZM, zf=zf.astype(np.float32), 남긴띠=ALLOW & ~ZM & land, 묶음리전=REG4 | M4,
                    바이옴칸=fin.astype(np.int16), 바이옴이름=np.array(BNL), 식물묶음=gsel, 시험구역=TZ)
log('끝', json.dumps({k: v for k, v in NUMG.items() if k not in ('꽃밭', '검사')}, ensure_ascii=False, default=str)[:3000])
