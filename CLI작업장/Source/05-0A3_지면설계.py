"""05-0A3 지면 재질 시안 설계(월드 쓰기 없음). 출발점 = 지금 작업장(05-0A3_전판독 = 백업/05-0A3).
규칙(해결 방안 3-1·3-2·3-3-1)
 - 안산암: 경사 0.6↑ 에서만, 돌·응회암·자갈과 2–16블록 노이즈로 섞음. 경사 0.3–0.6 은 섞임 확률을 경사에 따라 직선으로 올림(문턱 직선 없음). 평지 0.
 - 회백토: 짙은 침엽·짙은 숲(dark_oak·spruce) 수관 장(σ3) 0.45↑ 이고 바이옴이 dark_forest·taiga류일 때만, 블록 단위 섞임 최대 35%.
   옛 덩어리 모양이 남지 않게, 그 자리의 잔디·회백토 모두에 같은 확률을 줌.
 - 거친 흙: 건조 바이옴(사바나·사막 바깥·악지) 바닥에 블록 단위 섞임(평균 약 12%, 최대 30%, 옛 고리와 관계없는 큰 노이즈), 능선, 길 둘레 2–6칸(원래 거친 흙·흙이던 칸).
 - 세 재질을 걷은 자리는 잔디 + 05-0A2 덮개 규칙(풀·큰 풀·고사리·낙엽 깔개·이끼 깔개·꽃밭).
 - ① 화산 서쪽: 회백토·자갈·현무암 고리를 다시 칠함. 화산 지역(1) 경계에서 현무암은 폭이 0–30칸으로 크게 바뀌는 혀 모양만 남기고(용암 흐름처럼),
   그 바깥 몇 칸은 현무암·자갈·잔디가 블록 단위로 섞여 사라짐. 평지는 잔디, 경사는 돌·자갈. 화산 지역 안·용암·구조물은 잠금.
 - ② 사막 바깥: 사막 지역(7) 안·테라코타 8칸 안 잠금. 그 바깥 발치는 폭 0–14칸(굽은 노이즈+경사)만 원래 재질을 블록 섞임으로 남기고, 바깥 평지는 잔디+마른 풀.
 - ③ 엘프 숲: 활엽 수관 아래 회백토·거친 흙·뿌리 흙 → 잔디 + 낙엽 깔개·이끼 깔개·고사리. dark_oak 짙은 수관 아래만 회백토 섞임 ≤35%. 꽃밭·덮개·바이옴 유지.
 - ④ 마른 풀 경계: 식물 종류(마른↔초록)를 바이옴 4칸 칸과 따로, 건조 바이옴 지시값을 σ6으로 흐리고 굽은 노이즈로 흔든 장에서 ±8칸 직선 비율로 정함. 덮개 양 유지(종류만 바꿈).
 - 바이옴은 바꾸지 않는다. 지형 높이·유체·나무 0.
출력: Editing/05-0A3_지면설계.npz·json. 시드 50063. 실행: python -I Source/05-0A3_지면설계.py"""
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
ZONES = {'①화산서쪽': (136, 1536), '②사막바깥': (4290, 2560), '③엘프숲바닥': (900, 2120), '④마른풀경계': (4880, 2560)}
ZS = 256; MG = 48
ALLOWR = ['r.0.3', 'r.8.5', 'r.1.4', 'r.2.4', 'r.9.5', 'r.10.5']
assert 'r.9.3' not in ALLOWR
AL = np.zeros((6000, 6000), bool)
for r_ in ALLOWR:
    rx, rz = map(int, r_.split('.')[1:3]); AL[rz*512:rz*512+512, rx*512:rx*512+512] = True
S, names, bnames = load_read('05-0A3_전')
g = S['g'].astype(np.int32); gid = S['gid'].astype(np.int32); cov = S['cov'].astype(np.int32); fl = S['fl'].astype(np.int32)
top = S['top'].astype(np.int32); tid = S['tid'].astype(np.int32); bio = S['bio'].astype(np.int32); flv = S['flv']
NN = np.array(names, dtype=object); BNO = np.array(bnames, dtype=object)
core = np.load(ED/'03-2A_진단.npz')['core31']
RMAP = region_map()[0]
E16, _ = wind_entry_lock(ED)
KEYS = []; KI = {}
def key(s):
    if s not in KI: KI[s] = len(KEYS); KEYS.append(s)
    return KI[s]
EXCN = np.array([any(k in n for k in ('planks', 'slab', 'stairs', 'bricks', 'wall', 'glass', 'concrete', 'polished', 'chiseled', 'cut_', 'smooth_stone', 'hay', 'crafting',
                                      'bone_block', 'fence', 'lantern', 'torch', 'door', 'carpet', 'wool', 'bed', 'barrel', 'chest', 'rail', 'sign', 'campfire', 'bell')) and n != 'moss_carpet' for n in names])
LOGN = np.array([('_log' in n or '_wood' in n or n in ('mushroom_stem', 'red_mushroom_block', 'brown_mushroom_block')) for n in names])
LEAFN = np.array(['leaves' in n for n in names])
DENSEN = np.array([('leaves' in n) and any(k in n for k in ('spruce', 'pine', 'dark_oak', 'pale_oak')) for n in names])     # 짙은 침엽·짙은 숲 수관
CONIFN = np.array([('spruce' in n or 'pine' in n) and 'leaves' in n for n in names])
TERRN = np.array([n.endswith('terracotta') and 'glazed' not in n for n in names])
PLANTN = np.isin(NN, sum((list(v) for k, v in PLANT_GROUPS.items() if k not in ('눈층', '선인장')), []))
GREEN2DRY = {'short_grass': 'short_dry_grass', 'tall_grass': 'tall_dry_grass', 'fern': 'short_dry_grass', 'large_fern': 'tall_dry_grass', 'bush': 'short_dry_grass'}     # 덤불 무리가 둥근 고사 관목 덩어리로 바뀌지 않게
DRY2GREEN = {'short_dry_grass': 'short_grass', 'tall_dry_grass': 'tall_grass', 'dead_bush': 'bush'}
GROUP = dict(MS.GROUP)
DRYB = {'savanna', 'desert', 'badlands', 'wooded_badlands', 'eroded_badlands', 'savanna_plateau', 'windswept_savanna'}
PODB = {'dark_forest', 'pale_garden', 'taiga', 'snowy_taiga', 'old_growth_spruce_taiga', 'old_growth_pine_taiga', 'grove'}
PAL = {'P': [('short_grass', .49), ('tall_grass', .41), ('fern', .05), ('bush', .05)],
       'F': [('short_grass', .45), ('fern', .30), ('tall_grass', .10), ('bush', .08), ('large_fern', .07)],
       'D': [('fern', .40), ('large_fern', .15), ('short_grass', .25), ('bush', .20)],
       'Y': [('short_dry_grass', .50), ('tall_dry_grass', .32), ('short_grass', .07), ('dead_bush', .06), ('bush', .05)]}
FLP = ['dandelion', 'poppy', 'oxeye_daisy', 'azure_bluet', 'cornflower', 'wildflowers']
DOUBLE = {'tall_grass', 'large_fern', 'sunflower', 'lilac', 'peony', 'rose_bush'}
ROCKMIX = {'wet': [('stone', .35), ('andesite', .30), ('tuff', .15), ('gravel', .20)], 'dry': [('stone', .25), ('andesite', .20), ('gravel', .25), ('coarse_dirt', .30)]}
def warp_noise(shape, sig, amp, rng):
    h, w = shape; base = noise(shape, sig, rng); wx = noise(shape, sig*1.4, rng)*amp; wz = noise(shape, sig*1.4, rng)*amp
    zz, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    return ndi.map_coordinates(base, [np.clip(zz+wz, 0, h-1), np.clip(xx+wx, 0, w-1)], order=1, mode='nearest')
def solve_scale(mod, need, cap=0.95):
    if need <= 0 or mod.sum() == 0: return 0.0
    lo, hi = 0.0, 50.0
    for _ in range(50):
        s = (lo+hi)/2
        if np.clip(s*mod, 0, cap).sum() < need: lo = s
        else: hi = s
    return (lo+hi)/2
def edt_or_inf(mask):
    return ndi.distance_transform_edt(~mask) if mask.any() else np.full(mask.shape, 1e9)
OUT = {}; NUM = {}
rng_master = np.random.default_rng(50063)
for zname, (zx, zz) in ZONES.items():
    zk = zname[0]
    rng = np.random.default_rng(rng_master.integers(1 << 30))
    x0, z0 = zx-MG, zz-MG; x1, z1 = zx+ZS+MG, zz+ZS+MG
    sl = (slice(z0, z1), slice(x0, x1)); hh, ww = z1-z0, x1-x0
    G = g[sl]; GI = gid[sl]; CV = cov[sl]; FL = fl[sl]; TP = top[sl]; TI = tid[sl]; BI = bio[sl]; RM = RMAP[sl]
    GN = NN[GI]; CN = NN[CV]; BN = BNO[BI]
    BOX = np.zeros((hh, ww), bool); BOX[MG:MG+ZS, MG:MG+ZS] = True
    water = FL > G; land = (G > -64) & ~water
    dW = edt_or_inf(water)       # 창 안에 물이 없으면 무한(05-0A2 남은 문제 6 고침)
    nearw = dW <= 12
    rbd_ = np.zeros((hh, ww), bool); rbd_[:, 1:] |= RM[:, 1:] != RM[:, :-1]; rbd_[1:, :] |= RM[1:, :] != RM[:-1, :]
    REFS = {'해안·물가': dW, '지역경계': edt_or_inf(rbd_)}
    path = GN == 'dirt_path'; dpath = edt_or_inf(path)
    snowc = np.isin(GN, ['snow_block', 'powder_snow']) | (CN == 'snow')
    trunk = LOGN[CV]
    struct6 = ndi.binary_dilation(EXCN[GI] | EXCN[CV], iterations=6)
    R7 = RM == 7; R1 = RM == 1
    # 외벽 테라코타 = 사막 지역(7) 안에 절반 이상 걸친 테라코타 덩어리(3×3 연결). 사막 밖 평지 테라코타 조각은 외벽이 아님
    terA = TERRN[GI] & land
    labT, nT = ndi.label(terA, structure=np.ones((3, 3)))
    if nT:
        frac7 = np.bincount(labT.ravel(), weights=R7.ravel().astype(float), minlength=nT+1)/np.maximum(np.bincount(labT.ravel(), minlength=nT+1), 1)
        wallok = frac7 >= 0.5; wallok[0] = False; isTer = wallok[labT]
    else:
        isTer = terA
    dT = edt_or_inf(isTer)
    landmark = R1 | R7 | (dT <= 8)          # ① 화산 지역 / ②④ 사막 지역 안·외벽 테라코타 8칸
    hardlk = E16[sl] | core[sl] | struct6
    lock = ~land | nearw | (dpath <= 2) | hardlk | snowc | trunk | ~AL[sl] | landmark
    Nm1 = noise((hh, ww), 10.0, rng); Nm2 = noise((hh, ww), 9.0, rng)
    # 굽은 여유는 잘라내기(clip) 대신 부드러운 함수로: 노이즈가 포화된 구간에서 같은 거리(곧은 변·나란한 띠)가 생기지 않게
    softlock = (dW <= 12 + 6*np.exp(0.5*Nm1)) | (edt_or_inf(hardlk) <= 4*np.exp(0.5*Nm2))
    # 구역 마스크: 상자 + 굽은 바깥 여유(−3…+20칸), 대상 리전 밖 경계에서는 안쪽으로 4–20칸 굽은 여유
    NW = noise((hh, ww), 10.0, rng); NW2 = noise((hh, ww), 10.0, rng)
    ar_h = np.arange(hh)[:, None] + np.zeros((1, ww)); ar_w = np.arange(ww)[None, :] + np.zeros((hh, 1))
    dbox = np.minimum.reduce([ar_h-MG, MG+ZS-1-ar_h, ar_w-MG, MG+ZS-1-ar_w])
    dforb = ndi.distance_transform_edt(AL[sl])
    # 지수형 여유: 바깥 여유는 20칸에 다가가기만 하고 닿지 않음, 대상 리전 밖 경계 안쪽 여유는 4칸보다 늘 큼 → 어느 값에도 몰리지 않아 곧은 변이 없음
    zf = np.minimum(dbox + (20 - 12*np.exp(-0.45*NW)), dforb - (4 + 9*np.exp(0.6*NW2)))
    ZM = zf > 0
    FADE = np.clip(zf/12, 0, 1).astype(np.float32)
    EDIT = ZM & ~lock & ~softlock
    # ---- 지형·수관 장 ----
    gf = G.astype(np.float32); gs = ndi.gaussian_filter(gf, 1.5)
    gz_, gx_ = np.gradient(gs); slope15 = np.hypot(gz_, gx_)
    gz3, gx3 = np.gradient(ndi.gaussian_filter(gf, 3.0)); slope = np.hypot(gz3, gx3)     # 규칙용 경사(σ3): 1칸 계단 턱을 따라 바위 띠가 생기지 않게
    curv = gf - ndi.gaussian_filter(gf, 4.0)
    N16 = noise((hh, ww), 4.0, rng); N48 = noise((hh, ww), 12.0, rng); N128 = noise((hh, ww), 32.0, rng)
    ridge = (curv + 0.4*N16 > 1.3) & (slope > 0.25) & (slope < 1.0)
    canopy = LEAFN[TI] & (TP > G+2); dense = DENSEN[TI] & (TP > G+2); conif = CONIFN[TI] & (TP > G+2)
    cd3 = ndi.gaussian_filter(canopy.astype(np.float32), 3.0)
    ndense = ndi.gaussian_filter(dense.astype(np.float32), 3.0)
    broadS = ndi.gaussian_filter((canopy & ~conif).astype(np.float32), 4.0)
    grp = np.vectorize(lambda b: GROUP.get(b, 'P'))(BN)
    dryb = np.isin(BN, list(DRYB))
    podb = np.isin(BN, list(PODB))
    # 건조 지시 장(②④ 식물 종류): 건조 바이옴 칸을 σ6으로 흐림 + 굽은 노이즈 → ±8칸 직선 비율
    dryF = ndi.gaussian_filter(dryb.astype(np.float32), 6.0) + 0.22*warp_noise((hh, ww), 10.0, 14.0, rng)
    pdry = np.clip((dryF - 0.5)/0.32 + 0.5, 0, 1)
    udry = ndtr(0.55*noise((hh, ww), 1.5, rng) + 0.85*rng.standard_normal((hh, ww)))     # 블록 단위 + 약한 무리
    want_dry = udry < pdry
    # ---- 다시 칠할 재질 ----
    REP = {'andesite', 'podzol', 'coarse_dirt', 'rooted_dirt', 'dirt'}
    if zk == '①': REP |= {'gravel', 'basalt', 'smooth_basalt', 'blackstone', 'sand'}
    if zk == '②': REP |= {'gravel', 'sand', 'red_sand'}
    if zk == '③': REP |= {'moss_block'}      # 05-0A2 이끼 블록 덩어리(직선 막대 3줄 포함)도 짙은 수관 아래 섞임 바닥으로 다시 칠함
    soil_now = np.isin(GN, ['grass_block', 'podzol', 'coarse_dirt', 'rooted_dirt', 'dirt'])
    covok = (CN == 'air') | PLANTN[CV]        # 위에 풀·꽃·깔개가 있어도 바닥만 바꿈(선인장·사탕수수·줄기 밑은 제외)
    rep = EDIT & np.isin(GN, list(REP)) & covok
    # 회백토 섞임 대상(옛 덩어리와 관계없이 그 자리의 잔디·회백토 모두): 짙은 수관 + dark_forest·taiga류
    # 바이옴 칸 경계(③에서는 지역 경계와 같은 계단선)에서 칼같이 끊기지 않게 바이옴 지시값을 σ6으로 흐리고 굽은 노이즈로 흔듦
    podF = ndi.gaussian_filter(podb.astype(np.float32), 8.0) + 0.35*warp_noise((hh, ww), 8.0, 12.0, rng)
    pod_area = EDIT & (podF > 0.15) & (ndense > 0.45) & ~(slope >= 0.6)
    p_pod = 0.35*np.clip((ndense - 0.45)/0.25, 0, 1)*np.clip((podF - 0.15)/0.6, 0, 1)
    # 거친 흙 섞임 대상: ② 건조 바닥 전체(옛 고리와 관계없는 큰 노이즈), 능선, 길 둘레(원래 거친 흙·흙)
    dry_area = np.zeros((hh, ww), bool); p_co = np.zeros((hh, ww), np.float32)
    if zk == '②':
        # 섞임 세기는 바이옴 경계(지역 경계와 나란함)를 따르지 않게: 아주 크게 흐린 건조 지시(σ24) × 큰 노이즈(σ14)
        dryBig = ndi.gaussian_filter(dryb.astype(np.float32), 24.0)
        dry_area = EDIT & (dryBig > 0.2) & (slope < 0.6)
        p_co = np.where(dry_area, np.clip(0.12 + 0.09*noise((hh, ww), 14.0, rng), 0.0, 0.30)*np.clip((dryBig - 0.2)/0.4, 0, 1), 0).astype(np.float32)
    ridge_co = EDIT & ridge
    p_co = np.where(ridge_co, np.maximum(p_co, 0.25), p_co)
    path_co = EDIT & (dpath > 2) & (dpath <= 6) & np.isin(GN, ['coarse_dirt', 'dirt'])
    p_co = np.where(path_co, np.maximum(p_co, 0.25), p_co)
    # ① 화산 가장자리: 현무암 혀(폭 0–30칸) + 섞여 사라지는 가장자리 / ② 외벽 발치: 폭 8–22칸(굽은 노이즈+경사)
    keep_old = np.zeros((hh, ww), bool); fringe = np.zeros((hh, ww), bool); fringe_mat = np.full((hh, ww), '', dtype=object)
    uk = ndtr(0.5*noise((hh, ww), 1.2, rng) + 0.9*rng.standard_normal((hh, ww)))
    if zk == '①' and R1.any():
        dV = edt_or_inf(R1)
        wb = 8*np.exp(0.7*warp_noise((hh, ww), 12.0, 22.0, rng))      # 혀 폭 약 2–30칸, 어느 값에도 몰리지 않음
        isB = np.isin(GN, ['basalt', 'smooth_basalt', 'blackstone'])
        pb = np.clip((wb - dV)/5 + 0.5, 0, 1)                    # 현무암 남김 확률(가장자리 5칸에 걸쳐 섞이며 줄어듦)
        pg = np.clip((wb + 7 - dV)/5 + 0.5, 0, 1) - pb            # 그 바깥 자갈 섞임
        kb = rep & isB & (uk < pb); keep_old |= kb
        gv = rep & ~kb & (dV <= 40) & (uk < pb + 0.55*pg)
        fringe |= gv; fringe_mat[gv] = 'gravel'
        fringe |= kb
    if zk == '②' and (isTer.any() or R7.any()):
        # 외벽 발치(테라코타 8칸 밖) 폭 0–14칸 + 사막 지역 경계 밖 폭 0–12칸: 원래 재질을 블록 섞임으로 남기며 줄어듦(폭이 굽은 노이즈·경사로 바뀜)
        wn = warp_noise((hh, ww), 10.0, 14.0, rng)
        wsh = warp_noise((hh, ww), 5.0, 8.0, rng)       # 짧은 파장(약 20–30칸)으로 폭이 크게 바뀜 → 외벽과 64칸 넘게 나란한 선이 생기지 않게
        wa = 8 + np.minimum(6*np.exp(0.55*wn + 0.75*wsh + 1.2*np.clip(slope, 0, 1)), 26)      # 잠금(8칸) 밖 약 1–26칸, 가파를수록 넓게
        wr = np.minimum(4*np.exp(0.55*wn + 0.75*wsh + 1.2*np.clip(slope, 0, 1)), 20)
        dR7 = edt_or_inf(R7)
        pa_ = np.maximum(np.clip((wa - dT)/4 + 0.5, 0, 1)*(dT < 1e8), np.clip((wr - dR7)/4 + 0.5, 0, 1)*(dR7 < 1e8))
        ka = rep & (np.minimum(dT, dR7) <= 30) & (uk < pa_) & ~R7
        keep_old |= ka; fringe |= ka
    # ---- 새 바닥 정하기 ----
    newtop = np.where(rep, 'grass_block', GN).astype(object)
    u1 = ndtr(0.5*noise((hh, ww), 1.2, rng) + 0.9*rng.standard_normal((hh, ww)))
    u2 = ndtr(0.5*noise((hh, ww), 1.2, rng) + 0.9*rng.standard_normal((hh, ww)))
    # 경사: 0.6↑ 바위 섞임, 0.3–0.6 확률이 경사에 따라 직선으로 오름
    p_rock = np.clip((slope - 0.3)/0.3, 0, 1)
    rockc = (EDIT & np.isin(GN, list(REP) + ['grass_block']) & (slope >= 0.3)) & (u2 < p_rock)
    rockc &= ~(EDIT & (GN == 'grass_block') & (slope < 0.6))      # 잔디는 0.6↑ 에서만 바위로(완만한 비탈 잔디는 그대로)
    rockc &= covok & ~np.isin(CN, list(set(PLANT_GROUPS['꽃']) | {'wildflowers', 'pink_petals', 'sweet_berry_bush', 'bush', 'firefly_bush', 'dead_bush', 'short_dry_grass', 'tall_dry_grass'}))     # 바위 위에 둘 수 없는 식물 칸은 바위로 안 바꿈
    kind = 'dry' if zk in ('②', '④') else 'wet'
    mats = [a for a, _ in ROCKMIX[kind]]; wts = np.array([b for _, b in ROCKMIX[kind]])
    Fm = np.stack([0.7*noise((hh, ww), 2.0, rng) + 0.5*noise((hh, ww), 6.0, rng) for _ in mats])
    rk = np.argmax(Fm + 1.6*np.log(wts)[:, None, None], 0)
    rock_name = np.array(mats, dtype=object)[rk]
    # 평지·완만: 잔디 + 섞임
    floorable = pod_area & np.isin(GN, ['grass_block', 'podzol', 'moss_block'])
    sel_pod = floorable & (u1 < p_pod)
    p_moss = (0.12/0.35)*p_pod if zk == '③' else np.zeros_like(p_pod)            # ③ 짙은 수관 바닥: 회백토 ≤35% + 이끼 ≤12%, 나머지 잔디
    sel_moss = floorable & ~sel_pod & (u1 >= p_pod) & (u1 < p_pod + p_moss)
    u3 = ndtr(0.8*noise((hh, ww), 1.6, rng) + 0.6*rng.standard_normal((hh, ww)))     # 거친 흙: 블록 단위지만 2–6칸 작은 무리
    sel_co = (rep | dry_area) & ~sel_pod & ~sel_moss & (u3 < p_co) & np.isin(GN, list(REP) + ['grass_block'])
    newtop[pod_area & np.isin(GN, ['podzol', 'moss_block'])] = 'grass_block'
    newtop[sel_pod] = 'podzol'
    newtop[sel_moss] = 'moss_block'
    newtop[sel_co] = 'coarse_dirt'
    newtop[fringe & ~keep_old] = fringe_mat[fringe & ~keep_old]
    newtop[keep_old] = GN[keep_old]
    newtop[rockc & ~keep_old] = rock_name[rockc & ~keep_old]
    newtop[~EDIT] = GN[~EDIT]
    newtop[newtop == ''] = 'grass_block'
    chg_top = newtop != GN
    # ---- 덮개 ----
    newcov = np.full((hh, ww), '', dtype=object)
    stony = np.isin(newtop, ['stone', 'andesite', 'tuff', 'gravel', 'basalt', 'smooth_basalt', 'blackstone', 'sand', 'red_sand'])
    newcov[chg_top & stony & PLANTN[CV]] = 'air'
    soil_after = np.isin(newtop, ['grass_block', 'podzol', 'coarse_dirt', 'moss_block', 'rooted_dirt'])
    can_plant = EDIT & soil_after & (CN == 'air') & ~(slope >= 0.6)
    freed = chg_top & soil_after & (GN != 'grass_block') | (chg_top & (newtop == 'grass_block'))
    # 심을 곳: ①② 구역 안 편집 가능 잔디 전체, ③④ 걷은 자리만
    plant_zone = can_plant & (freed if zk in ('③', '④') else np.ones((hh, ww), bool))
    zgrp = np.full((hh, ww), 'P', dtype=object)
    if zk == '①':
        zgrp[cd3 > 0.3] = 'F'
    elif zk == '②':
        zgrp[:] = np.where(want_dry, 'Y', np.where(cd3 > 0.3, 'F', 'P'))
    elif zk == '③':
        zgrp[:] = np.where(np.isin(grp, ['D']), 'D', np.where(cd3 > 0.2, 'F', 'P'))
    else:
        zgrp[:] = np.where(want_dry, 'Y', 'P')
    uu = rng.random((hh, ww)); uu2 = rng.random((hh, ww))
    # 낙엽 깔개·이끼 깔개(③ 걷은 자리, ① 숲 조각)
    if zk in ('①', '③'):
        Nl = noise((hh, ww), 5.0, rng)
        p_lit = np.clip((broadS - 0.12)*2.6, 0, 0.93)*np.clip(0.8 + 0.25*Nl, 0.4, 1.1)*FADE
        lit = plant_zone & (uu < p_lit)
        seg = np.clip((broadS*5 + 1.2*N16 + 1).astype(int), 1, 4)
        for s_ in range(1, 5): newcov[lit & (seg == s_)] = f'leaf_litter#{s_}'
        mcz = plant_zone & (newcov == '') & (zgrp == 'D') & (ndense > 0.3) & (uu2 < 0.30*FADE)
        newcov[mcz] = 'moss_carpet'
    # 꽃밭(① 열린 초지만, 05-0A2 규칙: 지름 30–150, 1–2종, 고리·길쭉한 띠·가장자리에서 잘린 것 버림)
    patches = []; patch_lab = np.zeros((hh, ww), np.int32)
    if zk == '①':
        PF = warp_noise((hh, ww), 14.0, 30.0, rng)
        gm = EDIT & land & (zgrp == 'P') & ZM & ~trunk      # 꽃밭 모양은 편집 가능한 열린 땅 기준(이미 풀이 난 칸 때문에 구멍이 생기지 않게), 꽃은 심을 수 있는 칸에만
        if gm.sum() > 2000:
            thr = np.quantile(PF[gm], 1-0.16)
            pm = ndi.binary_opening(gm & (PF > thr), iterations=2)
            for rep_ in range(6):
                lab_, n_ = ndi.label(pm); sz_ = np.bincount(lab_.ravel()); dia = 2*np.sqrt(sz_/np.pi)
                big = np.nonzero((dia > 150) & (np.arange(len(sz_)) > 0))[0]
                if not len(big): break
                for j in big: pm &= ~((lab_ == j) & (PF < thr + 0.12*(rep_+1)))
            lab_, n_ = ndi.label(pm); sz_ = np.bincount(lab_.ravel()); dia = 2*np.sqrt(sz_/np.pi)
            for j in range(1, n_+1):
                if dia[j] < 30 or dia[j] > 150: continue
                m_ = lab_ == j
                if (ndi.binary_fill_holes(m_).sum() - sz_[j]) > 0.05*sz_[j]: continue
                zz_, xx_ = np.nonzero(m_); ev = np.linalg.eigvalsh(np.cov(np.stack([zz_, xx_]).astype(float)))
                if np.sqrt(ev[1]/max(ev[0], 1e-6)) > 2.5: continue
                bd_ = m_ & ~ndi.binary_erosion(m_)
                if (bd_ & (FADE < 0.8)).sum() > 0.25*bd_.sum(): continue
                pid = len(patches)+1; patch_lab[m_] = pid
                k1 = rng.integers(len(FLP)); k2 = (k1 + 1 + rng.integers(len(FLP)-1)) % len(FLP)
                patches.append(dict(id=pid, 지름=round(float(dia[j])), 종류=[FLP[k1], FLP[k2]], x=int(xx_.mean())+x0, z=int(zz_.mean())+z0))
            din = ndi.distance_transform_edt(patch_lab > 0)
            pf_p = 0.62*np.clip(din/3.0, 0, 1)**0.7*(0.85 + 0.25*N16)*FADE
            flm = plant_zone & (newcov == '') & (patch_lab > 0) & (uu2 < pf_p)
            Nsp = noise((hh, ww), 4.0, rng)
            for pt in patches:
                m_ = flm & (patch_lab == pt['id']); a, b_ = pt['종류']
                newcov[m_ & (Nsp > -0.67)] = a; newcov[m_ & (Nsp <= -0.67)] = b_
    # 풀(덮개 목표): 상자 안 묶음별
    TGT = {'①': {'P': 0.68, 'F': 0.55}, '②': {'Y': 0.50, 'P': 0.55, 'F': 0.50}, '③': {'D': 0.62, 'F': 0.58, 'P': 0.58}, '④': {'Y': 0.55, 'P': 0.55}}[zk]
    mod = np.clip(1 + 0.45*N128 + 0.3*N48 + 0.2*N16, 0.2, 1.9)*(1 - 0.5*np.clip(slope, 0, 1))*FADE
    hasP0 = PLANTN[CV]
    gsc = {}
    Mbase = BOX & land & ~trunk & soil_after & (freed if zk in ('③', '④') else np.ones((hh, ww), bool)) & ZM
    for gk, t in TGT.items():
        gm = Mbase & (zgrp == gk)
        if gm.sum() < 200: continue
        have = int((gm & ((hasP0 & (newcov != 'air')) | ((newcov != '') & (newcov != 'air')))).sum())
        need = t*gm.sum() - have
        pc = plant_zone & (newcov == '') & (zgrp == gk)
        s = solve_scale(mod[pc & BOX], need)
        gsc[gk] = dict(칸=int(gm.sum()), 있던것=have, 필요=int(need), 심을수있는칸=int((pc & BOX).sum()), 배율=round(s, 3))
        pg = pc & (uu < np.clip(s*mod, 0, 0.95))
        nm_ = [a for a, _ in PAL[gk]]; w_ = np.array([b for _, b in PAL[gk]], np.float64)
        v = 0.65*noise((hh, ww), 5.0, rng) + 0.35*rng.standard_normal((hh, ww)).astype(np.float32); uq = ndtr(v/np.sqrt(0.65**2+0.35**2))
        selq = np.searchsorted(np.cumsum(w_/w_.sum()), uq)
        for i, nm in enumerate(nm_): newcov[pg & (selq == np.minimum(i, len(nm_)-1))] = nm
    # ④(②) 식물 종류 바꿈: 마른 ↔ 초록(덮개 양 유지), 편집 가능 칸
    swap_n = dict(초록to마른=0, 마른to초록=0)
    if zk in ('②', '④'):
        cur = np.where(newcov != '', newcov, CN).astype(object)
        isGreen = np.isin(cur, list(GREEN2DRY)); isDry = np.isin(cur, list(DRY2GREEN))
        sw = EDIT & ~stony
        a = sw & isGreen & want_dry; b = sw & isDry & ~want_dry
        for k_, v_ in GREEN2DRY.items(): newcov[a & (cur == k_)] = v_
        for k_, v_ in DRY2GREEN.items(): newcov[b & (cur == k_)] = v_
        swap_n = dict(초록to마른=int(a.sum()), 마른to초록=int(b.sum()))
    blocked_up = (TP == G+2) | (TP == G+1)
    for a_, b_ in (('tall_grass', 'short_grass'), ('large_fern', 'fern')):
        newcov[(newcov == a_) & blocked_up & (CN != a_)] = b_
    newcov[(newcov != '') & (newcov == CN)] = ''
    # ---- 키 ----
    rot = rng.integers(0, 4, (hh, ww)); FACE = ['north', 'east', 'south', 'west']; amt = rng.integers(1, 5, (hh, ww))
    NT = np.full((hh, ww), -1, np.int32); NC = NT.copy(); NU = NT.copy()
    for nm in np.unique(newtop[chg_top]):
        k = {'grass_block': 'minecraft:grass_block[snowy=false]', 'podzol': 'minecraft:podzol[snowy=false]', 'basalt': 'minecraft:basalt[axis=y]'}.get(nm, 'minecraft:'+nm)
        NT[chg_top & (newtop == nm)] = key(k)
    for zz_, xx_ in zip(*np.nonzero(newcov != '')):
        nm = newcov[zz_, xx_]
        if nm.startswith('leaf_litter#'): k = f"minecraft:leaf_litter[facing={FACE[rot[zz_, xx_]]},segment_amount={nm.split('#')[1]}]"
        elif nm == 'wildflowers': k = f"minecraft:wildflowers[facing={FACE[rot[zz_, xx_]]},flower_amount={amt[zz_, xx_]}]"
        elif nm in DOUBLE:
            k = f'minecraft:{nm}[half=lower]'; NU[zz_, xx_] = key(f'minecraft:{nm}[half=upper]')
        else: k = 'minecraft:'+nm
        NC[zz_, xx_] = key(k)
    # ---- 설계 단계 자체 수치 ----
    def three(nmap, msk):
        r = {}
        for m in ('andesite', 'podzol', 'coarse_dirt'):
            mm = (nmap == m) & msk; fl_ = mm & (slope < 0.3)
            lab, n = ndi.label(fl_); sz = np.bincount(lab.ravel())[1:] if n else np.zeros(0, int)
            r[m] = dict(칸=int(mm.sum()), 평지비율=round(float(fl_.sum())/max(mm.sum(), 1), 3), 평지600덩어리=int((sz >= 600).sum()), 평지최대덩어리=int(sz.max()) if len(sz) else 0)
        return r
    meas = ZM & land & ~landmark
    NUM[zname] = dict(바닥바뀐칸=int(chg_top.sum()), 덮개바뀐칸=int((NC >= 0).sum()), 세재질_전=three(GN, meas), 세재질_후=three(newtop, meas),
                      세재질_후_편집칸만=three(newtop, meas & EDIT), 새바닥종류={k: int(v) for k, v in zip(*np.unique(newtop[chg_top].astype(str), return_counts=True))},
                      덮개종류={k: int(v) for k, v in zip(*np.unique(np.where(np.char.startswith(newcov[newcov != ''].astype(str), 'leaf_litter'), 'leaf_litter', newcov[newcov != ''].astype(str)), return_counts=True))},
                      종류바꿈=swap_n, 꽃밭=patches, 풀배율=gsc, 구역칸=int(ZM.sum()), 편집가능칸=int(EDIT.sum()), 회백토섞임구역칸=int(pod_area.sum()), 건조섞임구역칸=int(dry_area.sum()),
                      현무암남김=int(keep_old.sum()) if zk == '①' else None, 외벽발치남김=int(keep_old.sum()) if zk == '②' else None)
    MIX = pod_area | dry_area | ridge_co | path_co | fringe | (slope >= 0.3)      # 규칙상 섞임이 허용된 칸(반점 검사에서 지형 이유로 봄)
    OUT[zname] = dict(x0=x0, z0=z0, NT=NT, NC=NC, NU=NU, ZM=ZM, EDIT=EDIT, lock=lock | softlock, LANDMARK=landmark, MIX=MIX, PATCH=patch_lab, PDRY=pdry.astype(np.float32))
    log(zname, json.dumps({k: v for k, v in NUM[zname].items() if k not in ('꽃밭',)}, ensure_ascii=False)[:2500])
arr = {}
for k, v in OUT.items():
    for a in ('NT', 'NC', 'NU', 'ZM', 'EDIT', 'lock', 'LANDMARK', 'MIX', 'PATCH', 'PDRY'): arr[f'{k}|{a}'] = v[a]
np.savez_compressed(ED/'05-0A3_지면설계.npz', **arr)
(ED/'05-0A3_지면설계.json').write_text(json.dumps(dict(KEYS=KEYS, 구역={k: dict(x0=v['x0'], z0=v['z0'], 상자=[ZONES[k][0], ZONES[k][1], ZS]) for k, v in OUT.items()},
                                                   수치=NUM), ensure_ascii=False, indent=1, default=str), encoding='utf8')
log('끝')
