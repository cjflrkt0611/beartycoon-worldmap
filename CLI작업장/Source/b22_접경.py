"""03-2B2 공통 정의(서부 묶음): 접경 유형·진행도·목표·바닥/나무 분류(측정 정의). 설계·검수·그림이 함께 쓴다.
유형 (p = 0 이 예고대 쪽 지역 A, 03-2A 1.2 정의)
  VE 엘프→화산 : W1 + W11 화산–엘프 짝(102).  W1 p = d엘프/(d엘프+d화산), W11 102 는 03-2A에서 d화산 기준이라 1−p 로 뒤집어 같은 방향으로 잇는다.
  LE 로비→엘프 : W4.                           p = d로비/(d로비+d엘프)
  ES 엘프→늪   : W7 + W11 엘프–쌍둥이산·늪 짝(212). p = d엘프/(d엘프+d늪) (W7·W11 같은 방향)
  LS 로비→늪   : W11 로비–쌍둥이산·늪 짝(612).  p = d로비/(d로비+d늪)
물리 분류(열): 1 잔디·흙 2 거친 흙 3 암반 4 눈·얼음 5 진흙 6 포드졸 7 자갈 8 점토 9 이끼 블록 10 모래 0 기타(길·구조물)
측정 분류(03-2A 1.2 표)
  VE: 1 = 잔디·포드졸·이끼, 2 = 거친 흙·자갈·점토, 3 = 암반·눈
  LE: 1 = 잔디·포드졸·이끼, 2 = 거친 흙·자갈·모래·점토, 3 = 암반
  ES·LS: 3 = 진흙·물(바다 아님), 2 = 물·진흙 8칸 안 흙 또는 거친 흙·점토, 1 = 그 밖 흙(숲 잔디)
"""
import numpy as np
from scipy import ndimage as ndi
TYPES = ('VE', 'LE', 'ES', 'LS')
TNAME = {'VE': 'W1·화산–엘프(W11 포함)', 'LE': 'W4·로비–엘프', 'ES': 'W7·엘프–늪(W11 포함)', 'LS': 'W11 로비–늪'}
ALLOW = ('r.0.0 r.0.1 r.0.2 r.0.3 r.0.4 r.0.5 r.0.6 r.0.7 r.1.3 r.1.4 r.1.6 r.1.7 r.1.8 r.2.3 r.2.4 r.2.6 r.2.7 r.2.8 r.2.9 r.3.3 r.3.4 r.3.5 '
         r'r.3.6 r.3.9 r.4.4 r.4.5 r.4.6 r.4.7 r.4.8 r.5.5 r.5.6 r.5.7').split()
FLOOR_T = {'VE': [(75, 15, 10), (50, 20, 30), (20, 25, 55)],
           'LE': [(20, 25, 55), (30, 30, 40), (55, 25, 20)],      # 사용자 결정 ② 뒤집기
           'ES': [(50, 40, 10), (20, 35, 45), (5, 25, 70)],
           'LS': [(50, 40, 10), (20, 35, 45), (5, 25, 70)]}
TREE_T = {'VE': [(70, 25, 5), (45, 35, 20), (15, 35, 50)],
          'LE': [(50, 40, 10), (20, 35, 45), (5, 20, 75)],
          'ES': [(50, 40, 10), (20, 35, 45), (5, 25, 70)],
          'LS': [(50, 40, 10), (20, 35, 45), (5, 25, 70)]}
TREE_NAME = {'VE': ('엘프(짙은참나무·참나무)', '창백한 나무(자작)', '화산 고목(가문비·수관 없음)'),
             'LE': ('로비 참나무', '산록(자작·가문비)', '엘프 가장자리(짙은참나무)'),
             'ES': ('엘프(짙은참나무)', '습윤 산록(물가 6칸 밖 활엽)', '늪 수목(물가 6칸 안)'),
             'LS': ('엘프(짙은참나무)', '습윤 산록(물가 6칸 밖 활엽)', '늪 수목(물가 6칸 안)')}
def interp3(pv, vals):
    return np.interp(pv, [0.15, 0.5, 0.85], vals)
def allow_mask(H=6000, W=6000):
    AM = np.zeros((12, 12), bool)
    for r in ALLOW:
        a, b = map(int, r.split('.')[1:3]); AM[b, a] = True
    return np.repeat(np.repeat(AM, 512, 0), 512, 1)[:H, :W]
def domains(wz, pair):
    return {'VE': (wz == 1) | ((wz == 11) & (pair == 102)),
            'LE': wz == 4,
            'ES': (wz == 7) | ((wz == 11) & (pair == 212)),
            'LS': (wz == 11) & (pair == 612)}
def p_common(p, wz, pair):
    """유형 방향으로 맞춘 진행도(0 = 예고대 쪽)"""
    q = p.astype(np.float32).copy()
    m = (wz == 11) & (pair == 102); q[m] = 1-q[m]
    return q
def zone_of(p):
    return np.where(p < 0.3, 1, np.where(p <= 0.7, 2, 3)).astype(np.uint8)
PH_N = {1: ('grass_block', 'dirt', 'rooted_dirt', 'mycelium'), 2: ('coarse_dirt',), 3: ('stone', 'andesite', 'cobblestone', 'mossy_cobblestone', 'diorite',
        'granite', 'calcite', 'tuff', 'deepslate', 'dripstone_block', 'basalt', 'smooth_basalt', 'polished_basalt', 'blackstone', 'magma_block', 'obsidian'),
        4: ('snow_block', 'powder_snow', 'ice', 'packed_ice', 'blue_ice'), 5: ('mud',), 6: ('podzol',), 7: ('gravel',), 8: ('clay',), 9: ('moss_block',),
        10: ('sand', 'red_sand')}
def phys_map(gid, cov, names):
    lut = np.zeros(len(names), np.uint8)
    for k, ns in PH_N.items():
        for i, n in enumerate(names):
            if n in ns: lut[i] = k
    snowl = np.array([n == 'snow' for n in names])
    ph = lut[gid]
    ph = np.where((ph > 0) & (ph != 5) & snowl[cov], 4, ph).astype(np.uint8)
    return ph
def wet_src(ph, water, sea):
    return (water & ~sea) | (ph == 5)
def meas_cls(t, ph, water=None, sea=None, dwet=None):
    """측정 분류 1·2·3 (0 = 분모 밖). ES·LS 는 물(바다 아님)도 3."""
    G = np.isin(ph, (1, 6, 9))
    if t == 'VE':
        return np.select([G, np.isin(ph, (2, 7, 8)), np.isin(ph, (3, 4))], [1, 2, 3], 0).astype(np.uint8)
    if t == 'LE':
        return np.select([G, np.isin(ph, (2, 7, 10, 8)), ph == 3], [1, 2, 3], 0).astype(np.uint8)
    wet = wet_src(ph, water, sea)
    soil = (G | (ph == 2) | (ph == 8)) & ~wet
    out = np.zeros(ph.shape, np.uint8)
    out[soil & (dwet > 8)] = 1
    out[soil & ((dwet <= 8) | (ph == 2) | (ph == 8))] = 2
    out[wet] = 3
    return out
def zone_table(t, cls, dom, p, den):
    out = {}
    z = zone_of(p)
    for zi, zn in ((1, '예고대'), (2, '혼합대'), (3, '진입대')):
        m = dom & den & (z == zi) & (cls > 0)
        c = np.bincount(cls[m], minlength=4)[1:]
        tot = max(int(c.sum()), 1)
        out[zn] = dict(값=[round(x/tot*100, 1) for x in c], 분모=int(c.sum()), 목표=list(FLOOR_T[t][zi-1]))
        out[zn]['차'] = [round(a-b, 1) for a, b in zip(out[zn]['값'], out[zn]['목표'])]
    return out
def tree_base(lognames):
    return np.array([l.replace('stripped_', '').split('_log')[0].split('_wood')[0] for l in lognames], dtype=object)
def tree_cls(t, base, crowned, wet6):
    """나무 측정 분류(03-2A 1.2 표). base: 줄기 수종, wet6: 물·진흙 6칸 안"""
    dark = (base == 'dark_oak') | (base == 'mushroom_stem'); oak = base == 'oak'; birch = base == 'birch'; spr = base == 'spruce'
    if t == 'VE':
        return np.where(dark | (oak & crowned), 1, np.where(birch, 2, np.where(spr | ~crowned, 3, 0))).astype(np.uint8)
    if t == 'LE':
        return np.where(dark, 3, np.where(oak, 1, np.where(birch | spr, 2, 0))).astype(np.uint8)
    return np.where(dark, 1, np.where(wet6 & (oak | birch), 3, np.where(oak | birch | spr, 2, 0))).astype(np.uint8)
def trans_overlap(cls, bidx, m):
    """재질 전환선(측정 분류 1→0, 2→0.5, 3→1 의 σ24블록 평균 0.5 등치선)과 바이옴 경계(같은 방식)가 8블록 안에서 나란한 최장 길이(블록).
    03-2B1보정_검수.py 전환선 겹침과 같은 계산(4블록 격자)."""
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
    if n == 0: return 0
    return int((np.bincount(lab.ravel())[1:]*4).max())
