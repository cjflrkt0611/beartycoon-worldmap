"""05-0A2 강도 시험 지면 설계(월드 쓰기 없음). 05-0A_지면설계.py 를 바탕으로 양·대비를 크게 올림. 출발점 = 05-0A 전 판독(05-0A_판독.npz = 백업/05-0시험).
바뀐 점
 - 구역 마스크: 상자 가장자리 밖까지(−3…+20칸, 굽은 노이즈), 허용 9리전 밖 경계에서는 굽은 여유 2–26칸.
 - 잠금: 지시 목록(물가 12·길 2·구조물 6·진입로 16·동굴①16·03-1 핵심층)+눈·밑동. 03-2/04-1 바뀐 열 잠금은 뺌.
   물가·진입로·핵심층·구조물 잠금 경계에는 굽은 여유를 더해 해안·경계와 나란한 띠가 생기지 않게 함.
 - 바이옴: ① 수관(σ8) 없는 열린 초지 forest → plains(큰 노이즈 높은 곳 sunflower_plains), ② 수관 짙은 곳 dark_forest(가장자리 56블록 띠 규칙 없앰).
 - 청소: 옛 흙 조각은 구역에 닿으면 덩어리째(허용 리전 안), 잔디 둘레 흙·자갈·모래 덩어리는 크기와 관계없이 지형 이유 없으면 잔디, 모래밭 가는 잔재(폭<4) 정리.
 - 숲 바닥: 수관을 σ7로 흐린 장 + σ6 노이즈 → 포드졸·거친 흙·뿌리 흙·이끼 블록, 수관 아래 바닥의 약 1/3. 나무 하나짜리 원은 생기지 않음(문턱이 한 그루 봉우리보다 높음).
 - 지표 식물: 바이옴 묶음별 덮개 목표를 상자 안 수치로 맞춤(이분법), 종류는 매끄러운 노이즈로 무리 지게, 꽃은 굽은(영역 비틀기) 노이즈 꽃밭 덩어리(지름 30–150, 1–2종, 안 밀도 0.5).
 - 낙엽 깔개: 활엽 수관(σ4) 아래 60%↑.
출력: Editing/05-0A2_지면설계.npz·json. 시드 50061. 실행: python -I Source/05-0A2_지면설계.py"""
import sys, json, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy import ndimage as ndi
from scipy.special import expit, ndtr
from b50_공통 import *
import b50_검사 as K
import b5a2_측정 as MS
from b23_접경 import wind_entry_lock
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
ZONES = {'①평지초원': (1700, 2540), '②숲가장자리': (900, 2120), '③추운사면': (3880, 1520), '④건조': (4880, 2560)}
ZS = 256; MG = 64
ALLOWR = ['r.1.4', 'r.2.4', 'r.3.4', 'r.3.5', 'r.7.2', 'r.7.3', 'r.8.3', 'r.9.5', 'r.10.5']
AL = np.zeros((6000, 6000), bool)
for r_ in ALLOWR:
    rx, rz = map(int, r_.split('.')[1:3]); AL[rz*512:rz*512+512, rx*512:rx*512+512] = True
S, names, bnames = load_read()
g = S['g'].astype(np.int32); gid = S['gid'].astype(np.int32); cov = S['cov'].astype(np.int32); fl = S['fl'].astype(np.int32)
top = S['top'].astype(np.int32); tid = S['tid'].astype(np.int32)
NN = np.array(names, dtype=object)
BZ = np.load(ED/'05-0A_바이옴설계.npz'); BNEW = BZ['new'].copy(); BCUR = BZ['cur']; BNAMES = list(BZ['names'])
core = np.load(ED/'03-2A_진단.npz')['core31']
RMAP = region_map()[0]
E16, _ = wind_entry_lock(ED)
CAVE = np.zeros((6000, 6000), bool); CAVE[1862-16:2014+17, 4296-16:4492+17] = True     # 04-1B 동굴① 상자 + 16
KEYS = []; KI = {}
def key(s):
    if s not in KI: KI[s] = len(KEYS); KEYS.append(s)
    return KI[s]
def bix(n):
    if n not in BNAMES: BNAMES.append(n)
    return BNAMES.index(n)
EXCN = np.array([any(k in n for k in ('planks', 'slab', 'stairs', 'bricks', 'wall', 'glass', 'concrete', 'polished', 'chiseled', 'cut_', 'smooth_stone', 'hay', 'crafting',
                                      'bone_block', 'fence', 'lantern', 'torch', 'door', 'carpet', 'wool', 'bed', 'barrel', 'chest', 'rail', 'sign', 'campfire', 'bell')) for n in names])
LOGN = np.array([('_log' in n or '_wood' in n or n in ('mushroom_stem', 'red_mushroom_block', 'brown_mushroom_block')) for n in names])
LEAFN = np.array(['leaves' in n for n in names]); CONIFN = np.array([('spruce' in n or 'pine' in n) and 'leaves' in n for n in names])
SOFT = np.isin(NN, ['grass_block', 'dirt', 'coarse_dirt', 'podzol', 'rooted_dirt', 'moss_block'])
LOOSE = np.isin(NN, ['dirt', 'coarse_dirt', 'gravel', 'sand', 'red_sand', 'rooted_dirt'])     # 잔디 위 반점 대상(흙·자갈·모래)
SANDG = np.isin(NN, ['sand', 'gravel', 'red_sand'])
COVOK = np.isin(NN, ['air', 'short_grass', 'tall_grass', 'fern', 'large_fern'])
COVG = ~np.isin(NN, ['cactus', 'sugar_cane', 'bamboo', 'snow', 'cactus_flower']) & ~np.array([('_log' in n or '_wood' in n) for n in names])
PLANTN = np.isin(NN, sum((list(v) for k, v in PLANT_GROUPS.items() if k not in ('눈층', '선인장')), []))
GROUP = {'plains': 'P', 'sunflower_plains': 'P', 'meadow': 'M', 'forest': 'F', 'birch_forest': 'F', 'flower_forest': 'FF', 'dark_forest': 'D', 'pale_garden': 'D',
         'taiga': 'T', 'snowy_taiga': 'T', 'grove': 'T', 'old_growth_spruce_taiga': 'T', 'snowy_plains': 'C', 'windswept_hills': 'C', 'stony_peaks': 'C',
         'snowy_slopes': 'C', 'frozen_peaks': 'C', 'savanna': 'Y', 'desert': 'Y', 'badlands': 'Y', 'wooded_badlands': 'Y', 'swamp': 'S', 'cherry_grove': 'M'}
for t in TWI6: GROUP[t] = 'F'
# 덮개 목표(상자 안 육지·밑동 제외), 풀 무게, 꽃밭(면적 비율, 안 밀도, 종류)
PL = {'P': dict(t=0.53, grass=[('short_grass', .49), ('tall_grass', .41), ('fern', .05), ('bush', .05)], pa=0.20, pd=0.62,
                fl=['dandelion', 'poppy', 'oxeye_daisy', 'azure_bluet', 'cornflower', 'wildflowers']),
      'M': dict(t=0.70, grass=[('short_grass', .44), ('tall_grass', .52), ('bush', .04)], pa=0.30, pd=0.55,
                fl=['cornflower', 'allium', 'oxeye_daisy', 'dandelion', 'azure_bluet', 'poppy', 'wildflowers']),
      'F': dict(t=0.53, grass=[('short_grass', .50), ('fern', .28), ('tall_grass', .10), ('bush', .07), ('large_fern', .05)], pa=0.04, pd=0.42,
                fl=['lily_of_the_valley', 'dandelion', 'poppy']),
      'D': dict(t=0.64, grass=[('fern', .40), ('large_fern', .15), ('short_grass', .25), ('bush', .20)], pa=0.0, pd=0, fl=[]),
      'FF': dict(t=0.68, grass=[('short_grass', .60), ('fern', .15), ('tall_grass', .15), ('bush', .10)], pa=0.65, pd=0.75,
                 fl=['allium', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'lily_of_the_valley', 'red_tulip', 'orange_tulip', 'white_tulip', 'pink_tulip', 'pink_petals']),
      'T': dict(t=0.53, grass=[('fern', .42), ('large_fern', .18), ('short_grass', .25), ('sweet_berry_bush', .15)], pa=0.0, pd=0, fl=[]),
      'C': dict(t=0.28, grass=[('short_grass', .65), ('fern', .30), ('bush', .05)], pa=0.0, pd=0, fl=[]),
      'Y': dict(t=0.50, grass=[('short_dry_grass', .50), ('tall_dry_grass', .32), ('short_grass', .07), ('dead_bush', .06), ('bush', .05)], pa=0.0, pd=0, fl=[]),
      'S': dict(t=0.35, grass=[('short_grass', .40), ('fern', .40), ('bush', .20)], pa=0.06, pd=0.45, fl=['blue_orchid'])}
ZBOOST = {'①': 0.09, '②': 0.06, '④': 0.15}     # 맨 잔디를 05-0A의 절반 아래로 맞추려고 더한 덮개(구역별)
DOUBLE = {'tall_grass', 'large_fern', 'sunflower', 'lilac', 'peony', 'rose_bush', 'tall_dry_grass'}
DOUBLE.discard('tall_dry_grass')      # 26.2 tall_dry_grass 는 한 칸 블록
def flow_acc(h):
    hh, ww = h.shape; acc = np.ones(h.size, np.float32)
    order = np.argsort(-h.ravel(), kind='stable')
    hp = np.pad(h, 1, mode='edge'); best = np.full(h.shape, -1, np.int64); bestv = h.copy()
    idx = np.arange(h.size).reshape(h.shape); ip = np.pad(idx, 1, mode='edge')
    for dz in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dz == 0 and dx == 0: continue
            nb = hp[1+dz:1+dz+hh, 1+dx:1+dx+ww]; ni = ip[1+dz:1+dz+hh, 1+dx:1+dx+ww]
            m = nb < bestv - 1e-6; bestv = np.where(m, nb, bestv); best = np.where(m, ni, best)
    bf = best.ravel()
    for i in order:
        j = bf[i]
        if j >= 0: acc[j] += acc[i]
    return acc.reshape(h.shape)
def warp_noise(shape, sig, amp, rng):
    """영역 비틀기 노이즈: 굽은 덩어리(원·타원·곧은 변 없음)"""
    h, w = shape; base = noise(shape, sig, rng); wx = noise(shape, sig*1.4, rng)*amp; wz = noise(shape, sig*1.4, rng)*amp
    zz, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    return ndi.map_coordinates(base, [np.clip(zz+wz, 0, h-1), np.clip(xx+wx, 0, w-1)], order=1, mode='nearest')
def solve_scale(mod, need, cap=0.95):
    """sum(clip(s*mod,0,cap)) = need 인 s (이분법)"""
    if need <= 0 or mod.sum() == 0: return 0.0
    lo, hi = 0.0, 50.0
    for _ in range(50):
        s = (lo+hi)/2
        if np.clip(s*mod, 0, cap).sum() < need: lo = s
        else: hi = s
    return (lo+hi)/2
OUT = {}; NUM = {}
rng_master = np.random.default_rng(50061)
for zname, (zx, zz) in ZONES.items():
    rng = np.random.default_rng(rng_master.integers(1 << 30))
    x0, z0 = zx-MG, zz-MG; x1, z1 = zx+ZS+MG, zz+ZS+MG
    sl = (slice(z0, z1), slice(x0, x1)); hh, ww = z1-z0, x1-x0
    G = g[sl]; GI = gid[sl]; CV = cov[sl]; FL = fl[sl]; TP = top[sl]; TI = tid[sl]
    BOX = np.zeros((hh, ww), bool); BOX[MG:MG+ZS, MG:MG+ZS] = True
    water = FL > G; land = (G > -64) & ~water
    dW = ndi.distance_transform_edt(~water)
    nearw = dW <= 12
    rbw = RMAP[sl]; rbd_ = np.zeros((hh, ww), bool); rbd_[:, 1:] |= rbw[:, 1:] != rbw[:, :-1]; rbd_[1:, :] |= rbw[1:, :] != rbw[:-1, :]
    REFS = {'해안·물가': dW, '지역경계': ndi.distance_transform_edt(~rbd_) if rbd_.any() else np.full((hh, ww), 1e9)}
    path = NN[GI] == 'dirt_path'
    snowc = np.isin(NN[GI], ['snow_block', 'powder_snow']) | (NN[CV] == 'snow')
    trunk = LOGN[CV]
    struct6 = ndi.binary_dilation(EXCN[GI] | EXCN[CV], iterations=6)
    hardlk = E16[sl] | core[sl] | struct6 | CAVE[sl]
    lock = ~land | nearw | ndi.binary_dilation(path, iterations=2) | hardlk | snowc | trunk | ~AL[sl]
    # 굽은 여유(띠 방지): 물가 12칸 밖 0–26칸, 진입로·핵심층·구조물 둘레 0–14칸
    Nm1 = noise((hh, ww), 10.0, rng); Nm2 = noise((hh, ww), 9.0, rng)
    softlock = (dW <= 12 + np.clip(5 + 8*Nm1, 0, 20)) | (ndi.distance_transform_edt(~hardlk) <= np.clip(3 + 6*Nm2, 0, 12))
    # 구역 마스크
    NW = noise((hh, ww), 10.0, rng); NW2 = noise((hh, ww), 10.0, rng)
    ar_h = np.arange(hh)[:, None] + np.zeros((1, ww)); ar_w = np.arange(ww)[None, :] + np.zeros((hh, 1))
    dbox = np.minimum.reduce([ar_h-MG, MG+ZS-1-ar_h, ar_w-MG, MG+ZS-1-ar_w])
    dforb = ndi.distance_transform_edt(AL[sl])
    zf = np.minimum(dbox + 8 + 11*NW, dforb - 4 - 9*np.abs(NW2))
    ZM = zf > 0
    FADE = np.clip(zf/12, 0, 1).astype(np.float32)
    EDIT = ZM & ~lock & ~softlock
    E = EDIT & SOFT[GI] & COVOK[CV]
    # ---- 지형 장 ----
    gf = G.astype(np.float32); gs = ndi.gaussian_filter(gf, 1.5)
    gz_, gx_ = np.gradient(gs); slope = np.hypot(gz_, gx_)
    curv = gf - ndi.gaussian_filter(gf, 4.0)
    acc = flow_acc(ndi.gaussian_filter(gf, 2.0)); wet = np.clip((np.log1p(acc)-2.5)/3.0, 0, 1) * (slope < 0.35)
    wet = ndi.gaussian_filter(wet, 1.5)
    canopy = LEAFN[TI] & (TP > G+2); conif = CONIFN[TI] & (TP > G+2)
    cd = ndi.gaussian_filter(canopy.astype(np.float32), 2.5); cdc = ndi.gaussian_filter(conif.astype(np.float32), 2.5)
    cd3 = ndi.gaussian_filter(canopy.astype(np.float32), 3.0)
    cdS = ndi.gaussian_filter(canopy.astype(np.float32), 7.0); cdcS = ndi.gaussian_filter(conif.astype(np.float32), 7.0)
    broadS = ndi.gaussian_filter((canopy & ~conif).astype(np.float32), 4.0)
    N16 = noise((hh, ww), 4.0, rng); N16b = noise((hh, ww), 4.0, rng); N48 = noise((hh, ww), 12.0, rng); N128 = noise((hh, ww), 32.0, rng)
    ridge = (curv + 0.4*N16 > 1.3) & (slope > 0.25) & (slope < 1.0)
    # ---- 바이옴 덮어쓰기(구역 칸, 수관 σ8) ----
    cz0, cx0 = z0//4, x0//4
    bc = BNEW[cz0:(z1+3)//4, cx0:(x1+3)//4].copy()
    hb0, wb0 = bc.shape
    can8 = ndi.gaussian_filter(canopy.astype(np.float32), 8.0)[2::4, 2::4][:hb0, :wb0]
    Nc = ndi.gaussian_filter(rng.standard_normal((hb0, wb0)), 2.0); Nc /= Nc.std()+1e-9
    Nbig = ndi.gaussian_filter(rng.standard_normal((hb0, wb0)), 6.0); Nbig /= Nbig.std()+1e-9
    cinZ = ZM[2::4, 2::4][:hb0, :wb0]
    BNO = np.array(BNAMES, dtype=object)
    bc_orig = bc.copy(); touched = np.zeros(bc.shape, bool)
    # 바이옴 덮어쓰기는 구역 밖까지 굽은 폭(약 8–56블록)으로 이어 상자 모양 경계를 만들지 않음(허용 리전 안 여유 16블록)
    Nc2 = ndi.gaussian_filter(rng.standard_normal((hb0, wb0)), 3.0); Nc2 /= Nc2.std()+1e-9
    dforbC = ndi.distance_transform_edt(AL[sl])[2::4, 2::4][:hb0, :wb0]
    extZ = (cinZ | (ndi.distance_transform_edt(~cinZ) <= 8 + 6*Nc2)) & (dforbC > 16 + 8*np.abs(Nc2))
    extZ[[0, -1], :] = False; extZ[:, [0, -1]] = False
    R7 = (RMAP[sl] == 7)
    over = {}
    if zname.startswith('①'):
        isF = extZ & (BNO[bc] == 'forest')
        opn = isF & (can8 + 0.05*Nc < 0.10)
        lab_, n_ = ndi.label(opn); sz_ = np.bincount(lab_.ravel()); tz_ = np.bincount(lab_.ravel(), weights=cinZ.ravel().astype(float), minlength=n_+1)
        keep = (sz_ >= 49) & (tz_ >= 20); keep[0] = False; opn = keep[lab_]
        sun = opn & (Nbig > 0.55)
        lab_, n_ = ndi.label(sun); sz_ = np.bincount(lab_.ravel()); tz_ = np.bincount(lab_.ravel(), weights=cinZ.ravel().astype(float), minlength=n_+1)
        keep = (sz_ >= 60) & (tz_ >= 20); keep[0] = False; sun = keep[lab_]
        bc[opn] = bix('plains'); bc[sun] = bix('sunflower_plains'); touched = opn
        over = dict(plains칸=int((opn & ~sun).sum()), sunflower칸=int(sun.sum()), 수관8분포=[round(float(q), 3) for q in np.quantile(can8[isF], [.1, .25, .5, .75, .9])] if isF.any() else [])
    if zname.startswith('②'):
        isF = extZ & np.isin(BNO[bc], ['forest', 'dark_forest']) & (RMAP[sl][2::4, 2::4][:hb0, :wb0] == 2)     # 엘프 지역 안만(접경은 그대로)
        dk = isF & (can8 + 0.06*Nc > 0.26)
        lab_, n_ = ndi.label(isF & ~dk); sz_ = np.bincount(lab_.ravel()); small = sz_ < 49; small[0] = False; dk |= small[lab_] & isF     # 작은 forest 구멍은 메움
        lab_, n_ = ndi.label(dk); sz_ = np.bincount(lab_.ravel()); keep = sz_ >= 49; keep[0] = False; dk = keep[lab_]
        bc[isF] = bix('forest'); bc[dk] = bix('dark_forest'); touched = isF
        over = dict(dark칸=int(dk.sum()), forest칸=int((isF & ~dk).sum()), 수관8분포=[round(float(q), 3) for q in np.quantile(can8[isF], [.1, .25, .5, .75, .9])] if isF.any() else [])
    if zname.startswith('④'):
        # savanna / plains: 사막 지역까지 거리 + 굽은 큰 노이즈(경계가 사막 둘레와 나란하지 않게)
        dS = ndi.distance_transform_edt(~R7)[2::4, 2::4][:hb0, :wb0]
        NwB = warp_noise((hb0, wb0), 5.0, 6.0, rng)
        isG = extZ & np.isin(BNO[bc], ['savanna', 'plains'])
        sav = isG & (dS/45.0 + 0.8*NwB < 1.1)
        lab_, n_ = ndi.label(sav); sz_ = np.bincount(lab_.ravel()); keep = sz_ >= 49; keep[0] = False; sav = keep[lab_]
        lab_, n_ = ndi.label(isG & ~sav); sz_ = np.bincount(lab_.ravel()); small = sz_ < 49; small[0] = False; sav |= small[lab_] & isG
        bc[isG] = bix('plains'); bc[sav] = bix('savanna'); touched = isG.copy()
        # badlands: 테라코타 비율(σ12) + 굽은 노이즈(외벽 띠를 그대로 따라가지 않게), 사막 지역 안 desert·badlands 칸만
        terrB = ndi.gaussian_filter(np.char.endswith(NN[GI].astype(str), 'terracotta').astype(np.float32), 12.0)[2::4, 2::4][:hb0, :wb0]
        NwB2 = warp_noise((hb0, wb0), 6.0, 8.0, rng)
        isD = extZ & np.isin(BNO[bc], ['desert', 'badlands']) & (R7[2::4, 2::4][:hb0, :wb0])
        bad_ = isD & (terrB + 0.38*NwB2 > 0.45)
        lab_, n_ = ndi.label(bad_); sz_ = np.bincount(lab_.ravel()); keep = sz_ >= 49; keep[0] = False; bad_ = keep[lab_]
        lab_, n_ = ndi.label(isD & ~bad_); sz_ = np.bincount(lab_.ravel()); small = sz_ < 49; small[0] = False; bad_ |= small[lab_] & isD
        # 바이옴 동심 띠 검사(블록 단위): 걸리면 그 둘레 칸의 badlands 를 빼고 다시 섬 정리
        cur_w = BCUR[cz0:cz0+hb0, cx0:cx0+wb0]
        def blk(c): return np.repeat(np.repeat(c, 4, 0), 4, 1)[z0 % 4: z0 % 4 + hh, x0 % 4: x0 % 4 + ww]
        for itb in range(5):
            tmp = bc.copy(); tmp[isD] = bix('desert'); tmp[bad_] = bix('badlands')
            hcb, hmb = MS.concentric(blk(np.where(touched | isD, cur_w, cur_w)), blk(np.where(isD, tmp, cur_w)), land, REFS, masks=True)
            if not hcb: break
            hp_ = np.zeros((hb0*4, wb0*4), bool); hp_[z0 % 4:z0 % 4+hh, x0 % 4:x0 % 4+ww] = hmb
            nearc = ndi.binary_dilation(hp_.reshape(hb0, 4, wb0, 4).any((1, 3)), iterations=3)
            bad_ &= ~nearc
            lab_, n_ = ndi.label(bad_); sz_ = np.bincount(lab_.ravel()); keep = sz_ >= 49; keep[0] = False; bad_ = keep[lab_]
            log(zname, 'badlands 동심 띠 고침', itb, [(h['거리'], h['길이']) for h in hcb])
        bc[isD] = bix('desert'); bc[bad_] = bix('badlands'); touched |= isD
        over = dict(savanna칸=int(sav.sum()), plains칸=int((isG & ~sav).sum()))
    BNO = np.array(BNAMES, dtype=object)
    bb = np.repeat(np.repeat(bc, 4, 0), 4, 1)[z0 % 4: z0 % 4 + hh, x0 % 4: x0 % 4 + ww]
    grpL = np.array([GROUP.get(BNAMES[i], 'P') for i in range(len(BNAMES))], dtype=object)
    grp = grpL[bb]
    terr_near = ndi.distance_transform_edt(~(NN[GI] == 'terracotta') & ~np.char.endswith(NN[GI].astype(str), '_terracotta')) <= 16
    # ---- 0 청소 ----
    # 구역에 닿은 덩어리는 구역 밖이라도 덩어리째(허용 리전 안). 덮개는 선인장·사탕수수 등 땅을 가리는 것만 피함(마른 풀 밑 흙도 함께 청소해 점무늬를 남기지 않음).
    # 사막 지역(7) 안과 테라코타(외벽) 8칸 안은 청소하지 않음(사막 바닥·외벽 발치는 지형 이유가 있음)
    terr8 = ndi.distance_transform_edt(~np.char.endswith(NN[GI].astype(str), 'terracotta')) <= 8
    EXT = AL[sl] & ~lock & ~softlock & COVG[CV] & ~R7 & ~terr8
    softp = SOFT[GI] & (NN[GI] != 'grass_block') & land
    reset = np.zeros((hh, ww), bool)
    labp, npp = ndi.label(softp)
    if npp:
        szp = np.bincount(labp.ravel()); inX = np.bincount(labp.ravel(), weights=(EXT & softp).ravel().astype(float))
        inZ = np.bincount(labp.ravel(), weights=(ZM & softp).ravel().astype(float))
        inB = np.bincount(labp.ravel(), weights=(BOX & softp).ravel().astype(float))
        ok = (inX >= 0.85*szp) & ((inZ >= 0.2*szp) | (inB >= 0.5*szp)) & (szp <= 12000); ok[0] = False
        reset = ok[labp] & softp & EXT
    # 잔디 위 흙·자갈·모래 덩어리(크기 무관): 둘레 대부분이 잔디이고 지형 이유(경사≥0.3·능선·물가 12칸·낙석)가 거의 없으면 잔디로
    cliff = slope >= 1.4
    if cliff.any():
        dcl, (iz, ix) = ndi.distance_transform_edt(~cliff, return_indices=True); drop = gf[iz, ix] - gf
        talus_zone = (dcl > 0) & (dcl <= np.clip(drop*0.5, 0, 9)) & (drop >= 3)
    else:
        talus_zone = np.zeros_like(cliff)
    reason = (slope >= 0.3) | ridge | nearw | talus_zone
    grassish = (NN[GI] == 'grass_block') | reset
    spk = LOOSE[GI] & land & ~reset
    lab, n = ndi.label(spk); small_sp = np.zeros_like(spk); sp_list = []
    if n:
        sz = np.bincount(lab.ravel())
        ring = ndi.binary_dilation(spk, iterations=2) & ~spk
        # 덩어리마다 둘레 잔디 비율: 둘레 칸을 가장 가까운 덩어리에 배정
        _, (iz, ix) = ndi.distance_transform_edt(~spk, return_indices=True); owner = lab[iz, ix]
        rg = np.bincount(owner[ring], weights=grassish[ring].astype(float), minlength=n+1); rt = np.bincount(owner[ring], minlength=n+1)
        rs = np.bincount(lab.ravel(), weights=reason.ravel().astype(float), minlength=n+1)
        ex = np.bincount(lab.ravel(), weights=(EXT & spk).ravel().astype(float), minlength=n+1)
        tz = np.bincount(lab.ravel(), weights=(ZM & spk).ravel().astype(float), minlength=n+1)
        tw = np.bincount(lab.ravel(), weights=(nearw & spk).ravel().astype(float), minlength=n+1)
        tb = np.bincount(lab.ravel(), weights=(BOX & spk).ravel().astype(float), minlength=n+1)
        okj = (rg >= 0.6*np.maximum(rt, 1)) & (rs < 0.3*sz) & (ex >= 0.9*sz) & ((tz > 0) | (tb > 0)) & (tw == 0); okj[0] = False
        small_sp = okj[lab] & spk & EXT
        sp_list = [int(sz[j]) for j in np.nonzero(okj)[0]]
    # 모래·자갈 밭의 가는 잔재(폭<4, 열기 반지름 3으로 떨어지는 부분, 둘레 절반 이상 잔디, 지형 이유 적음)
    sg = SANDG[GI] & land & ~small_sp
    thin = sg & ~ndi.binary_opening(sg, structure=np.ones((3, 3)), iterations=2)
    labt, nt = ndi.label(thin, structure=np.ones((3, 3))); thin_rm = np.zeros_like(thin); thin_list = []
    if nt:
        szt = np.bincount(labt.ravel())
        for j in np.nonzero(szt >= 10)[0]:
            if j == 0: continue
            m_ = labt == j
            rr = ndi.binary_dilation(m_, iterations=2) & ~sg
            if rr.sum() == 0: continue
            if grassish[rr].mean() >= 0.5 and reason[m_].mean() < 0.3 and (EXT[m_]).mean() >= 0.9 and (ZM[m_]).any() and not (nearw & m_).any():
                thin_rm |= m_ & EXT; thin_list.append(int(szt[j]))
    small_sp |= thin_rm
    # 사막 외벽(테라코타) 발치 낙석 앞치마: 폭이 굽게 바뀜(1–12칸). 앞치마에 닿은 흙·자갈·모래 잔재(B3 모래 가장자리)는 앞치마 밖 부분을 잔디로, 앞치마 안 잔디는 자갈·거친 흙
    isTer = np.char.endswith(NN[GI].astype(str), 'terracotta') & land
    rim_fill = np.zeros((hh, ww), bool); rim_clean = np.zeros((hh, ww), bool)
    if isTer.sum() > 500:
        dT = ndi.distance_transform_edt(~isTer)
        apw = np.clip(5 + 5*warp_noise((hh, ww), 10.0, 12.0, rng), 1, 12)
        rz_ = ~R7 & land & AL[sl] & ~nearw & ~hardlk & ~ndi.binary_dilation(path, iterations=2) & COVG[CV] & (ZM | BOX)
        loose_r = np.isin(NN[GI], ['sand', 'red_sand', 'gravel', 'coarse_dirt', 'dirt']) & ~R7 & land
        labr, nr_ = ndi.label(loose_r, structure=np.ones((3, 3)))
        if nr_:
            mind = ndi.minimum(dT, labr, np.arange(nr_+1)); att = np.asarray(mind) <= apw.mean() + 3; att[0] = False
            rim_clean = att[labr] & loose_r & rz_ & (dT > apw) & (slope < 0.6)
        # (앞치마 채움은 외벽과 나란한 띠가 되어 검사에서 전부 되돌려짐 → 쓰지 않음, 잔재 정리만)
        small_sp |= rim_clean
    # ---- 1 지형 재질 ----
    cls = np.zeros((hh, ww), np.uint8)   # 0 잔디 1 돌 2 안산암 3 거친 흙 4 자갈 5 조약돌 6 이끼 7 진흙 8 포드졸 9 테라코타 10 뿌리 흙
    steep = (slope + 0.18*N16) >= 1.0
    rockt = np.where(N48 > 0.45, 2, 1)
    cls[steep] = rockt[steep]
    dry = grp == 'Y'
    cls[steep & dry & terr_near] = 9; cls[steep & dry & ~terr_near] = 3
    cls[ridge & (cls == 0)] = np.where(N16b[ridge & (cls == 0)] > 0.7, 4, 3)
    if cliff.any():
        tl = np.clip(drop*0.5, 0, 9)*(0.75+0.25*N16)
        tal = (dcl > 0) & (dcl <= tl) & (drop >= 3) & (slope < 1.0) & (cls == 0)
        tm = np.where(dcl < 0.35*tl + 0.8*N16b, 5, np.where(dcl < 0.7*tl, 4, 3))
        cls[tal] = tm[tal]
    if rim_fill.any():
        cls[rim_fill] = np.where(dT[rim_fill] <= 0.55*apw[rim_fill], 4, 3)
    wetm = (wet + 0.15*N16 > 0.55) & (cls == 0)
    cls[wetm & (grp == 'S')] = 7
    # ---- 2 숲 바닥(σ7 수관 장) ----
    forestg = np.isin(grp, ['F', 'D', 'FF', 'T', 'C'])
    Q = cdS + 0.12*warp_noise((hh, ww), 5.0, 10.0, rng) + 0.05*noise((hh, ww), 2.0, rng)     # 비틀기 노이즈로 가장자리를 굽게(둥근 덩어리 방지)
    cand = E & (cls == 0) & forestg & (cdS > 0.12) & ~steep
    U = BOX & land & ~trunk & (cd3 > 0.3)
    floor = np.zeros((hh, ww), bool); thrQ = None
    if U.sum() > 300 and cand.any():
        qs = np.sort(Q[cand & U])[::-1]; want = int(0.40*U.sum())
        thrQ = float(qs[min(want, len(qs)-1)]) if len(qs) else 9
        thrQ = max(thrQ, 0.16)
        floor = cand & (Q > thrQ)
    # 재질 종류: 매끄러운 노이즈 argmax(덩어리 안에서 섞임)
    Fm = np.stack([noise((hh, ww), 6.0, rng) for _ in range(4)])     # 0 포드졸 1 거친 흙 2 뿌리 흙 3 이끼
    wts = {'F': [0.30, 0.35, 0.20, 0.15], 'FF': [0.25, 0.35, 0.25, 0.15], 'D': [0.35, 0.15, 0.15, 0.35], 'T': [0.70, 0.25, 0.05, 0.0], 'C': [0.6, 0.4, 0, 0]}
    # 바이옴 묶음별 비율을 σ12로 흐려 섞음(재질 종류가 바이옴 경계를 따라 칼같이 바뀌지 않게)
    Wm = np.zeros((4, hh, ww), np.float32)
    for gk, wv in wts.items():
        m_ = (grp == gk).astype(np.float32)
        for i in range(4): Wm[i] += m_*wv[i]
    Wm = np.stack([ndi.gaussian_filter(Wm[i], 12.0) for i in range(4)])
    sc = Fm + 2.2*np.log(Wm + 1e-3) + np.stack([1.0*cdcS, np.zeros_like(wet), np.zeros_like(wet), 1.2*wet])
    fk = np.argmax(sc, 0)
    FLOORMAT = [8, 3, 10, 6]
    for i in range(4): cls[floor & (fk == i)] = FLOORMAT[i]
    MATN = {1: 'stone', 2: 'andesite', 3: 'coarse_dirt', 4: 'gravel', 5: 'cobblestone', 6: 'moss_block', 7: 'mud', 8: 'podzol', 9: 'terracotta', 10: 'rooted_dirt'}
    ALLN = names + [v for v in MATN.values() if v not in names]
    ALLI = {n_: i for i, n_ in enumerate(ALLN)}
    cls[~E] = 0
    ph_before = phys_map(GI, CV, names)
    PHL = phys_lut(ALLN)
    for it in range(8):
        c0 = ph_before
        after_name = np.where(cls > 0, np.vectorize(lambda k: MATN.get(int(k), 'grass_block'))(cls), np.where(reset | small_sp, 'grass_block', NN[GI]))
        ph_after = PHL[np.vectorize(ALLI.get)(after_name)]
        ph_after = np.where((ph_after > 0) & (ph_after != 5) & (NN[CV] == 'snow'), 4, ph_after).astype(np.uint8)
        chg = (ph_after != ph_before)
        msk = land & ~path
        bad = np.zeros((hh, ww), bool)
        for k in np.unique(ph_after[chg]):
            lab, n = ndi.label((ph_after == k) & msk)
            if n == 0: continue
            sz = np.bincount(lab.ravel())
            hasc = np.bincount(lab.ravel(), weights=(chg & (ph_after == k)).ravel().astype(float)) > 0
            old_same = np.bincount(lab.ravel(), weights=((ph_before == k) & (ph_after == k) & ~reset & ~small_sp).ravel().astype(float))
            badj = hasc & ((sz < 50) | ((sz < 600) & (old_same < 0.3*sz) & (k not in (1,)) & ~np.isin(np.arange(len(sz)), []))); badj[0] = False
            if k in (2, 6, 9):     # 숲 바닥 재질은 600칸 미만이라도 σ7 장 안이면 허용(외딴 판정은 50칸 미만만)
                badj = hasc & (sz < 50); badj[0] = False
            bad |= badj[lab] & chg
        bl = K.blobs(ph_after, msk & ZM)
        for b_ in bl:
            lab, _ = ndi.label((ph_after == [k for k, v in K.GRPN.items() if v == b_['재질']][0]) & msk & ZM)
            j = lab[b_['z'], b_['x']]
            if j and chg[lab == j].any(): bad |= (lab == j) & chg
        bd = K.bands(ph_after, G, msk & ZM)
        for b_ in bd:
            k = [k for k, v in K.GRPN.items() if v == b_['재질']][0]
            lab, _ = ndi.label((ph_after == k) & msk & ZM, structure=np.ones((3, 3)))
            j = lab[b_['z'], b_['x']]
            if j and chg[lab == j].any(): bad |= (lab == j) & chg
        n0, n1, lst, lk = K.lines_all(ph_after, msk & ZM, c0=ph_before)
        if n0 + n1:
            bad |= ndi.binary_dilation(lk, iterations=2) & chg
        # 동심 띠(지역 경계·물가 거리 등고선과 ±2칸 64칸↑ 나란한 새 경계) → 그 가장자리 둘레를 되돌려 나란함을 깸
        ca_ = ph_before.astype(np.int32) + 20*(NN[GI] == 'rooted_dirt'); cb_ = ph_after.astype(np.int32) + 20*(after_name == 'rooted_dirt')
        hc, hmask = MS.concentric(ca_, cb_, msk, REFS, masks=True)
        if hc:
            bad |= ndi.binary_dilation(hmask, iterations=5) & (chg | (ca_ != cb_))
            log(zname, '동심 띠 되돌림', it, [(h['기준'], h['거리'], h['길이']) for h in hc])
        if not bad.any(): break
        cls[bad] = 0
        undo_reset = bad & (cls == 0) & (reset | small_sp) & (it >= 2)
        reset &= ~undo_reset; small_sp &= ~undo_reset
        log(zname, '검사 되돌림', it, int(bad.sum()), '직선', n0, n1, '도형', len(bl), '띠', len(bd))
    after_name = np.where(cls > 0, np.vectorize(lambda k: MATN.get(int(k), 'grass_block'))(cls), np.where(reset | small_sp, 'grass_block', NN[GI]))
    newtop_name = np.where((after_name != NN[GI]) & (ZM | reset | small_sp) & ~lock, after_name, '')
    floor_fin = np.isin(after_name, ['podzol', 'coarse_dirt', 'rooted_dirt', 'moss_block']) & (cls >= 3)
    # ---- 바이옴(05-0A 방식: 구역 칸 + 눈 맞춤 + 섬 정리), 덮어쓴 bc 를 새 바이옴으로 ----
    newcov = np.full((hh, ww), '', dtype=object)
    bio_t = np.full(bc.shape, -1, np.int32)
    cell_in = ZM[2::4, 2::4]
    hb, wb = min(cell_in.shape[0], bc.shape[0]), min(cell_in.shape[1], bc.shape[1])
    cell_in = cell_in[:hb, :wb]
    curc = BCUR[cz0:cz0+hb, cx0:cx0+wb]; nc = bc[:hb, :wb]
    cell_in = cell_in | touched[:hb, :wb]
    bio_t[:hb, :wb] = np.where(cell_in & (nc != curc), nc, -1)
    def csum(a): return a[:hb*4, :wb*4].reshape(hb, 4, wb, 4).sum((1, 3))
    snowb = snowc & land; layer = snowb & ~np.isin(NN[GI], ['snow_block', 'powder_snow'])
    cnt_s = csum(snowb); cnt_blk = csum(snowb & ~layer)
    lock2 = ~land | nearw | ndi.binary_dilation(path, iterations=2) | hardlk | trunk | ~AL[sl]
    labs, nls = ndi.label(snowb, structure=np.ones((3, 3)))
    szs_ = np.bincount(labs.ravel()); lk_ = np.bincount(labs.ravel(), weights=(snowb & lock2).ravel().astype(float))
    compok = (szs_ <= 1200) & (lk_ == 0); compok[0] = True
    meltable_all = csum(snowb & ~compok[labs]) == 0
    gmx_c = G[:hb*4, :wb*4].reshape(hb, 4, wb, 4).max((1, 3)); gmn_c = G[:hb*4, :wb*4].reshape(hb, 4, wb, 4).min((1, 3))
    canc = csum(canopy)/16.0
    SNOWYMAP = {'taiga': 'snowy_taiga', 'forest': 'snowy_taiga', 'dark_forest': 'snowy_taiga', 'plains': 'snowy_plains', 'meadow': 'snowy_plains',
                'windswept_hills': 'snowy_slopes', 'stony_peaks': 'snowy_slopes', 'pale_garden': 'snowy_slopes', 'savanna': 'snowy_plains', 'sunflower_plains': 'snowy_plains'}
    BNL = BNAMES
    melt_c = np.zeros((hb, wb), bool); melt_blk = np.zeros((hb, wb), bool)
    ALc = (dforb[2::4, 2::4] > 6)[:hb, :wb]
    cell_ext = ndi.binary_dilation(cell_in, iterations=10) & ALc
    cell_ext[[0, -1], :] = False; cell_ext[:, [0, -1]] = False
    def snowy_t(n0, a, b):
        t = SNOWYMAP.get(n0, 'snowy_plains')
        if t in ('snowy_taiga', 'snowy_plains') and gmx_c[a, b] >= 150: t = 'grove' if canc[a, b] > 0.12 else 'snowy_slopes'
        if t == 'snowy_taiga' and canc[a, b] < 0.08: t = 'snowy_plains'
        return t
    SNOWYB = {'snowy_plains', 'snowy_taiga', 'grove', 'snowy_slopes', 'frozen_peaks', 'snowy_beach', 'ice_spikes', 'frozen_river'}
    for n_ in ('snowy_plains', 'snowy_taiga', 'grove', 'snowy_slopes'): bix(n_)
    fin = np.where(bio_t[:hb, :wb] >= 0, bio_t[:hb, :wb], curc)
    WLz = weather_lut(BNL)
    def rains(f): return (WLz[f, np.clip(gmx_c+1, -64, 320)+64] != 2) | (WLz[f, np.clip(gmn_c+1, -64, 320)+64] != 2)
    hasS = cnt_s > 0
    SZ = hasS | (ndi.gaussian_filter(hasS.astype(np.float32), 1.0) >= 0.3)
    labz, nz_ = ndi.label(SZ)
    if nz_:
        szz = np.bincount(labz.ravel())
        for j in np.nonzero(szz < 49)[0]:
            if j == 0: continue
            cm = labz == j
            if not cell_ext[cm].all(): continue
            if meltable_all[cm].all():
                melt_c |= cm & hasS; melt_blk |= cm & (cnt_blk > 0); SZ &= ~cm
    labz, nz_ = ndi.label(SZ)
    BNO = np.array(BNL, dtype=object)
    for j in range(1, nz_+1):
        cm = (labz == j); tgt = cm & cell_ext & rains(fin)
        if not tgt.any(): continue
        ex = fin[cm & np.isin(BNO[fin], list(SNOWYB))]
        if len(ex): tb = np.bincount(ex).argmax()
        else:
            cands = [bix(snowy_t(BNL[fin[a, b]], a, b)) for a, b in zip(*np.nonzero(tgt))]; tb = np.bincount(cands).argmax(); BNO = np.array(BNL, dtype=object)
        bio_t[:hb, :wb][tgt] = np.where(tb != curc[tgt], tb, -1)
    WLz = weather_lut(BNL)
    for it in range(30):
        fin = np.where(bio_t[:hb, :wb] >= 0, bio_t[:hb, :wb], curc); chg_c = fin != curc; nfix = 0
        for k in np.unique(fin):
            lab_, n_ = ndi.label(fin == k)
            if n_ == 0: continue
            sz_ = np.bincount(lab_.ravel())
            for j in np.nonzero(sz_ < 49)[0]:
                if j == 0: continue
                cm = lab_ == j
                if cm[0].any() or cm[-1].any() or cm[:, 0].any() or cm[:, -1].any(): continue
                near = ndi.binary_dilation(cm)
                if not (chg_c & near).any() or not cell_ext[cm].all(): continue
                needS = (hasS & cm & ~melt_c).any()
                if chg_c[cm].all() and not needS:
                    bio_t[:hb, :wb][cm] = -1; nfix += 1; continue
                ring = near & ~cm; vals = fin[ring]
                if needS:
                    vals = vals[np.isin(np.array(BNL, dtype=object)[vals], list(SNOWYB))]
                    if not len(vals): continue
                rep = np.bincount(vals).argmax()
                bio_t[:hb, :wb][cm] = np.where(rep != curc[cm], rep, -1); nfix += 1
        if nfix == 0: break
    left = []
    for it3 in range(40):
        fin = np.where(bio_t[:hb, :wb] >= 0, bio_t[:hb, :wb], curc); chg_c = fin != curc; left = []; nrev = 0
        for k in np.unique(fin):
            lab_, n_ = ndi.label(fin == k); sz_ = np.bincount(lab_.ravel())
            for j in np.nonzero(sz_ < 49)[0]:
                if j == 0: continue
                cm = lab_ == j
                if cm[0].any() or cm[-1].any() or cm[:, 0].any() or cm[:, -1].any(): continue
                if not (chg_c & ndi.binary_dilation(cm)).any(): continue
                needS = (hasS & cm & ~melt_c).any()
                if chg_c[cm].all() and not needS:
                    bio_t[:hb, :wb][cm] = -1; nrev += 1; continue
                if not chg_c[cm].any():
                    ring = ndi.binary_dilation(cm, iterations=2) & ~cm & chg_c
                    rv = ring & ~(hasS & ~melt_c)
                    if rv.any(): bio_t[:hb, :wb][rv] = -1; nrev += 1; continue
                if cell_ext[cm].all():
                    ring = ndi.binary_dilation(cm) & ~cm; vals = fin[ring]
                    if needS: vals = vals[np.isin(np.array(BNL, dtype=object)[vals], list(SNOWYB))]
                    if len(vals):
                        rep = np.bincount(vals).argmax(); bio_t[:hb, :wb][cm] = np.where(rep != curc[cm], rep, -1); nrev += 1; continue
                    if needS and meltable_all[cm & hasS].all():
                        melt_c |= cm & hasS; melt_blk |= cm & (cnt_blk > 0); nrev += 1; continue
                left.append((BNL[k], int(sz_[j]), int((np.nonzero(cm)[1].mean()+cx0)*4), int((np.nonzero(cm)[0].mean()+cz0)*4)))
        if nrev == 0: break
    log(zname, '남은 작은 바이옴 조각', left[:8])
    meltb = np.repeat(np.repeat(melt_c, 4, 0), 4, 1)
    mb = np.zeros((hh, ww), bool); mb[:hb*4, :wb*4] = meltb
    if nls:
        hit = np.unique(labs[mb & snowb]); hit = hit[hit > 0]; mb = np.isin(labs, hit[compok[hit]])
    else:
        mb = np.zeros_like(mb)
    newcov[mb & (NN[CV] == 'snow')] = 'air'
    newtop_name = np.where(mb & np.isin(NN[GI], ['snow_block', 'powder_snow']), 'grass_block', newtop_name)
    melt_n = int(mb.sum())
    # 최종 바이옴 → 블록 묶음
    fin = np.where(bio_t[:hb, :wb] >= 0, bio_t[:hb, :wb], curc)
    finfull = bc.copy(); finfull[:hb, :wb] = fin
    grpL = np.array([GROUP.get(BNL[i], 'P') for i in range(len(BNL))], dtype=object)
    bbf = np.repeat(np.repeat(finfull, 4, 0), 4, 1)[z0 % 4: z0 % 4 + hh, x0 % 4: x0 % 4 + ww]
    grp = grpL[bbf]; bnameb = np.array(BNL, dtype=object)[bbf]
    # ---- 3 낙엽 깔개·이끼 깔개 ----
    on_soil = np.isin(after_name, ['grass_block', 'podzol', 'coarse_dirt', 'moss_block', 'rooted_dirt'])
    can_plant = EDIT & on_soil & (NN[CV] == 'air') & ~steep & (newtop_name != 'air') & ~R7     # 사막 지역 안은 심지 않음
    u = rng.random((hh, ww)); u2 = rng.random((hh, ww))
    Nl = noise((hh, ww), 5.0, rng)
    p_lit = np.clip((broadS - 0.12)*2.6, 0, 0.93)*np.clip(0.8 + 0.25*Nl, 0.4, 1.1)*FADE
    lit = can_plant & np.isin(grp, ['F', 'D', 'FF', 'P', 'M', 'T']) & (u < p_lit)
    seg = np.clip((broadS*5 + 1.2*N16 + 1).astype(int), 1, 4)
    for s_ in range(1, 5): newcov[lit & (seg == s_)] = f'leaf_litter#{s_}'
    mcz = can_plant & (newcov == '') & (grp == 'D') & ((after_name == 'moss_block') | ((cdS > 0.3) & (Fm[3] + wet > 0.9))) & (u2 < 0.45*FADE)
    newcov[mcz] = 'moss_carpet'
    # ---- 4 꽃밭 덩어리 ----
    PF = warp_noise((hh, ww), 14.0, 30.0, rng)
    landM = land & ~trunk
    patch_lab = np.zeros((hh, ww), np.int32); patches = []
    for gk, p in PL.items():
        if not p['fl'] or p['pa'] <= 0: continue
        gm = (grp == gk) & landM & ZM
        if gm.sum() < 2000: continue
        thr = np.quantile(PF[gm], 1-p['pa']*1.15)
        pm = gm & (PF > thr)
        for rep_ in range(6):
            lab_, n_ = ndi.label(pm); sz_ = np.bincount(lab_.ravel()); dia = 2*np.sqrt(sz_/np.pi)
            big = np.nonzero((dia > 150) & (np.arange(len(sz_)) > 0))[0]
            if not len(big): break
            for j in big: pm &= ~((lab_ == j) & (PF < thr + 0.12*(rep_+1)))
        lab_, n_ = ndi.label(pm); sz_ = np.bincount(lab_.ravel()); dia = 2*np.sqrt(sz_/np.pi)
        for j in range(1, n_+1):
            if dia[j] < 30 or dia[j] > 150: continue
            m_ = lab_ == j
            if (ndi.binary_fill_holes(m_).sum() - sz_[j]) > 0.05*sz_[j]: continue     # 나무 덩어리 등을 둘러싼 고리 모양 꽃밭은 버림
            zz_, xx_ = np.nonzero(m_); ev = np.linalg.eigvalsh(np.cov(np.stack([zz_, xx_]).astype(float)))
            if np.sqrt(ev[1]/max(ev[0], 1e-6)) > 2.5: continue                          # 길쭉한 띠·초승달 모양 꽃밭은 버림
            bd_ = m_ & ~ndi.binary_erosion(m_)
            if (bd_ & (FADE < 0.8)).sum() > 0.25*bd_.sum(): continue                    # 둘레의 1/4 넘게가 구역 가장자리에서 잘린 꽃밭(곧은 변)은 버림
            pid = len(patches)+1; patch_lab[m_] = pid
            k1 = rng.integers(len(p['fl'])); k2 = (k1 + 1 + rng.integers(max(len(p['fl'])-1, 1))) % len(p['fl'])
            if zname.startswith('①') and gk == 'P' and (bnameb[m_] == 'sunflower_plains').mean() > 0.5: sp = ['sunflower', p['fl'][k1]]
            else: sp = [p['fl'][k1], p['fl'][k2]]
            zz_, xx_ = np.nonzero(m_)
            patches.append(dict(id=pid, 묶음=gk, 지름=round(float(dia[j])), 종류=sp, x=int(xx_.mean())+x0, z=int(zz_.mean())+z0))
    din = ndi.distance_transform_edt(patch_lab > 0)
    pdens = np.zeros((hh, ww), np.float32)
    for gk, p in PL.items():
        if p['pd']: pdens[(grp == gk)] = p['pd']
    pf_p = pdens*np.clip(din/3.0, 0, 1)**0.7*(0.85 + 0.25*N16)*FADE
    flm = can_plant & (newcov == '') & (patch_lab > 0) & (u2 < pf_p)
    Nsp = noise((hh, ww), 4.0, rng)
    for pt in patches:
        m_ = flm & (patch_lab == pt['id'])
        a, b_ = pt['종류']
        newcov[m_ & (Nsp > -0.67)] = a; newcov[m_ & (Nsp <= -0.67)] = b_     # 약 75 : 25, 덩어리 안에서도 무리
    # ---- 5 풀(덮개 목표에 맞춤) ----
    mod = np.clip(1 + 0.45*N128 + 0.3*N48 + 0.2*N16, 0.2, 1.9)*(1 + 0.3*wet)*(1 - 0.5*np.clip(slope, 0, 1))*FADE
    Mbox = BOX & landM
    hasP0 = PLANTN[CV]      # 원래 있던 식물(유지)
    gsc = {}
    for gk, p in PL.items():
        gm = Mbox & (grp == gk)
        if gk == 'Y': gm &= on_soil      # 건조 묶음은 '건조 잔디' 칸 기준(사막 모래·테라코타 바닥 제외)
        if gm.sum() < 300: continue
        have = int((gm & (hasP0 | (newcov != '') & (newcov != 'air'))).sum())
        need = (p['t'] + ZBOOST.get(zname[0], 0)*(gk in ('P', 'F', 'Y')))*gm.sum() - have
        pc = can_plant & (newcov == '') & (grp == gk)
        s = solve_scale(mod[pc & BOX], need)
        gsc[gk] = dict(칸=int(gm.sum()), 있던것=have, 필요=int(need), 심을수있는칸=int((pc & BOX).sum()), 배율=round(s, 3),
                       최대도달=round(float((have + np.clip(9*mod[pc & BOX], 0, 0.95).sum())/gm.sum()), 3))
        pg = pc & (u < np.clip(s*mod, 0, 0.95))
        names_g = [a for a, _ in p['grass']]; w = np.array([b for _, b in p['grass']], np.float64)
        v = 0.65*noise((hh, ww), 5.0, rng) + 0.35*rng.standard_normal((hh, ww)).astype(np.float32); uu = ndtr(v/np.sqrt(0.65**2+0.35**2))
        sel = np.searchsorted(np.cumsum(w/w.sum()), uu)
        for i, nm in enumerate(names_g): newcov[pg & (sel == i)] = nm
    # 두 칸 식물 윗칸이 막힐 곳(바로 위 블록 있음)은 한 칸짜리로
    blocked_up = (TP == G+2) | (TP == G+1)
    for a, b_ in (('tall_grass', 'short_grass'), ('large_fern', 'fern'), ('sunflower', 'dandelion')):
        newcov[(newcov == a) & blocked_up] = b_
    # 바위가 된 칸 위 풀 제거
    stony = np.isin(after_name, ['stone', 'andesite', 'gravel', 'cobblestone', 'terracotta']) & (newtop_name != '')
    newcov[stony & np.isin(NN[CV], ['short_grass', 'tall_grass', 'fern', 'large_fern'])] = 'air'
    newcov[stony & (newcov != 'air')] = ''
    # ---- 키 ----
    rot = rng.integers(0, 4, (hh, ww)); FACE = ['north', 'east', 'south', 'west']
    amt = rng.integers(1, 5, (hh, ww))
    NT = np.full((hh, ww), -1, np.int32); NC = NT.copy(); NU = NT.copy()
    for nm in np.unique(newtop_name[newtop_name != '']):
        if nm == 'grass_block': NT[newtop_name == nm] = key('minecraft:grass_block[snowy=false]')
        elif nm == 'podzol': NT[newtop_name == nm] = key('minecraft:podzol[snowy=false]')
        else: NT[newtop_name == nm] = key('minecraft:'+nm)
    for zz_, xx_ in zip(*np.nonzero(newcov != '')):
        nm = newcov[zz_, xx_]
        if nm.startswith('leaf_litter#'):
            k = f"minecraft:leaf_litter[facing={FACE[rot[zz_, xx_]]},segment_amount={nm.split('#')[1]}]"
        elif nm in ('wildflowers', 'pink_petals'):
            k = f"minecraft:{nm}[facing={FACE[rot[zz_, xx_]]},flower_amount={amt[zz_, xx_]}]"
        elif nm == 'sweet_berry_bush': k = 'minecraft:sweet_berry_bush[age=2]'
        elif nm in DOUBLE:
            k = f'minecraft:{nm}[half=lower]'; NU[zz_, xx_] = key(f'minecraft:{nm}[half=upper]')
        elif nm == 'air': k = 'minecraft:air'
        else: k = 'minecraft:'+nm
        NC[zz_, xx_] = key(k)
    # 예상 덮개(상자, 설계 기준)
    afterP = (hasP0 & ~((newcov == 'air'))) | ((newcov != '') & (newcov != 'air'))
    exp_cov = round(100*float((afterP & Mbox).sum())/max(Mbox.sum(), 1), 1)
    exp_bare = int(((after_name == 'grass_block') & ~afterP & Mbox & (NN[CV] == 'air') | ((after_name == 'grass_block') & (newcov == 'air') & Mbox)).sum())
    bareM = (after_name == 'grass_block') & ~afterP & Mbox
    exp_bare_by = dict(편집가능=int((bareM & EDIT).sum()), 물가12=int((bareM & nearw).sum()), 물가여유=int((bareM & softlock & ~nearw & ~lock).sum()),
                       길=int((bareM & ndi.binary_dilation(path, iterations=2)).sum()), 경사=int((bareM & EDIT & steep).sum()), 구역밖=int((bareM & ~ZM).sum()), 그밖잠금=int((bareM & lock & ~nearw).sum()))
    OUT[zname] = dict(x0=x0, z0=z0, NT=NT, NC=NC, NU=NU, BIO=bio_t, ZM=ZM, E=E, lock=lock, PATCH=patch_lab)
    mats = {MATN[k]: int(((after_name == MATN[k]) & (NT >= 0)).sum()) for k in MATN}
    NUM[zname] = dict(바닥바뀐칸=int((NT >= 0).sum()), 청소칸=int(((reset | small_sp) & (newtop_name == 'grass_block')).sum()), 반점청소덩어리=len(sp_list), 반점청소크기=sorted(sp_list)[-10:],
                     가는잔재정리=thin_list, 외벽앞치마=dict(채움=int((rim_fill & (cls > 0)).sum()), 잔재정리=int((rim_clean & small_sp).sum())),재질=mats, 숲바닥칸=int((floor_fin & (NT >= 0)).sum()), 숲바닥문턱=thrQ, 덮개바뀐칸=int((NC >= 0).sum()),
                     덮개종류={k: int(v) for k, v in zip(*np.unique(np.where(np.char.startswith(newcov[newcov != ''].astype(str), 'leaf_litter'), 'leaf_litter', newcov[newcov != ''].astype(str)), return_counts=True))},
                     바이옴바꿀칸=int((bio_t >= 0).sum()), 바이옴덮어쓰기=over, 녹인눈층=melt_n, 바이옴=sorted({BNL[v] for v in np.unique(bio_t[bio_t >= 0])}),
                     꽃밭=dict(수=len(patches), 목록=patches[:12]), 풀배율=gsc, 예상덮개=exp_cov, 예상맨잔디=exp_bare, 맨잔디자리=exp_bare_by,구역칸=int(ZM.sum()), 고칠수있는칸=int(E.sum()))
    log(zname, json.dumps({k: v for k, v in NUM[zname].items() if k not in ('꽃밭',)}, ensure_ascii=False)[:1500])
arr = {}
for k, v in OUT.items():
    for a in ('NT', 'NC', 'NU', 'BIO', 'ZM', 'E', 'lock', 'PATCH'): arr[f'{k}|{a}'] = v[a]
np.savez_compressed(ED/'05-0A2_지면설계.npz', **arr)
(ED/'05-0A2_지면설계.json').write_text(json.dumps(dict(KEYS=KEYS, BIONAMES=BNAMES, 구역={k: dict(x0=v['x0'], z0=v['z0'], 상자=[ZONES[k][0], ZONES[k][1], ZS]) for k, v in OUT.items()},
                                                   수치=NUM), ensure_ascii=False, indent=1, default=str), encoding='utf8')
log('끝')
