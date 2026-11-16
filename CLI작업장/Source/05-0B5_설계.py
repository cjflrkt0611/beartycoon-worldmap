"""05-0B5 바이옴·지면 전면 적용 설계 — B5 동남·섬(사막 + 네 섬 + 연결지대) + 앞 묶음 남긴띠 마무리. 월드 쓰기 없음. B4(05-0B4_설계.py) 방식을 이어 씀.
출발점 = Editing/05-0B5_전판독(= 백업/05-0B5), 3차원 바이옴 Editing/05-0B5_3D바이옴_전, 처마 Editing/05-0B5_처마. 시드 50075.
허용: B5 30리전 + 남긴띠 12리전(r.3.7–3.9, r.4.7, r.6.6, r.6.7, r.7.5, r.7.6, r.8.4, r.9.4, r.10.4, r.11.4)은 앞 묶음(B1·B1b·B3·B4) 경계 npz 의 칠한 칸(ZM) 밖만.
끝난 칸(앞 묶음이 칠한 칸·묶음 밖 바다 리전)은 지금 바이옴 그대로, 여유 없이 맞닿음. 마지막 묶음이라 칠하지 않은 육지(남긴띠) 0 이 목표.
바이옴(공통 규칙 1):
  - 출발 = 05-0A 배정(연결지대·접경), 사막은 분지 desert · 외벽+바깥 바닥 badlands · 잔디 가장자리 savanna
  - 섬은 실제 섬 자리로(지역 지도 21–23 번호가 실제와 어긋남): 버려진 plains · 아칼라 sparse_jungle · 멜레멜레 meadow · 포니 wooded_badlands, 해변 beach
  - 바다: 섬 둘레 같은 폭 warm_ocean 고리를 없애고 네 섬 무리 둘레 큰 굽은 덩어리 warm_ocean·lukewarm_ocean(묶음 밖 바다와는 굽은 여유)
  - 눈 바닥 없음 → 기온 0.3 이하 바이옴 0(3차원)
지면: B1–B4 규칙 + 사막 바깥 바닥(색 테라코타 → 단색, 자갈 타원 고리 → 굽은 테라코타 확장/잔디, 반점 청소, 팔레트 주재질 85%↑·보조 2가지),
      섬(포니 잔디 고원만 식물, 협곡·붉은 바위 그대로 / 멜레멜레 화원 그대로 / 아칼라 호숫가 식생 / 버려진 섬 마른 풀·이끼 낀 돌 무리, 덮개 낮게)
출력: Editing/05-0B5_설계.npz·json, Editing/05-0B5_경계.npz. 실행: python -I Source/05-0B5_설계.py"""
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
    r -= r.mean(); r /= r.std()+1e-9
    return r.astype(np.float32)
def solve_scale(mod, need, cap=0.95):
    if need <= 0 or mod.sum() == 0: return 0.0
    lo, hi = 0.0, 50.0
    for _ in range(50):
        s = (lo+hi)/2
        if np.clip(s*mod, 0, cap).sum() < need: lo = s
        else: hi = s
    return (lo+hi)/2
RSB5 = [f'r.8.{z}' for z in range(5, 9)] + [f'r.9.{z}' for z in range(5, 9)] + [f'r.10.{z}' for z in range(5, 9)] + [f'r.11.{z}' for z in range(5, 9)] \
       + [f'r.5.{z}' for z in range(8, 11)] + [f'r.6.{z}' for z in range(8, 11)] + [f'r.7.{z}' for z in range(7, 11)] + ['r.3.10'] + [f'r.4.{z}' for z in range(8, 11)]
RSM = ['r.3.7', 'r.3.8', 'r.3.9', 'r.4.7', 'r.6.6', 'r.6.7', 'r.7.5', 'r.7.6', 'r.8.4', 'r.9.4', 'r.10.4', 'r.11.4']
RS = RSB5 + RSM
WX0, WZ0, WX1, WZ1 = 1456, 1968, 6000, 6000
HH, WW = WZ1-WZ0, WX1-WX0; HC, WC = HH//4, WW//4
sl = (slice(WZ0, WZ1), slice(WX0, WX1))
rng = np.random.default_rng(50075)
zz_, xx_ = np.mgrid[WZ0:WZ1, WX0:WX1].astype(np.int32)
def regmask(rs):
    m = np.zeros((HH, WW), bool)
    for r in rs:
        rx, rz = map(int, r.split('.')[1:3])
        za, zb, xa, xb = max(rz*512, WZ0), min(rz*512+512, WZ1), max(rx*512, WX0), min(rx*512+512, WX1)
        if za < zb and xa < xb: m[za-WZ0:zb-WZ0, xa-WX0:xb-WX0] = True
    return m
REG5 = regmask(RSB5); REGM = regmask(RSM)
def paste(dst, src, win):
    x0, z0, x1, z1 = map(int, win)
    xa, za, xb, zb = max(x0, WX0), max(z0, WZ0), min(x0+src.shape[1], WX1), min(z0+src.shape[0], WZ1)
    if xa < xb and za < zb: dst[za-WZ0:zb-WZ0, xa-WX0:xb-WX0] |= src[za-z0:zb-z0, xa-x0:xb-x0]
PAINTED = np.zeros((HH, WW), bool); LEFTPREV = np.zeros((HH, WW), bool)
for f in ('05-0B1', '05-0B1b', '05-0B2', '05-0B3', '05-0B4'):
    E_ = np.load(ED/f'{f}_경계.npz'); paste(PAINTED, E_['ZM'], E_['창']); paste(LEFTPREV, E_['남긴띠'], E_['창']); del E_
M5 = REGM & ~PAINTED
S, names, bnames = load_read('05-0B5_전')
RM = region_map()[0][sl]
ALLOW = REG5 | M5
DONE = ~ALLOW                                 # 앞 묶음이 칠한 칸 + 묶음 밖 바다 리전: 여유 없이 맞닿음
log('마스크', dict(B5리전칸=int(REG5.sum()), 남긴띠마스크=int(M5.sum()), 앞묶음남긴띠중_남긴띠리전안=int((LEFTPREV & M5).sum()), 허용=int(ALLOW.sum())))
NN = list(names); NI = {n: i for i, n in enumerate(NN)}
def nid(n):
    if n not in NI: NI[n] = len(NN); NN.append(n)
    return NI[n]
g = S['g'][sl].astype(np.int32); GI = S['gid'][sl].astype(np.int32); CV0 = S['cov'][sl].astype(np.int32); FL = S['fl'][sl].astype(np.int32)
TP = S['top'][sl].astype(np.int32); TI = S['tid'][sl].astype(np.int32); BIOR = S['bio'][sl].astype(np.int32)
del S
for n in ('grass_block', 'stone', 'andesite', 'tuff', 'gravel', 'cobblestone', 'coarse_dirt', 'podzol', 'moss_block', 'mud', 'air', 'snow', 'sand', 'dirt', 'terracotta', 'red_sand', 'mossy_cobblestone'): nid(n)
def lut(fn):
    return np.array([bool(fn(n)) for n in NN] + [False]*8)
EXCN = lut(lambda n: any(k in n for k in ('planks', 'slab', 'stairs', 'bricks', 'wall', 'glass', 'concrete', 'polished', 'chiseled', 'cut_', 'smooth_stone', 'hay', 'crafting',
                                          'bone_block', 'fence', 'lantern', 'torch', 'door', 'carpet', 'wool', 'bed', 'barrel', 'chest', 'rail', 'sign', 'campfire', 'bell', 'mossy_cobblestone',
                                          'iron_bars', 'chain', 'sandstone', 'ladder', 'scaffolding')) and n != 'moss_carpet')
LOGN = lut(lambda n: '_log' in n or '_wood' in n or n in ('mushroom_stem', 'red_mushroom_block', 'brown_mushroom_block'))
LEAFN = lut(lambda n: 'leaves' in n)
DENSEN = lut(lambda n: 'leaves' in n and any(k in n for k in ('spruce', 'pine', 'dark_oak', 'pale_oak')))
CONIFN = lut(lambda n: 'leaves' in n and ('spruce' in n or 'pine' in n))
TERRAN = lut(lambda n: 'terracotta' in n and 'glazed' not in n)
CTERRAN = lut(lambda n: 'terracotta' in n and 'glazed' not in n and n != 'terracotta')
PLANTS = set(sum((list(v) for k, v in PLANT_GROUPS.items() if k not in ('눈층', '선인장')), []))
PLANTN = lut(lambda n: n in PLANTS)
FLOWERN = lut(lambda n: n in set(PLANT_GROUPS['꽃']) | {'wildflowers', 'pink_petals', 'sweet_berry_bush', 'bush', 'firefly_bush', 'dead_bush', 'short_dry_grass', 'tall_dry_grass', 'leaf_litter', 'moss_carpet'})
BIGFLN = lut(lambda n: n in ('sunflower', 'peony', 'rose_bush', 'lilac'))
def isn(arr, ns): return np.isin(arr, [NI[n] for n in ns if n in NI])
GRASS = NI['grass_block']; STONE = NI['stone']; AIRI = NI['air']; TERRA = NI['terracotta']
# ---------------- 기본 장 ----------------
water = FL > g; land = (g > -64) & ~water
dW = ndi.distance_transform_edt(~water); nearw = dW <= 12
path = GI == NI.get('dirt_path', -1); dpath = ndi.distance_transform_edt(~path)
trunk = LOGN[CV0]
struct = EXCN[GI] | EXCN[CV0]; struct6 = ndi.distance_transform_edt(~struct) <= 6
core = np.load(ED/'03-2A_진단.npz')['core31'][sl]
E16 = wind_entry_lock(ED)[0][sl]
OHK = np.load(ED/'05-0B5_처마.npz')['OHK'][sl]
CAVEY = np.load(ED/'05-0B4_동굴발자국.npz')['CAVEY'][sl]
log('기본 장', dict(핵심층칸=int((core & ALLOW).sum()), 진입로16=int((E16 & ALLOW).sum()), 처마=int((OHK & ALLOW).sum())))
# ---------------- 섬(06-2 무게중심으로 실제 섬 자리) ----------------
ISL = {'버려진 섬': (3077, 4438), '아칼라': (3718, 4432), '멜레멜레': (3823, 5066), '포니': (3118, 5087)}
isl_rm = np.isin(RM, [20, 21, 22, 23]) | ((zz_ > 4100) & (zz_ < 5450) & (xx_ > 2780) & (xx_ < 4150))
dist_c = np.stack([np.hypot(xx_-x, zz_-z) for x, z in ISL.values()])
ISLID = np.where(isl_rm & (dist_c.min(0) < 420), np.argmin(dist_c, 0), -1).astype(np.int8)
del dist_c
ISLAND = (ISLID >= 0) & land
IKEY = list(ISL)
def isl(nm): return (ISLID == IKEY.index(nm))
# ---------------- 사막 구역 ----------------
sandy = isn(GI, ['sand', 'red_sand'])
drm = RM == 7
d_drm = ndi.distance_transform_edt(~drm)
DZ = (d_drm <= 420) & ~ISLAND & ~isl_rm & (zz_ > 2440)        # 사막과 그 둘레(외벽 바깥 바닥·잔디 가장자리)
gf8 = ndi.gaussian_filter(g.astype(np.float32), 8.0)
a_, b_ = np.gradient(ndi.gaussian_filter(g.astype(np.float32), 1.5)); slope15 = np.hypot(a_, b_); del a_, b_
ters = ndi.gaussian_filter((TERRAN[GI] | isn(GI, ['red_sand', 'coarse_dirt'])).astype(np.float32), 6.0)
# 분지: 사막 지역 안 모래가 주재질인 낮은 땅(σ16 모래 0.5↑), 구멍 채움
sf16 = ndi.gaussian_filter(sandy.astype(np.float32), 16.0)
basin0 = drm & (sf16 > 0.5) & (gf8 < 100)
lab_, n_ = ndi.label(basin0); szb = np.bincount(lab_.ravel()); szb[0] = 0
BASIN = ndi.binary_fill_holes(lab_ == szb.argmax()) & land
del lab_
# 외벽: 사막 구역 안 높은 고리(지면 Y100↑, σ8) 또는 가파른 테라코타 면 — 블록 0(악지식 층상 테라코타 그대로)
WALL = DZ & land & ~BASIN & ((gf8 >= 100) | ((slope15 >= 0.6) & (ters > 0.3)))
WALL = ndi.binary_closing(WALL, iterations=3) & DZ & land & ~BASIN
dwall = ndi.distance_transform_edt(~WALL)
BASIN40 = ndi.binary_dilation(BASIN, iterations=40)
# 바깥 바닥 후보: 외벽 밖·분지 밖, 사막 구역, 완만
OUTZ = DZ & land & ~WALL & ~BASIN40 & (dwall <= 600)
apmat = TERRAN[GI] | isn(GI, ['red_sand', 'coarse_dirt', 'gravel'])
AP0 = ndi.gaussian_filter((TERRAN[GI] & OUTZ).astype(np.float32), 5.0) > 0.45          # 지금 단색·색 테라코타 바닥
AP0 = ndi.binary_opening(AP0, iterations=2) & OUTZ
sd_ap = ndi.distance_transform_edt(~AP0) - ndi.distance_transform_edt(AP0)
off_ap = np.clip(14 + 30*warp_noise((HH, WW), 30.0, 45.0, rng) + 8*noise((HH, WW), 6.0, rng), -14, 70)
cap_ap = 230 + 70*warp_noise((HH, WW), 40.0, 60.0, rng) + 15*noise((HH, WW), 8.0, rng)      # 외벽에서 끝 거리도 굽게(고정 260이면 외벽·지역경계와 나란한 띠)
APN = OUTZ & (sd_ap < off_ap) & (dwall <= cap_ap)               # 새 바깥 바닥(굽은 가장자리, 옛 자갈 고리 안으로 들쭉날쭉 퍼짐)
APN = ndi.binary_opening(APN, iterations=2)
lab_, n_ = ndi.label(APN); sza = np.bincount(lab_.ravel()); sza[0] = 0; APN &= (sza >= 600)[lab_]; del lab_
log('사막', dict(분지=int(BASIN.sum()), 외벽=int(WALL.sum()), 바깥후보=int(OUTZ.sum()), 옛테라코타바닥=int(AP0.sum()), 새바깥바닥=int(APN.sum())))
# ---------------- 랜드마크 잠금(블록 잠금, 바이옴은 이어 칠함) ----------------
LMK = np.zeros((HH, WW), bool); LMLIST = {}
def circ(x, z, r, nm): m = np.hypot(xx_-x, zz_-z) <= r; LMLIST[nm] = int(m.sum()); return m
def box(xa, za, xb, zb, nm): m = (xx_ >= xa) & (xx_ <= xb) & (zz_ >= za) & (zz_ <= zb); LMLIST[nm] = int(m.sum()); return m
# 바람(B4 남긴띠 리전 r.8.4–11.4 쪽): B4 와 같은 부지·동굴·다리 잠금
for nm, (x, z) in (('SE 위성 부지', (5429, 2129)), ('W 위성 부지', (4489, 1944))):
    LMK |= circ(x, z, 40, f'바람 정상 {nm}({x},{z}) 반지름 40')
for nm, (x, z, r) in (('동굴② 입구 M2', (5344, 2258, 16)), ('동굴② 운석 구멍', (5436, 2216, 16))):
    LMK |= circ(x, z, r, f'{nm}({x},{z}) 반지름 {r}')
LMK |= box(4687-4, 1932-4, 4725+4, 1938+4, 'C 다리 X4687–4725 Z1932–1938 + 4')
# 사막: 피라미드 2·화석 4는 구조물 묶음(사암·뼈 블록) 상자 + 8, 북서 진입로(모래 길·사암 문) 상자
LMK |= box(4837-12, 3362-12, 5102+12, 3634+12, '큰 피라미드 X4837–5102 Z3362–3634 + 12')
LMK |= box(5139-12, 3367-12, 5303+12, 3539+12, '작은 피라미드 X5139–5303 Z3367–3539 + 12')
for k, (xa, za, xb, zb) in enumerate(((5253, 3718, 5371, 3814), (5235, 3120, 5343, 3235), (4561, 3732, 4680, 3794), (4525, 3227, 4611, 3323)), 1):
    LMK |= box(xa-8, za-8, xb+8, zb+8, f'갈비뼈 화석 {k} X{xa}–{xb} Z{za}–{zb} + 8')
ent = (xx_ >= 4150) & (xx_ <= 4560) & (zz_ >= 2700) & (zz_ <= 3060) & (sandy | isn(GI, ['sandstone', 'cut_sandstone', 'smooth_sandstone']))
ent = ndi.binary_dilation(ent, iterations=4) & (xx_ >= 4146) & (xx_ <= 4564) & (zz_ >= 2696) & (zz_ <= 3064)
LMK |= ent; LMLIST['사막 북서 진입로(모래 길·사암, X4150–4560 Z2700–3060) + 4'] = int(ent.sum())
# 처마(아치·화석 갈비뼈 아래·다리): 땅이 걸친 열 + 8 — 침식 아치 2·포니 자연 아치
ohk8 = ndi.distance_transform_edt(~OHK) <= 8; LMK |= ohk8; LMLIST['처마 열(아치·갈비뼈·다리) + 8'] = int(ohk8.sum())
# 섬: 포니 남서 마을 부지(06-2) + 6, 멜레멜레 화원(모란·장미 덤불·라일락·해바라기) 구역
LMK |= box(2840-6, 5145-6, 2965+6, 5230+6, '포니 남서 마을 부지 X2840–2965 Z5145–5230 + 6')
bigfl = BIGFLN[CV0] & isl('멜레멜레')
GARDEN = ndi.binary_closing(ndi.binary_dilation(bigfl, iterations=4), iterations=6) & isl('멜레멜레')
GARDEN = ndi.binary_fill_holes(GARDEN)
LMK |= GARDEN; LMLIST['멜레멜레 화원(키 큰 꽃 4종 + 4, 닫힘)'] = int(GARDEN.sum())
# 구조물 묶음(다리·쉼터·폐허·부두) 상자 + 8
lab_s, nl_s = ndi.label(ndi.binary_dilation(struct, iterations=8))
for j, s_ in enumerate(ndi.find_objects(lab_s), 1):
    if s_ is None: continue
    zs, xs = s_
    if ((lab_s[s_] == j) & struct[s_]).sum() < 30: continue
    LMK |= box(xs.start+WX0-8, zs.start+WZ0-8, xs.stop+WX0+8, zs.stop+WZ0+8, f'구조물 묶음 X{xs.start+WX0}–{xs.stop+WX0} Z{zs.start+WZ0}–{zs.stop+WZ0} + 8')
del lab_s
fire = isn(CV0, ['campfire']) | isn(GI, ['hay_block'])
if fire.any(): m_ = ndi.distance_transform_edt(~fire) <= 8; LMK |= m_; LMLIST['모닥불·건초 + 8'] = int(m_.sum())
# 시험 구역: 05-0A3 ②사막바깥·④마른풀경계, 05-0A2 ④건조 는 공통 규칙 7(사바나 덮개 30–40%, ② 타원 팔레트)·청소 목록(타원 고리·④ 서쪽 반점) 때문에 다시 칠함. 나머지는 블록 잠금
TZ = np.zeros((HH, WW), bool); TZRE = np.zeros((HH, WW), bool)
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
            redo = (tag, k) in (('05-0A3', '②사막바깥'), ('05-0A3', '④마른풀경계'), ('05-0A2', '④건조'))
            (TZRE if redo else TZ)[za:zb, xa:xb] |= zm[za-zz0:zb-zz0, xa-xx0:xb-xx0]
            LMLIST[f'시험구역 {tag} {k}(창 안){" 다시 칠함" if redo else ""}'] = int(zm[za-zz0:zb-zz0, xa-xx0:xb-xx0].sum())
TZ &= ~TZRE
# ---------------- 묶음 마스크(끝난 칸과 여유 0) ----------------
ZM = ALLOW.copy()
zf = np.full((HH, WW), 1000.0, np.float32)
FADE = np.ones((HH, WW), np.float32)
hardlk = E16 | core | struct6 | LMK
Nm1 = noise((HH, WW), 7.0, rng); Nm2 = noise((HH, WW), 9.0, rng)
lakeA = np.zeros((HH, WW), bool)          # 아칼라 안쪽 호수(바다와 이어지지 않은 물)
labw_, _ = ndi.label(water); szw_ = np.bincount(labw_.ravel()); szw_[0] = 0
ocean_b = np.isin(labw_, np.nonzero(szw_ > 200000)[0])
lakeA = water & ~ocean_b & ndi.binary_dilation(isl('아칼라'), iterations=2)
del labw_
dLake = ndi.distance_transform_edt(~lakeA)
LAKESIDE = isl('아칼라') & land & (dLake >= 2) & (dLake <= 12) & (dW > 0)
wlock = np.where(ISLID >= 0, 12 + 12*ndtr(1.3*Nm1), 12 + 32*ndtr(1.3*Nm1))
lock = ~land | nearw | (dpath <= 2) | hardlk | trunk | ~ALLOW | TZ
softlock = (dW <= wlock) | (ndi.distance_transform_edt(~hardlk) <= 4*np.exp(0.6*Nm2))
EDIT = ZM & ~lock & ~softlock
PLANTONLY = LAKESIDE & ~(hardlk | trunk | (dpath <= 2) | TZ | (dW <= 1))    # 아칼라 호숫가: 덮개만(바닥 그대로)
log('잠금', dict(묶음칸=int(ZM.sum()), 편집가능=int(EDIT.sum()), 시험구역잠금=int(TZ.sum()), 시험구역다시칠함=int(TZRE.sum()), 아칼라호숫가덮개만=int((PLANTONLY & ~EDIT).sum())))
# ---------------- 지형·수관 장 ----------------
gf = g.astype(np.float32); gf[~land] = np.where(water, FL, gf)[~land].astype(np.float32)
a_, b_ = np.gradient(ndi.gaussian_filter(gf, 3.0)); slope = np.hypot(a_, b_)
curv = gf - ndi.gaussian_filter(gf, 4.0)
del a_, b_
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
    accl = [1.0]*n; bfl = bf.tolist()
    for i in order.tolist():
        j = bfl[i]
        if j >= 0: accl[j] += accl[i]
    return np.array(accl, np.float32).reshape(h.shape)
acc = flow_acc(ndi.gaussian_filter(gf, 2.0))
wet = ndi.gaussian_filter(np.clip((np.log1p(acc)-2.5)/3.0, 0, 1)*(slope < 0.35), 1.5).astype(np.float32)
del acc
log('지형 장')
# ---------------- 바이옴 ----------------
BZ = np.load(ED/'05-0A_바이옴설계.npz'); BNL = [str(n) for n in BZ['names']]
def bix(n):
    if n not in BNL: BNL.append(n)
    return BNL.index(n)
bmap = np.array([bix(n.split(':')[-1]) for n in bnames], np.int32)
cur = bmap[BIOR[2::4, 2::4]]
T = BZ['new'][WZ0//4:WZ1//4, WX0//4:WX1//4].astype(np.int32).copy()
del BZ
DONEc = DONE[2::4, 2::4]; T[DONEc] = cur[DONEc]
RMc = RM[2::4, 2::4]
ALc = ALLOW[2::4, 2::4].copy()
ZMc = ZM[2::4, 2::4] & ALc
landc = land.reshape(HC, 4, WC, 4).mean((1, 3)) > 0.3
def frac(m): return m.reshape(HC, 4, WC, 4).mean((1, 3))
WATB = {'ocean', 'deep_ocean', 'cold_ocean', 'deep_cold_ocean', 'lukewarm_ocean', 'deep_lukewarm_ocean', 'warm_ocean', 'frozen_ocean', 'deep_frozen_ocean', 'river', 'frozen_river',
        'beach', 'stony_shore', 'snowy_beach'}
WATI = [bix(n) for n in WATB]
SEAN = ('ocean', 'deep_ocean', 'lukewarm_ocean', 'deep_lukewarm_ocean', 'warm_ocean')
keepb = np.isin(cur, [bix(n) for n in ('river', 'stony_shore')]) | (np.isin(cur, WATI) & ~landc)    # 강·물 칸(바다는 아래에서 따로)
CH = ZMc.copy()
T[~CH & ~DONEc] = cur[~CH & ~DONEc]
def cnoise(sig): a = ndi.gaussian_filter(rng.standard_normal((HC, WC)), sig); return (a/(a.std()+1e-9)).astype(np.float32)
def cwarp(sig, amp):
    base = cnoise(sig); wx = cnoise(sig*1.4)*amp; wz = cnoise(sig*1.4)*amp
    zz, xx = np.mgrid[0:HC, 0:WC].astype(np.float32)
    r = ndi.map_coordinates(base, [np.clip(zz+wz, 0, HC-1), np.clip(xx+wx, 0, WC-1)], order=1, mode='nearest')
    return ((r - r.mean())/(r.std()+1e-9)).astype(np.float32)
B = {n: bix(n) for n in ('forest', 'meadow', 'plains', 'sunflower_plains', 'cherry_grove', 'windswept_hills', 'taiga', 'snowy_taiga', 'snowy_plains', 'swamp', 'desert', 'savanna',
                        'beach', 'stony_peaks', 'badlands', 'wooded_badlands', 'sparse_jungle', 'ocean', 'deep_ocean', 'warm_ocean', 'lukewarm_ocean', 'deep_lukewarm_ocean', 'river')}
def coldlist(): return [i for i, n in enumerate(BNL) if (lambda b: b is not None and b['기온'] <= 0.3 and bool(b['강수']))(BINFO.get(n))]
BIONUM = {}
m_ = (T == B['cherry_grove']) & (cur != B['cherry_grove']) & CH; T[m_] = B['meadow']; BIONUM['cherry_새로_안넣음칸'] = int(m_.sum())
# 1) 사막: 분지 desert, 외벽·새 바깥 바닥 badlands, 사막 구역 잔디 savanna(05-0A: W6·W8 잔디 덮인 desert = savanna)
DZc = frac(DZ) > 0.5
basinc = frac(BASIN) > 0.5
wallapc = frac(WALL | APN) > 0.45
grassc = frac(isn(GI, ['grass_block', 'dirt', 'coarse_dirt', 'podzol']) & land) > 0.5
sandc = frac(sandy & land) > 0.5
DES = CH & landc & DZc
T[DES & basinc] = B['desert']
T[DES & ~basinc & wallapc] = B['badlands']
m_ = DES & ~basinc & ~wallapc & (np.isin(T, [B['desert'], B['badlands']]) | np.isin(cur, [B['desert'], B['badlands'], B['savanna']]))
T[m_ & grassc] = B['savanna']
T[m_ & ~grassc & sandc] = B['desert']
T[m_ & ~grassc & ~sandc] = B['savanna']
# 사막 구역 밖 잔디 위 desert(연결지대) → savanna, 테라코타 판 위 → savanna(바닥은 잔디로 청소)
m_ = CH & landc & ~DZc & (T == B['desert']) & ~sandc; T[m_] = B['savanna']
BIONUM['사막'] = dict(분지칸4=int((DES & basinc).sum()), badlands칸4=int((DES & ~basinc & wallapc).sum()), 사바나칸4=int((CH & landc & (T == B['savanna'])).sum()))
# 2) 섬
ISLc = ISLID[2::4, 2::4]
islandc = (ISLc >= 0) & CH
ibio = {'버려진 섬': 'plains', '아칼라': 'sparse_jungle', '멜레멜레': 'meadow', '포니': 'wooded_badlands'}
# 섬 둘레 같은 폭 beach 고리(해안 나란한 띠)는 없애고 섬 바이옴을 물가까지. beach 는 포니 새 모래사장(06-2, 북동)만
zcc_, xcc_ = np.mgrid[0:HC, 0:WC]*4 + 2; xcc_ += WX0; zcc_ += WZ0
PONIBEACH = (ISLc == IKEY.index('포니')) & sandc & (xcc_ >= 3250) & (xcc_ <= 3410) & (zcc_ >= 4850) & (zcc_ <= 5050)
del zcc_, xcc_
for nm, bn_ in ibio.items():
    m_ = islandc & (ISLc == IKEY.index(nm)) & landc
    beachc = PONIBEACH & m_
    T[m_ & ~beachc] = B[bn_]; T[m_ & beachc] = B['beach']
    BIONUM[f'섬_{nm}'] = dict(칸4=int(m_.sum()), 해변=int((m_ & beachc).sum()))
# 3) 바다: 바다 물 칸(물 70%↑, 강 아님) — 네 섬 무리 둘레 큰 굽은 덩어리 warm_ocean / lukewarm_ocean, 그 밖 ocean. 묶음 밖·끝난 칸과는 굽은 여유
seac = ALc & ~DONEc & (frac(water & ocean_b) > 0.7) & np.isin(cur, [bix(n) for n in SEAN])
isl_landc = frac(ISLAND) > 0.2
d_isl = ndi.distance_transform_edt(~isl_landc)*4            # 블록 단위
cen_x, cen_z = np.mean([v[0] for v in ISL.values()]), np.mean([v[1] for v in ISL.values()])
zc_, xc_ = (np.mgrid[0:HC, 0:WC]*4 + 2).astype(np.float32); xc_ += WX0; zc_ += WZ0
d_cen = np.hypot(xc_-cen_x, zc_-cen_z)
dnob = ndi.distance_transform_edt(ALc)*4      # 허용 밖(끝난 칸·묶음 밖 바다)까지 거리(블록)
del zc_, xc_
NS1 = cwarp(28.0, 30.0); NS2 = cwarp(9.0, 10.0)
score = 1.0 - d_isl/170.0 - np.maximum(d_cen - 420, 0)/700.0 + 0.55*NS1 + 0.2*NS2
margin = np.maximum(24, 60 + 30*NS2)
WARMc = seac & (score > 0.15) & (dnob > margin)
LUKEc = seac & ~WARMc & (score > -0.75) & (dnob > margin*0.6)
for m0 in (WARMc, LUKEc):          # 덩어리 정리(작은 조각 버림)
    lab_, n_ = ndi.label(m0); sz_ = np.bincount(lab_.ravel()); sz_[0] = 0; m0 &= (sz_ >= 400)[lab_]
LUKEc |= seac & ~WARMc & ndi.binary_fill_holes(WARMc | LUKEc) & ~(WARMc | LUKEc) & (dnob > 20)
old_ring = seac & (cur == B['warm_ocean'])
SEANEW = np.full((HC, WC), -1, np.int32)
SEANEW[seac] = np.where(cur[seac] == B['warm_ocean'], B['ocean'], cur[seac])
SEANEW[LUKEc] = B['lukewarm_ocean']; SEANEW[WARMc] = B['warm_ocean']
deepc = (np.where(water, FL - g, 0)).reshape(HC, 4, WC, 4).max((1, 3)) >= 30
SEANEW[LUKEc & deepc & (cur == B['deep_ocean'])] = B['deep_lukewarm_ocean']
seachg = seac & (SEANEW != cur)
BIONUM['바다'] = dict(바다칸4=int(seac.sum()), warm=int(WARMc.sum()), lukewarm=int(LUKEc.sum()), 옛warm고리=int(old_ring.sum()), 옛고리중ocean으로=int((old_ring & ~WARMc & ~LUKEc).sum()))
log('바다', BIONUM['바다'])
CH &= ~seac; T[seac] = cur[seac]
SEAc = seachg
# 4) 높이 따라 오는 눈 금지(눈 바닥 없음): 추운 바이옴 → 비틀린 최근접 따뜻한 바이옴
snowok = np.zeros((HC, WC), bool)
gmx = g.reshape(HC, 4, WC, 4).max((1, 3))
D3 = np.load(ED/'05-0B5_3D바이옴_전.npz'); cold3 = D3['cold'][WZ0//4:WZ1//4, WX0//4:WX1//4]; del D3
WL = weather_lut(BNL)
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
    return warm_fill(T, np.isin(T, CL) & M & landc)
BIONUM['추운바이옴_3D전_묶음칸'] = int((cold3 & CH).sum())
BIONUM['높이눈고침'] = cold_fix(T, CH)
log('높이눈', BIONUM['추운바이옴_3D전_묶음칸'], BIONUM['높이눈고침'])
# 5) 곧은 경계·섬·동심 띠(B4 와 같음; 물 바이옴과 맞닿은 해안선은 뺌)
CHB = CH.copy()
CHX = ALc & ~keepb & ~seac & landc
MARGX = CHX.copy()
def fin_of(T): return np.where(CHB, T, cur)
watc = np.isin(cur, WATI) | ~landc
OLDW = ndi.binary_dilation(watc, iterations=2)
FIXI = np.zeros((HC, WC), bool)       # 섬 정리에서 바꾸지 않을 칸(섬 해변 등은 그대로 둬도 됨)
def islands_fix(T, it=30):
    nfix = 0; CL = coldlist()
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
                if k in WATI: continue
                ring = ndi.binary_dilation(cm) & ~cm; vals = fin[s][ring]
                vals = vals[~np.isin(vals, WATI)] if (~np.isin(vals, WATI)).any() else vals
                vals = vals[~np.isin(vals, CL)] if (~np.isin(vals, CL)).any() else vals
                if not len(vals): continue
                Ts = T[s]
                if not chb[cm].all():
                    if (CHX[s] | MARGX[s])[cm].all():
                        chb[cm] = True; Ts[cm] = np.bincount(vals).argmax(); n_ += 1; continue
                    rr = ndi.binary_dilation(cm, iterations=6) & ~cm & chb & (Ts != cur[s]) & ~np.isin(cur[s], CL)
                    if rr.any(): Ts[rr] = cur[s][rr]; n_ += 1
                    continue
                Ts[cm] = np.bincount(vals).argmax(); n_ += 1
        nfix += n_
        if n_ == 0: break
    return nfix
def smooth_assign(band, amp=0.35, sig=2.5, warp=False):
    fin = fin_of(T); ks = np.unique(fin[band])
    ks = ks[~np.isin(ks, WATI)]
    if len(ks) < 2: return
    F = np.stack([ndi.gaussian_filter((fin == k).astype(np.float32), sig) + amp*(cwarp(2.5, 3.0) if warp else cnoise(3.0)) for k in ks])
    b2 = band & ~np.isin(fin, WATI)
    T[b2] = ks[np.argmax(F, 0)][b2]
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
    smooth_assign(band, amp=0.35 + 0.2*nst, warp=nst > 0)
    islands_fix(T)
  return BEND
# 사막·섬 결정(분지 desert·외벽 badlands·섬 바이옴)은 지형 이유라 굽힘에서 덮지 않게 다시 씀
def reassert():
    T[DES & basinc] = B['desert']; T[DES & ~basinc & wallapc] = B['badlands']
    for nm, bn_ in ibio.items():
        m_ = islandc & (ISLc == IKEY.index(nm)) & landc
        T[m_ & ~PONIBEACH] = B[bn_]; T[m_ & PONIBEACH] = B['beach']
BIONUM['섬정리_0'] = islands_fix(T); log('섬정리', BIONUM['섬정리_0'])
BIONUM['곧은경계굽힘'] = bend(10); reassert(); log('굽힘', BIONUM['곧은경계굽힘'])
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
    band = ndi.binary_dilation(cells, iterations=4) & CHB & ~(DES & (basinc | wallapc)) & ~islandc
    smooth_assign(band, amp=0.5)
    islands_fix(T)
BIONUM['동심띠고침'] = CONC; log('동심띠', CONC)
NZ1 = cwarp(3.0, 4.0); NZ2 = cnoise(1.2)
def break_lines(T, maxit=5):
    rec = []
    for it in range(maxit):
        fin = fin_of(T)
        n0, l0, k0 = K.biome_lines(fin, ALc, 16, 0); n1, l1, k1 = K.biome_lines(fin, ALc, 32, 1)
        kk = (k0 | k1) & ~OLDW & ~DONEc
        rec.append(dict(반복=it, 정확16=n0, 칸32=n1, 고칠칸=int(kk.sum())))
        if not kk.any(): break
        CL = coldlist()
        lab, nl = ndi.label(ndi.binary_dilation(kk, iterations=1))
        for j, s0 in enumerate(ndi.find_objects(lab), 1):
            if s0 is None: continue
            s = (slice(max(s0[0].start-10, 0), min(s0[0].stop+10, HC)), slice(max(s0[1].start-10, 0), min(s0[1].stop+10, WC)))
            line = lab[s] == j
            f = fin[s]
            vals, cnts = np.unique(f[ndi.binary_dilation(line, iterations=2)], return_counts=True)
            if len(vals) < 2: continue
            a, b = vals[np.argsort(-cnts)[:2]]
            band = ndi.binary_dilation(line, iterations=7) & (CHB | CHX)[s] & landc[s] & ~DONEc[s] & ~seac[s] & np.isin(f, [a, b])
            if band.sum() < 8: continue
            da = ndi.distance_transform_edt(f != a); db = ndi.distance_transform_edt(f != b)
            newv = np.where(da - db > 2.6*NZ1[s] + 1.2*NZ2[s], b, a)
            m = band & ~np.isin(newv, CL)
            Ts = T[s]; Ts[m] = newv[m]; T[s] = Ts
            cb = CHB[s]; cb |= m; CHB[s] = cb
        islands_fix(T, it=3)
    return rec
BIONUM['곧은경계끊기'] = break_lines(T); log('곧은경계끊기', BIONUM['곧은경계끊기'])
BIONUM['곧은경계굽힘_2'] = bend(6)
for rep in range(4):
    nc_ = cold_fix(T, CHB | CHX); ni_ = islands_fix(T)
    BIONUM[f'마무리_{rep}'] = dict(높이눈=nc_, 섬=ni_)
    if nc_ == 0 and ni_ == 0: break
fm_ = np.isin(T, coldlist()) & CHX & ~CHB
BIONUM['여유칸_높이눈'] = warm_fill(T, fm_); np.logical_or(CHB, fm_, out=CHB)
reassert(); islands_fix(T, it=5)
fin = fin_of(T)
hc_, _ = MS.concentric(blk4(cur), blk4(fin), land, REFB, masks=True); BIONUM['동심띠_최종'] = [(h['기준'], h['거리'], h['길이'], h['x']+WX0, h['z']+WZ0) for h in hc_]
CL = coldlist()
rewrite = cold3 & CHB & ~np.isin(fin, CL) & (fin == cur)         # 3차원 추운 칸: 기둥 전체를 다시 씀
T[SEAc] = SEANEW[SEAc]; np.logical_or(CHB, SEAc, out=CHB); fin = fin_of(T)
CAVEc = (CAVEY < 999).reshape(HC, 4, WC, 4).any((1, 3))
rewrite |= CAVEc & ALc & landc & CHB
BALc = ALc.copy()
CHF = np.zeros_like(ALc)
BIO = np.where(CHB & ((fin != cur) | rewrite) & BALc, fin, -1).astype(np.int32)
BIONUM['3D추운칸_다시씀'] = int(rewrite.sum())
n0, l0, _ = K.biome_lines(fin, ALc, 16, 0); n1, l1, _ = K.biome_lines(fin, ALc, 32, 1)
BIONUM['최종_곧은경계'] = dict(정확16=n0, 칸32=n1, 목록=[dict(l, x=l['x']*4+WX0, z=l['z']*4+WZ0, x1=l['x1']*4+WX0, z1=l['z1']*4+WZ0) for l in (l0+l1)][:20])
BIONUM['최종_섬'] = [dict(b, 바이옴=BNL[b['바이옴']], x=b['x']+WX0, z=b['z']+WZ0) for b in K.biome_islands(fin, ALc)][:20]
BIONUM['바꿀칸'] = int((BIO >= 0).sum()); BIONUM['바다칸'] = int(((BIO >= 0) & SEAc).sum())
snw = WL[fin, np.clip(gmx+1, -64, 320)+64]
BIONUM['날씨_후'] = dict(눈오는육지칸_허용=int((landc & (snw == 2) & ALc).sum()), 추운바이옴육지칸_허용=int((landc & np.isin(fin, CL) & ALc).sum()))
def comp(arr, m):
    v, c = np.unique(arr[m], return_counts=True); s = c.sum()
    return {BNL[a]: round(100*b/s, 1) for a, b in sorted(zip(v, c), key=lambda q: -q[1]) if b/s > 0.003}
BIONUM['구성'] = {RNAME.get(int(k), str(k)): dict(전=comp(cur, (RMc == k) & ALc & landc), 후=comp(fin, (RMc == k) & ALc & landc)) for k in np.unique(RMc)
                 if ((RMc == k) & ALc & landc).sum() > 50}
BIONUM['구성_섬(실제)'] = {nm: dict(전=comp(cur, (ISLc == i) & landc), 후=comp(fin, (ISLc == i) & landc)) for i, nm in enumerate(IKEY)}
BIONUM['구성_바다(허용 물)'] = dict(전=comp(cur, seac), 후=comp(fin, seac))
log('바이옴 곧은경계', n0, n1, '섬', len(BIONUM['최종_섬']), BIONUM['날씨_후'], '동심', len(BIONUM['동심띠_최종']))
log('곧은경계목록', [(l['x'], l['z'], l['x1'], l['z1'], BNL[l['a']] if 'a' in l else '', BNL[l['b']] if 'b' in l else '') for l in BIONUM['최종_곧은경계']['목록']])
log('동심목록', BIONUM['동심띠_최종'][:20]); log('섬목록', [(b['바이옴'], b['x'], b['z'], b.get('칸')) for b in BIONUM['최종_섬']])
finb = np.repeat(np.repeat(fin, 4, 0), 4, 1)
GROUP = dict(MS.GROUP); GROUP['wooded_badlands'] = 'PO'; GROUP['sparse_jungle'] = 'J'
GK = ['P', 'M', 'F', 'D', 'FF', 'T', 'C', 'Y', 'S', 'J', 'PO', 'AB', 'LK']; GKI = {k: i for i, k in enumerate(GK)}
glut = np.array([GKI[GROUP.get(n, 'P')] for n in BNL], np.int32)
grpb = glut[finb]
grpb[isl('버려진 섬')] = GKI['AB']
PODB = {'dark_forest', 'pale_garden', 'taiga', 'snowy_taiga', 'old_growth_spruce_taiga', 'old_growth_pine_taiga', 'grove'}
podb = np.isin(finb, [bix(n) for n in PODB])
# ---------------- 0 청소 ----------------
melt = np.zeros((HH, WW), bool)
covok = (CV0 == AIRI) | PLANTN[CV0]
covok_g = covok
RESET_OUT = ['dirt', 'coarse_dirt', 'podzol', 'rooted_dirt', 'moss_block', 'andesite', 'gravel', 'sand', 'red_sand', 'mud', 'clay', 'diorite', 'granite'] + [n for n in NN if TERRAN[NI[n]]]
sandfrac = ndi.gaussian_filter(sandy.astype(np.float32), 8.0)
dryb = np.isin(finb, [B['desert'], B['beach'], bix('badlands'), bix('wooded_badlands'), bix('eroded_badlands')])
keep_s = sandy & (dryb | (sandfrac > 0.35) | (dW <= 20))
keep_m = isn(GI, ['mud']) & (finb == B['swamp'])
ISLKEEP = ISLAND & (GI != GRASS)          # 섬은 바닥 그대로(포니 협곡·붉은 바위·검은 해안, 아칼라 호수 단, 해변) — 잔디 위 식물만
DESKEEP = DZ & (BASIN | WALL)               # 사막 분지·외벽 바닥 그대로
gen = EDIT & ~DZ & ~ISLAND                   # 일반 규칙 칸
reset = gen & covok_g & isn(GI, RESET_OUT) & ~keep_s & ~keep_m
top = GI.copy()
top[reset] = GRASS
# 사막 바깥: 새 바깥 바닥(APN) = 단색 테라코타(색 테라코타·자갈·작은 모래 반점·거친 흙·붉은 모래 → terracotta), 그 밖 사막 구역 = 잔디(자갈 고리·반점 청소)
dz_ed = EDIT & DZ & ~DESKEEP & covok_g
sandbig = sandy & ndi.binary_opening(sandy, iterations=1)
lab_, n_ = ndi.label(sandbig); szs_ = np.bincount(lab_.ravel()); szs_[0] = 0; sandbig &= (szs_ >= 600)[lab_]; del lab_
toT = dz_ed & APN & (apmat | (sandy & ~sandbig) | isn(GI, ['grass_block', 'dirt', 'podzol', 'rooted_dirt', 'andesite', 'moss_block']))   # 바깥 바닥 = 단색 테라코타 주재질(85%↑)
toG = dz_ed & ~APN & (apmat | (sandy & ~sandbig & ~keep_s) | isn(GI, ['dirt', 'podzol', 'rooted_dirt', 'andesite', 'moss_block']))
top[toT] = TERRA; top[toG] = GRASS
reset |= toG
DESG = toT | toG
log('청소', dict(일반칸=int((reset & gen).sum()), 사막_테라코타로=int(toT.sum()), 사막_잔디로=int(toG.sum()), 모래그대로=int((EDIT & keep_s).sum()), 늪진흙그대로=int((EDIT & keep_m).sum())))
# ---------------- 1 지형 재질 ----------------
u1 = ndtr(0.5*noise((HH, WW), 1.2, rng) + 0.9*rng.standard_normal((HH, WW))).astype(np.float32)
u2 = ndtr(0.5*noise((HH, WW), 1.2, rng) + 0.9*rng.standard_normal((HH, WW))).astype(np.float32)
u3 = ndtr(0.8*noise((HH, WW), 1.6, rng) + 0.6*rng.standard_normal((HH, WW))).astype(np.float32)
soilable = EDIT & ~ISLAND & ~DESKEEP & covok & np.isin(top, [GRASS, NI['podzol'], NI['moss_block'], NI['coarse_dirt']])
noflower = ~FLOWERN[CV0]
p_rock = np.clip((slope - 0.5)/0.3, 0, 1)
rockc = soilable & noflower & (slope >= 0.5) & (slope15 >= 0.3) & (u2 < p_rock)
remix = EDIT & ~DZ & ~ISLAND & covok & noflower & (top == STONE) & (slope >= 0.6)
rockc |= remix
mats = ['stone', 'andesite', 'tuff', 'gravel']
Fm = np.stack([0.7*noise((HH, WW), 2.0, rng) + 0.5*noise((HH, WW), 6.0, rng) for _ in mats])
W_ = np.array([.35, .30, .15, .20], np.float32)[:, None, None]
rk = np.argmax(Fm + 1.6*np.log(W_), 0).astype(np.int8); del Fm
rock_id = np.array([NI[m] for m in mats], np.int32)[rk]; del rk
rock_id = np.where((rock_id == NI['andesite']) & (slope < 0.6), STONE, rock_id)
rock_id = np.where((rock_id == NI['gravel']) & (slope15 > 1.2), STONE, rock_id)
# 사막 구역 잔디 사면: 바깥 바닥 16칸 안이면 테라코타, 아니면 거친 흙(05-0A 건조 바이옴 경사 규칙)
dAPN = ndi.distance_transform_edt(~APN)
rock_id = np.where(DZ & (dAPN <= 16), TERRA, np.where(DZ, NI['coarse_dirt'], rock_id))
top[rockc] = rock_id[rockc]; del rock_id
rid = soilable & ~rockc & ridge & (slope15 >= 0.3) & noflower & (u3 < 0.25)
top[rid] = np.where(N16b[rid] > 0.7, NI['gravel'], NI['coarse_dirt'])
top[rid & DZ] = NI['coarse_dirt']
cliff = slope15 >= 1.2
tal = np.zeros((HH, WW), bool)
if cliff.any():
    hmax = ndi.maximum_filter(gf, size=13)
    dcl, (iz, ix) = ndi.distance_transform_edt(~cliff, return_indices=True); drop = hmax[iz, ix] - gf; del iz, ix, hmax
    tl = np.clip(drop*0.5, 0, 9)*(0.75 + 0.25*N16)
    talable = soilable & ~rockc & ~DZ
    tal = talable & noflower & (dcl > 0) & (dcl <= tl) & (drop >= 3) & (slope < 1.0) & (u1 < 0.85*(1 - dcl/np.maximum(tl, 1)))
    tm = np.where(dcl < 0.35*tl + 0.8*N16b, NI['cobblestone'], np.where(dcl < 0.7*tl, NI['gravel'], NI['coarse_dirt']))
    top[tal] = tm[tal]; del dcl, drop, tm, tl
Npth = noise((HH, WW), 8.0, rng); Npth2 = noise((HH, WW), 3.0, rng)
wpath = 2 + 5*np.exp(0.6*Npth + 0.6*Npth2); del Npth, Npth2
cl_ = ndtr(1.6*noise((HH, WW), 2.5, rng)).astype(np.float32)
p_path = np.clip(0.6*(1 - (dpath - 2)/wpath), 0, 0.6)
pathco = soilable & ~rockc & ~rid & noflower & np.isin(GI, [NI['coarse_dirt'], NI['dirt']]) & (dpath > 2) & (dpath <= 2 + wpath) & (cl_ < p_path)
top[pathco] = NI['coarse_dirt']; del cl_, p_path
# 사막 바깥 바닥 보조 재질 2가지(10칸↑ 굽은 무리): 붉은 모래 = 낮은 오목한 곳(모래 흐름), 거친 흙 = 능선
apT = dz_ed & APN & (top == TERRA)
rsF = 0.8*warp_noise((HH, WW), 7.0, 9.0, rng) - 0.5*np.clip(curv, -3, 3) + 0.6*wet
cdF = 0.8*warp_noise((HH, WW), 6.0, 8.0, rng) + 0.6*np.clip(curv, -3, 3)
rsm = apT & (rsF > np.quantile(rsF[apT], 0.94)) if apT.any() else apT
cdm = apT & ~rsm & (cdF > np.quantile(cdF[apT], 0.95)) & (slope15 >= 0.12) if apT.any() else apT
for m0 in (rsm, cdm):
    m0 &= ndi.binary_opening(m0, iterations=1)
    lab_, n_ = ndi.label(m0); sz_ = np.bincount(lab_.ravel()); sz_[0] = 0; m0 &= (sz_ >= 24)[lab_]
top[rsm] = NI['red_sand']; top[cdm] = NI['coarse_dirt']
log('층1', dict(길둘레=int(pathco.sum()), 바위=int(rockc.sum()), 돌비탈섞음=int(remix.sum()), 능선=int(rid.sum()), 낙석=int(tal.sum()), 바깥바닥_붉은모래=int(rsm.sum()), 바깥바닥_거친흙=int(cdm.sum())))
# 버려진 섬: 폐허 둘레 이끼 낀 돌 무리(구조물 7–40칸, 완만, 10칸↑ 굽은 무리)
dstr = ndi.distance_transform_edt(~struct)
abm = isl('버려진 섬') & EDIT & (GI == GRASS) & covok & (dstr >= 7) & (dstr <= 40) & (slope15 < 0.45) & ~trunk
mcF = warp_noise((HH, WW), 5.0, 7.0, rng)
mcm = abm & (mcF > 1.15)
mcm &= ndi.binary_opening(mcm, iterations=1)
lab_, n_ = ndi.label(mcm); sz_ = np.bincount(lab_.ravel()); sz_[0] = 0; mcm &= ((sz_ >= 14) & (sz_ <= 220))[lab_]; del lab_
ISLED = mcm.copy()
top[mcm] = NI['mossy_cobblestone']
# ---------------- 2 숲 바닥 ----------------
podF = ndi.gaussian_filter(podb.astype(np.float32), 8.0) + 0.35*warp_noise((HH, WW), 8.0, 12.0, rng)
pod_area = gen & (podF > 0.15) & (ndense > 0.45) & (slope < 0.6)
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
def apron_major(t):
    """바깥 바닥 칸의 작은 점(10칸 미만)은 주재질(테라코타)로"""
    o = np.zeros(t.shape, bool)
    for k in (NI['red_sand'], NI['coarse_dirt'], GRASS, NI['sand'], NI['gravel']):
        lab, n = ndi.label((t == k) & dz_ed & APN)
        if n == 0: continue
        sz = np.bincount(lab.ravel()); sm = sz < 10; sm[0] = False; o |= sm[lab]
    return o
for it in range(8):
    am_ = apron_major(top); top[am_] = TERRA
    ph_a = phys(top); chg = (ph_a != ph_b) & msk
    bad = np.zeros((HH, WW), bool)
    newc = chg & (ph_a != 1)
    dm = dots_mask(top, EDIT & flatopen & land & ~APN & ~ISLAND) & EDIT & ~keep_s & ~keep_m & ~ISLAND & ~DESKEEP & (covok_g | (top != GI)); bad |= dm
    for k in np.unique(ph_a[newc]):
        lab, nl = ndi.label((ph_a == k) & msk)
        sz = np.bincount(lab.ravel()); nn_ = np.bincount(lab.ravel(), weights=(newc & (ph_a == k)).ravel().astype(float), minlength=nl+1)
        mxk = np.bincount(lab.ravel(), weights=((ph_a == k) & MIX).ravel().astype(float), minlength=nl+1)
        badj = (nn_ > 0) & (mxk < 0.5*sz) & ((sz < 50) | ((sz < 600) & (nn_ > 0.7*sz))); badj[0] = False
        bad |= badj[lab] & EDIT & ~APN & ~ISLED
        del lab
    mx_ = msk & ~ndi.binary_dilation(MIX & newc, iterations=1)
    n0, n1, lst, lk = K.lines_all(ph_a, mx_, c0=ph_b)
    if n0 + n1: bad |= ndi.binary_dilation(lk, iterations=2) & chg
    nbl, bm_ = blobs_mask(np.where(chg, ph_a, 0), msk & chg); bad |= bm_ & ~APN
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
                    동심띠=[(h['기준'], h['거리'], h['길이'], h['x']+WX0, h['z']+WZ0) for h in hc][:10], 되돌림=int(bad.sum()), 바깥바닥점=int(am_.sum())))
    log('검사', CHK[-1])
    if not bad.any(): break
    # 되돌림: 사막 바깥 바닥 칸은 주재질(테라코타)로, 그 밖은 잔디로(청소는 유지) — 2회차부터 청소 칸은 원래 바닥으로
    inap = bad & APN & dz_ed
    # 바깥 바닥은 주재질로(원래 자갈·흙으로 되돌리면 팔레트가 깨짐). 단 동심 띠로 걸린 칸은 2회차부터 원래 바닥(색 테라코타면 단색)
    cin = inap & concbad if it >= 1 else np.zeros_like(inap)
    top[inap & ~cin & (top != TERRA)] = TERRA
    top[cin] = np.where(CTERRAN[GI[cin]], TERRA, GI[cin])
    nb_ = bad & ~inap & (top != GRASS) & (top != GI); top[nb_] = GRASS
    od_ = dm & covok_g & (top == GI) & (GI != GRASS); top[od_] = GRASS; reset |= od_
    if it >= 1:
        rb_ = bad & ~inap & ~dm & (top == GRASS) & reset & ~od_ & ~DESG; top[rb_] = GI[rb_]; reset &= ~rb_
# 마무리: 사막 바깥 새 테라코타 작은 조각(50칸 미만, 또는 600칸 미만에 새 칸 70%↑, 섞임구역 밖) → 원래 바닥(색 테라코타면 단색)
fin_rv = 0
for _ in range(2):
    am_ = apron_major(top); top[am_] = TERRA
    tm = (top == TERRA) & msk
    lab_, n_ = ndi.label(tm)
    sz_ = np.bincount(lab_.ravel(), minlength=n_+1)
    nw_ = np.bincount(lab_.ravel(), weights=(tm & (GI != TERRA)).ravel().astype(float), minlength=n_+1)
    mx_ = np.bincount(lab_.ravel(), weights=(tm & MIX).ravel().astype(float), minlength=n_+1)
    smallp = ((sz_ < 50) | ((sz_ < 600) & (nw_ > 0.7*sz_))) & (nw_ > 0) & (mx_ < 0.5*sz_); smallp[0] = False
    rv = smallp[lab_] & dz_ed & (GI != TERRA) & (top == TERRA)
    top[rv] = np.where(CTERRAN[GI[rv]], TERRA, GI[rv]); fin_rv += int(rv.sum()); del lab_
log('마무리 작은 조각 되돌림', fin_rv)
NUMG = dict(검사=CHK, 마무리되돌림=fin_rv)
# ---------------- 3 지표 식물 ----------------
SOILN = [GRASS, NI['podzol'], NI['coarse_dirt'], NI['moss_block'], NI.get('rooted_dirt', -9), NI['mud']]
soil_after = np.isin(top, SOILN)
stony = np.isin(top, [NI[m] for m in ('stone', 'andesite', 'tuff', 'gravel', 'cobblestone', 'terracotta', 'red_sand', 'mossy_cobblestone')])
CV = CV0.copy()
PL_ED = (EDIT | PLANTONLY) & ~GARDEN & ~DESKEEP      # 사막 분지·외벽은 덮개도 그대로(외벽 블록 0)
can_plant = PL_ED & soil_after & (CV == AIRI) & (slope < 0.6) & ~trunk
can_plant &= ~(ISLAND & (GI != GRASS))
COVN = ['', 'air']; CI = {'': 0, 'air': 1}
def cid(n):
    if n not in CI: CI[n] = len(COVN); COVN.append(n)
    return CI[n]
newcov = np.zeros((HH, WW), np.int16)
newcov[(top != GI) & (stony | ~soil_after) & PLANTN[CV] & EDIT] = 1          # 바위·테라코타가 된 칸 위 풀은 걷음
gsel = np.zeros((HH, WW), np.int8)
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
for i, nm in enumerate(IKEY):                 # 섬은 섬 묶음 그대로(바다로 떨어져 있어 섞임 없음)
    m_ = isl(nm)
    gsel[m_] = {'버려진 섬': GKI['AB'], '아칼라': GKI['J'], '멜레멜레': GKI['M'], '포니': GKI['PO']}[nm]
gsel[LAKESIDE] = GKI['LK']
uu = rng.random((HH, WW), dtype=np.float32); uu2 = rng.random((HH, WW), dtype=np.float32)
Nl = noise((HH, WW), 5.0, rng)
p_lit = np.clip((broadS - 0.12)*2.6, 0, 0.93)*np.clip(0.8 + 0.25*Nl, 0.4, 1.1)*FADE
p_lit = p_lit*np.where(gsel == GKI['D'], 0.7, 1.0)
lit = can_plant & ~np.isin(gsel, [GKI['C'], GKI['Y'], GKI['AB'], GKI['PO'], GKI['LK']]) & (uu < p_lit)
seg = np.clip((broadS*5 + 1.2*N16 + 1).astype(int), 1, 4)
for s_ in range(1, 5): newcov[lit & (seg == s_)] = cid(f'leaf_litter#{s_}')
mcz = can_plant & (newcov == 0) & (((gsel == GKI['D']) & (ndense > 0.3) & (uu2 < 0.30*FADE)))
newcov[mcz] = cid('moss_carpet')
del Nl, p_lit, seg
FLP = {'P': (0.20, 0.62, ['dandelion', 'poppy', 'oxeye_daisy', 'azure_bluet', 'cornflower', 'wildflowers']),
       'M': (0.30, 0.55, ['cornflower', 'allium', 'oxeye_daisy', 'dandelion', 'azure_bluet', 'poppy', 'wildflowers']),
       'F': (0.04, 0.42, ['lily_of_the_valley', 'dandelion', 'poppy']),
       'FF': (0.65, 0.75, ['allium', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'lily_of_the_valley', 'red_tulip', 'orange_tulip', 'white_tulip', 'pink_tulip', 'pink_petals']),
       'J': (0.12, 0.45, ['poppy', 'dandelion', 'oxeye_daisy'])}
PF = warp_noise((HH, WW), 14.0, 30.0, rng)
patch_lab = np.zeros((HH, WW), np.int32); patches = []
open_ = PL_ED & land & ~trunk
for gk, (pa, pd, fl_) in FLP.items():
    gm = open_ & (gsel == GKI[gk]) & ((cd3 < 0.3) | (gk == 'FF'))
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
        if (m_ & GARDEN[s1]).any() or (ndi.binary_dilation(m_, iterations=8) & GARDEN[s1]).any(): continue      # 화원 둘레는 화원과 섞지 않음
        pid = len(patches)+1; patch_lab[s1][m_] = pid
        k1 = int(rng.integers(len(fl_))); k2 = (k1 + 1 + int(rng.integers(max(len(fl_)-1, 1)))) % len(fl_)
        sunf = (finb[s1][m_] == B['sunflower_plains']).mean() > 0.5
        sp = ['sunflower', fl_[k1]] if sunf else [fl_[k1], fl_[k2]]
        patches.append(dict(id=pid, 묶음=gk, 지름=round(float(dia[j])), 종류=sp, x=int(xx2.mean())+s1[1].start+WX0, z=int(zz2.mean())+s1[0].start+WZ0))
    del lab_
del PF
din = ndi.distance_transform_edt(patch_lab > 0)
pdens = np.zeros((HH, WW), np.float32)
for gk, (pa, pd, fl_) in FLP.items(): pdens[gsel == GKI[gk]] = pd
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
TGT = {'P': 0.60, 'M': 0.70, 'F': 0.55, 'D': 0.58, 'FF': 0.68, 'T': 0.48, 'C': 0.25, 'Y': 0.35, 'S': 0.45, 'J': 0.55, 'PO': 0.33, 'AB': 0.25, 'LK': 0.62}
PAL = {'P': [('short_grass', .49), ('tall_grass', .41), ('fern', .05), ('bush', .05)],
       'M': [('short_grass', .44), ('tall_grass', .52), ('bush', .04)],
       'F': [('short_grass', .45), ('fern', .30), ('tall_grass', .10), ('bush', .08), ('large_fern', .07)],
       'D': [('fern', .40), ('large_fern', .15), ('short_grass', .25), ('bush', .20)],
       'FF': [('short_grass', .60), ('fern', .15), ('tall_grass', .15), ('bush', .10)],
       'T': [('fern', .42), ('large_fern', .18), ('short_grass', .25), ('sweet_berry_bush', .15)],
       'C': [('short_grass', .65), ('fern', .30), ('bush', .05)],
       'Y': [('short_dry_grass', .50), ('tall_dry_grass', .32), ('short_grass', .07), ('dead_bush', .06), ('bush', .05)],
       'S': [('short_grass', .35), ('fern', .35), ('bush', .15), ('large_fern', .10), ('firefly_bush', .05)],
       'J': [('short_grass', .38), ('fern', .28), ('tall_grass', .12), ('large_fern', .12), ('bush', .10)],
       'PO': [('short_grass', .42), ('short_dry_grass', .28), ('tall_grass', .10), ('bush', .10), ('fern', .10)],
       'AB': [('short_dry_grass', .36), ('short_grass', .28), ('tall_dry_grass', .14), ('bush', .12), ('dead_bush', .10)],
       'LK': [('fern', .30), ('tall_grass', .22), ('firefly_bush', .20), ('large_fern', .14), ('short_grass', .14)]}
mod = (np.clip(1 + 0.45*N128 + 0.3*N48 + 0.2*N16, 0.2, 1.9)*(1 + 0.3*wet)*(1 - 0.5*np.clip(slope, 0, 1))*FADE).astype(np.float32)
mod[LAKESIDE] *= (1.4 - 0.06*np.clip(dLake[LAKESIDE], 2, 12))            # 물가에 가까울수록 짙게
hasP0 = PLANTN[CV]
elig = PL_ED & soil_after & ~trunk & ~(ISLAND & (GI != GRASS))
vq = 0.65*noise((HH, WW), 5.0, rng) + 0.35*rng.standard_normal((HH, WW)).astype(np.float32); uq = ndtr(vq/np.sqrt(0.65**2+0.35**2)).astype(np.float32); del vq
gscl = {}
for gk, t in TGT.items():
    gi_ = GKI[gk]; gm = elig & (gsel == gi_) & (slope < 0.6)
    if gm.sum() < 300: continue
    hm_ = gm & ((hasP0 & (newcov != 1)) | (newcov > 1))
    have = int(hm_.sum())
    need = t*gm.sum() - have
    pc = can_plant & (newcov == 0) & (gsel == gi_)
    if need < -0.05*gm.sum():
        # 덮개가 목표보다 많으면(사바나 시험 구역 등) 마른 풀·풀부터 무작위로 걷음(낮은 노이즈 쪽부터 → 무리 모양 유지)
        rem_c = gm & hasP0 & (newcov == 0) & isn(CV, ['short_grass', 'tall_grass', 'fern', 'short_dry_grass', 'tall_dry_grass', 'dead_bush', 'bush'])
        k_ = int(min(-need, rem_c.sum()))
        if k_ > 0:
            thr = np.sort(mod[rem_c] + 0.3*uu[rem_c])[k_-1]
            rr = rem_c & (mod + 0.3*uu <= thr)
            newcov[rr] = 1
        gscl[gk] = dict(칸=int(gm.sum()), 있던것=have, 걷음=int(k_), 목표=t)
        continue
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
log('식물', json.dumps(gscl, ensure_ascii=False))
# ---------------- 키 ----------------
KEYS = []; KI = {}
def key(s):
    if s not in KI: KI[s] = len(KEYS); KEYS.append(s)
    return KI[s]
chg_top = (top != GI) & EDIT
NT = np.full((HH, WW), -1, np.int32); NC = NT.copy(); NU = NT.copy()
SKEY = {'grass_block': 'minecraft:grass_block[snowy=false]', 'podzol': 'minecraft:podzol[snowy=false]', 'mycelium': 'minecraft:mycelium[snowy=false]'}
for t_ in np.unique(top[chg_top]):
    nm = NN[t_]
    NT[chg_top & (top == t_)] = key(SKEY.get(nm, 'minecraft:'+nm))
DOUBLE = {'tall_grass', 'large_fern', 'sunflower', 'lilac', 'peony', 'rose_bush'}
rot = rng.integers(0, 4, (HH, WW)).astype(np.int8); FACE = ['north', 'east', 'south', 'west']; amt = rng.integers(1, 5, (HH, WW)).astype(np.int8)
PLW = EDIT | PLANTONLY
for c_ in range(1, len(COVN)):
    m_ = (newcov == c_) & PLW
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
ALLOWB = EDIT | PLANTONLY
assert not ((NT >= 0) & ~EDIT).any() and not ((NC >= 0) & ~ALLOWB).any() and not ((NT >= 0) & ~ALLOW).any()
assert not (((NT >= 0) | (NC >= 0)) & (core | DONE | hardlk | TZ | GARDEN)).any()
_v1 = (NT >= 0) & DESKEEP; _v2 = (NT >= 0) & ISLAND & ~ISLED
if _v1.any() or _v2.any():
    for nm_, vv in (('사막분지외벽', _v1), ('섬', _v2)):
        if vv.any():
            zq, xq = np.nonzero(vv)
            log('위반', nm_, int(vv.sum()), {f'{NN[a]}->{NN[b]}': int(c) for (a, b), c in zip(*np.unique(np.stack([GI[vv], top[vv]], 1), axis=0, return_counts=True))},
                [(int(xq[i])+WX0, int(zq[i])+WZ0) for i in range(0, len(xq), max(1, len(xq)//5))][:6],
                dict(바위=int((vv & rockc).sum()), 능선=int((vv & rid).sum()), 길둘레=int((vv & pathco).sum()), 청소=int((vv & reset).sum())))
assert not (_v1.any() or _v2.any())
assert not ((BIO >= 0) & ~BALc).any() and not ((BIO >= 0) & DONEc).any()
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
apm = APN & land
NUMG.update(바닥바뀐칸=int(chg_top.sum()), 청소칸=int(reset.sum()), 새바닥종류={NN[a]: int(b) for a, b in zip(v_, c_)},
            덮개바뀐칸=int((NC >= 0).sum()), 덮개종류={COVN[a].split('#')[0]: int(((newcov == a) & PLW).sum()) for a in range(1, len(COVN))},
            세재질_전=three(GI, meas), 세재질_후=three(top, meas), 세재질_후_편집칸=three(top, meas & EDIT), 꽃밭=patches, 풀배율=gscl, 묶음칸=int(ZM.sum()), 편집가능칸=int(EDIT.sum()),
            회백토섞임구역=int(pod_area.sum()), 랜드마크잠금=LMLIST,
            층1=dict(바위=int((rockc & (top != GRASS)).sum()), 돌비탈섞음=int(remix.sum()), 능선=int(rid.sum()), 낙석=int(tal.sum())),
            사막=dict(분지=int(BASIN.sum()), 외벽=int(WALL.sum()), 바깥바닥=int(apm.sum()),
                    바깥바닥_재질_전={NN[a]: int(b) for a, b in zip(*np.unique(GI[apm], return_counts=True)) if b > 500},
                    바깥바닥_재질_후={NN[a]: int(b) for a, b in zip(*np.unique(top[apm], return_counts=True)) if b > 500},
                    테라코타로=int(toT.sum()), 잔디로=int(toG.sum()), 색테라코타_바깥바닥_전=int((CTERRAN[GI] & apm).sum()), 색테라코타_바깥바닥_후=int((CTERRAN[top] & apm).sum()),
                    색테라코타_외벽=int((CTERRAN[GI] & WALL).sum())),
            섬=dict(이끼낀돌=int(mcm.sum()), 아칼라호숫가=int(LAKESIDE.sum()), 멜레멜레화원=int(GARDEN.sum())),
            남긴띠=dict(칸=int(M5.sum()), 육지=int((M5 & land).sum()), 편집칸=int((EDIT & M5).sum())))
np.savez_compressed(ED/'05-0B5_설계.npz', NT=NT, NC=NC, NU=NU, BIO=BIO, ZM=ZM, EDIT=EDIT, PLANTONLY=PLANTONLY, LOCK=lock | softlock, TZ=TZ, TZRE=TZRE, MIX=MIX, PATCH=patch_lab, LMK=LMK,
                    GSEL=gsel, FIN=fin.astype(np.int16), CUR=cur.astype(np.int16), PODAREA=pod_area, ROCK=rockc, TALUS=tal, RIDGE=rid, ALLOW=ALLOW, M5=M5, DONE=DONE,
                    SEAc=SEAc, CAVEc=CAVEc, RESET=reset, CHF=CHF, BALc=BALc, CHB=CHB, COLD3=cold3, DZ=DZ, BASIN=BASIN, WALL=WALL, APN=APN, ISLID=ISLID, GARDEN=GARDEN,
                    LAKESIDE=LAKESIDE, MOSSC=mcm, TOPNEW=top.astype(np.int16))
(ED/'05-0B5_설계.json').write_text(json.dumps(dict(KEYS=KEYS, BIONAMES=BNL, 블록이름=NN, 창=dict(x0=WX0, z0=WZ0, x1=WX1, z1=WZ1), 리전=RS, B5리전=RSB5, 남긴띠리전=RSM, 섬=ISL, 바이옴=BIONUM, 지면=NUMG),
                                         ensure_ascii=False, indent=1, default=str), encoding='utf8')
np.savez_compressed(ED/'05-0B5_경계.npz', 창=np.array([WX0, WZ0, WX1, WZ1]), ZM=ZM, zf=zf, 남긴띠=ALLOW & ~ZM & land, 묶음리전=REG5 | M5,
                    바이옴칸=fin.astype(np.int16), 바이옴이름=np.array(BNL), 식물묶음=gsel, 시험구역=TZ)
log('끝', json.dumps({k: v for k, v in NUMG.items() if k not in ('꽃밭', '검사', '랜드마크잠금')}, ensure_ascii=False, default=str)[:4000])
