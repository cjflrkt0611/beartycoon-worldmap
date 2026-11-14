"""03-2B3 공통 정의(동부·중앙 묶음): 접경 유형·진행도·목표·바닥/지표식물 분류(03-2A 1.2 측정 정의). 설계·검수·그림이 함께 쓴다.
유형 (p = 0 이 예고대 쪽 지역 A, 03-2A 1.2 정의. W11 짝은 a*100+b, p = d(a)/(d(a)+d(b)) 이고 a 가 A 라 뒤집을 필요 없음)
  LD 로비→사막 : W6 + W11 로비–사막 짝(607).  p = d로비/(d로비+d사막)
  WD 바람→사막 : W8 + W11 바람–사막 짝(507).  p = d바람/(d바람+d사막)
  TL 황혼→로비 : W11 황혼–로비 짝(306).       p = d황혼/(d황혼+d로비)  (바닥은 양쪽 다 잔디라 서명 구분 불가 — 나무·바이옴만)
물리 분류(열): 1 잔디·흙 2 거친 흙 3 암반 4 눈·얼음 5 진흙 6 포드졸 7 자갈 8 점토 9 이끼 블록 10 모래·사암 11 테라코타(모든 색) 0 기타(길·구조물)
측정 분류(03-2A 1.2 표)
  LD: 1 = 잔디·흙(잔디·흙·거친 흙·포드졸·이끼), 2 = 테라코타, 3 = 모래·자갈
  WD: 1 = 잔디·흙, 2 = 침식 암반(돌·자갈), 3 = 테라코타·모래
  지표 식물(LD·WD): 1 = 푸른 풀·꽃, 2 = 마른 풀·고사 관목, 3 = 선인장·맨 모래/테라코타(식물 없음)
"""
import numpy as np
from scipy import ndimage as ndi
TYPES = ('LD', 'WD', 'TL')
TNAME = {'LD': 'W6·로비–사막(W11 포함)', 'WD': 'W8·바람–사막(W11 포함)', 'TL': 'W11 황혼–로비'}
ALLOW = ('r.4.4 r.4.5 r.5.3 r.5.4 r.5.5 r.6.3 r.6.4 r.6.5 r.6.6 r.6.7 r.7.3 r.7.4 r.7.5 r.7.6 r.7.7 r.8.4 r.8.5 r.8.6 r.8.7 r.8.8 r.9.3 r.9.4 r.9.5 '
         'r.9.8 r.10.3 r.10.4 r.10.5 r.10.6 r.10.7 r.10.8 r.11.3 r.11.4 r.11.5 r.11.6 r.11.7 r.11.8').split()
FLOOR_T = {'LD': [(75, 15, 10), (45, 30, 25), (15, 35, 50)],
           'WD': [(60, 35, 5), (30, 40, 30), (5, 35, 60)]}
PLANT_T = {'LD': [(70, 25, 5), (40, 35, 25), (10, 30, 60)],
           'WD': [(60, 35, 5), (30, 45, 25), (5, 40, 55)]}
TL_SIG_T = (80, 50, 20)          # 황혼 서명(단풍 활엽) 비율 목표
TWI = ('maple', 'copper', 'amber', 'russet', 'olive')
SNOWYB = ('snowy_plains', 'snowy_taiga', 'frozen_peaks', 'snowy_slopes', 'frozen_river', 'ice_spikes', 'grove', 'jagged_peaks', 'snowy_beach', 'frozen_ocean')
def interp3(pv, vals):
    return np.interp(pv, [0.15, 0.5, 0.85], vals)
def allow_mask(H=6000, W=6000):
    AM = np.zeros((12, 12), bool)
    for r in ALLOW:
        a, b = map(int, r.split('.')[1:3]); AM[b, a] = True
    return np.repeat(np.repeat(AM, 512, 0), 512, 1)[:H, :W]
def domains(wz, pair):
    return {'LD': (wz == 6) | ((wz == 11) & (pair == 607)),
            'WD': (wz == 8) | ((wz == 11) & (pair == 507)),
            'TL': (wz == 11) & (pair == 306)}
def p_common(p, wz, pair):
    return p.astype(np.float32).copy()
def zone_of(p):
    return np.where(p < 0.3, 1, np.where(p <= 0.7, 2, 3)).astype(np.uint8)
PH_N = {1: ('grass_block', 'dirt', 'rooted_dirt', 'mycelium'), 2: ('coarse_dirt',), 3: ('stone', 'andesite', 'cobblestone', 'mossy_cobblestone', 'diorite',
        'granite', 'calcite', 'tuff', 'deepslate', 'dripstone_block', 'basalt', 'smooth_basalt', 'polished_basalt', 'blackstone', 'magma_block', 'obsidian'),
        4: ('snow_block', 'powder_snow', 'ice', 'packed_ice', 'blue_ice'), 5: ('mud',), 6: ('podzol',), 7: ('gravel',), 8: ('clay',), 9: ('moss_block',),
        10: ('sand', 'red_sand', 'sandstone', 'red_sandstone', 'smooth_sandstone'), 11: ()}
def phys_map(gid, cov, names):
    lut = np.zeros(len(names), np.uint8)
    for k, ns in PH_N.items():
        for i, n in enumerate(names):
            if n in ns: lut[i] = k
    for i, n in enumerate(names):
        if n == 'terracotta' or n.endswith('_terracotta') and 'glazed' not in n: lut[i] = 11
    snowl = np.array([n == 'snow' for n in names])
    ph = lut[gid]
    ph = np.where((ph > 0) & (ph != 5) & snowl[cov], 4, ph).astype(np.uint8)
    return ph
def meas_cls(t, ph):
    G = np.isin(ph, (1, 2, 6, 9))
    if t == 'LD':
        return np.select([G, ph == 11, np.isin(ph, (10, 7))], [1, 2, 3], 0).astype(np.uint8)
    if t == 'WD':
        return np.select([G, np.isin(ph, (3, 7)), np.isin(ph, (11, 10))], [1, 2, 3], 0).astype(np.uint8)
    return np.zeros(ph.shape, np.uint8)
GREEN_N = ('short_grass', 'tall_grass', 'fern', 'large_fern', 'poppy', 'dandelion', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'allium', 'blue_orchid', 'lilac',
           'peony', 'rose_bush', 'sunflower', 'red_tulip', 'orange_tulip', 'white_tulip', 'pink_tulip', 'pink_petals', 'firefly_bush', 'bush', 'wildflowers',
           'lily_of_the_valley')
DRY_N = ('short_dry_grass', 'tall_dry_grass', 'dead_bush')
def plant_cls(cov, ph, names):
    """지표 식물 3분류(03-2A 1.2): 1 푸른 풀, 2 마른 풀·관목, 3 선인장 또는 맨 모래·테라코타. 0 = 분모 밖(식물 없는 잔디 등)"""
    nm = np.array(names, dtype=object)
    gr = np.isin(nm, GREEN_N); dr = np.isin(nm, DRY_N); ca = nm == 'cactus'; air = np.array([n == 'air' or n.endswith('_air') for n in names])
    out = np.zeros(cov.shape, np.uint8)
    out[gr[cov]] = 1; out[dr[cov]] = 2; out[ca[cov]] = 3
    out[(out == 0) & np.isin(ph, (10, 11)) & air[cov]] = 3
    return out
def zone_table(t, cls, dom, p, den, T=None):
    T = T or FLOOR_T[t]
    out = {}
    z = zone_of(p)
    for zi, zn in ((1, '예고대'), (2, '혼합대'), (3, '진입대')):
        m = dom & den & (z == zi) & (cls > 0)
        c = np.bincount(cls[m], minlength=4)[1:]
        tot = max(int(c.sum()), 1)
        out[zn] = dict(값=[round(x/tot*100, 1) for x in c], 분모=int(c.sum()), 목표=list(T[zi-1]))
        out[zn]['차'] = [round(a-b, 1) for a, b in zip(out[zn]['값'], out[zn]['목표'])]
    return out
def tree_base(lognames):
    return np.array([l.replace('stripped_', '').split('_log')[0].split('_wood')[0] for l in lognames], dtype=object)
def trans_overlap(cls, bidx, m, loc=False):
    """재질 전환선(σ24 평균 0.5 등치선)과 바이옴 경계가 8블록 안에서 나란한 최장 길이(블록). b22_접경.trans_overlap 과 같은 계산.
    loc=True 면 (길이, 최장 조각 중심 x, z, 64 이상 조각 수)"""
    sub = (slice(None, None, 4), slice(None, None, 4)); mm = m[sub]
    fidx = np.where(cls == 1, 0.0, np.where(cls == 2, 0.5, np.where(cls == 3, 1.0, np.nan)))
    def field(a):
        a = np.where(mm, a[sub], np.nan); wgt = (~np.isnan(a)).astype(float); a0 = np.nan_to_num(a)
        num = ndi.gaussian_filter(a0, 6); den = ndi.gaussian_filter(wgt, 6)
        return np.where(den > 0.05, num/np.maximum(den, 1e-6), np.nan)
    def contour(f):
        a = f >= 0.5; v = ~np.isnan(f); e = np.zeros_like(a)
        e[:-1] |= (a[:-1] != a[1:]) & v[:-1] & v[1:]; e[:, :-1] |= (a[:, :-1] != a[:, 1:]) & v[:, :-1] & v[:, 1:]
        return e & mm
    ff = np.where(m, fidx, np.nan); bf = np.where(m, bidx, np.nan)
    cf, cb = contour(field(ff)), contour(field(bf))
    near = cf & ndi.binary_dilation(cb, iterations=2); lab, n = ndi.label(near, structure=np.ones((3, 3)))
    if n == 0: return (0, -1, -1, 0) if loc else 0
    sz = np.bincount(lab.ravel())[1:]*4
    if not loc: return int(sz.max())
    k = int(np.argmax(sz))+1; zz, xx = np.nonzero(lab == k)
    return (int(sz.max()), int(xx.mean()*4), int(zz.mean()*4), int((sz >= 64).sum()))
WIND_OX, WIND_OZ, WIND_N = 4104, 1054, 1792
def wind_entry_lock(ED, H=6000, W=6000, R=16):
    """바람 진입로와 공사 흔적(04-1A: E1–E6 범위 상자, 복구 바뀌는 열, 인공 블록, 다리 끊김, 동굴 입구 M1·M2, R12 협곡 길 끝) + 둘레 R칸.
    큐 0014(04-1)에서 원본 기준으로 지우고 복구할 곳이라 B3는 건드리지 않는다."""
    m = np.zeros((H, W), bool)
    for (x0, z0, x1, z1) in ((4405, 2062, 4436, 2100), (5340, 2244, 5362, 2262), (4744, 1265, 4760, 1352), (4893, 2236, 5205, 2398),
                             (5268, 2108, 5592, 2292), (4335, 1866, 4440, 1950), (4337, 2090, 4436, 2104), (4633, 1869, 4639, 1872), (5201, 2173, 5206, 2179)):
        m[z0:z1+1, x0:x1+1] = True
    for (x, z) in ((4314, 1977), (5352, 2251), (4303, 1977)):
        m[z-3:z+4, x-3:x+4] = True
    try:
        C = np.load(ED/'04-1A_복구.npz')
        sub = C['changed'] | C['gap']
        m[WIND_OZ:WIND_OZ+WIND_N, WIND_OX:WIND_OX+WIND_N] |= sub[:H-WIND_OZ, :W-WIND_OX]
    except FileNotFoundError:
        pass
    try:
        P = np.load(ED/'04-1A_인공블록.npy').astype(int)
        m[P[:, 2], P[:, 0]] = True
    except FileNotFoundError:
        pass
    core = m.copy()
    return ndi.distance_transform_edt(~m) <= R, core
def wind_wall_zone(g, own, R=12):
    """바람 고원 외벽 둘레: 바람 본체(owner 5) 안 높은 몸체(지반 Y140 이상)에서 R칸 안(몸체 밖). 새 나무 금지 구역."""
    body = (own == 5) & (g >= 140)
    body = ndi.binary_opening(body, iterations=2)
    return (ndi.distance_transform_edt(~body) <= R) & ~body, body
