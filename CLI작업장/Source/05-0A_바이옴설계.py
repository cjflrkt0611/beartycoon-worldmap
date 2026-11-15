"""05-0A 바이옴 배정 설계(월드 쓰기 없음, 전체 맵): 4×4 블록 칸(1500×1500) 단위로 새 바이옴을 정한다.
순서: 지역 본체 규칙(지시서 1.1) → 황혼 단풍 6종 배치 다시 짜기(배치만) → 날씨 규칙(눈 바닥 ↔ 눈 바이옴, 드러난 땅 ↔ 비 바이옴, 북쪽 바다 cold_ocean)
     → 28×28 미만 섬 정리(작은 눈 섬은 '녹일 눈'으로 목록) → 검사(새 곧은 경계 64↑, 섬, 날씨 불일치 예상).
경계는 지형(높이·수관·재질 비율)과 큰 매끄러운 노이즈로 굽힌다. 접경 W·연결지대는 지금 바이옴을 두고 날씨·단풍 배치만 고친다(03-2 전환 위치 유지).
동굴·지하는 바꾸지 않는다(적용 때 지면 칸 −8부터 하늘까지만).
출력: Editing/05-0A_바이옴설계.npz(cur, new 이름번호, 이름표 json 안), QA/05-0A_바이옴설계.json
시드 50051. 실행: python -I Source/05-0A_바이옴설계.py"""
import sys, json, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy import ndimage as ndi
from b50_공통 import *
import b50_검사 as K
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
S, names, bnames = load_read()
g = S['g'].astype(np.int32); gid = S['gid'].astype(np.int32); cov = S['cov'].astype(np.int32); fl = S['fl'].astype(np.int32); flv = S['flv']
top = S['top'].astype(np.int32); tid = S['tid'].astype(np.int32); bio = S['bio'].astype(np.int32)
X = np.load(ED/'05-0A_실측.npz'); R = X['R']
core = np.load(ED/'03-2A_진단.npz')['core31']
NN = np.array(names, dtype=object)
water = fl > g; land = (g > -64) & ~water
ph = phys_map(gid, cov, names)
snowsurf = land & (np.isin(NN[gid], ['snow_block', 'powder_snow']) | (NN[cov] == 'snow'))
EXPO = land & ~snowsurf & np.isin(ph, (1, 2, 3, 6, 7, 9, 10))
leafn = np.array(['leaves' in n for n in names]); sprn = np.array([('spruce' in n or 'pine' in n) and 'leaves' in n for n in names])
canopy = leafn[tid] & (top > g+2); conif = sprn[tid] & (top > g+2)
lava = flv & (fl > g)
C = 1500
def cell(a, f=np.mean):
    return f(a[:6000, :6000].reshape(C, 4, C, 4), axis=(1, 3))
gmean = cell(g.astype(np.float32)); gmax = cell(g, np.max); gmin = cell(g, np.min)
snowf = cell(snowsurf.astype(np.float32)); expf = cell(EXPO.astype(np.float32)); watf = cell(water.astype(np.float32))
canf = cell(canopy.astype(np.float32)); conf = cell(conif.astype(np.float32))
terf = cell((ph == 11).astype(np.float32)); volf = cell((ph == 12).astype(np.float32)); grassf = cell(np.isin(ph, (1, 2, 6, 9)).astype(np.float32))
mudf = cell((ph == 5).astype(np.float32)); coref = cell(core.astype(np.float32))
Rc = R[2::4, 2::4].astype(np.int32)
cur = bio[2::4, 2::4].copy()
# 바다·물 칸은 판독 바이옴이 물 밑 지반 높이 것 — 같은 칸 그대로
log('칸 특성')
BN = list(bnames)
def bi(n):
    if n not in BN: BN.append(n)
    return BN.index(n)
rng = np.random.default_rng(50051)
def nz(sig): return noise((C, C), sig, rng)
cz, cx = np.mgrid[0:C, 0:C]
new = cur.copy()
curn = np.array(BN, dtype=object)[cur]
OCEANS = {'ocean', 'warm_ocean', 'cold_ocean', 'lukewarm_ocean', 'deep_ocean', 'frozen_ocean', 'beach', 'river', 'frozen_river', 'snowy_beach', 'stony_shore'}
isocean = np.isin(curn, list(OCEANS))
lnd = (watf < 0.5) & ~isocean
gz, gx = np.gradient(ndi.gaussian_filter(gmean, 1.0)); slopec = np.hypot(gx, gz)/4      # 블록당 경사
# ---------------- 1. 지역 본체 규칙 ----------------
W1 = nz(6.0)*4      # 경계 굽힘(칸)
WB = nz(9.0)*6
def inside(r, margin=7):
    """지역 마스크 안쪽에서 굽은 띠(약 28±24블록)만큼 들어간 곳: 지역 마스크의 곧은 변을 새 바이옴 경계로 옮기지 않게 한다."""
    return (Rc == r) & (ndi.distance_transform_edt(Rc == r) + WB > margin)
# 로비: 고원 위 meadow, 산록·바깥 plains, 바깥 열린 초지 sunflower_plains 소량
m = inside(6) & lnd
plat = ndi.gaussian_filter(gmean, 2) + 4*nz(5.0) >= 150
new[m & plat] = bi('meadow'); new[m & ~plat] = bi('plains')
sun = nz(30.0) > 1.15
new[m & ~plat & sun & (canf < 0.1) & (gmean < 140)] = bi('sunflower_plains')
# 엘프: 본체 dark_forest, 가장자리 forest, 호숫가·빈터 flower_forest
m = inside(2) & lnd
d_edge = ndi.distance_transform_edt(Rc == 2) + W1
new[m] = bi('dark_forest'); new[m & (d_edge < 14)] = bi('forest')
nearw = ndi.distance_transform_edt(watf < 0.5) if False else ndi.distance_transform_edt(~(watf >= 0.5))
# 빈터만(강·물가를 따라 띠로 칠하지 않음): 크게 흐린 수관 밀도가 낮은 100칸 이상 덩어리
clear = ndi.gaussian_filter(canf, 3) + 0.03*nz(5.0) < 0.10
_lc, _ = ndi.label(clear & m & (d_edge >= 10)); _sc = np.bincount(_lc.ravel()); _sc[0] = 0
new[(_sc >= 60)[_lc]] = bi('flower_forest')
# 화산: 산록 pale_garden, 분화구·용암 지대 badlands
m = inside(1) & lnd
lavac = cell(lava.astype(np.float32)) > 0
dl = ndi.distance_transform_edt(~lavac)
# 고리 모양을 피하려고 용암·화산암을 크게 흐린 장의 덩어리(구멍 메움, 300칸 미만 버림)로
hotf = ndi.gaussian_filter(lavac.astype(np.float32), 6) * 3 + ndi.gaussian_filter(volf, 5) + 0.10*nz(8.0) + 0.08*nz(3.0)   # 둥근 원이 되지 않게 두 크기 노이즈로 비틂
hot = ndi.binary_fill_holes(ndi.binary_closing(hotf > 0.32, iterations=3))
_lh, _ = ndi.label(hot); _sh = np.bincount(_lh.ravel()); _sh[0] = 0; hot = (_sh >= 500)[_lh]
new[m] = bi('pale_garden'); new[(m | (inside(1) & lavac)) & hot] = bi('badlands')     # 분화구 용암 칸도 함께(가운데가 빈 고리 방지)
# 툰드라: 설원 snowy_plains, 숲 snowy_taiga, 높은 사면 grove·snowy_slopes, 산정 frozen_peaks, 북쪽 암반 해안 stony_shore
m = inside(4) & lnd & ~np.isin(curn, ['frozen_river', 'river'])
can_s = ndi.gaussian_filter(canf, 2)
hs = ndi.gaussian_filter(gmean, 2) + 4*nz(5.0)
t_ = np.where(can_s > 0.18, bi('snowy_taiga'), bi('snowy_plains'))
t_ = np.where((hs >= 150) & (can_s > 0.12), bi('grove'), np.where(hs >= 150, bi('snowy_slopes'), t_))
t_ = np.where(hs >= 195, bi('frozen_peaks'), t_)
sea_c = (watf >= 0.5) & (cz < 200)
dsea = ndi.distance_transform_edt(~sea_c)
shore = (dsea + 2*nz(4.0) <= 8) & (snowf < 0.15) & (cz < 200)
t_ = np.where(shore, bi('stony_shore'), t_)
new[m] = t_[m]
# 바람: 고원 정상 meadow(높아도 비), 저지대 forest
m = inside(5) & lnd
top5 = hs >= 150
new[m & top5] = bi('meadow'); new[m & top5 & (ndi.gaussian_filter(canf, 2) > 0.45)] = bi('forest'); new[m & ~top5] = bi('forest')
# 사막: desert, 테라코타 바깥 바닥 badlands
m = inside(7) & lnd
new[m] = bi('desert'); new[m & (ndi.gaussian_filter(terf, 3) + 0.08*nz(5.0) > 0.42)] = bi('badlands')
# W6·W8 사막 바이옴인데 잔디가 덮인 칸 → savanna(로비·바람 쪽 가장자리)
m = np.isin(Rc, (106, 108)) & lnd & (curn == 'desert') & (ndi.gaussian_filter(grassf, 2) > 0.5)
new[m] = bi('savanna')
# 늪: swamp 유지
new[(Rc == 13) & lnd & (curn == 'swamp')] = bi('swamp')
# 쌍둥이산: 산록 forest·meadow, 사토리 선반 cherry_grove, 상부 stony_peaks
m = inside(12) & lnd
bx, bz = cx*4, cz*4
sat = (bx >= 1836) & (bx <= 1952) & (bz >= 3828) & (bz <= 3906) & (gmean >= 125) & (gmean <= 150)
keep_sw = (curn == 'swamp') & ((mudf > 0.2) | (gmean < 76))
t_ = np.where(ndi.gaussian_filter(canf, 2) > 0.2, bi('forest'), bi('meadow'))
t_ = np.where(hs >= 150, bi('stony_peaks'), t_)
t_ = np.where(keep_sw, bi('swamp'), t_); t_ = np.where(sat | (curn == 'cherry_grove') & (gmean >= 125), bi('cherry_grove'), t_)
new[m] = t_[m]
# 섬
nob = lnd & ~np.isin(curn, ['beach'])
_labl, _ = ndi.label(nob); _szl = np.bincount(_labl.ravel()); _szl[0] = 0; BIGL = _szl[_labl] >= 200
ISL = lambda r: ndi.binary_dilation(Rc == r, iterations=5) & nob & np.isin(Rc, (r, 0, 109, 110)) & BIGL
new[ISL(20)] = bi('plains')
m22 = ISL(22); new[m22] = bi('meadow')
new[ISL(23)] = bi('wooded_badlands')
# 바람 동쪽 저지대(접경·연결지대 포함) snowy_taiga → forest (눈 없을 때)
m = (curn == 'snowy_taiga') & np.isin(Rc, (5, 108, 0, 111)) & (bz + 60*nz(8.0) > 1500) & (bx + 60*nz(8.0) > 4700) & (ndi.gaussian_filter(snowf, 1) < 0.05)
new[m] = bi('forest')
log('지역 규칙')
# ---------------- 2. 황혼 단풍 6종 배치(배치만 다시) ----------------
TW = [bi(n) for n in TWI6]
twm = np.isin(curn, list(TWI6))
dz_, dx_ = nz(10.0)*10, nz(10.0)*10            # 영역 비틀기(칸)
zz2 = np.clip(cz + dz_, 0, C-1).astype(int); xx2 = np.clip(cx + dx_, 0, C-1).astype(int)
F = [nz(26.0)[zz2, xx2] for _ in range(6)]
hn = (ndi.gaussian_filter(gmean, 3) - 100)/40
gz3, gx3 = np.gradient(ndi.gaussian_filter(gmean, 4)); north = np.clip(gz3*2, -1, 1)          # +: 북쪽(−Z)을 향한 사면
lake = ndi.distance_transform_edt(~((watf >= 0.5) & (Rc == 3)))
F[0] += 0.15                    # maple(가장 흔함)
F[3] += 0.7*north               # russet: 북향
F[4] += 0.6*hn                  # olive: 높은 곳
F[5] += -0.9 + 1.6*np.clip(1 - lake/10, 0, 1) - 0.4*hn   # old_lakebed: 호숫가 낮은 곳
tw = np.array(TW)[np.argmax(np.stack(F), 0)]
new[twm] = tw[twm]
# 단풍 안 평원 작은 섬 → 둘레 단풍으로 (B3 뒤 남은 섬)
log('단풍 배치')
# ---------------- 3. 날씨 규칙 ----------------
NBn = lambda: np.array(BN, dtype=object)
WL = weather_lut(BN + ['snowy_slopes', 'grove', 'snowy_plains', 'snowy_taiga', 'cold_ocean', 'stony_peaks', 'meadow', 'forest', 'taiga', 'plains'])
def wcode(bidx, y): return WL[bidx, np.clip(y+1, -64, 320)+64]
gmx = gmax.astype(int); gmn = gmin.astype(int)
SNOWY = {'taiga': 'snowy_taiga', 'forest': 'snowy_taiga', 'dark_forest': 'snowy_taiga', 'flower_forest': 'snowy_taiga', 'plains': 'snowy_plains', 'sunflower_plains': 'snowy_plains',
         'meadow': 'snowy_plains', 'windswept_hills': 'snowy_slopes', 'windswept_forest': 'snowy_taiga', 'pale_garden': 'snowy_slopes', 'stony_peaks': 'snowy_slopes',
         'cherry_grove': 'grove', 'swamp': 'snowy_plains', 'stony_shore': 'snowy_plains', 'beach': 'snowy_beach', 'badlands': 'snowy_slopes', 'savanna': 'snowy_plains'}
for t in TWI6: SNOWY[t] = 'snowy_taiga'
def snowy_of(n, canv, h):
    s = SNOWY.get(n, 'snowy_plains')
    if s in ('snowy_taiga', 'snowy_plains') and h >= 150: s = 'grove' if canv > 0.12 else 'snowy_slopes'
    if s == 'snowy_taiga' and canv < 0.08: s = 'snowy_plains'
    return s
def rain_of(n, canv, h, grassy):
    if n in ('snowy_taiga',): return 'taiga' if h < 145 else ('forest' if canv > 0.12 else 'meadow')
    if n in ('snowy_plains', 'ice_spikes'): return 'plains' if h < 145 else 'meadow'
    if n == 'grove': return 'taiga' if h < 145 else 'forest'
    if n in ('snowy_slopes', 'frozen_peaks', 'jagged_peaks'): return 'stony_peaks' if not grassy else ('meadow' if h >= 110 else 'plains')
    if n in ('windswept_hills', 'windswept_gravelly_hills'): return 'meadow' if grassy else 'stony_peaks'
    if n == 'windswept_forest': return 'forest'
    if n in ('taiga', 'old_growth_spruce_taiga', 'old_growth_pine_taiga'): return 'forest' if canv > 0.12 else 'meadow'
    if n == 'snowy_beach': return 'beach'
    return n
newn = NBn()[new]
# 3a 눈 바닥: 칸 안 눈 바닥 열이 하나라도 있고 그 높이에서 비가 오면 → 눈 바이옴
wc_hi = wcode(new, gmx); wc_lo = wcode(new, gmn)
cnt = cell(snowsurf.astype(np.int32), np.sum)
need_snow = (cnt >= 1) & lnd & ((wc_hi != 2) | (wc_lo != 2))
for i in zip(*np.nonzero(need_snow)):
    new[i] = bi(snowy_of(newn[i], canf[i], gmean[i]))
log('눈 바닥 → 눈 바이옴', int(need_snow.sum()))
newn = NBn()[new]
# 3b 드러난 땅(눈 바닥 없음): 눈이 오는 바이옴이면 비 바이옴으로(툰드라 본체·03-1 핵심층 예외)
WL = weather_lut(BN + ['stony_peaks', 'meadow', 'forest', 'taiga', 'plains', 'beach'])
wc_lo = wcode(new, gmn); wc_hi = wcode(new, gmx)
exempt = (Rc == 4) | (coref > 0.5)
need_rain = (cnt == 0) & lnd & (expf > 0.3) & ((wc_lo == 2) | (wc_hi == 2) | (wc_lo == 3) | (wc_hi == 3)) & ~exempt
for i in zip(*np.nonzero(need_rain)):
    new[i] = bi(rain_of(newn[i], canf[i], gmean[i], grassf[i] > 0.3))
log('드러난 땅 → 비 바이옴', int(need_rain.sum()))
# 3c 북쪽 바다: 물 위 눈 바이옴 → cold_ocean (내륙 툰드라 얼음 호수·결빙 하천은 둠)
newn = NBn()[new]
WL = weather_lut(BN + ['cold_ocean'])
wsea = (watf >= 0.5) & (cz < 200) & (wcode(new, gmx) == 2) & ~np.isin(newn, ['frozen_river'])
# 큰 바다와 물로 이어진 칸만(내륙 얼음 호수 제외): 물 칸 덩어리 중 가장 큰 것 = 바다
_lw, _ = ndi.label(watf >= 0.5); _sw = np.bincount(_lw.ravel()); _sw[0] = 0; seaw = _lw == np.argmax(_sw)
wsea2 = wsea & seaw
new[wsea2] = bi('cold_ocean')
log('북쪽 바다 cold_ocean', int(wsea2.sum()))
# ---------------- 4. 28×28 미만 섬 정리 ----------------
changed = new != cur
melt = np.zeros((C, C), bool)
for it in range(14):
    nfix = 0
    for k in np.unique(new[lnd]):
        lab, n = ndi.label((new == k) & lnd)
        if n == 0: continue
        sz = np.bincount(lab.ravel())
        small = np.nonzero(sz < 49)[0]; small = small[small > 0]
        if not len(small): continue
        sm = np.isin(lab, small) & ((new != cur) | ndi.binary_dilation(new != cur, iterations=3))  # 이번 설계가 만들었거나 옆을 바꾼 섬만
        if not sm.any(): continue
        lab2, n2 = ndi.label(sm)
        for j, sl in enumerate(ndi.find_objects(lab2), 1):
            sl2 = (slice(max(sl[0].start-1, 0), sl[0].stop+1), slice(max(sl[1].start-1, 0), sl[1].stop+1))
            isl = lab2[sl2] == j; ring = ndi.binary_dilation(isl) & ~isl & lnd[sl2]
            if not ring.any(): continue
            vals = new[sl2][ring]; rep = np.bincount(vals).argmax()
            if NBn()[k] in ('snowy_plains', 'snowy_taiga', 'grove', 'snowy_slopes', 'frozen_peaks') and NBn()[rep] not in ('snowy_plains', 'snowy_taiga', 'grove', 'snowy_slopes', 'frozen_peaks'):
                melt[sl2][isl & (cnt[sl2] > 0)] = True
            new[sl2][isl] = rep; nfix += 1
    log('섬 정리', it, nfix)
    if nfix == 0: break
# ---------------- 4b. 새 곧은 경계 비틀기(64블록↑) → 섬 정리 다시 ----------------
from b21보정_직선 import straight_new
NWG = nz(3.0)
def merge_islands(new, iters=14):
    for it in range(iters):
        nfix = 0
        for k in np.unique(new[lnd]):
            lab, n = ndi.label((new == k) & lnd)
            if n == 0: continue
            sz = np.bincount(lab.ravel()); small = np.nonzero(sz < 49)[0]; small = small[small > 0]
            if not len(small): continue
            sm = np.isin(lab, small) & ((new != cur) | ndi.binary_dilation(new != cur, iterations=3))
            if not sm.any(): continue
            lab2, n2 = ndi.label(sm)
            for j, sl in enumerate(ndi.find_objects(lab2), 1):
                sl2 = (slice(max(sl[0].start-1, 0), sl[0].stop+1), slice(max(sl[1].start-1, 0), sl[1].stop+1))
                isl = lab2[sl2] == j; ring = ndi.binary_dilation(isl) & ~isl & lnd[sl2]
                if not ring.any(): continue
                new[sl2][isl] = np.bincount(new[sl2][ring]).argmax(); nfix += 1
        if nfix == 0: break
    return new
for rnd in range(6):
    nnew, lnew, kmask = straight_new(cur, new, lnd & ndi.binary_dilation(new != cur, iterations=2), L=16, tol=0)
    if nnew == 0: break
    band = ndi.binary_dilation(kmask, iterations=6)
    zz, xx = np.nonzero(band)
    sh = np.round(4*NWG[zz, xx]*(1+rnd*0.5)).astype(int)
    vert = ndi.binary_dilation(kmask & (np.abs(np.diff(np.pad(new, ((0, 0), (0, 1)), mode='edge'), axis=1)) > 0), iterations=6)[zz, xx]
    sz_ = np.clip(zz + np.where(vert, 0, sh), 0, C-1); sx_ = np.clip(xx + np.where(vert, sh, 0), 0, C-1)
    snap = new.copy(); new[zz, xx] = np.where(lnd[zz, xx] & lnd[sz_, sx_], snap[sz_, sx_], new[zz, xx])
    new = merge_islands(new)
    log('직선 비틀기', rnd, nnew)
# ---------------- 4c. 마지막 날씨 맞춤: 비틀기 뒤 눈 바닥 칸 다시 → 눈 바이옴, 작은 눈 섬은 녹일 눈으로 ----------------
SNOWYSET = ('snowy_plains', 'snowy_taiga', 'grove', 'snowy_slopes', 'frozen_peaks', 'snowy_beach')
for rnd in range(3):
    newn = NBn()[new]; WL = weather_lut(BN + ['snowy_slopes', 'grove', 'snowy_plains', 'snowy_taiga'])
    wc_hi = wcode(new, gmx); wc_lo = wcode(new, gmn)
    ns = (cnt >= 1) & lnd & ((wc_hi != 2) | (wc_lo != 2)) & ~melt
    for i in zip(*np.nonzero(ns)): new[i] = bi(snowy_of(newn[i], canf[i], gmean[i]))
    newn = NBn()[new]; nfix = 0
    for k in [bi(n) for n in SNOWYSET if n in BN]:
        lab, n = ndi.label((new == k) & lnd)
        if n == 0: continue
        sz = np.bincount(lab.ravel()); small = np.nonzero(sz < 49)[0]; small = small[small > 0]
        sm = np.isin(lab, small) & ((new != cur) | ndi.binary_dilation(new != cur, iterations=3))
        lab2, n2 = ndi.label(sm)
        for j, sl in enumerate(ndi.find_objects(lab2), 1):
            sl2 = (slice(max(sl[0].start-1, 0), sl[0].stop+1), slice(max(sl[1].start-1, 0), sl[1].stop+1))
            isl = lab2[sl2] == j; ring = ndi.binary_dilation(isl) & ~isl & lnd[sl2]
            if not ring.any(): continue
            rep = np.bincount(new[sl2][ring]).argmax()
            if NBn()[rep] not in SNOWYSET: melt[sl2][isl & (cnt[sl2] > 0)] = True
            new[sl2][isl] = rep; nfix += 1
    new = merge_islands(new)
    log('마지막 날씨', rnd, int(ns.sum()), nfix)
    if ns.sum() == 0 and nfix == 0: break
# ---------------- 4d. 날씨 맞춤 뒤 다시 생긴 곧은 경계 비틀기(눈 칸을 비 바이옴으로 옮기지 않게) ----------------
SNOWYIDX = np.array([n in SNOWYSET for n in BN] + [False]*64)
for rnd in range(6):
    nnew, lnew, kmask = straight_new(cur, new, lnd & ndi.binary_dilation(new != cur, iterations=2), L=16, tol=0)
    if nnew == 0: break
    band = ndi.binary_dilation(kmask, iterations=6); zz, xx = np.nonzero(band)
    sh = np.round(4*NWG[zz, xx]*(1+rnd*0.5)).astype(int)
    sz_ = np.clip(zz, 0, C-1); sx_ = np.clip(xx + sh, 0, C-1)
    sz2 = np.clip(zz + sh, 0, C-1); sx2 = xx
    horiz = np.array([l['축'] == '가로' for l in lnew]).any()
    tz, tx = (sz2, sx2) if horiz else (sz_, sx_)
    snap = new.copy(); val = snap[tz, tx]
    SNOWYIDX = np.array([n in SNOWYSET for n in BN] + [False]*64)
    ok = lnd[zz, xx] & lnd[tz, tx] & ((cnt[zz, xx] == 0) | SNOWYIDX[val])
    new[zz[ok], xx[ok]] = val[ok]
    new = merge_islands(new)
    log('날씨 뒤 직선 비틀기', rnd, nnew)
# ---------------- 5. 검사 ----------------
newn = NBn()[new]
nl0, _, k0 = K.biome_lines(cur, lnd, L=16, tol=0)
nlA, lstA, kA = K.straight_new_b = K.biome_lines(new, lnd, L=16, tol=0)
nnew, lnew, _ = straight_new(cur, new, lnd & (ndi.binary_dilation(new != cur, iterations=2)), L=16, tol=0)
isl0 = K.biome_islands(cur, lnd); isl1 = K.biome_islands(new, lnd)
def new_islands(cur, new, m):
    """설계가 만든 섬만: 섬 칸에 바뀐 칸이 있거나, 지금 바이옴에서는 49칸 이상 덩어리였는데 둘레가 바뀌어 작아진 것"""
    out = []; chg = new != cur
    for k in np.unique(new[m]):
        lab, n = ndi.label((new == k) & m); 
        if n == 0: continue
        sz = np.bincount(lab.ravel())
        labc, _ = ndi.label((cur == k) & m); szc = np.bincount(labc.ravel())
        for j in np.nonzero(sz < 49)[0]:
            if j == 0: continue
            cells = lab == j
            if chg[cells].any() or (szc[labc[cells]].max() >= 49 if (labc[cells] > 0).any() else False):
                zz, xx = np.nonzero(cells); out.append(dict(바이옴=int(k), 칸=int(sz[j]), x=int(xx.mean()*4), z=int(zz.mean()*4)))
    return out
isl_new = new_islands(cur, new, lnd)
# 블록 단위 날씨 불일치 예상(설계 바이옴을 블록으로 펼쳐서)
newb = np.repeat(np.repeat(new, 4, 0), 4, 1)
L2 = weather_lut(BN)
yy = np.where(water, fl+1, g+1); yy = np.clip(yy, -64, 320)
wb = L2[newb, yy+64]; wb0 = L2[bio, yy+64]
meltb = np.repeat(np.repeat(melt, 4, 0), 4, 1) & snowsurf
Rb = R; exb = (Rb == 4) | core
snowland = np.repeat(np.repeat(ndi.gaussian_filter(snowf, 16) >= 0.12, 4, 0), 4, 1)   # 눈 풍경(64블록 둘레 눈 바닥 12%↑)
def wx_count(w, ms):
    s = snowsurf & ~ms
    return dict(눈바닥_비=int((s & (w == 1)).sum()), 눈바닥_경계=int((s & (w == 3)).sum()),
                드러난땅_눈_툰드라밖=int((EXPO & (w == 2) & ~exb).sum()), 드러난땅_눈_툰드라본체=int((EXPO & (w == 2) & exb).sum()),
                드러난땅_눈_설산풍경밖=int((EXPO & (w == 2) & ~exb & ~snowland).sum()),
                바다얼음=int((water & (w == 2) & (np.arange(6000)[:, None] < 800) & (R == 0)).sum()))
WXb = wx_count(wb0, np.zeros_like(snowsurf)); WXa = wx_count(wb, meltb)
comp = {}
for r in sorted(set(np.unique(Rc).tolist())):
    m = (Rc == r) & lnd
    if m.sum() < 500: continue
    a = np.bincount(cur[m], minlength=len(BN)); b = np.bincount(new[m], minlength=len(BN))
    comp[RNAME.get(r, str(r))] = dict(전={BN[i]: round(a[i]/m.sum()*100, 1) for i in np.argsort(-a) if a[i]/m.sum() >= 0.005},
                                     후={BN[i]: round(b[i]/m.sum()*100, 1) for i in np.argsort(-b) if b[i]/m.sum() >= 0.005}, 바뀐칸비율=round(float((new != cur)[m].mean()*100), 1))
out = dict(이름=BN, 지역별=comp, 바뀐칸=int((new != cur).sum()), 날씨_전=WXb, 날씨_후=WXa, 녹일눈_블록=int(meltb.sum()),
           바이옴직선64_전=nl0, 바이옴직선64_후=nlA, 새직선64=nnew, 새직선목록=[dict(l, x=l['x']*4, z=l['z']*4, x1=l['x1']*4, z1=l['z1']*4, 길이=l['길이']*4) for l in lnew][:30],
           섬28_전=len(isl0), 섬28_후=len(isl1), 새섬28=len(isl_new), 새섬목록=[dict(i, 바이옴=BN[i['바이옴']]) for i in isl_new][:40])
(QA/'05-0A_바이옴설계.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
np.savez_compressed(ED/'05-0A_바이옴설계.npz', cur=cur.astype(np.int16), new=new.astype(np.int16), melt=melt, names=np.array(BN))
log('바뀐 칸', out['바뀐칸'], '날씨 전', WXb, '후', WXa, '녹일 눈', out['녹일눈_블록'])
log('직선64 전후', nl0, nlA, '새 직선', nnew, '섬 전후', len(isl0), len(isl1), '새 섬', len(isl_new))
for k, v in comp.items(): print(k, v['바뀐칸비율'], v['후'])
