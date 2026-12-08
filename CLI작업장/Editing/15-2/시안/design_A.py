"""15-2 시안 A: 길 옆 둑 3칸↑ 새 턱 눕히기 (읽기만, 세계에 쓰지 않음).
방법: 턱 묶음 둘레(턱 높이에 따라 7–14칸, 잡음으로 들쭉날쭉) 안의 땅을 '무너짐(열 침식)'으로 푼다.
 - 칸 사이 허용 기울기 = max(0.45, 원래 그 칸 쌍의 높이차, 원래 둘레 경사)  → 원래보다 가파르게 만들지 않고, 완만하던 곳은 0.45 이하
 - 높은 쪽은 깎이고 낮은 쪽(깎인 선반·길 아래 낭떠러지)은 무너진 흙·돌로 메워짐. 길 칸·잠금 칸·구역 밖은 고정.
 - 길 3칸 안은 길 높이+거리(원래 둑 깎기 한도)보다 높이지 않음. 나무 줄기·물·인공 블록·설치 상자 둘레는 잠금.
 - 반올림은 잡음을 섞어 등고선 띠를 깨고, 마지막에 남은 3칸 턱을 한 칸씩 고친다.
산출: plan_둑턱.json, design_A.npz(그림용), 로그 수치
python -I -X utf8 design_A.py"""
import sys, json, time, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b94_lib as L, b31_io as io
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); OUT = WS/'Editing/15-2/시안'
sys.path.insert(0, str(OUT))
import common as CM
t0 = time.time()
GSMK = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0
FIX2 = len(sys.argv) > 2 and sys.argv[2] == 'fix2'
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
C = np.load(WS/'Editing/15-0/길/길칸.npz'); OX, OZ = [int(v) for v in C['origin']]; ROAD = C['ROAD']; SZ, SX = ROAD.shape
S = np.load(OUT/'scan.npz'); H = S['H'].astype(np.int32); HB = S['HB'].astype(np.int32); CHG = S['CHG']
LJ = json.load(open(OUT/'ledge_now.json', encoding='utf8'))
BOX = json.load(open(WS/'Editing/15-1/나무시안/설치상자.json', encoding='utf8'))
dout, (oz, ox) = nd.distance_transform_edt(~ROAD, return_indices=True)
HROAD = H[oz, ox]
rng = np.random.default_rng(15201)
def field(sig, seed):
    r = np.random.default_rng(seed).standard_normal((SZ, SX)).astype(np.float32)
    f = nd.gaussian_filter(r, sig); return f/f.std()
NZ1 = field(5.0, 15202)          # 구역 반경 흔들기
NZ2 = field(1.6, 15203)          # 반올림 잡음
# ---- 구역: 턱 묶음별 반경
LEDM = np.zeros((SZ, SX), bool); RAD = np.zeros((SZ, SX), np.float32)
for e in LJ:
    r = float(np.clip(5 + 0.9*e['최대높이차'], 7, 14))
    for x, z in e['cells']: LEDM[z-OZ, x-OX] = True; RAD[z-OZ, x-OX] = r
EXF = OUT/'extra_led.json'
if EXF.exists():
    for x, z in json.load(open(EXF, encoding='utf8')): LEDM[z-OZ, x-OX] = True; RAD[z-OZ, x-OX] = max(RAD[z-OZ, x-OX], 8)
dl, (lz, lx) = nd.distance_transform_edt(~LEDM, return_indices=True)
ZONE = (dl <= RAD[lz, lx] + 2.0*NZ1) & ~ROAD & (dout <= 15) & (H > -900) & (HB > -900)
for nm, a, b, c, d in CM.OTHER: ZONE[max(0, b-OZ):d-OZ+1, max(0, a-OX):c-OX+1] = False
for bx in BOX:
    x0, z0, x1, z1 = bx['box'][:4]
    ZONE[max(0, z0-3-OZ):max(0, z1+4-OZ), max(0, x0-3-OX):max(0, x1+4-OX)] = False
# 주 세션 흙길 목록의 열(길로 다룸)과 유성의 폭포 동굴① 입구 둘레 8칸은 고정
TJ = WS/'Editing/15-2/고침_흙길.json'
DIRTCOL = np.zeros((SZ, SX), bool)
if TJ.exists():
    for c in json.load(open(TJ, encoding='utf8'))['칸']:
        i, j = c['z']-OZ, c['x']-OX
        if 0 <= i < SZ and 0 <= j < SX: DIRTCOL[i, j] = True
ZONE &= ~DIRTCOL
zz_, xx_ = np.ogrid[:SZ, :SX]
ZONE &= ~(((xx_+OX-4314)**2+(zz_+OZ-1978)**2) <= 64)
grp, ng = nd.label(nd.binary_dilation(ZONE, iterations=3))
log('구역 칸', int(ZONE.sum()), '묶음', ng)
# ---- 블록 분류
OPEN = set('air cave_air void_air light short_grass tall_grass fern large_fern bush snow leaf_litter wildflowers firefly_bush dandelion poppy cornflower oxeye_daisy azure_bluet '
           'pink_petals short_dry_grass tall_dry_grass sweet_berry_bush dead_bush moss_carpet allium lily_of_the_valley red_mushroom brown_mushroom vine glow_lichen '
           'pale_moss_carpet cactus_flower red_tulip orange_tulip white_tulip pink_tulip blue_orchid sunflower lilac rose_bush peony open_eyeblossom closed_eyeblossom '
           'torchflower hanging_roots spore_blossom pitcher_plant small_dripleaf'.split())
FLU = set('water lava bubble_column kelp kelp_plant seagrass tall_seagrass ice packed_ice blue_ice lily_pad'.split())
NAT = set(('stone dirt grass_block snow_block gravel andesite diorite granite tuff coarse_dirt podzol rooted_dirt moss_block clay sand red_sand calcite deepslate powder_snow mud '
           'dirt_path mycelium sandstone red_sandstone cobblestone mossy_cobblestone basalt smooth_basalt blackstone bedrock packed_mud dripstone_block obsidian magma_block '
           'sulfur potent_sulfur pale_moss_block farmland').split())
SURF_KEEP = set('grass_block podzol mycelium moss_block pale_moss_block snow_block rooted_dirt coarse_dirt dirt mud sand red_sand gravel clay dirt_path sandstone red_sandstone'.split())
SOILTOP = set('grass_block podzol mycelium moss_block pale_moss_block snow_block rooted_dirt coarse_dirt dirt mud dirt_path farmland'.split())
FILLER = {'grass_block': 'dirt', 'podzol': 'dirt', 'mycelium': 'dirt', 'moss_block': 'dirt', 'pale_moss_block': 'dirt', 'snow_block': 'dirt', 'rooted_dirt': 'dirt',
          'coarse_dirt': 'dirt', 'dirt_path': 'dirt', 'mud': 'dirt', 'farmland': 'dirt', 'powder_snow': 'dirt'}
def tabs():
    N = io.REG.names
    op = np.array([n in OPEN or n.endswith(('_carpet', '_sapling')) for n in N])
    fl = np.array([n in FLU for n in N]); lf = np.array([n.endswith('_leaves') for n in N])
    lg = np.array([n.endswith(('_log', '_wood', '_stem', '_hyphae')) or n in ('mushroom_stem', 'red_mushroom_block', 'brown_mushroom_block') for n in N])
    nat = np.array([n in NAT or n.endswith(('_ore', 'terracotta')) for n in N])
    grav = np.array([n in ('sand', 'red_sand', 'gravel', 'suspicious_sand', 'suspicious_gravel') or n.endswith('_concrete_powder') for n in N])
    return N, op, fl, lf, lg, nat, grav
def groundf(V, op, fl, lf, lg):
    s = ~op[V] & ~fl[V] & ~lf[V] & ~lg[V]
    g = 383-np.argmax(s[::-1], 0); g[~s.any(0)] = 0
    return g
# ---- 묶음별 설계
FREEG = np.zeros((SZ, SX), bool); LOCKG = np.zeros((SZ, SX), bool); LOCKR = np.zeros((SZ, SX), np.int8)
LANTM = np.zeros((SZ, SX), bool)
for x, z, t in C['LANT']: LANTM[int(z)-OZ, int(x)-OX] = True
PLAN = []; H2 = H.copy(); CH2 = CHG.copy(); STAT = collections.Counter(); SITE = {}
FLOATNEW = []; HANGNEW = []; LEAKNEW = []; UNFIX = []
objs = nd.find_objects(grp)
for gi, sl in enumerate(objs, 1):
    if sl is None: continue
    a0, a1 = max(0, sl[0].start-8), min(SZ, sl[0].stop+8); b0, b1 = max(0, sl[1].start-8), min(SX, sl[1].stop+8)
    x0, z0, x1, z1 = b0+OX, a0+OZ, b1-1+OX, a1-1+OZ
    V, (vx, vz) = L.read_box(x0, z0, x1, z1)
    N_, op, fl, lf, lg, nat, grav = tabs()
    ia, ib = a0-(vz-OZ), b0-(vx-OX)              # 상자 안 배열 → V 좌표 이동
    hz, hx = a1-a0, b1-b0
    Vs = V[:, ia:ia+hz, ib:ib+hx]
    g = groundf(Vs, op, fl, lf, lg)
    Hl = H[a0:a1, b0:b1].copy(); HBl = HB[a0:a1, b0:b1]
    if not ((g-64) == Hl).all():
        STAT['스캔과다른열'] += int(((g-64) != Hl).sum()); Hl = g-64     # 스캔 뒤 바뀐 열(게임 실행 등) → 지금 읽은 값
    yy = np.arange(384)[:, None, None]
    near = lambda lo, hi: (yy >= g[None]+lo) & (yy <= g[None]+hi)
    trunk = (lg[Vs] & near(-3, 12)).any(0)
    wet = (fl[Vs] & near(-2, 3)).any(0)
    art = (~nat[Vs] & ~op[Vs] & ~fl[Vs] & ~lf[Vs] & ~lg[Vs] & near(-4, 6)).any(0) & ~ROAD[a0:a1, b0:b1]   # 길 칸 반블록·노면은 인공으로 안 봄
    lock = nd.binary_dilation(trunk | wet | art, iterations=2) | (g == 0)
    free = ZONE[a0:a1, b0:b1] & (grp[a0:a1, b0:b1] == gi) & ~lock & ~ROAD[a0:a1, b0:b1] & ~DIRTCOL[a0:a1, b0:b1]
    FREEG[a0:a1, b0:b1] |= free; LOCKG[a0:a1, b0:b1] |= lock
    LOCKR[a0:a1, b0:b1] |= (nd.binary_dilation(trunk, iterations=2)*1 | nd.binary_dilation(wet, iterations=2)*2 | nd.binary_dilation(art, iterations=2)*4).astype(np.int8)
    STAT['잠금으로뺀구역칸'] += int((ZONE[a0:a1, b0:b1] & (grp[a0:a1, b0:b1] == gi) & lock).sum())
    # 위 막힘(잎 등) 한도, 아래 동굴 한도
    above = ~op[Vs] & (yy > g[None])
    yb = np.where(above.any(0), np.argmax(above, 0), 400)
    Hi = (yb-2-64).astype(np.float32)
    solid = ~op[Vs] & ~fl[Vs]
    dep = np.zeros_like(g)
    for k in range(0, 40):
        ok = np.take_along_axis(solid, np.clip(g-k, 0, 383)[None], 0)[0]
        dep = np.where((dep == k) & ok, k+1, dep)
    Lo = (g-dep+2-64).astype(np.float32)
    dl_ = dout[a0:a1, b0:b1]; hr = HROAD[a0:a1, b0:b1]
    capr = np.where(dl_ <= 3.5, np.maximum(Hl, hr+np.ceil(dl_)), 9999)
    Hi = np.maximum(np.minimum(Hi, capr), Hl)     # 올리기만 막음(지금 높이까지는 늘 허용)
    Lo = np.minimum(Lo, Hl)
    # 허용 기울기(칸 쌍마다): 0.45, 원래 쌍 높이차, 원래 둘레 경사 중 큰 값
    gb = np.hypot(*np.gradient(nd.gaussian_filter(HBl.astype(np.float32), 1.5)))
    Nf = Hl.astype(np.float32)
    dirs = ((0, 1), (1, 0))
    TAL = {}
    for dz, dx in dirs:
        hb2 = np.roll(HBl, (-dz, -dx), (0, 1)); gb2 = np.roll(gb, (-dz, -dx), (0, 1))
        TAL[(dz, dx)] = np.maximum(0.45, np.maximum(np.abs(HBl-hb2), 0.5*(gb+gb2)*GSMK))
    fr2 = {d: np.roll(free, (-d[0], -d[1]), (0, 1)) for d in dirs}
    valid = {d: np.ones_like(free) for d in dirs}
    for d in dirs:
        v = valid[d]
        if d[0]: v[-1, :] = False
        if d[1]: v[:, -1] = False
    for it in range(1500):
        delta = np.zeros_like(Nf)
        for d in dirs:
            n2 = np.roll(Nf, (-d[0], -d[1]), (0, 1)); diff = Nf-n2; T = TAL[d]
            exc = np.abs(diff)-T; m = (exc > 0) & valid[d] & (free | fr2[d])
            if not m.any(): continue
            both = free & fr2[d]
            k = np.where(both, 0.22, 0.45)*np.where(m, exc, 0)*np.sign(diff)
            # 높은 쪽에서 낮은 쪽으로
            mv_p = np.where(free, k, 0); mv_q = np.where(fr2[d], k, 0)
            delta -= mv_p
            delta += np.roll(mv_q, (d[0], d[1]), (0, 1))
        Nf = np.where(free, np.clip(Nf+delta, Lo, Hi), Hl)
        if it % 100 == 99 and np.abs(delta).max() < 0.01: break
    # 반올림(잡음 섞기) + 남은 새 턱 고치기
    nz = np.clip(0.42*NZ2[a0:a1, b0:b1], -0.45, 0.45)
    Ni = np.where(free & (np.abs(Nf-Hl) >= 0.35), np.round(Nf+nz), Hl).astype(np.int32)
    Ni = np.where(free, np.clip(Ni, np.ceil(Lo), np.floor(Hi)), Hl).astype(np.int32)
    Ni = np.where(free, Ni, Hl)
    for rep in range(100):
        f2on = FIX2 and rep < 50
        bad = 0
        for dz, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
            n2 = np.roll(Ni, (-dz, -dx), (0, 1)); hb2 = np.roll(HBl, (-dz, -dx), (0, 1)); f2 = np.roll(free, (-dz, -dx), (0, 1))
            rise = Ni-n2; riseb = HBl-hb2
            vv = ((rise >= 3) & (riseb < 3)) | (f2on & (rise == 2) & (riseb < 2))
            if dz == 1: vv[-1] = False
            if dz == -1: vv[0] = False
            if dx == 1: vv[:, -1] = False
            if dx == -1: vv[:, 0] = False
            # 높은 칸 낮추기(자유면), 아니면 낮은 칸 올리기
            hi_ok = vv & free & (Ni-1 >= np.ceil(Lo))
            Ni = np.where(hi_ok, Ni-1, Ni)
            lo_need = vv & ~hi_ok & f2
            up = np.roll(lo_need, (dz, dx), (0, 1)) & free
            Ni = np.where(up & (Ni+1 <= np.floor(Hi)), Ni+1, Ni)
            bad += int(vv.sum())
        if bad == 0 and (not f2on): break
        if bad == 0 and f2on: continue
    # ---- 블록 바꾸기
    V2 = Vs.copy()
    zs, xs = np.nonzero(free & (Ni != Hl))
    for z, x in zip(zs.tolist(), xs.tolist()):
        col = V2[:, z, x]; gy = int(g[z, x]); ny = int(Ni[z, x])+64
        top0 = int(col[gy]); tn = N_[top0]
        plants = []
        k = gy+1
        while k <= gy+2 and op[col[k]] and N_[col[k]] not in ('air', 'cave_air', 'void_air'):
            plants.append(int(col[k])); k += 1
        for kk in range(gy+1, gy+1+len(plants)): col[kk] = io.AIR
        if ny < gy:
            col[ny+1:gy+1] = io.AIR
            if tn.endswith('terracotta'): pass        # 띠 지층: 그 높이의 블록을 그대로 드러냄
            elif (tn in SURF_KEEP or tn in NAT) and not (grav[top0] and op[col[ny-1]]):
                col[ny] = top0
                if tn not in SOILTOP:                 # 바위 윗면이면 드러나는 옆면 2칸의 흙도 같은 바위로
                    for kk in (ny-1, ny-2):
                        if N_[col[kk]] in ('dirt', 'grass_block', 'coarse_dirt', 'rooted_dirt', 'podzol'): col[kk] = top0
            STAT['깎은열'] += 1; STAT['깎은칸'] += gy-ny
        else:
            fill_n = FILLER.get(tn, tn)
            fid = io.REG.get(fill_n) if fill_n != tn else top0
            col[gy+1:ny] = fid; col[ny] = top0
            if tn.endswith('terracotta'):            # 메움도 옆 칸의 같은 높이 지층 색을 이어 씀
                for yv in range(gy+1, ny+1):
                    best = None
                    for rr_ in range(1, 6):
                        zs_, xs_ = slice(max(0, z-rr_), z+rr_+1), slice(max(0, x-rr_), x+rr_+1)
                        cand = Vs[yv, zs_, xs_].ravel(); cand = [int(c) for c in cand if N_[c].endswith('terracotta')]
                        if cand: best = collections.Counter(cand).most_common(1)[0][0]; break
                    if best is not None: col[yv] = best
            if N_[top0] in ('grass_block', 'mycelium', 'podzol', 'moss_block', 'pale_moss_block'): col[gy] = io.REG.get('dirt')
            STAT['메운열'] += 1; STAT['메운칸'] += ny-gy
        for j, p in enumerate(plants):
            if col[ny+1+j] == io.AIR: col[ny+1+j] = p
            else: break
    N_, op, fl, lf, lg, nat, grav = tabs()     # 이름표 늘었을 수 있음
    D = V2 != Vs
    for y, z, x in zip(*np.nonzero(D)):
        PLAN.append(dict(x=int(x+b0+OX), y=int(y-64), z=int(z+a0+OZ), 전=io.REG.keys[int(Vs[y, z, x])], 후=io.REG.keys[int(V2[y, z, x])],
                         왜='둑 턱 눕히기(깎기)' if V2[y, z, x] == io.AIR or Ni[z, x] < Hl[z, x] else '둑 턱 눕히기(메우기)'))
    g2 = groundf(V2, op, fl, lf, lg)
    H2[a0:a1, b0:b1] = np.where(free, g2-64, H2[a0:a1, b0:b1])
    CH2[a0:a1, b0:b1] |= D.any(0)
    # 3차원 검사(이 상자): 새 뜬 덩어리(26방, 풀·눈 덮개 빼고), 걸린 모래, 물 옆 빈칸
    if D.any():
        cz_, cx_ = np.nonzero(D.any(0)); ys = np.nonzero(D.any((1, 2)))[0]
        yl, yh = max(0, ys.min()-12), min(383, ys.max()+12)
        def floats(VV):
            Sx = ~op[VV[yl:yh+1]] & ~fl[VV[yl:yh+1]]
            lab, nl = nd.label(Sx, np.ones((3, 3, 3)))
            grd = np.zeros(nl+1, bool)
            for fc in (lab[0], lab[:, 0, :], lab[:, -1, :], lab[:, :, 0], lab[:, :, -1]): grd[np.unique(fc)] = True
            return lab, grd
        lab2, grd2 = floats(V2); lab1, grd1 = floats(Vs)
        fl_ids = np.unique(lab2[(lab2 > 0) & ~grd2[lab2] & D[yl:yh+1]])
        for k in fl_ids:
            m = lab2 == k
            if not (lab1[m] > 0).all() or grd1[lab1[m]].any():
                ww = np.nonzero(m); FLOATNEW.append((int(ww[2][0]+b0+OX), int(ww[0][0]+yl-64), int(ww[1][0]+a0+OZ), int(m.sum())))
        bel2 = np.zeros_like(V2, bool); bel2[1:] = op[V2[:-1]] | fl[V2[:-1]]
        bel1 = np.zeros_like(Vs, bool); bel1[1:] = op[Vs[:-1]] | fl[Vs[:-1]]
        hg = grav[V2] & bel2 & ~(grav[Vs] & bel1)
        for y, z, x in zip(*np.nonzero(hg)): HANGNEW.append((int(x+b0+OX), int(y-64), int(z+a0+OZ)))
        wa = np.array([n in ('water', 'lava') for n in N_])
        air2 = op[V2]; air1 = op[Vs]
        lk = np.zeros_like(D)
        for sh, ax in ((1, 1), (-1, 1), (1, 2), (-1, 2), (1, 0)):
            lk |= wa[V2] & np.roll(air2, sh, ax) & ~(wa[Vs] & np.roll(air1, sh, ax))
        lk[:, [0, -1], :] = False; lk[:, :, [0, -1]] = False
        for y, z, x in zip(*np.nonzero(lk)): LEAKNEW.append((int(x+b0+OX), int(y-64), int(z+a0+OZ)))
    SITE[gi] = dict(box=[x0, z0, x1, z1], 바뀐열=int(D.any(0).sum()), 바뀐칸=int(D.sum()))
    del V, V2, Vs
    if gi % 20 == 0: log('묶음', gi, '/', ng, '칸', len(PLAN))
# ---- 후 수치
LEDa, LED2a, La = CM.ledges(H2, HB, CH2, dout, OX, OZ, ROAD, LANTM)
LEDb, LED2b, Lb = CM.ledges(H, HB, CHG, dout, OX, OZ, ROAD, LANTM)
log('턱3↑ 전', len(Lb), sum(e['칸'] for e in Lb), '후', len(La), sum(e['칸'] for e in La))
log('턱2 전', int((LED2b & ~LEDb).sum()), '후', int((LED2a & ~LEDa).sum()))
log('곧음 후', [(e['x'], e['y'], e['z']) for e in La if e['곧음']])
log('남은 턱', [(e['x'], e['y'], e['z'], e['칸'], e['최대높이차']) for e in La][:40])
log('새 뜬', FLOATNEW[:10], len(FLOATNEW), '걸린모래', len(HANGNEW), HANGNEW[:5], '물샘', len(LEAKNEW), LEAKNEW[:5])
log(dict(STAT))
# 경사: 바뀐 열에서 매끈한 기울기(1칸 가우스), 전(지금 정본)·원래(길 전)와 비교
chg = (H2 != H)
sm = lambda A: np.hypot(*np.gradient(nd.gaussian_filter(A.astype(np.float32), 1.0)))
sa = []; sh = []; sn = []; st_a = []; st_h = []; st_n = []
lab, nlb = nd.label(nd.binary_dilation(chg, iterations=4))
def stepmax(A):
    A = A.astype(np.int32); o = np.zeros_like(A)
    o[:-1] = np.maximum(o[:-1], np.abs(A[1:]-A[:-1])); o[1:] = np.maximum(o[1:], np.abs(A[1:]-A[:-1]))
    o[:, :-1] = np.maximum(o[:, :-1], np.abs(A[:, 1:]-A[:, :-1])); o[:, 1:] = np.maximum(o[:, 1:], np.abs(A[:, 1:]-A[:, :-1]))
    return o
for sl in nd.find_objects(lab):
    m = chg[sl]
    sa += sm(H2[sl])[m].tolist(); sh += sm(H[sl])[m].tolist(); sn += sm(HB[sl])[m].tolist()
    st_a += stepmax(H2[sl])[m].tolist(); st_h += stepmax(H[sl])[m].tolist(); st_n += stepmax(HB[sl])[m].tolist()
sa, sh, sn, st_a, st_h, st_n = map(np.array, (sa, sh, sn, st_a, st_h, st_n))
gentle = sn <= 0.45
q = lambda v: [round(float(np.percentile(v, p)), 2) for p in (50, 90, 99)] + [round(float(v.max()), 2)]
SLP = dict(바뀐열=int(chg.sum()), 기울기_후_중앙90_99최대=q(sa), 기울기_지금=q(sh), 기울기_원래=q(sn),
           원래완만열수=int(gentle.sum()), 원래완만열_후045이하=round(float((sa[gentle] <= 0.45).mean()), 3) if gentle.any() else None,
           원래완만열_후중앙=round(float(np.median(sa[gentle])), 2) if gentle.any() else None,
           후가_원래보다_025넘게가파른열=round(float((sa > sn+0.25).mean()), 3), 후가_지금보다_가파른열=round(float((sa > sh+0.25).mean()), 3),
           이웃최대높이차_후분포=dict(sorted(collections.Counter(np.minimum(st_a, 6).astype(int).tolist()).items())),
           이웃최대높이차_지금분포=dict(sorted(collections.Counter(np.minimum(st_h, 6).astype(int).tolist()).items())),
           이웃최대높이차_원래분포=dict(sorted(collections.Counter(np.minimum(st_n, 6).astype(int).tolist()).items())))
log('경사', SLP)
json.dump([c for e in La for c in e['cells'] if not LOCKG[c[1]-OZ, c[0]-OX]], open(OUT/'extra_led_next.json', 'w', encoding='utf8'))
json.dump(dict(칸=PLAN), open(OUT/'plan_둑턱.json', 'w', encoding='utf8'), ensure_ascii=False)
json.dump(dict(전=dict(묶음=len(Lb), 칸=sum(e['칸'] for e in Lb), 턱2칸=int((LED2b & ~LEDb).sum())),
               후=dict(묶음=len(La), 칸=sum(e['칸'] for e in La), 턱2칸=int((LED2a & ~LEDa).sum()), 곧음=[(e['x'], e['y'], e['z']) for e in La if e['곧음']]),
               남은턱=[{k: v for k, v in e.items() if k != 'cells'} for e in La], 경사=SLP, 통계=dict(STAT), 바뀐칸=len(PLAN),
               새뜬=FLOATNEW, 걸린모래=HANGNEW, 물샘=LEAKNEW, 자리=SITE),
          open(OUT/'design_A_수치.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=int)
np.savez_compressed(OUT/'design_A.npz', H2=H2, chg=chg, ZONE=ZONE, FREE=FREEG, LOCK=LOCKG, LOCKR=LOCKR)
log('끝 바뀐 칸', len(PLAN))
