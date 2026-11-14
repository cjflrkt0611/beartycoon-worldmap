"""03-1B 적용(9차): 9차 높이장(Editing/03-1A_설계높이_9차.npy)을 작업장 월드에 쓴다. 늘 백업(원래 상태)에서 다시 만든다.
9차에서 바뀐 점(8차 규칙 위에)
 - 계단식 턱으로 완만하게 다시 만든 산계. 턱 면(단차 3 이상)은 7차 오름면 규칙(회색 돌·안산암·자갈·조약돌)으로 저절로 칠해진다.
 - 등산로·샛길 ①②: 노면 흙길(dirt_path) 폭 5, 가장자리 1칸 눈 블록·자갈(거친 흙 없음). 전망 턱 2: 눈 블록 평탄면, 나무 없음.
 - 얼음 호수: 겉면 단단한 얼음·얼음(물 없음), 둘레 2칸 눈 블록·눈층. 빙벽: 북쪽을 보는 턱 면의 드러난 블록을 단단한 얼음·푸른 얼음으로.
 - 은신 동굴: 설계 칸(입구 바닥 = 노면 높이, 머리 공간 3)을 공기로. 돌무더기 2: 조약돌·돌 2–3단.
 - NE 어깨: 눈 블록 위주, 바위는 작은 노두(단차 4 이상 칸)만. P1 협곡 바닥: 거친 흙 → 자갈·조약돌·돌. 모든 동선 둘레 2칸: 거친 흙 → 풀(눈 구역은 눈 블록).
 - 툰드라 겉면 배분: 남향 낮은 사면은 풀·흙 쪽, 북향은 눈 쪽으로 점수를 기울인다(설선을 높이로 자르지 않음).
 - 쓰기 전 현재(8차) 리전 해시를 QA/03-1B_8차_리전해시.json에 남긴다(확장층이 8차와 같은지 검수에서 대조).
8차에서 바뀐 점
 - NE 경사로·옹벽·바깥 턱 벽 없음(경사로 재질·벽 블록을 놓지 않는다). 어깨는 설계 높이 그대로.
 - 3차 산맥을 낮춘 산계 + 핵심층(툰드라 동쪽·바람 북쪽 설원)을 툰드라화: 겉면은 툰드라 본체 표본 비율(눈 블록·돌·안산암·눈 덮인 풀·자갈·거친 흙·응회암·
   얼음), 가문비는 툰드라 본체 크기별 틀(작음·중간·큼) 15개, 밀도는 툰드라 본체 수준, 바이옴은 눈 덮인 평원·눈 덮인 타이가·얼어붙은 봉우리·바람 부는 언덕.
   회색 돌 오름면(턱 오름면)·해안 절벽·탈루스·해변은 7차 규칙 그대로. 남쪽(Z≈1400, 노이즈로 굽힘) 바람 고원 기슭은 7차 재질·바이옴 그대로.
 - 화산 북쪽·황혼 북쪽 확장층(X<3500)은 7차와 같은 결과를 다시 만든다(7차 나무 목록을 7차 입력으로 다시 계산해 그 부분만 씀).
 - 새로 바뀌는 리전(r.8.0, r.8.1 등)은 쓰기 전에 적용 전 해시와 같은지 확인하고 백업/03-1/에 복사한다(기존 백업은 덮어쓰지 않음).
 - 쓰기 전 현재(7차) 리전 해시를 QA/03-1B_7차_리전해시.json에 남긴다(확장층이 7차와 같은지 검수에서 대조).
- 허용: r.*.0–3 (Z<2048). 보존 마스크 칸 블록은 바꾸지 않는다(단 m8 능선띠·m10 칼날 원판 중 설계가 바꾼 칸은 예외, 보고).
실행: python -I Source/03-1B_적용.py [write] [only=r.10.2]"""
import sys, json, time, shutil, hashlib
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import numpy as np
from scipy import ndimage as ndi
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from b31_io import *

WRITE = 'write' in sys.argv
ONLY = [a.split('=')[1] for a in sys.argv if a.startswith('only=')]
WORLD = WS/'월드/BearTycoon_W07_6000'; REGION = WORLD/'dimensions/minecraft/overworld/region'
ED = WS/'Editing'; BK = WS/'백업/03-1'; QA = WS/'QA'
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:6.0f}s]', *a, flush=True)

# ======================= 입력 =======================
z = np.load(ED/'03-1A_현황.npz')
g0 = z['ground'].astype(np.int32); sea = z['sea']; dsea = z['dsea']
H, W = g0.shape
pm = np.load(ED/'03-1A_보존마스크3.npz'); pres0 = pm['preserve']; MK = [pm[f'm{i}'] for i in range(13)]
h8 = np.load(ED/'03-1A_설계높이_9차.npy').astype(np.int32)              # 이 스크립트의 h8 = 이번(9차) 설계 높이장
h7 = np.load(ED/'03-1A_설계높이_7차.npy').astype(np.int32)
A8 = np.load(ED/'03-1A_설계9_보조.npz'); RANGE = A8['range'] | np.load(ED/'03-1A_설계8_보조.npz')['range']
EXP9 = json.loads((ED/'03-1A_탐험_9차.json').read_text(encoding='utf8'))
PATH9 = A8['path']; LEDGE9 = A8['ledges']; LAKE9 = A8['lake']; ICEW9 = A8['icewall']; NE9 = A8['ne_shoulder']
CAVE9 = [(x, zc, EXP9['은신동굴']['공기Y'][0], EXP9['은신동굴']['공기Y'][1]) for x, zc in EXP9['은신동굴']['칸']]
CAIRN9 = [(c['자리'][0], c['자리'][2], c['자리'][1], c['단']) for c in EXP9['돌무더기'] if c['자리']]
own = np.load(WS/'참고/01_owner_W05.npz')['mask'][:H]
AX = np.load(ED/'03-1A_설계6_보조.npz'); RAMP7 = AX['ramp']; RIS = AX['ris_c'] | (AX['band_w'] < -99); WK = AX['wk_c'].astype(np.float32)
RAMP = np.zeros_like(RAMP7)                                              # 8차: 경사로 폐기
A7 = np.load(ED/'03-1A_설계7_보조.npz')
def a7(k): return A7[k]
FACE7o = a7('face_c') | a7('face_s'); TAL7o = a7('talus'); CANY7o = a7('canyon')
LIP7o = (a7('lip_c') | a7('lip_s')) & ~FACE7o
BR7o = a7('beach_r') & ~sea & ~pres0; BS7o = a7('beach_s') & ~sea & ~pres0
RCLR = ndi.binary_dilation(RANGE, iterations=2)                           # 산계를 다시 만든 곳: 7차 절벽·해변 표시 지움
FACE7, TAL7, CANY7, LIP7, BR7, BS7 = (m & ~RCLR for m in (FACE7o, TAL7o, CANY7o, LIP7o, BR7o, BS7o))
D7 = json.loads((ED/'03-1A_설계수치_설계7.json').read_text(encoding='utf8'))
CAVES = [tuple(v) for c in D7['해식동_칸'] for v in c]+CAVE9
# 보존: 설계가 바꾼 m8·m10 칸만 풀어 준다(그 밖의 보존 칸은 블록 단위로 막음)
UNLOCK = (MK[8] | MK[10]) & (h8 != g0) & ~(MK[0] | MK[1] | MK[2] | MK[3] | MK[4] | MK[5] | MK[6] | MK[7] | MK[9] | MK[11] | MK[12])
pres = pres0 & ~UNLOCK
CHG = (h8 != g0) | BR7 | BS7
assert not (CHG & pres).any() and not (CHG & sea).any()
CHG7 = (h7 != g0) | BR7o | BS7o
TPL7 = json.loads((ED/'03-1B_가문비틀.json').read_text(encoding='utf8'))['틀']
TPL8 = json.loads((ED/'03-1B_가문비틀_8차.json').read_text(encoding='utf8'))['틀']
def _key_state(k):
    if '[' not in k: return REG.get(k)
    nm, rest = k.split('[', 1)
    return REG.get(nm, **dict(kv.split('=') for kv in rest[:-1].split(',')))
tpl7_ids = [[(b[0], b[1], b[2], _key_state(b[3])) for b in t['블록']] for t in TPL7]
TPL_ALL = list(tpl7_ids); OFF8 = len(tpl7_ids)
# 새 블록 상태(툰드라 틀·얼음)는 확장층 리전을 다 쓴 뒤에 등록한다: 팔레트 순서(전역 번호 순)가 7차와 같아져 확장층 바이트가 7차와 같게
PICE, ICEB, DPATH, BICE = -10, -11, -12, -13
def ensure8():
    global PICE, ICEB, DPATH, BICE, TOP, FACE
    if len(TPL_ALL) > OFF8: return
    TPL_ALL.extend([[(b[0], b[1], b[2], _key_state(b[3])) for b in t['블록']] for t in TPL8])
    PICE = S('packed_ice'); ICEB = S('ice'); DPATH = S('dirt_path'); BICE = S('blue_ice')
    def m_(a): return np.where(a == -10, PICE, np.where(a == -11, ICEB, np.where(a == -12, DPATH, np.where(a == -13, BICE, a))))
    TOP = m_(TOP); FACE = m_(FACE)
SIZE8 = [t['크기'] for t in TPL8]
ZZ, XX = np.mgrid[0:H, 0:W]
def route_mask(path):
    D = json.loads(path.read_text(encoding='utf8')); R = np.zeros((H, W), bool)
    for r in D['동선']:
        for x, zc, _ in r['좌표']: R[zc, x] = True
    return D, R
DONG, ROUTE = route_mask(ED/'03-1A_동선_9차.json')
DONG7, ROUTE7 = route_mask(ED/'03-1A_동선_7차.json')
ROUTE_D = ndi.distance_transform_edt(~ROUTE); ROUTE_D7 = ndi.distance_transform_edt(~ROUTE7)

# ======================= 블록 상태 =======================
S = lambda n, **p: REG.get(n, **p)
SNOWB = S('snow_block'); SNOW1 = S('snow', layers=1); SNOW2 = S('snow', layers=2)
GRASS = S('grass_block', snowy='false'); GRASS_S = S('grass_block', snowy='true')
POD = S('podzol', snowy='false'); POD_S = S('podzol', snowy='true')
DIRT = S('dirt'); CDIRT = S('coarse_dirt'); STONE = S('stone'); ANDE = S('andesite'); COBB = S('cobblestone')
MCOBB = S('mossy_cobblestone'); GRAV = S('gravel'); TUFF = S('tuff'); SAND = S('sand')
SGRASS = S('short_grass'); FERN = S('fern')
def wall_state(n, s, e, w, mossy):
    c = sum((n, s, e, w)); straight = (n and s and not e and not w) or (e and w and not n and not s)
    return S('mossy_cobblestone_wall' if mossy else 'cobblestone_wall', north='low' if n else 'none', south='low' if s else 'none',
             east='low' if e else 'none', west='low' if w else 'none', up='false' if straight else 'true', waterlogged='false')
PLANT = ('leaves', '_log', '_wood', 'sapling', 'flower', 'tulip', 'poppy', 'dandelion', 'orchid', 'allium',
         'bluet', 'daisy', 'cornflower', 'lily', 'rose', 'peony', 'lilac', 'sunflower', 'bush', 'vine',
         'torch', 'sign', 'fence', 'button', 'carpet', 'kelp', 'seagrass', 'coral', 'ladder', 'lantern',
         'campfire', 'rail', 'sugar_cane', 'bamboo', 'berry', 'pointed_dripstone', 'mushroom', 'banner',
         'head', 'skull', 'pane', 'bars', 'chain', 'door', 'trapdoor', 'pressure_plate', 'frogspawn',
         'propagule', 'roots', 'petals', 'dripleaf', 'spore', 'azalea', 'lichen', 'eyeblossom', 'leaf_litter',
         'cactus_flower', 'firefly')
PLANT_EXACT = {'short_grass', 'tall_grass', 'grass', 'fern', 'large_fern', 'snow', 'dead_bush', 'cobweb',
               'short_dry_grass', 'tall_dry_grass', 'bush', 'cactus', 'fire', 'soul_fire', 'light'}
def kind_of(n):
    if n.endswith('air'): return 0
    if n in ('water', 'lava', 'bubble_column'): return 2
    if n in PLANT_EXACT or any(k in n for k in PLANT): return 1
    return 3
ROCKY = {'stone', 'andesite', 'diorite', 'granite', 'deepslate', 'tuff', 'calcite', 'cobblestone', 'blackstone', 'basalt', 'smooth_basalt'}
def tables():
    nm = REG.names
    kind = np.array([kind_of(n) for n in nm], np.int8)
    tree = np.array([('leaves' in n) or n.endswith('_log') or n.endswith('_wood') for n in nm])
    log_ = np.array([n.endswith('_log') or n.endswith('_wood') for n in nm])
    rocky = np.array([n in ROCKY for n in nm])
    natural_top = np.array([n in ('grass_block', 'podzol', 'mycelium') for n in nm])
    return kind, tree, log_, rocky, natural_top

# ======================= 2D 재질 지도 (전역, 결정적) — 7차와 같은 난수 순서 =======================
log('재질 지도')
rng = np.random.default_rng(3121)
def vnoise(wl, shape=(H, W), r=None):
    r = r or rng
    gh, gw = shape[0]//wl+3, shape[1]//wl+3
    a = ndi.zoom(r.standard_normal((gh, gw)).astype(np.float32), wl, order=1)[:shape[0], :shape[1]]
    return a/np.abs(a).max()
N40, N90, N18 = vnoise(40), vnoise(90), vnoise(18)
R1 = rng.random((H, W), np.float32); R2 = rng.random((H, W), np.float32); R3 = rng.random((H, W), np.float32)
def fields(hmap, chg, rampm):
    HNf = np.where(chg, hmap, g0).astype(np.float32)
    hs = ndi.gaussian_filter(HNf, 3)
    gz_, gx_ = np.gradient(hs); slope = np.hypot(gx_, gz_)
    north = np.clip(gz_/(slope+1e-3), -1, 1)*np.clip(slope*5, 0, 1)
    lap = ndi.gaussian_filter(HNf, 8)-ndi.gaussian_filter(HNf, 2.5)
    valley = -np.clip(-lap/3, -1, 1)
    dhn = np.zeros((H, W), np.float32)
    for sh in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        dhn = np.maximum(dhn, HNf-np.roll(HNf, sh, (0, 1)))
    riser = (ndi.binary_dilation(RIS, iterations=1) | (dhn >= 3)) & ~(WK > 0.5) & ~rampm
    riser |= (XX < 3500) & chg & (slope > 0.42) & (R2 < 0.85)
    return HNf, slope, north, valley, riser
HNf, slope, north, valley, riser = fields(h8, CHG, RAMP)
volc = XX < 2000; twil = (XX >= 2000) & (XX < 3500)
thr = 130 - 9*north + 4*N40 + 2*N18
S_ = (HNf-thr)/24 + 0.85*north + 0.55*np.clip(valley, 0, 1) + 0.45*N90 + 0.2*N18
S_ = np.where(volc, S_-0.5, np.where(twil, S_-0.4, S_))
full_snow = (HNf >= thr) & ~volc & (S_ > -0.35)
resid = ~full_snow & (S_ > -0.8)
frost = ~full_snow & ~resid & (S_ > -1.4)
TOP = np.where(full_snow, SNOWB, GRASS).astype(np.int32)
soil_mix = np.where(R1 < 0.18, CDIRT, np.where(R1 < 0.30, POD, GRASS))
TOP = np.where(~full_snow & ~resid & ~frost, soil_mix, TOP)
TOP = np.where(frost, np.where(R1 < 0.35, CDIRT, np.where(R1 < 0.45, POD, GRASS)), TOP)
TOP = np.where(resid, np.where(R1 < 0.15, CDIRT, GRASS), TOP)
rockmix = np.where(R2 < 0.40, STONE, np.where(R2 < 0.62, ANDE, np.where(R2 < 0.82, GRAV, COBB)))
TOP = np.where(riser, rockmix, TOP)
COV = np.full((H, W), -1, np.int32)
COV = np.where(full_snow & ~riser, np.where(R3 < 0.7, SNOW1, SNOW2), COV)
COV = np.where(full_snow & riser & (R3 < 0.35), SNOW1, COV)
COV = np.where(resid & (R3 < 0.55+0.3*np.clip(S_+0.75, 0, 1)), SNOW1, COV)
COV = np.where(frost & ~riser & (R3 < 0.22+0.2*np.clip(north, 0, 1)), SNOW1, COV)
plain = ~full_snow & ~resid & ~riser
COV = np.where(plain & (COV < 0) & (R3 > 0.90), SGRASS, COV)
COV = np.where(plain & (COV < 0) & (R3 > 0.86) & (R3 <= 0.90), FERN, COV)
SOILD = np.where(R1 < 0.5, 3, 4).astype(np.int32)
FACE = np.where(R3 < 0.42, STONE, np.where(R3 < 0.66, ANDE, np.where(R3 < 0.80, COBB, np.where(R3 < 0.90, GRAV, MCOBB))))
# ---- 8차: 툰드라화(핵심층 X≥4440 + 산계, 남쪽 Z≈1400 노이즈 경계 북쪽) ----
TS = json.loads((ED/'03-1B_툰드라표본.json').read_text(encoding='utf8'))
r8 = np.random.default_rng(8801)
B1, B2, B3 = vnoise(160, r=r8), vnoise(60, r=r8), vnoise(20, r=r8)
N3 = 0.55*B1+0.3*B2+0.15*B3                                                    # 3절 노이즈
ZB = 1400+45*N3/0.6                                                             # 남쪽 경계(바람 고원 기슭 쪽)
TZONE = (XX >= 4440) & (ZZ < ZB) & ~volc & ~twil
TZM = TZONE & CHG & ~sea
special = TAL7 | BR7 | BS7 | CANY7 | LIP7 | FACE7
tz_plain = TZM & ~riser & ~special
Q1 = r8.random((H, W), np.float32); Q2 = r8.random((H, W), np.float32); Q3 = r8.random((H, W), np.float32)
# 점수: 바위(가파름·노이즈), 풀·흙(낮은 골짜기), 얼음(평평한 낮은 오목)
rock_s = np.clip((slope-0.30)/0.25, 0, 1)+0.35*B3+0.25*Q1
gras_s = np.clip((112-HNf)/30, 0, 1)+0.6*np.clip(valley, 0, 1)+0.3*B2+0.2*Q2
gras_s = gras_s+0.55*np.clip(-north, 0, 1)*np.clip((165-HNf)/50, 0, 1)-0.45*np.clip(north, 0, 1)   # 9차: 남향 낮은 사면은 풀·흙, 북향·그늘은 눈
ice_s = np.clip(valley, 0, 1)*np.clip((0.10-slope)/0.10, 0, 1)*np.clip((125-HNf)/40, 0, 1)+0.15*Q3
def frac(m): return float(m.sum())/max(int(tz_plain.sum()), 1)
nTZ = max(int(TZM.sum()), 1)
riser_share = float((TZM & riser).sum())/nTZ
sf = TS['겉면비율']
tgt_rock = max(0.0, (sf['stone']+sf['andesite']+sf['gravel']+sf['tuff'])/100-riser_share)/(1-riser_share)
tgt_gras = (sf['grass_block']+sf['coarse_dirt'])/100/(1-riser_share)
tgt_ice = (sf['packed_ice']+sf['ice'])/100/(1-riser_share)
def top_q(score, m, f):
    v = score[m]
    return np.inf if f <= 0 or not len(v) else np.quantile(v, 1-f)
IS_ROCK = tz_plain & (rock_s >= top_q(rock_s, tz_plain, tgt_rock))
rem = tz_plain & ~IS_ROCK
IS_ICE = rem & (ice_s >= top_q(ice_s, rem, tgt_ice*frac(tz_plain)/max(frac(rem), 1e-6)))
rem &= ~IS_ICE
IS_GRAS = rem & (gras_s >= top_q(gras_s, rem, tgt_gras*frac(tz_plain)/max(frac(rem), 1e-6)))
IS_SNOW = rem & ~IS_GRAS
rk_tot = sf['stone']+sf['andesite']+sf['gravel']+sf['tuff']
rmix8 = np.where(Q2 < sf['stone']/rk_tot, STONE, np.where(Q2 < (sf['stone']+sf['andesite'])/rk_tot, ANDE, np.where(Q2 < (sf['stone']+sf['andesite']+sf['gravel'])/rk_tot, GRAV, TUFF)))
gr_tot = sf['grass_block']+sf['coarse_dirt']
gmix8 = np.where(Q3 < sf['grass_block']/gr_tot, GRASS, CDIRT)
imix8 = np.where(Q1 < sf['packed_ice']/(sf['packed_ice']+sf['ice']), PICE, ICEB)
TOP = np.where(IS_ROCK, rmix8, np.where(IS_ICE, imix8, np.where(IS_GRAS, gmix8, np.where(IS_SNOW, SNOWB, TOP))))
COV = np.where(tz_plain, -1, COV)
COV = np.where(IS_GRAS & (TOP == GRASS) & (Q1 < 0.10), SNOW1, COV)                       # 눈 덮인 풀(눈층) 조금
COV = np.where(IS_GRAS & (TOP == GRASS) & (Q1 > 0.93), SGRASS, COV)                       # 짧은 풀 조금
COV = np.where(TZM & riser & (COV >= 0) & (Q3 < 0.6), -1, COV)                             # 툰드라 오름면은 눈층을 줄임(돌이 드러나게)
snowy_cov = (COV == SNOW1) | (COV == SNOW2)
TOP = np.where(snowy_cov & (TOP == GRASS), GRASS_S, TOP)
TOP = np.where(snowy_cov & (TOP == POD), POD_S, TOP)
# ---- 7차: 절벽·탈루스·해변 재질 ----
RUB = np.where(R2 < 0.30, COBB, np.where(R2 < 0.55, GRAV, np.where(R2 < 0.75, STONE, np.where(R2 < 0.88, ANDE, MCOBB))))
TOP = np.where(TAL7, RUB, TOP); COV = np.where(TAL7, -1, COV)
FACE = np.where(TAL7, RUB, FACE)
BRK = np.where(R1 < 0.42, GRAV, np.where(R1 < 0.66, STONE, np.where(R1 < 0.80, ANDE, np.where(R1 < 0.92, COBB, TUFF))))
TOP = np.where(BR7, BRK, TOP); COV = np.where(BR7, -1, COV)
TOP = np.where(BS7, np.where(R1 < 0.62, SAND, GRAV), TOP); COV = np.where(BS7, -1, COV)
TOP = np.where(CANY7 & ~BS7 & ~BR7, np.where(R2 < 0.45, GRAV, np.where(R2 < 0.75, CDIRT, COBB)), TOP)
lipm = LIP7 & ~TAL7 & ~BR7 & ~BS7
TOP = np.where(lipm, np.where(R1 < 0.15, SNOWB, np.where(R1 < 0.25, STONE, GRASS_S)), TOP)
COV = np.where(lipm & (TOP != STONE), np.where(R3 < 0.75, SNOW1, np.where(R3 < 0.85, SNOW2, -1)), COV)
COV = np.where(lipm & (TOP == STONE) & (R3 < 0.5), SNOW1, COV)
fm = FACE7 & ~TAL7
TOP = np.where(fm, np.where(R1 < 0.45, GRASS_S, np.where(R1 < 0.7, STONE, ANDE)), TOP)
COV = np.where(fm, np.where(R3 < 0.6, SNOW1, -1), COV)
TOP = np.where(((COV == SNOW1) | (COV == SNOW2)) & (TOP == GRASS), GRASS_S, TOP)
TOP = np.where(~((COV == SNOW1) | (COV == SNOW2)) & (TOP == GRASS_S), GRASS, TOP)
# ---- 9차: 동선 거친 흙 정리·P1 협곡·NE 어깨 눈·노면·전망 턱·얼음 호수·빙벽 ----
STAT9 = {}
cdr = (ROUTE_D <= 2) & (TOP == CDIRT) & CHG
STAT9['동선2칸_거친흙→풀·눈'] = int(cdr.sum())
TOP = np.where(cdr, np.where(full_snow, SNOWB, GRASS), TOP)
canm = CANY7 & ~BS7 & ~BR7 & (TOP == CDIRT)
STAT9['P1협곡_거친흙→자갈·조약돌·돌'] = int(canm.sum())
TOP = np.where(canm, np.where(R2 < 0.6, GRAV, np.where(R2 < 0.85, COBB, STONE)), TOP)
dhn9 = np.zeros((H, W), np.float32)
for sh in ((1, 0), (-1, 0), (0, 1), (0, -1)): dhn9 = np.maximum(dhn9, HNf-np.roll(HNf, sh, (0, 1)))
NEm = ndi.binary_dilation(NE9, iterations=3) & CHG & ~sea & ~special
NE_rock = NEm & (dhn9 >= 4)
TOP = np.where(NEm & ~NE_rock, SNOWB, TOP); COV = np.where(NEm & ~NE_rock, np.where(R3 < 0.5, SNOW1, -1), COV)
TOP = np.where(NE_rock, rockmix, TOP); COV = np.where(NE_rock, -1, COV)
riser = np.where(NEm, NE_rock, riser)
STAT9['NE어깨'] = dict(칸=int(NEm.sum()), 바위노두칸=int(NE_rock.sum()))
P9 = PATH9 & CHG
edge9 = ndi.binary_dilation(P9, iterations=1) & ~P9 & CHG & ~LEDGE9 & ~LAKE9
TOP = np.where(P9, DPATH, TOP); COV = np.where(P9, -1, COV)
TOP = np.where(edge9, np.where(R1 < 0.6, SNOWB, GRAV), TOP); COV = np.where(edge9, np.where((R1 < 0.6) & (R3 < 0.5), SNOW1, -1), COV)
LG = LEDGE9 & CHG & ~P9
TOP = np.where(LG, SNOWB, TOP); COV = np.where(LG, np.where(R3 < 0.5, SNOW1, -1), COV)
LK = LAKE9 & CHG; rimk = ndi.binary_dilation(LAKE9, iterations=2) & ~LAKE9 & CHG & ~P9
TOP = np.where(LK, np.where(R1 < 0.7, PICE, ICEB), TOP); COV = np.where(LK, -1, COV)
TOP = np.where(rimk, SNOWB, TOP); COV = np.where(rimk, SNOW1, COV)
IW = ICEW9 & CHG
FACE = np.where(IW, np.where(R2 < 0.6, PICE, BICE), FACE)
STAT9.update(노면칸=int(P9.sum()), 노면가장자리칸=int(edge9.sum()), 전망턱칸=int(LG.sum()), 얼음호수칸=int(LK.sum()), 호수둘레칸=int(rimk.sum()), 빙벽기둥=int(IW.sum()))
CAVEM = np.zeros((H, W), bool)
for x, zc, _, _ in CAVE9: CAVEM[zc, x] = True
STRATA = np.array([STONE, ANDE, TUFF, STONE, COBB, ANDE, TUFF, STONE], np.int32)
SOFF = (N90*6+N40*2).astype(np.int32)
SOILD = np.where(BR7 | BS7, 1, SOILD)
CLIFFCOL = (ndi.binary_dilation(FACE7, iterations=2) | ndi.binary_dilation(CANY7, iterations=4) & ~CANY7) & ~ICEW9
MAT_STAT = dict(툰드라재질칸=int(TZM.sum()), 오름면비율=round(riser_share*100, 1),
                목표=dict(바위=round(tgt_rock*100, 1), 풀흙=round(tgt_gras*100, 1), 얼음=round(tgt_ice*100, 1)), 구차=STAT9)

# ---- 바위 노두 3곳 ----
def outcrops(chg, route_d, rampm):
    OUTC = np.zeros((H, W), np.int32); info = []
    for o in DONG7['암반노두_후보_B단계']['위치']:
        cx_, cz_ = o['X'], o['Z']; best = None
        for dx in range(-14, 15, 2):
            for dz in range(-14, 15, 2):
                x, zc = cx_+dx, cz_+dz
                if route_d[zc-6:zc+7, x-8:x+9].min() < 4 or not chg[zc-5:zc+6, x-7:x+8].all() or rampm[zc-6:zc+7, x-8:x+9].any(): continue
                d = abs(dx)+abs(dz)
                if best is None or d < best[0]: best = (d, x, zc)
        if best is None: info.append(dict(후보=[cx_, cz_], 결과='자리 없음')); continue
        _, x, zc = best; rr = np.random.default_rng(x*31+zc)
        for dz in range(-5, 6):
            for dx in range(-7, 8):
                e = (dx/7.0)**2+(dz/4.5)**2
                if e > 1: continue
                hgt = int(round((1-e)**0.6*4+rr.random()*0.8))
                if hgt >= 1: OUTC[zc+dz, x+dx] = max(OUTC[zc+dz, x+dx], hgt)
        info.append(dict(후보=[cx_, cz_], 자리=[x, zc], 높이최대=int(OUTC[zc-5:zc+6, x-7:x+8].max())))
    return OUTC, info
OUTC, OUT_INFO = outcrops(CHG, ROUTE_D, RAMP)

# ---- 나무 자리: 확장층은 7차 입력으로 7차 목록을 다시 계산해 그대로, 툰드라 구역은 8차 규칙 ----
log('나무 자리')
def trees7():
    HN7, sl7, _, va7, ri7 = fields(h7, CHG7, RAMP7)
    OUT7, _ = outcrops(CHG7, ROUTE_D7, RAMP7)
    rt = np.random.default_rng(777)
    foot = HN7 < 112; vly = va7 > 0.25
    bas_edge = (HN7 >= 84) & (HN7 <= 104) & (sl7 > 0.08)
    zone_w = np.where(foot | vly | bas_edge, 1.0, 0.0)*np.clip((N40+0.15)*2.2, 0, 1)
    cand = CHG7 & ~sea & (HN7 >= 70) & (HN7 <= 136) & (sl7 < 0.42) & ~ri7 & ~ndi.binary_dilation(RAMP7, iterations=4) & \
           (ROUTE_D7 > 5) & (ndi.distance_transform_edt(~pres0) > 3) & (dsea > 8) & (OUT7 == 0) & ~ndi.binary_dilation(OUT7 > 0, iterations=3) & (zone_w > 0.05) & \
           ~ndi.binary_dilation(FACE7o | TAL7o | CANY7o, iterations=5) & ~BR7o & ~BS7o
    cz_l, cx_l = np.nonzero(cand)
    keep = rt.random(len(cz_l)) < zone_w[cz_l, cx_l]*0.035
    cz_l, cx_l = cz_l[keep], cx_l[keep]
    order = rt.permutation(len(cz_l)); occ = np.zeros((H//4+2, W//4+2), bool); T = []
    for k in order:
        zc, x = int(cz_l[k]), int(cx_l[k])
        if occ[zc//4-1:zc//4+2, x//4-1:x//4+2].any(): continue
        occ[zc//4, x//4] = True
        T.append((x, zc, int(rt.integers(len(TPL7))), int(rt.integers(4))))
    return T
T7 = trees7()
TREES = [t for t in T7 if t[0] < 3500]
# 8차 툰드라 가문비: 숲(군락) 노이즈 × 높이(나무선 약 Y185) × 밀도(툰드라 본체 수준)
dens = TS['나무']['밀도_그루per1000칸']/1000.0
grove = np.clip((B2*0.7+B1*0.5+0.25)*1.6, 0, 1)
alt_w = np.clip((188-HNf)/40, 0, 1)*np.clip((HNf-66)/6, 0, 1)
crest = HNf >= ndi.maximum_filter(HNf, 25)-2                                     # 마루(국소 최고 ±2)는 비움
cand8 = TZM & (slope < 0.40) & ~riser & ~special & ~ndi.binary_dilation(FACE7 | TAL7 | CANY7 | LIP7, iterations=5) & (ROUTE_D > 5) & \
        (ndi.distance_transform_edt(~pres) > 3) & (dsea > 8) & (OUTC == 0) & ~ndi.binary_dilation(OUTC > 0, iterations=3) & ~crest & (alt_w > 0) & \
        ~ndi.binary_dilation(IS_ICE, iterations=2) & ~ndi.binary_dilation(LEDGE9 | LAKE9 | CAVEM | PATH9, iterations=6)
w8 = grove*alt_w
cz8, cx8 = np.nonzero(cand8)
pr = w8[cz8, cx8]
pr = pr*(dens*nTZ/max(pr.sum(), 1e-6))*2.4                                       # 간격 규칙으로 빠지는 몫을 보정
rt8 = np.random.default_rng(8877)
keep = rt8.random(len(cz8)) < pr
cz8, cx8 = cz8[keep], cx8[keep]
occ8 = np.zeros((H//4+2, W//4+2), bool); NT8 = 0; SZC = {'작음': 0, '중간': 0, '큼': 0}
idx_by = {s: [i for i, t in enumerate(SIZE8) if t == s] for s in ('작음', '중간', '큼')}
for k in rt8.permutation(len(cz8)):
    zc, x = int(cz8[k]), int(cx8[k])
    hgt = HNf[zc, x]
    pb = np.array([0.30, 0.40, 0.30])+np.array([0.10, 0.0, -0.10])*np.clip((hgt-110)/50, 0, 1)   # 높을수록 작은 나무
    s = ('작음', '중간', '큼')[int(rt8.choice(3, p=pb/pb.sum()))]
    r_ = 2 if s == '큼' else 1
    if occ8[zc//4-r_:zc//4+r_+1, x//4-r_:x//4+r_+1].any(): continue
    ti_ = int(rt8.choice(idx_by[s]))
    if ROUTE_D[zc, x] <= TPL8[ti_]['반지름']+2: continue                          # 수관이 동선 위로 걸치지 않게
    occ8[zc//4, x//4] = True
    TREES.append((x, zc, OFF8+ti_, int(rt8.integers(4)))); NT8 += 1; SZC[s] += 1
log('나무 후보', '확장층(7차 그대로)', len(TREES)-NT8, '툰드라 구역', NT8, SZC)

# ---- 바이옴 목표(4칸 격자) ----
BIOZ = TZONE & ndi.binary_dilation(CHG & ~sea, iterations=6) & ~sea & ~ndi.binary_dilation(MK[7], iterations=12) & (own != 1) & (own != 3)
B_SNP, B_SNT, B_FRP, B_WSH = BIO.get('snowy_plains'), BIO.get('snowy_taiga'), BIO.get('frozen_peaks'), BIO.get('windswept_hills')
HN4 = HNf[::4, ::4][:H//4, :W//4]
bz4 = ndi.zoom(BIOZ.astype(np.float32), 0.25, order=0)[:H//4, :W//4] > 0.5
bz4 = BIOZ[2::4, 2::4][:H//4, :W//4]
HN4 = ndi.uniform_filter(HNf, 4)[2::4, 2::4][:H//4, :W//4]
n4 = N3[2::4, 2::4][:H//4, :W//4]; gr4 = grove[2::4, 2::4][:H//4, :W//4]; ri4 = ndi.uniform_filter(riser.astype(np.float32), 4)[2::4, 2::4][:H//4, :W//4]
BTGT = np.full(bz4.shape, -1, np.int32)
BTGT = np.where(bz4, B_SNP, BTGT)
BTGT = np.where(bz4 & (gr4 > 0.55) & (HN4 < 125+8*n4), B_SNT, BTGT)
BTGT = np.where(bz4 & (ri4 > 0.45) & (HN4 >= 105) & (HN4 < 150), B_WSH, BTGT)
BTGT = np.where(bz4 & (HN4 >= 152+14*n4/0.6), B_FRP, BTGT)
GMIN4 = ndi.minimum_filter(HNf, 4)[2::4, 2::4][:H//4, :W//4] if False else None

# ======================= 리전별 처리 =======================
cz_, cx_ = np.nonzero(CHG | (OUTC > 0))
CHUNKS = set(zip((cx_//16).tolist(), (cz_//16).tolist()))
CM = np.zeros((128, 376), bool)
for a, b in CHUNKS: CM[b, a] = True
LOADC = set((a+i, b+j) for a, b in CHUNKS for i in (-1, 0, 1) for j in (-1, 0, 1) if 0 <= b+j < 128)
REGS = sorted(set((a//32, b//32) for a, b in LOADC), key=lambda t: (t[1], t[0]))
assert all(rz <= 3 for _, rz in REGS)
log('리전', len(REGS), [f'r.{a}.{b}' for a, b in REGS], '청크', len(CHUNKS), '+여유', len(LOADC))

BK.mkdir(parents=True, exist_ok=True)
bk_rows = []
man_path = QA/'03-1B_적용전_리전해시.json'
MAN = json.loads(man_path.read_text(encoding='utf8'))
h7path = QA/'03-1B_8차_리전해시.json'                                   # 9차: 쓰기 전 현재(8차 결과) 리전 해시
if WRITE and not h7path.exists():
    h7path.write_text(json.dumps({p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(REGION.glob('*.mca'))}, indent=0), encoding='utf8')
NEW_BK = []
for rx, rz in REGS:
    src = REGION/f'r.{rx}.{rz}.mca'; dst = BK/src.name
    if not dst.exists():
        if hashlib.sha256(src.read_bytes()).hexdigest() != MAN.get(src.name):
            raise SystemExit(f'{src.name}: 적용 전 해시와 달라 백업할 수 없다 — 중단')
        if WRITE:
            shutil.copy2(src, dst); NEW_BK.append(src.name)
    bk_rows.append([src.name, src.stat().st_size, dst.stat().st_size if dst.exists() else None])
RESTORE = [p.name for p in sorted(BK.glob('*.mca')) if p.name not in {f'r.{a}.{b}.mca' for a, b in REGS}]

YLO, YHI = 30, 320; NY = YHI-YLO                                         # 3차 산맥 꼭대기(Y307)를 읽도록 위를 넓힘
OFF = YLO+64
HALO = 16
STATS = dict(리전={}, 노두=OUT_INFO, 나무후보=len(TREES), 툰드라나무후보=NT8, 툰드라나무크기=SZC, 재질=MAT_STAT, 백업=bk_rows,
             새로백업한리전=NEW_BK, 백업있고이번에안바꾸는리전_되돌림=RESTORE, 산계지운나무성분=[], 산계인공블록=[])
if WRITE:
    for nm_ in RESTORE:
        shutil.copy2(BK/nm_, REGION/nm_)

def sparse_components(coords, Wn):
    key = (coords[:, 0].astype(np.int64)*Wn+coords[:, 1])*Wn+coords[:, 2]
    order = np.argsort(key); ks = key[order]
    src, dst = [], []
    for dy in (-1, 0, 1):
        for dz in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if (dy, dz, dx) <= (0, 0, 0): continue
                nk = ks+(dy*Wn+dz)*Wn+dx
                j = np.searchsorted(ks, nk); j = np.clip(j, 0, len(ks)-1)
                m = ks[j] == nk
                src.append(np.nonzero(m)[0]); dst.append(j[m])
    s = np.concatenate(src); d = np.concatenate(dst); n = len(ks)
    G = coo_matrix((np.ones(len(s), np.int8), (s, d)), shape=(n, n))
    _, lab = connected_components(G, directed=False)
    out = np.empty(n, np.int64); out[order] = lab
    return out
NATURAL_EXTRA = {'ice', 'packed_ice', 'blue_ice', 'snow_block', 'gravel', 'sand', 'sandstone', 'clay', 'dirt', 'coarse_dirt', 'podzol', 'grass_block', 'mud',
                 'cobblestone', 'mossy_cobblestone', 'obsidian', 'bedrock', 'moss_block', 'rooted_dirt', 'dripstone_block', 'amethyst_block', 'budding_amethyst',
                 'powder_snow', 'magma_block', 'red_sand', 'terracotta', 'suspicious_gravel', 'suspicious_sand'}
def is_natural(n): return n in ROCKY or n in NATURAL_EXTRA or n.endswith('_ore') or 'infested' in n or n.startswith('raw_')

HASHCHECK = 'hashcheck' in sys.argv
H7M = json.loads(h7path.read_text(encoding='utf8')) if h7path.exists() else {}
REGS = [r for r in REGS if r[0] <= 6]+[r for r in REGS if r[0] > 6]                # 확장층(화산북·황혼북) 리전 먼저
for rx, rz in REGS:
    rname = f'r.{rx}.{rz}.mca'
    if ONLY and f'r.{rx}.{rz}' not in ONLY: continue
    if rx > 6: ensure8()
    X0, Z0 = rx*512-HALO, rz*512-HALO; Wn = 512+2*HALO
    vol = np.full((NY, Wn, Wn), -1, np.int16)
    roots = {}; raws = {}
    for (cxx, czz) in sorted(LOADC):
        if not (X0 <= cxx*16 < X0+Wn and Z0 <= czz*16 < Z0+Wn): continue
        rxx, rzz = cxx//32, czz//32
        p = REGION/f'r.{rxx}.{rzz}.mca'
        if p.name not in raws:
            raws[p.name] = (BK/p.name).read_bytes() if (BK/p.name).exists() else p.read_bytes()
        b = payload(raws[p.name], 32*(czz % 32)+cxx % 32)
        if b is None: continue
        name, root = parse(b)
        v = chunk_volume(root)
        lz0, lx0 = czz*16-Z0, cxx*16-X0
        vol[:, lz0:lz0+16, lx0:lx0+16] = v[OFF:OFF+NY]
        if (rxx, rzz) == (rx, rz):
            be = set()
            for e in root['block_entities'][1][1]:
                be.add((gint(e, 'x'), gint(e, 'y'), gint(e, 'z')))
            roots[(cxx, czz)] = (name, root, v, be)
    KIND, TREE, LOG, ROCKT, NATTOP = tables()
    loaded = (vol[0] >= 0)
    old = vol.copy()
    V = vol.astype(np.int32); V[V < 0] = AIR
    kind = KIND[V]
    isg = kind == 3
    G = np.where(isg.any(0), NY-1-np.argmax(isg[::-1], axis=0), -1)+YLO
    zv = np.arange(Z0, Z0+Wn); xv = np.arange(X0, X0+Wn)
    inb = ((zv >= 0) & (zv < H))[:, None] & ((xv >= 0) & (xv < W))[None, :]
    def crop(a, fill=0):
        out = np.full((Wn, Wn), fill, a.dtype)
        zi = slice(max(Z0, 0)-Z0, min(Z0+Wn, H)-Z0); xi = slice(max(X0, 0)-X0, min(X0+Wn, W)-X0)
        out[zi, xi] = a[max(Z0, 0):min(Z0+Wn, H), max(X0, 0):min(X0+Wn, W)]
        return out
    chg = crop(CHG, False) & loaded; hn = crop(h8); gg0 = crop(g0)
    mism = chg & (G != gg0)
    st = dict(변경열=int(chg.sum()), 판독불일치열=int(mism.sum()))
    if mism.sum() > max(20, chg.sum()*0.001):
        mz, mx = np.nonzero(mism)
        raise SystemExit(f'{rname}: 현재 월드 지반이 판독과 다르다 {int(mism.sum())}열 — 중단 예 {[(int(a+X0), int(b+Z0), int(G[b, a]), int(gg0[b, a]), REG.keys[int(V[G[b, a]-YLO, b, a])]) for a, b in list(zip(mx, mz))[:8]]}')
    presw = crop(pres, False); own_ = np.zeros((Wn, Wn), bool)
    own_[HALO:HALO+512, HALO:HALO+512] = True
    edit = own_ & loaded & inb
    rangew = crop(RANGE, False) & edit
    # 산계에서 바뀌는 열의 인공 블록(자연 블록·식물 아님) 목록 — 있으면 보고(덮어쓰지 않도록 보존 칸이 막음)
    if rangew.any():
        names_ = REG.names
        natm = np.array([kind_of(n) != 3 or is_natural(n) for n in names_])
        art = ~natm[V] & rangew[None]
        for (yy, zz_, xx_) in zip(*np.nonzero(art)):
            if len(STATS['산계인공블록']) < 200: STATS['산계인공블록'].append([int(xx_+X0), int(yy+YLO), int(zz_+Z0), REG.keys[int(V[yy, zz_, xx_])]])
    # ---- 나무 성분 ----
    tm = TREE[V] & (V != AIR)
    cy, czz_, cxx_ = np.nonzero(tm)
    if len(cy):
        lab = sparse_components(np.stack([cy, czz_, cxx_], 1), Wn)
        touch = chg[czz_, cxx_]; touchp = presw[czz_, cxx_]
        nlab = lab.max()+1
        t_ch = np.bincount(lab, weights=touch, minlength=nlab) > 0
        t_pr = np.bincount(lab, weights=touchp, minlength=nlab) > 0
        nlg = np.bincount(lab, weights=LOG[V[cy, czz_, cxx_]], minlength=nlab); nal = np.bincount(lab, minlength=nlab)
        gz_c = np.clip((Z0+czz_)//16, 0, CM.shape[0]-1); gx_c = np.clip((X0+cxx_)//16, 0, CM.shape[1]-1)
        inC = CM[gz_c, gx_c]
        t_c = np.bincount(lab, weights=inC, minlength=nlab) > 0
        orphan = ((nlg == 0) | (nlg == nal)) & t_c & ~t_pr
        dele = (t_ch & ~t_pr) | orphan
        st['짝없는기존성분_지움'] = int((orphan & ~t_ch).sum())
        m = dele[lab] & edit[czz_, cxx_]
        # 산계(낮춘 3차 산맥) 위 나무: 성분 목록(쌍으로 통째로 지움)
        t_rg = np.bincount(lab, weights=rangew[czz_, cxx_], minlength=nlab) > 0
        for k in np.nonzero(dele & t_rg)[0]:
            mk = lab == k
            STATS['산계지운나무성분'].append([int(cxx_[mk].mean()+X0), int(cy[mk].min()+YLO), int(czz_[mk].mean()+Z0), int(nlg[k]), int(nal[k]-nlg[k])])
        V[cy[m], czz_[m], cxx_[m]] = AIR
        # 지운 나무 위에 얹혀 있던 눈층은 함께 지운다(떠 있게 되지 않게)
        ISSNOW = np.array([n == 'snow' for n in REG.names])
        ya = np.minimum(cy[m]+1, NY-1)
        sn = ISSNOW[V[ya, czz_[m], cxx_[m]]]
        V[ya[sn], czz_[m][sn], cxx_[m][sn]] = AIR
        st['지운나무위_눈층'] = int(sn.sum())
        st['나무_지운성분'] = int(dele.sum()); st['나무_지운블록'] = int(m.sum()); st['나무_보존마스크에걸려지킨성분'] = int((t_ch & t_pr).sum())
    # ---- 지반 ----
    HN = np.where(chg, hn, G)
    top = crop(TOP); cov = crop(COV); soild = crop(SOILD); face = crop(FACE); cliffc = crop(CLIFFCOL, False) & ~crop(TAL7, False); soff = crop(SOFF)
    hnf = HN.astype(np.float32); nbmin = hnf.copy()
    for sh in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        nbmin = np.minimum(nbmin, np.roll(hnf, sh, (0, 1)))
    yi6 = np.clip(G-6-YLO, 0, NY-1)
    deep = np.take_along_axis(V, yi6[None], 0)[0]
    ROCKF = np.where(ROCKT[deep], deep, STONE)
    bepos = set()
    for (cxx, czz), (_, _, _, be) in roots.items():
        for (x, y, zc) in be: bepos.add((y, zc-Z0, x-X0))
    ew = edit & chg & ~presw
    ROCKTOP = np.isin(top, (STONE, ANDE, GRAV, COBB, TUFF, MCOBB))
    ICETOP = np.isin(top, (PICE, ICEB))
    for yi in range(NY):
        y = yi+YLO
        cur = V[yi]
        k = KIND[cur]
        above = y > HN
        clear = ew & above & (k != 0) & ~(TREE[cur])
        new = np.where(clear, AIR, cur)
        d = HN-y
        is_top = ew & (d == 0)
        is_soil = ew & (d > 0) & (d <= soild)
        is_fill = ew & (d > soild) & (y > G)
        new = np.where(is_top, top, new)
        new = np.where(is_soil, np.where(top == SNOWB, DIRT, np.where(ROCKTOP, ROCKF, np.where(top == SAND, SAND, np.where(ICETOP & (d == 1), PICE, DIRT)))), new)
        new = np.where(is_fill, ROCKF, new)
        new = np.where(ew & (d > soild) & (y <= G) & NATTOP[cur], DIRT, new)
        exposed = ew & (d > 0) & (y > nbmin) & ((HN-nbmin) >= 2)
        new = np.where(exposed, np.where(cliffc, STRATA[(y+soff)//3 % 8], face), new)
        V[yi] = new
    yi_c = HN+1-YLO
    okc = ew & (cov >= 0) & (yi_c >= 0) & (yi_c < NY)
    zc_, xc_ = np.nonzero(okc)
    cur = V[yi_c[zc_, xc_], zc_, xc_]
    put = cur == AIR
    V[yi_c[zc_, xc_][put], zc_[put], xc_[put]] = cov[zc_, xc_][put]
    # 노두
    outc = crop(OUTC)
    zo, xo = np.nonzero((outc > 0) & ew)
    nout = 0
    for zc, x in zip(zo, xo):
        for kk in range(1, outc[zc, x]+1):
            yy = HN[zc, x]+kk-YLO
            hsh = (int(x)*73856093 ^ int(yy)*19349663 ^ int(zc)*83492791) % 100
            V[yy, zc, x] = STONE if hsh < 45 else (ANDE if hsh < 75 else (COBB if hsh < 90 else MCOBB)); nout += 1
        yy = HN[zc, x]+outc[zc, x]+1-YLO
        if HN[zc, x]+outc[zc, x] >= 128 and V[yy, zc, x] == AIR: V[yy, zc, x] = SNOW1
    st['노두블록'] = nout
    ncairn = 0
    for (x, _y, zc, k) in CAIRN9:                                          # 돌무더기: 조약돌·돌 번갈아 k단
        lz, lx = zc-Z0, x-X0
        if 0 <= lz < Wn and 0 <= lx < Wn and ew[lz, lx]:
            for kk in range(1, k+1):
                V[HN[lz, lx]+kk-YLO, lz, lx] = COBB if kk % 2 else STONE; ncairn += 1
            if V[HN[lz, lx]+k+1-YLO, lz, lx] != AIR and KIND[V[HN[lz, lx]+k+1-YLO, lz, lx]] == 1: V[HN[lz, lx]+k+1-YLO, lz, lx] = AIR
    st['돌무더기블록'] = ncairn
    ncave = 0
    for (x, zc, y0, y1) in CAVES:
        lz, lx = zc-Z0, x-X0
        if 0 <= lz < Wn and 0 <= lx < Wn and edit[lz, lx] and not presw[lz, lx]:
            for yy in range(y0, y1+1):
                yi = yy-YLO
                if 0 <= yi < NY and V[yi, lz, lx] != AIR:
                    V[yi, lz, lx] = AIR; ncave += 1
    st['해식동_공기블록'] = ncave
    # 나무 심기
    KIND, TREE, LOG, ROCKT, NATTOP = tables()
    planted = 0; skipped = 0; PL = []; p8 = 0
    for (x, zc, ti, rot) in TREES:
        lz, lx = zc-Z0, x-X0
        if not (HALO <= lz < HALO+512 and HALO <= lx < HALO+512): continue
        base = HN[lz, lx]+1-YLO
        okk = True; cells = []
        for (dx, dy, dz, sid_) in TPL_ALL[ti]:
            for _ in range(rot): dx, dz = -dz, dx
            tz, tx, ty = lz+dz, lx+dx, base+dy
            if not (0 <= tz < Wn and 0 <= tx < Wn and 0 <= ty < NY) or not edit[tz, tx] or presw[tz, tx]:
                okk = False; break
            c = V[ty, tz, tx]
            if not (c == AIR or KIND[c] == 1 and not TREE[c]):
                okk = False; break
            if ty <= HN[tz, tx]-YLO:
                okk = False; break
            cells.append((ty, tz, tx, sid_))
        if not okk: skipped += 1; continue
        for ty, tz, tx, sid_ in cells: V[ty, tz, tx] = sid_
        if V[base-1, lz, lx] in (SNOWB, PICE, ICEB): V[base-1, lz, lx] = DIRT
        planted += 1; p8 += int(ti >= OFF8); PL.append([x, int(HN[lz, lx]), zc, ti])
    st['나무_심음'] = planted; st['그중_툰드라틀'] = p8; st['나무_자리없어_건너뜀'] = skipped
    Vold = old.astype(np.int32); Vold[Vold < 0] = AIR
    pm3 = np.broadcast_to(presw[None] | ~edit[None], V.shape)
    nrev = int(((V != Vold) & pm3).sum())
    V = np.where(pm3, Vold, V)
    for (yy, lz, lx) in bepos:
        yi = yy-YLO
        if 0 <= yi < NY and V[yi, lz, lx] != Vold[yi, lz, lx]:
            V[yi, lz, lx] = Vold[yi, lz, lx]; nrev += 1
    st['되돌린블록_보존·범위밖·엔티티'] = nrev
    # ---- 청크 쓰기(블록 + 바이옴) ----
    patches = {}; nblk = 0; nsec = 0; nbsec = 0; nbcell = 0; BCNT = {}
    for (cxx, czz), (name, root, v, be) in roots.items():
        lz0, lx0 = czz*16-Z0, cxx*16-X0
        nv = v.copy(); nv[OFF:OFF+NY] = V[:, lz0:lz0+16, lx0:lx0+16]
        delta = nv != v
        # 바이옴: 4칸 기둥마다 목표가 있으면, 그 기둥 지면 최저 −8 위 칸들을 바꾼다(아래 동굴 바이옴은 그대로)
        bold = chunk_biomes(root); bnew = bold.copy()
        tg = BTGT[czz*4:czz*4+4, cxx*4:cxx*4+4] if czz*4+4 <= BTGT.shape[0] and cxx*4+4 <= BTGT.shape[1] else None
        if tg is not None and (tg >= 0).any():
            hcol = HN[lz0:lz0+16, lx0:lx0+16]
            for bz in range(4):
                for bx_ in range(4):
                    t_ = tg[bz, bx_]
                    if t_ < 0: continue
                    gmin = int(hcol[bz*4:bz*4+4, bx_*4:bx_*4+4].min())
                    c0 = max(0, (gmin-8+64)//4)
                    for c in range(c0, 96):
                        n_, k_ = c//4, (c % 4)*16+bz*4+bx_
                        if bold[n_, k_] >= 0 and bnew[n_, k_] != t_:
                            bnew[n_, k_] = t_; nbcell += 1
            if (bnew != bold).any():
                for t_ in np.unique(bnew[bnew != bold]): BCNT[BIO.names[t_]] = BCNT.get(BIO.names[t_], 0)+int(((bnew == t_) & (bnew != bold)).sum())
        if not delta.any() and (bnew == bold).all(): continue
        nblk += int(delta.sum())
        if delta.any():
            for tag in ('fluid_ticks', 'block_ticks'):
                if tag in root:
                    et, arr = root[tag][1]
                    root[tag] = (9, (et, [e for e in arr if not delta[gint(e, 'y')+64, gint(e, 'z') % 16, gint(e, 'x') % 16]]))
            nsec += store_volume(root, nv, v)
            top_ = 384-np.argmax((nv != AIR)[::-1], axis=0)
            top_[~(nv != AIR).any(0)] = 0
            root['Heightmaps'][1]['WORLD_SURFACE'] = (12, pack_heightmap(top_))
        nbsec += store_biomes(root, bnew, bold)
        patches[32*(czz % 32)+cxx % 32] = serialize(name, root)
    st['바뀐청크'] = len(patches); st['바뀐블록'] = nblk; st['다시쓴섹션'] = nsec; st['바이옴_다시쓴섹션'] = nbsec; st['바이옴_바꾼칸'] = nbcell; st['바이옴_종류별칸'] = BCNT
    if HASHCHECK and patches:
        st['8차해시와같음'] = hashlib.sha256(build_region(raws[rname], patches)).hexdigest() == H7M.get(rname)
    if WRITE and patches:
        raw = raws[rname]
        write_region(REGION/rname, raw, patches)
        st['저장'] = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime((REGION/rname).stat().st_mtime))
    STATS['리전'][rname] = st
    (ED/f'03-1B_심은나무_{rname}.json').write_text(json.dumps(PL), encoding='utf8')
    log(rname, json.dumps(st, ensure_ascii=False))
    del vol, old, V, Vold, kind, isg
(QA/('03-1B_적용_기록.json' if WRITE else '03-1B_적용_시험.json')).write_text(json.dumps(STATS, ensure_ascii=False, indent=1), encoding='utf8')
log('끝', '쓰기' if WRITE else '시험(쓰지 않음)')
