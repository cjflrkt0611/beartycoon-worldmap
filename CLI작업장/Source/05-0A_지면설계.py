"""05-0A 지면 설계 + 시험 구역 편집 목록(월드 쓰기 없음).
시험 구역 4곳(각 256×256, 가장자리는 굽은 노이즈로 12–34칸 안쪽에서 끝남)에 지시서 2장 규칙을 적용한 결과를 배열로 만든다.
 0 청소: 고칠 수 있는 칸의 옛 흙 무늬(거친 흙·흙·포드졸·이끼 조각, 반원·부채꼴 등)를 잔디로 되돌린 뒤 지형 규칙으로 다시 칠함.
   잔디 위 모래·자갈 낱개 반점(600칸 미만, 둘레가 대부분 잔디)은 잔디로.
 1 지형이 이유인 재질: 가파른 사면(경사 1:1↑) → 돌·안산암, 볼록한 능선 → 거친 흙·자갈, 절벽 밑 낙석 비탈 → 조약돌·자갈·거친 흙,
   물이 모이는 골(흐름 누적) → 숲은 이끼 블록, 늪은 진흙, 초지는 재질 대신 풀을 짙게.
 2 숲 바닥: 침엽 수관 덩어리 아래 포드졸(+거친 흙), 활엽 수관 아래 낙엽 깔개(leaf_litter, 덮개).
 3 지표 식물 흐름형 무리: 16·48·128블록 노이즈 + 습도(흐름) + 햇빛(수관) + 경사로 밀도, 꽃은 종류별 무리(경계 흐림), 열린 초원은 남김.
 바이옴: 시험 구역 굽은 마스크 안에서 05-0A_바이옴설계 의 새 바이옴.
잠금(바꾸지 않음): 물·유체 + 물가 12칸, 길(dirt_path) 2칸, 구조물 블록 6칸, 바람 진입로 둘레 16칸(b23), 03-1 핵심층, 03-2·04-1에서 바뀐 열(03-2A 판독과 다른 열),
   눈 바닥·눈층, 줄기 밑동, 지형 높이(바꾸지 않음).
검사(설계 단계, 저장 후 검수에서 다시): 새 곧은 경계 0, 둥근 도형 0, 반점·외딴 덩어리 0, 등고선 띠 0 — 걸리면 그 덩어리를 되돌리고 다시 검사.
출력: Editing/05-0A_지면설계.npz (구역마다 newtop·newcov·newup·biome), Editing/05-0A_지면설계.json (KEYS, 구역, 수치)
시드 50052. 실행: python -I Source/05-0A_지면설계.py"""
import sys, json, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy import ndimage as ndi
from scipy.special import expit
from b50_공통 import *
import b50_검사 as K
from b23_접경 import wind_entry_lock
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
ZONES = {'①평지초원': (1700, 2540), '②숲가장자리': (900, 2120), '③추운사면': (3880, 1520), '④건조': (4880, 2560)}
ZS = 256; MG = 48
S, names, bnames = load_read()
g = S['g'].astype(np.int32); gid = S['gid'].astype(np.int32); cov = S['cov'].astype(np.int32); fl = S['fl'].astype(np.int32)
top = S['top'].astype(np.int32); tid = S['tid'].astype(np.int32); bio = S['bio'].astype(np.int32)
NN = np.array(names, dtype=object)
A0 = np.load(ED/'03-2A_판독.npz'); nA = np.array(json.loads((ED/'03-2A_블록이름.json').read_text(encoding='utf8')), dtype=object)
BZ = np.load(ED/'05-0A_바이옴설계.npz'); BNEW = BZ['new']; BCUR = BZ['cur']; BNAMES = list(BZ['names']); MELT = BZ['melt']
R = np.load(ED/'05-0A_실측.npz')['R']; core = np.load(ED/'03-2A_진단.npz')['core31']
E16, _ = wind_entry_lock(ED)
KEYS = []; KI = {}
def key(s):
    if s not in KI: KI[s] = len(KEYS); KEYS.append(s)
    return KI[s]
EXCN = np.array([any(k in n for k in ('planks', 'slab', 'stairs', 'bricks', 'wall', 'glass', 'concrete', 'polished', 'chiseled', 'cut_', 'smooth_stone', 'hay', 'crafting',
                                      'bone_block', 'fence', 'lantern', 'torch', 'door', 'carpet', 'wool', 'bed', 'barrel', 'chest', 'rail', 'sign', 'campfire', 'bell')) for n in names])
LOGN = np.array([('_log' in n or '_wood' in n or n in ('mushroom_stem', 'red_mushroom_block', 'brown_mushroom_block')) for n in names])
LEAFN = np.array(['leaves' in n for n in names]); CONIFN = np.array([('spruce' in n or 'pine' in n) and 'leaves' in n for n in names])
SOFT = np.isin(NN, ['grass_block', 'dirt', 'coarse_dirt', 'podzol', 'rooted_dirt', 'moss_block'])
SANDG = np.isin(NN, ['sand', 'gravel', 'red_sand'])
COVOK = np.isin(NN, ['air', 'short_grass', 'tall_grass', 'fern', 'large_fern'])   # 덮개를 바꿔도 되는 것(빈칸·풀). 꽃·눈층·나무는 둠
GROUP = {'plains': 'P', 'sunflower_plains': 'P', 'meadow': 'M', 'forest': 'F', 'birch_forest': 'F', 'flower_forest': 'FF', 'dark_forest': 'D', 'pale_garden': 'D',
         'taiga': 'T', 'snowy_taiga': 'T', 'grove': 'T', 'old_growth_spruce_taiga': 'T', 'snowy_plains': 'C', 'windswept_hills': 'C', 'stony_peaks': 'C',
         'snowy_slopes': 'C', 'frozen_peaks': 'C', 'savanna': 'Y', 'desert': 'Y', 'badlands': 'Y', 'wooded_badlands': 'Y', 'swamp': 'S', 'cherry_grove': 'M'}
for t in TWI6: GROUP[t] = 'F'
# 지표 식물 표(바이옴 묶음 → 기본 밀도, 풀 무게, 꽃 종류)
PL = {'P': dict(d=0.22, grass=[('short_grass', .70), ('tall_grass', .20), ('bush', .04), ('fern', .06)], fl=['dandelion', 'poppy', 'oxeye_daisy', 'azure_bluet', 'cornflower'], fp=0.22, wild=0.10),
      'M': dict(d=0.34, grass=[('short_grass', .50), ('tall_grass', .42), ('bush', .03), ('fern', .05)], fl=['cornflower', 'allium', 'oxeye_daisy', 'dandelion', 'azure_bluet', 'poppy'], fp=0.30, wild=0.18),
      'F': dict(d=0.20, grass=[('short_grass', .52), ('fern', .30), ('bush', .08), ('tall_grass', .10)], fl=['lily_of_the_valley', 'dandelion', 'poppy'], fp=0.08, wild=0.0),
      'D': dict(d=0.22, grass=[('fern', .45), ('short_grass', .35), ('large_fern', .08), ('bush', .12)], fl=['lily_of_the_valley'], fp=0.04, wild=0.0),
      'FF': dict(d=0.30, grass=[('short_grass', .65), ('fern', .20), ('bush', .15)], fl=['allium', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'lily_of_the_valley', 'red_tulip', 'orange_tulip', 'white_tulip', 'pink_tulip'], fp=0.45, wild=0.0, petals=0.12),
      'T': dict(d=0.20, grass=[('fern', .45), ('large_fern', .12), ('short_grass', .35), ('sweet_berry_bush', .08)], fl=[], fp=0.0, wild=0.0),
      'C': dict(d=0.10, grass=[('short_grass', .65), ('fern', .30), ('bush', .05)], fl=[], fp=0.0, wild=0.0),
      'Y': dict(d=0.18, grass=[('short_dry_grass', .55), ('tall_dry_grass', .25), ('short_grass', .08), ('dead_bush', .08), ('bush', .04)], fl=[], fp=0.0, wild=0.0),
      'S': dict(d=0.18, grass=[('short_grass', .40), ('fern', .40), ('bush', .20)], fl=['blue_orchid'], fp=0.10, wild=0.0)}
DOUBLE = {'tall_grass', 'large_fern', 'sunflower', 'lilac', 'peony', 'rose_bush'}
def flow_acc(h):
    """D8 흐름 누적(높은 칸부터 가장 낮은 이웃으로)."""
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
OUT = {}; NUM = {}
rng_master = np.random.default_rng(50052)
for zname, (zx, zz) in ZONES.items():
    rng = np.random.default_rng(rng_master.integers(1 << 30))
    x0, z0 = zx-MG, zz-MG; x1, z1 = zx+ZS+MG, zz+ZS+MG
    sl = (slice(z0, z1), slice(x0, x1)); hh, ww = z1-z0, x1-x0
    G = g[sl]; GI = gid[sl]; CV = cov[sl]; FL = fl[sl]; TP = top[sl]; TI = tid[sl]
    water = FL > G; land = (G > -64) & ~water
    nearw = ndi.distance_transform_edt(~water) <= 12
    path = NN[GI] == 'dirt_path'
    chg_prev = (nA[A0['gid'][sl]] != NN[GI]) | (A0['g'][sl] != G) | (nA[A0['cov'][sl]] != NN[CV])
    snowc = np.isin(NN[GI], ['snow_block', 'powder_snow']) | (NN[CV] == 'snow')
    trunk = LOGN[CV]
    lock = ~land | nearw | ndi.binary_dilation(path, iterations=2) | ndi.binary_dilation(EXCN[GI] | EXCN[CV], iterations=6) | E16[sl] | core[sl] | chg_prev | snowc | trunk
    # 구역 굽은 마스크: 상자 가장자리에서 12–34칸 안쪽
    NW = noise((hh, ww), 10.0, rng)
    dbox = np.minimum.reduce([np.arange(hh)[:, None]-MG+np.zeros((1, ww)), MG+ZS-1-np.arange(hh)[:, None]+np.zeros((1, ww)),
                              np.arange(ww)[None, :]-MG+np.zeros((hh, 1)), MG+ZS-1-np.arange(ww)[None, :]+np.zeros((hh, 1))])
    ZM = dbox - 23 + 11*NW > 0
    FADE = np.clip((dbox - 23 + 11*NW)/28, 0, 1).astype(np.float32)          # 구역 가장자리 28칸에서 0→1 (식물·청소가 서서히)
    E = ZM & ~lock & SOFT[GI] & COVOK[CV]
    # ---- 지형 장 ----
    gf = G.astype(np.float32); gs = ndi.gaussian_filter(gf, 1.5)
    gz_, gx_ = np.gradient(gs); slope = np.hypot(gz_, gx_)
    curv = gf - ndi.gaussian_filter(gf, 4.0)                  # + 볼록(능선), − 오목(골)
    acc = flow_acc(ndi.gaussian_filter(gf, 2.0)); wet = np.clip((np.log1p(acc)-2.5)/3.0, 0, 1) * (slope < 0.35)
    wet = ndi.gaussian_filter(wet, 1.5)
    canopy = LEAFN[TI] & (TP > G+2); conif = CONIFN[TI] & (TP > G+2)
    cd = ndi.gaussian_filter(canopy.astype(np.float32), 2.5); cdc = ndi.gaussian_filter(conif.astype(np.float32), 2.5)
    N16 = noise((hh, ww), 4.0, rng); N16b = noise((hh, ww), 4.0, rng); N48 = noise((hh, ww), 12.0, rng); N128 = noise((hh, ww), 32.0, rng)
    # 블록마다 새 바이옴 묶음
    bc = BNEW[z0//4:(z1+3)//4, x0//4:(x1+3)//4]
    bb = np.repeat(np.repeat(bc, 4, 0), 4, 1)[z0 % 4: z0 % 4 + hh, x0 % 4: x0 % 4 + ww]
    grp = np.array([GROUP.get(BNAMES[i], 'P') for i in range(len(BNAMES))], dtype=object)[bb]
    terr_near = ndi.distance_transform_edt(~(NN[GI] == 'terracotta') & ~np.char.endswith(NN[GI].astype(str), '_terracotta')) <= 16
    # ---- 0 청소 ----
    newtop = np.full((hh, ww), -1, np.int32)
    base = np.where(E, NN.tolist().index('grass_block') if 'grass_block' in names else 0, GI)   # 이름번호
    # 옛 흙 조각은 덩어리째: 85% 이상이 고칠 수 있는 칸이면 통째로 청소, 아니면 통째로 둠(중간에서 잘라 반달 잔재를 남기지 않음).
    # 구역 가장자리 쪽 덩어리는 FADE 확률로 남겨 경계가 선으로 보이지 않게 한다.
    softp = ZM | ~ZM
    softp = SOFT[GI] & (NN[GI] != 'grass_block') & land
    reset = np.zeros((hh, ww), bool)
    labp, npp = ndi.label(softp)
    if npp:
        szp = np.bincount(labp.ravel()); inE = np.bincount(labp.ravel(), weights=(E & softp).ravel().astype(float))
        fz = ndi.mean(FADE, labp, np.arange(npp+1)); fz = np.nan_to_num(fz)
        ok = (inE >= 0.85*szp) & (rng.random(npp+1) < fz*1.3); ok[0] = False
        reset = ok[labp] & softp & ~lock
        E = E | reset
    # 잔디 위 모래·자갈 낱개 반점
    spk = ZM & ~lock & SANDG[GI]
    lab, n = ndi.label(spk); szs = np.bincount(lab.ravel())
    ring_grass = ndi.binary_dilation(spk, iterations=2) & ~spk & (NN[GI] == 'grass_block')
    small_sp = np.zeros_like(spk)
    if n:
        gr_frac = np.bincount(lab.ravel(), weights=ndi.binary_dilation(ring_grass, iterations=1).ravel().astype(float))
        for j in np.nonzero((szs < 600))[0]:
            if j == 0: continue
            small_sp |= lab == j
    if n:
        fzs = np.nan_to_num(ndi.mean(FADE, lab, np.arange(n+1))); keep_sp = rng.random(n+1) < fzs*1.3; keep_sp[0] = False
        small_sp &= keep_sp[lab]
    small_sp &= COVOK[CV]
    # ---- 1 지형 재질 ----
    cls = np.zeros((hh, ww), np.uint8)   # 0 잔디(바뀜 없음) 1 돌 2 안산암 3 거친 흙 4 자갈 5 조약돌 6 이끼 7 진흙 8 포드졸 9 테라코타
    steep = (slope + 0.18*N16) >= 1.0
    cliff = slope >= 1.4
    rockt = np.where(N48 > 0.45, 2, 1)
    cls[steep] = rockt[steep]
    dry = grp == 'Y'
    cls[steep & dry & terr_near] = 9; cls[steep & dry & ~terr_near] = 3
    ridge = (curv + 0.4*N16 > 1.3) & (slope > 0.25) & (slope < 1.0)
    cls[ridge & (cls == 0)] = np.where(N16b[ridge & (cls == 0)] > 0.7, 4, 3)
    if cliff.any():
        dcl, (iz, ix) = ndi.distance_transform_edt(~cliff, return_indices=True)
        drop = gf[iz, ix] - gf
        tl = np.clip(drop*0.5, 0, 9)*(0.75+0.25*N16)
        tal = (dcl > 0) & (dcl <= tl) & (drop >= 3) & (slope < 1.0) & (cls == 0)
        tm = np.where(dcl < 0.35*tl + 0.8*N16b, 5, np.where(dcl < 0.7*tl, 4, 3))
        cls[tal] = tm[tal]
    else:
        tal = np.zeros_like(cliff)
    wetm = (wet + 0.15*N16 > 0.55) & (cls == 0)
    cls[wetm & np.isin(grp, ['F', 'D', 'FF', 'T']) & (cd > 0.3)] = 6
    cls[wetm & (grp == 'S')] = 7
    # ---- 2 숲 바닥 ----
    pod = (cdc + 0.12*N16 > 0.42) & (cls == 0) & np.isin(grp, ['T', 'C', 'F', 'D'])
    cls[pod] = np.where(N16b[pod] > 0.75, 3, 8)
    MATN = {1: 'stone', 2: 'andesite', 3: 'coarse_dirt', 4: 'gravel', 5: 'cobblestone', 6: 'moss_block', 7: 'mud', 8: 'podzol', 9: 'terracotta'}
    # 편집 가능한 칸만, 그리고 검사 → 덩어리 되돌림 반복
    cls[~E] = 0
    for it in range(6):
        c0 = np.where(lock | ~ZM, 0, 1).astype(np.uint8)
        # 전(청소 뒤 기준 = 잔디), 후(cls) — 측정은 '지금 지면 묶음' 대비
        ph_before = phys_map(GI, CV, names)
        after_name = np.where(cls > 0, np.vectorize(lambda k: MATN.get(int(k), 'grass_block'))(cls), np.where(reset | small_sp, 'grass_block', NN[GI]))
        ph_after = phys_lut(names + list(MATN.values()))[np.vectorize(lambda s: (names + list(MATN.values())).index(s))(after_name)]
        ph_after = np.where((ph_after > 0) & (ph_after != 5) & (NN[CV] == 'snow'), 4, ph_after).astype(np.uint8)
        chg = (ph_after != ph_before)
        msk = land & ~path
        bad = np.zeros((hh, ww), bool)
        # 반점·외딴 덩어리(바뀐 칸이 든 50칸 미만, 600칸 미만이고 원래 같은 재질에 안 닿음)
        for k in np.unique(ph_after[chg]):
            lab, n = ndi.label((ph_after == k) & msk)
            if n == 0: continue
            sz = np.bincount(lab.ravel())
            hasc = np.bincount(lab.ravel(), weights=(chg & (ph_after == k)).ravel().astype(float)) > 0
            old_same = np.bincount(lab.ravel(), weights=((ph_before == k) & (ph_after == k) & ~reset & ~small_sp).ravel().astype(float))
            badj = hasc & ((sz < 50) | ((sz < 600) & (old_same < 0.3*sz))); badj[0] = False
            bad |= badj[lab] & chg
        # 둥근 도형·등고선 띠·곧은 경계
        bl = K.blobs(ph_after, msk & ZM);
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
        if not bad.any(): break
        # 되돌림: 새 재질이면 잔디로(cls 0), 청소 칸이면 원래대로 둠(청소 취소)
        cls[bad] = 0
        undo_reset = bad & (cls == 0) & (reset | small_sp) & (it >= 2)
        reset &= ~undo_reset; small_sp &= ~undo_reset
        log(zname, '검사 되돌림', it, int(bad.sum()), '직선', n0, n1, '도형', len(bl), '띠', len(bd))
    after_name = np.where(cls > 0, np.vectorize(lambda k: MATN.get(int(k), 'grass_block'))(cls), np.where(reset | small_sp, 'grass_block', NN[GI]))
    newtop_name = np.where((after_name != NN[GI]) & (ZM | reset) & ~lock, after_name, '')
    # ---- 3 지표 식물 + 낙엽 깔개 ----
    newcov = np.full((hh, ww), '', dtype=object)
    on_grass = (after_name == 'grass_block') | np.isin(after_name, ['podzol', 'coarse_dirt', 'moss_block'])
    can_plant = ZM & ~lock & on_grass & (NN[CV] == 'air') & ~steep
    u = rng.random((hh, ww)); u2 = rng.random((hh, ww)); u3 = rng.random((hh, ww))
    dens = np.zeros((hh, ww), np.float32); fp = np.zeros((hh, ww), np.float32); wild = np.zeros((hh, ww), np.float32)
    for gk, p in PL.items():
        m = grp == gk
        dens[m] = p['d']; fp[m] = p['fp']; wild[m] = p['wild']
    D = dens*(1 + 0.6*N128 + 0.35*N48 + 0.2*N16)*(1 + 0.6*wet)*(1 - np.clip(slope, 0, 1)*0.7)*(1 - 0.35*cd)
    D = np.where(N128 < -0.9, D*0.2, D)                         # 열린 초원은 남김
    D = np.clip(D, 0, 0.8)*FADE
    plant = can_plant & (u < D)
    # 꽃 무리: 꽃 종류는 큰 노이즈(σ40) argmax + 흔들림, 무리 여부는 N48·N16
    Fd = noise((hh, ww), 12.0, rng) + 0.6*noise((hh, ww), 4.0, rng)
    flower_p = fp*expit((Fd-0.9)/0.3)
    FN = [noise((hh, ww), 40.0/4, rng) for _ in range(9)]
    for gk, p in PL.items():
        m = plant & (grp == gk)
        if not m.any(): continue
        fl_m = m & (u2 < flower_p) & (len(p['fl']) > 0)
        if p['fl']:
            k = len(p['fl']); sc = np.stack(FN[:k]) + 0.35*rng.standard_normal((k, hh, ww)).astype(np.float32)
            ch = np.argmax(sc, 0)
            for i, f in enumerate(p['fl']): newcov[fl_m & (ch == i)] = f
        rest = m & ~fl_m
        names_g = [a for a, _ in p['grass']]; w = np.array([b for _, b in p['grass']], np.float64)
        # 그늘·물기에 따라 고사리·큰 풀 무게
        r = u3
        cum = np.cumsum(w/w.sum())
        sel = np.searchsorted(cum, r)
        for i, nm in enumerate(names_g): newcov[rest & (sel == i)] = nm
        if p.get('wild'):
            wm = can_plant & (grp == gk) & (u2 < p['wild']*expit((Fd-1.2)/0.25)*FADE) & ~plant
            newcov[wm] = 'wildflowers'
        if p.get('petals'):
            pm = can_plant & (grp == gk) & (u2 < p['petals']*expit((FN[0]-0.8)/0.3)*FADE) & ~plant & (newcov == '')
            newcov[pm] = 'pink_petals'
    # 해바라기(sunflower_plains)
    sunm = can_plant & (np.array(BNAMES, dtype=object)[bb] == 'sunflower_plains') & (u2 < 0.10*expit((Fd-0.6)/0.3)*FADE) & (newcov == '')
    newcov[sunm] = 'sunflower'
    # 낙엽 깔개: 활엽 수관 아래(빈 칸)
    broad = np.clip(cd - cdc, 0, 1)
    lit = ZM & ~lock & (newcov == '') & (NN[CV] == 'air') & on_grass & (u < np.clip((broad-0.25)*1.3*(0.6+0.4*N16), 0, 0.85)*FADE) & np.isin(grp, ['F', 'D', 'FF', 'P', 'M'])
    seg = np.clip((broad*4 + N16).astype(int), 1, 4)
    for s_ in range(1, 5):
        newcov[lit & (seg == s_)] = f'leaf_litter#{s_}'
    # 이끼 깔개: 짙은 숲 물기
    mc = ZM & ~lock & (newcov == '') & (NN[CV] == 'air') & on_grass & (grp == 'D') & (wet > 0.45) & (u2 < 0.35)
    newcov[mc] = 'moss_carpet'
    # 바위가 된 칸 위 풀 제거
    stony = np.isin(after_name, ['stone', 'andesite', 'gravel', 'cobblestone', 'terracotta']) & (newtop_name != '')
    clr = stony & np.isin(NN[CV], ['short_grass', 'tall_grass', 'fern', 'large_fern'])
    newcov[clr] = 'air'
    newcov[stony & (newcov != 'air')] = ''
    # 바이옴(구역 굽은 마스크 안 칸) + 구역 안 날씨 맞춤(눈 바닥 칸은 눈 바이옴, 작은 눈층 조각은 녹임) + 잘린 조각 정리
    cz0, cx0 = z0//4, x0//4
    bio_t = np.full(bc.shape, -1, np.int32)
    cell_in = ZM[2::4, 2::4]
    hb, wb = min(cell_in.shape[0], bc.shape[0]), min(cell_in.shape[1], bc.shape[1])
    cell_in = cell_in[:hb, :wb]
    curc = BCUR[cz0:cz0+hb, cx0:cx0+wb]; nc = bc[:hb, :wb]
    bio_t[:hb, :wb] = np.where(cell_in & (nc != curc), nc, -1)
    def csum(a): return a[:hb*4, :wb*4].reshape(hb, 4, wb, 4).sum((1, 3))
    snowb = snowc & land; layer = snowb & ~np.isin(NN[GI], ['snow_block', 'powder_snow'])
    cnt_s = csum(snowb); cnt_blk = csum(snowb & ~layer)
    lock2 = ~land | nearw | ndi.binary_dilation(path, iterations=2) | ndi.binary_dilation(EXCN[GI] | EXCN[CV], iterations=6) | E16[sl] | core[sl] | trunk   # 03-2 결과의 작은 눈 조각은 녹임 허용(다듬기)
    meltable_c = csum(layer & ~lock2) == csum(layer)
    labs, nls = ndi.label(snowb, structure=np.ones((3, 3)))
    szs_ = np.bincount(labs.ravel()); lk_ = np.bincount(labs.ravel(), weights=(snowb & lock2).ravel().astype(float))
    compok = (szs_ <= 1200) & (lk_ == 0); compok[0] = True
    meltable_all = csum(snowb & ~compok[labs]) == 0          # 칸에 걸린 눈 덩어리가 모두 1200칸 이하·잠금 없음 → 통째로 녹일 수 있음
    meltable_c = meltable_c & meltable_all
    melt_blk = np.zeros((hb, wb), bool)
    gmx_c = G[:hb*4, :wb*4].reshape(hb, 4, wb, 4).max((1, 3)); gmn_c = G[:hb*4, :wb*4].reshape(hb, 4, wb, 4).min((1, 3))
    canc = csum(canopy)/16.0
    SNOWYMAP = {'taiga': 'snowy_taiga', 'forest': 'snowy_taiga', 'dark_forest': 'snowy_taiga', 'plains': 'snowy_plains', 'meadow': 'snowy_plains',
                'windswept_hills': 'snowy_slopes', 'stony_peaks': 'snowy_slopes', 'pale_garden': 'snowy_slopes', 'savanna': 'snowy_plains', 'sunflower_plains': 'snowy_plains'}
    BNL = list(BNAMES)
    def bix(n):
        if n not in BNL: BNL.append(n); BNAMES.append(n)
        return BNL.index(n)
    melt_c = np.zeros((hb, wb), bool); melt_blk = np.zeros((hb, wb), bool)
    cell_ext = ndi.binary_dilation(cell_in, iterations=10)         # 바이옴만 구역 밖 40블록까지 손댈 수 있음(섬·눈 맞춤용)
    cell_ext[[0, -1], :] = False; cell_ext[:, [0, -1]] = False
    def snowy_t(n0, a, b):
        t = SNOWYMAP.get(n0, 'snowy_plains')
        if t in ('snowy_taiga', 'snowy_plains') and gmx_c[a, b] >= 150: t = 'grove' if canc[a, b] > 0.12 else 'snowy_slopes'
        if t == 'snowy_taiga' and canc[a, b] < 0.08: t = 'snowy_plains'
        return t
    SNOWYB = {'snowy_plains', 'snowy_taiga', 'grove', 'snowy_slopes', 'frozen_peaks', 'snowy_beach', 'ice_spikes', 'frozen_river'}
    fin = np.where(bio_t[:hb, :wb] >= 0, bio_t[:hb, :wb], curc)
    WLz = weather_lut(BNL)
    def rains(f): return (WLz[f, np.clip(gmx_c+1, -64, 320)+64] != 2) | (WLz[f, np.clip(gmn_c+1, -64, 320)+64] != 2)
    # 1) 눈 영역 SZ: 눈 바닥이 있는 칸 + 그 둘레를 매끄럽게(σ1칸) 감싼 칸. 구역(확장) 안에서만 의미
    hasS = cnt_s > 0
    SZ = hasS | (ndi.gaussian_filter(hasS.astype(np.float32), 1.0) >= 0.3)
    # 2) 49칸 미만 눈 영역 조각 → 그 안 눈 덩어리를 통째로 녹일 수 있으면 녹임(1200블록 이하·잠금 없음), 못 하면 둠
    labz, nz_ = ndi.label(SZ)
    if nz_:
        szz = np.bincount(labz.ravel())
        for j in np.nonzero(szz < 49)[0]:
            if j == 0: continue
            cm = labz == j
            if not cell_ext[cm].all(): continue
            if meltable_all[cm].all():
                melt_c |= cm & hasS; melt_blk |= cm & (cnt_blk > 0); SZ &= ~cm
    # 3) 눈 영역 안에서 비가 오는 칸 → 눈 바이옴(구역 확장 안만)
    WLz = weather_lut(BNL + ['snowy_plains', 'snowy_taiga', 'grove', 'snowy_slopes'])
    # 눈 영역 덩어리마다 눈 바이옴 한 종류로(칸마다 다르게 고르면 모자이크가 됨): 덩어리 안 기존 눈 바이옴 최빈, 없으면 후보 최빈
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
    fin = np.where(bio_t[:hb, :wb] >= 0, bio_t[:hb, :wb], curc)
    # 4) 섬 정리: 바뀐 칸이 들었거나 바뀐 칸에 닿은 49칸 미만 조각 → 둘레 최빈 바이옴(눈 칸이 든 조각을 비 바이옴으로 바꾸지는 않음)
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
                    bio_t[:hb, :wb][cm] = -1; nfix += 1; continue        # 새로 생긴 조각은 되돌림
                ring = near & ~cm; vals = fin[ring]
                if needS:
                    vals = vals[np.isin(np.array(BNL, dtype=object)[vals], list(SNOWYB))]
                    if not len(vals): continue
                rep = np.bincount(vals).argmax()
                bio_t[:hb, :wb][cm] = np.where(rep != curc[cm], rep, -1); nfix += 1
        if nfix == 0: break
    it2 = it
    # 마지막: 남은 49칸 미만 조각을 세어 보고(창 가장자리 제외), 바뀐 칸만으로 된 조각은 되돌림(되돌림만 하므로 끝남)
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
                    # 둘레가 바뀌어 작아진 옛 조각: 둘레의 바뀐 칸 중 눈 때문에 꼭 필요하지 않은 칸을 되돌려 다시 이어 줌
                    ring = ndi.binary_dilation(cm, iterations=2) & ~cm & chg_c
                    rv = ring & ~(hasS & ~melt_c)
                    if rv.any(): bio_t[:hb, :wb][rv] = -1; nrev += 1; continue
                if cell_ext[cm].all():
                    ring = ndi.binary_dilation(cm) & ~cm; vals = fin[ring]
                    if needS: vals = vals[np.isin(np.array(BNL, dtype=object)[vals], list(SNOWYB))]
                    if len(vals):
                        rep = np.bincount(vals).argmax(); bio_t[:hb, :wb][cm] = np.where(rep != curc[cm], rep, -1); nrev += 1; continue
                    if needS and meltable_all[cm & hasS].all():
                        melt_c |= cm & hasS; melt_blk |= cm & (cnt_blk > 0); nrev += 1; continue     # 작은 눈 조각은 녹이고 둘레 바이옴으로(다음 반복)
                left.append((BNL[k], int(sz_[j]), int((np.nonzero(cm)[1].mean()+cx0)*4), int((np.nonzero(cm)[0].mean()+cz0)*4), '바뀜%.2f' % chg_c[cm].mean(), '눈필요' if needS else '', '확장안' if cell_ext[cm].all() else '확장밖', sorted(set(BNL[v] for v in fin[ndi.binary_dilation(cm) & ~cm]))))
        if nrev == 0: break
    log(zname, '남은 작은 조각', left[:8])
    log(zname, '칸 단위 정리', it2)
    # 녹일 눈층(칸 안 눈층 열 → 공기)
    meltb = np.repeat(np.repeat(melt_c, 4, 0), 4, 1)
    mb = np.zeros((hh, ww), bool); mb[:hb*4, :wb*4] = meltb
    # 4칸 칸 모양으로 자르지 않게: 녹일 칸에 걸린 눈 덩어리(블록 단위, 8이웃)를 통째로 녹인다(덩어리가 400칸 넘거나 잠금 칸이 있으면 녹이지 않음)
    if nls:
        hit = np.unique(labs[mb & snowb]); hit = hit[hit > 0]
        okc = hit[compok[hit]]
        mb = np.isin(labs, okc)
    else:
        mb = np.zeros_like(mb)
    mbb = mb.copy()
    newcov[mb & (NN[CV] == 'snow')] = 'air'
    blkm = mb & mbb & np.isin(NN[GI], ['snow_block', 'powder_snow'])
    newtop_name = np.where(blkm, 'grass_block', newtop_name)
    melt_n = int(mb.sum())
    # 키 정리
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
    OUT[zname] = dict(x0=x0, z0=z0, NT=NT, NC=NC, NU=NU, BIO=bio_t, ZM=ZM, E=E, lock=lock)
    NUM[zname] = dict(바닥바뀐칸=int((NT >= 0).sum()), 청소칸=int(((reset | small_sp) & (newtop_name == 'grass_block')).sum()),
                     재질={MATN[k]: int(((cls == k) & (NT >= 0)).sum()) for k in MATN}, 덮개바뀐칸=int((NC >= 0).sum()),
                     덮개종류={k: int(v) for k, v in zip(*np.unique(newcov[newcov != ''].astype(str), return_counts=True))},
                     바이옴바꿀칸=int((bio_t >= 0).sum()), 녹인눈층=melt_n, 바이옴=sorted({BNAMES[v] for v in np.unique(bio_t[bio_t >= 0])}), 고칠수있는칸=int(E.sum()), 구역칸=int(ZM.sum()))
    log(zname, json.dumps(NUM[zname], ensure_ascii=False)[:600])
arr = {}
for k, v in OUT.items():
    for a in ('NT', 'NC', 'NU', 'BIO', 'ZM', 'E', 'lock'): arr[f'{k}|{a}'] = v[a]
np.savez_compressed(ED/'05-0A_지면설계.npz', **arr)
(ED/'05-0A_지면설계.json').write_text(json.dumps(dict(KEYS=KEYS, BIONAMES=BNAMES, 구역={k: dict(x0=v['x0'], z0=v['z0'], 상자=[ZONES[k][0], ZONES[k][1], ZS]) for k, v in OUT.items()},
                                                  수치=NUM), ensure_ascii=False, indent=1), encoding='utf8')
log('끝')
