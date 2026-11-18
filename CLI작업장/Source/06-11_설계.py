"""06-11 설계(읽기만 → Editing/06-11_설계.npz, QA/06-11_설계.json, Preview/06-11_설계_*.png)
① 화산 온천 3묶음 키우기: 지금 단(수면별 웅덩이)을 노이즈로 넓히고, 가장 낮은 단에서 내리막 쪽으로 새 단 3개를 이어 붙임(단마다 2–5칸 낮게).
   단 사이는 둑의 홈(윗단 수면 물) + 아랫단 위 떨어지는 물 기둥으로 이음. 용암에서 16칸 안이면 그 단은 만들지 않음.
② 본류 발원 호수: X3600–3900 Z1330–1705 분지에 수면 Y76 호수(노이즈 윤곽, 폐허 섬), 남쪽 출구에서 단 4개(Y73·70·67·64)를 거쳐 본류(Y62) 북단에 이음.
출력 배열(맵 전체 6144², 바뀌지 않는 칸은 -999/0): NG(새 지면), WS(물 수면 = 맨 위 물 블록 Y, 없으면 -999), FALLTOP/FALLBOT(떨어지는 물 기둥 위·아래 Y),
 KIND(0 없음 1 온천 웅덩이 2 온천 둑 3 호수 4 호수 둑 5 출구 단 6 출구 둑), RIVERB(바이옴 river로 칠할 칸)
실행: python -I Source/06-11_설계.py"""
import json, time
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS_ = Path(__file__).resolve().parents[1]; ED = WS_/'Editing'; QA = WS_/'QA'; PV = WS_/'Preview'
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
A = np.load(ED/'06-10_후판독.npz'); NM = json.loads((ED/'06-10_후이름.json').read_text(encoding='utf8')); L = np.load(ED/'06-10_잠금.npz')
g = A['g'].astype(np.int32); fl = A['fl'].astype(np.int32); flv = A['flv']
H, W = g.shape
water = (fl > g) & ~flv; lava = (fl > g) & flv
gname = np.array(NM['블록'])[A['gid']]
road = gname == 'dirt_path'
NG = np.full((H, W), -999, np.int32); WSA = np.full((H, W), -999, np.int32); FT = np.full((H, W), -999, np.int32); FB = np.full((H, W), -999, np.int32)
KIND = np.zeros((H, W), np.uint8); RIVERB = np.zeros((H, W), bool)
rng = np.random.default_rng(61101)
def ss(t): t = np.clip(t, 0, 1); return t*t*(3-2*t)
def noise_field(shape, scale, seed):
    r = np.random.default_rng(seed); n = r.standard_normal((shape[0]//scale+3, shape[1]//scale+3))
    up = nd.zoom(n, scale, order=3)[:shape[0], :shape[1]]; return up/up.std()
def blob(h, w, cz, cx, r, ratio, ang, seed, warp=0.35):
    zz, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u = (xx-cx)*np.cos(ang)+(zz-cz)*np.sin(ang); v = -(xx-cx)*np.sin(ang)+(zz-cz)*np.cos(ang)
    d = np.hypot(u/(r*np.sqrt(ratio)), v*np.sqrt(ratio)/r)
    nz = noise_field((h, w), max(4, int(r/2)), seed)*warp+noise_field((h, w), max(3, int(r/5)), seed+1)*warp*0.4
    return d+nz*0.5 < 1.0
LOCKBASE = nd.binary_dilation(road, iterations=3) | nd.binary_dilation(L['art'], iterations=6) | nd.binary_dilation(L['bone'], iterations=6)
lavaD = nd.distance_transform_edt(~lava)
REP = dict(온천=[], 호수={}, 출구=[])

def carve_pool(win, mask, S, kind_pool, kind_rim, depth_max, rim_w=3, seed=0, bank_w=0, ramp=None, lockw=None):
    """win=(z0,x0,h,w). mask: 웅덩이 칸. 바닥 = S − 깊이(가장자리 1 → 안쪽 depth_max), 둑 = 둘레 rim_w칸에서 지면이 S보다 낮으면 S로."""
    z0, x0, h, w = win
    sl = (slice(z0, z0+h), slice(x0, x0+w))
    dist = nd.distance_transform_edt(mask)
    nzf = noise_field((h, w), 6, seed)
    dep = np.clip(1+(depth_max-1)*ss(dist/(ramp if ramp else max(2.0, depth_max*1.6)))+0.6*nzf, 1, depth_max).round().astype(np.int32)
    gz = g[sl]
    floor = np.minimum(gz, S-dep)
    ng = NG[sl]; ws = WSA[sl]; kd = KIND[sl]
    m = mask & (kd == 0) | mask & np.isin(kd, [kind_rim, 2, 4, 6])
    ng[m] = floor[m]; ws[m] = S; kd[m] = kind_pool
    rim = (nd.distance_transform_edt(~mask) <= rim_w) & ~mask & (ws == -999)
    low = rim & (np.where(ng > -999, ng, gz) < S)
    ng[low] = S; kd[low] = kind_rim
    keep = rim & ~low & (kd == 0)
    kd[keep] = kind_rim; ng[keep] = np.where(ng[keep] > -999, ng[keep], gz[keep])
    # 둑 바깥 비탈: 둑을 높인 곳 바깥 10칸까지 1:1.3으로 내려가며 둘레 지면과 이음(벽처럼 선 둑 방지)
    dout0 = nd.distance_transform_edt(~mask)
    emb = (dout0 > rim_w) & (dout0 <= rim_w+10) & (ws == -999) & (gz < S-1)
    if lockw is not None: emb &= ~lockw
    tgt = np.ceil(S-(dout0-rim_w)/1.3).astype(np.int32)
    cur = np.where(ng > -999, ng, gz)
    upd = emb & (tgt > cur)
    ng[upd] = tgt[upd]; kd[upd & (kd == 0)] = kind_rim
    if bank_w:
        dout = nd.distance_transform_edt(~mask)
        bank = (dout > 0) & (dout <= bank_w) & (ws == -999) & (gz > S+1)
        if lockw is not None: bank &= ~lockw
        tgt = (S+1+(gz-S-1)*ss(dout/bank_w)**0.8).round().astype(np.int32)
        cur = np.where(ng > -999, ng, gz)
        upd = bank & (tgt < cur)
        ng[upd] = tgt[upd]; kd[upd & (kd == 0)] = kind_rim
    return int(m.sum())

def connect(win, upmask, S_up, downmask, S_dn):
    """윗단에서 아랫단으로: 가장 가까운 두 칸을 잇는 선. 윗단 쪽 칸 = 홈(지면 S_up−1, 물 S_up), 아랫단 첫 칸 = 떨어지는 물(S_up → S_dn+1)."""
    z0, x0, h, w = win
    du, iu = nd.distance_transform_edt(~upmask, return_indices=True)
    dd = np.where(downmask, du, 1e9)
    k = np.unravel_index(np.argmin(dd), dd.shape)
    bz, bx = k; az, ax = iu[0][k], iu[1][k]
    n = int(max(abs(bz-az), abs(bx-ax)))
    pts = [(int(round(az+(bz-az)*t/n)), int(round(ax+(bx-ax)*t/n))) for t in range(n+1)] if n else [(az, ax)]
    nf = 0
    for (pz, px) in pts:
        Z, X = pz+z0, px+x0
        if downmask[pz, px]:
            FT[Z, X] = S_up; FB[Z, X] = S_dn+1; nf += 1; break
        if upmask[pz, px]: continue
        for dz in (-1, 0, 1):
            for dx in (-1, 0, 1):
                Zz, Xx = Z+dz, X+dx
                if WSA[Zz, Xx] == -999 or (dz == 0 and dx == 0):
                    if dz == 0 and dx == 0:
                        NG[Zz, Xx] = S_up-1; WSA[Zz, Xx] = S_up; KIND[Zz, Xx] = 5 if KIND[Zz, Xx] in (5, 6) else KIND[Zz, Xx] or 1
                    elif WSA[Zz, Xx] == -999:
                        cur = NG[Zz, Xx] if NG[Zz, Xx] > -999 else g[Zz, Xx]
                        if cur < S_up: NG[Zz, Xx] = S_up
    return nf

# ---------------------------------------------------------------- ① 온천
SPR = [dict(이름='온천1', box=(560, 760, 920, 1060)), dict(이름='온천2', box=(1330, 1500, 1300, 1450)), dict(이름='온천3', box=(1390, 1570, 800, 920))]
for si, sp in enumerate(SPR):
    bz0, bz1, bx0, bx1 = sp['box']
    cz, cx = (bz0+bz1)//2, (bx0+bx1)//2
    R = 170
    z0, x0 = cz-R, cx-R; h = w = 2*R
    sl = (slice(z0, z0+h), slice(x0, x0+w))
    wl = water[sl] & (fl[sl] > 62) | water[sl] & (np.abs(fl[sl]-62) <= 0) & False
    # 이 묶음의 기존 단: 상자 안 물 + 수면값별
    inb = np.zeros((h, w), bool); inb[bz0-z0:bz1-z0, bx0-x0:bx1-x0] = True
    wat = water[sl] & inb
    levels = sorted(set(fl[sl][wat].tolist()), reverse=True)
    before = int(wat.sum())
    lock = LOCKBASE[sl] | (lavaD[sl] < 16) | (water[sl] & ~wat)
    gz = g[sl].astype(np.float32)
    pools = []
    area_new = 0
    for li, S in enumerate(levels):
        m0 = wat & (fl[sl] == S)
        if m0.sum() < 20: continue
        # 넓히기: 노이즈로 3–9칸, 지면이 S+8 이하인 곳만
        grow = nd.distance_transform_edt(~m0) <= (6+3*noise_field((h, w), 9, 61200+si*10+li))
        m = (m0 | grow) & ~lock & (gz <= S+8) & (gz >= S-12)
        lab, n = nd.label(m);
        if n > 1:
            keep = set(np.unique(lab[m0]).tolist())-{0}; m = np.isin(lab, list(keep))
        area_new += carve_pool((z0, x0, h, w), m, S, 1, 2, 3, seed=61300+si*10+li, bank_w=5)
        pools.append((m, S))
    # 새 단: 가장 높은 단에서 오르막(가장 낮은 단은 이미 바다 높이 근처라 아래로는 못 감)
    sm = nd.gaussian_filter(gz, 12); gy_, gx_ = np.gradient(sm); gy_, gx_ = -gy_, -gx_
    m_last, S_last = pools[0]
    cz_, cx_ = [float(v) for v in nd.center_of_mass(m_last)]
    r_last = float(np.sqrt(m_last.sum()/np.pi))
    made = 0
    for k in range(3):
        iz, ix = int(round(cz_)), int(round(cx_))
        dz_, dx_ = -gy_[iz, ix], -gx_[iz, ix]; nn = np.hypot(dz_, dx_)+1e-6; dz_, dx_ = dz_/nn, dx_/nn
        ang = rng.uniform(-0.45, 0.45); cdz = dz_*np.cos(ang)-dx_*np.sin(ang); cdx = dz_*np.sin(ang)+dx_*np.cos(ang)
        area = rng.uniform(600, 1000); r = np.sqrt(area/np.pi)
        ncz, ncx = cz_+cdz*(r_last+r+3), cx_+cdx*(r_last+r+3)
        if not (r+8 < ncz < h-r-8 and r+8 < ncx < w-r-8): break
        m = blob(h, w, ncz, ncx, r, rng.uniform(1.2, 1.8), rng.uniform(0, np.pi), 61400+si*10+k) & ~lock
        if m.sum() < 200: break
        rise = int(rng.integers(3, 6))
        Sn = int(min(S_last+6, max(S_last+rise, np.median(gz[m])-1)))
        if (lavaD[sl][m] < 16).any(): break
        area_new += carve_pool((z0, x0, h, w), m, Sn, 1, 2, 3, seed=61500+si*10+k, bank_w=5)
        connect((z0, x0, h, w), m, Sn, m_last, S_last)
        pools.append((m, Sn)); made += 1
        m_last, S_last = m, Sn; cz_, cx_ = ncz, ncx; r_last = r
    # 기존 단 사이도 다시 잇기(넓힌 모양 기준)
    after = int((WSA[sl] > -999).sum())
    REP['온천'].append(dict(이름=sp['이름'], 전_물칸=before, 후_물칸=after, 배=round(after/max(1, before), 2), 기존단=levels, 새단=[p[1] for p in pools[len(levels):]], 단수=len(pools)))
    log(sp['이름'], REP['온천'][-1])

# ---------------------------------------------------------------- ② 본류 발원 호수
z0, x0, h, w = 1250, 3480, 560, 520
sl = (slice(z0, z0+h), slice(x0, x0+w))
gz = g[sl].astype(np.float32)
S = 76
roadd = nd.distance_transform_edt(~road[sl])
lock = (roadd <= 7+5*(noise_field((h, w), 20, 61610)+1)) | nd.binary_dilation(L['art'][sl] | L['bone'][sl], iterations=6) | (water[sl] & (fl[sl] <= 62))
# 폐허 섬: 인공 상자 둘레 10–22칸(노이즈) 땅
ruin = np.zeros((h, w), bool); ruin[1529-z0:1565-z0, 3680-x0:3722-x0] = True
island = nd.distance_transform_edt(~ruin) <= 16+6*noise_field((h, w), 14, 61620)
base = np.zeros((h, w), bool)
for (cz_, cx_, r, ratio, ang, sd) in [(1500, 3730, 120, 1.7, 1.35, 1), (1420, 3770, 80, 1.5, 0.5, 2), (1610, 3700, 90, 1.4, 0.2, 3), (1560, 3800, 70, 1.3, 2.2, 4)]:
    base |= blob(h, w, cz_-z0, cx_-x0, r, ratio, ang, 61600+sd, warp=0.45)
lake = base & ~lock & ~island & (gz <= S+20)
lake = nd.binary_opening(lake, iterations=7)
lab, n = nd.label(lake); sz = np.bincount(lab.ravel()); sz[0] = 0; lake = lab == sz.argmax()
# 작은 섬 2–3개(둘레 노이즈 덩어리 중 지면 높은 곳)
isl2 = np.zeros((h, w), bool)
for (cz_, cx_, r, sd) in [(1430, 3760, 11, 5), (1640, 3735, 9, 6), (1495, 3850, 8, 7)]:
    isl2 |= blob(h, w, cz_-z0, cx_-x0, r, 1.4, 0.7*sd, 61700+sd, warp=0.3)
lake &= ~isl2
area = int(lake.sum())
carve_pool((z0, x0, h, w), lake, S, 3, 4, 14, rim_w=4, seed=61800, bank_w=16, ramp=45.0, lockw=lock)
# 섬 높이(물 위 2–5칸)
for m in (isl2 & base, ):
    ii = m & (gz < S+2)
    NG[sl][ii] = S+2; KIND[sl][ii] = 4
RIVERB[sl] |= lake
# 출구: 호수 남쪽 끝에서 본류 북단(3790,1712)까지 단 4개
lz, lx = np.nonzero(lake)
k = np.argmax(lz); oz, ox = lz[k]+z0, lx[k]+x0
tz, tx = 1712, 3790
steps = [73, 70, 67, 64]
prev_mask = np.zeros((H, W), bool); prev_mask[sl] = lake; S_prev = S
for i, Sk in enumerate(steps):
    t = (i+1)/(len(steps)+1)
    pz, px = oz+(tz-oz)*t, ox+(tx-ox)*t
    m = np.zeros((H, W), bool)
    zz, xx = np.mgrid[int(pz)-14:int(pz)+15, int(px)-14:int(px)+15]
    nzf = noise_field((29, 29), 4, 61900+i)
    m[int(pz)-14:int(pz)+15, int(px)-14:int(px)+15] = np.hypot(zz-pz, (xx-px)/1.3)+nzf*1.5 < 7
    m &= ~LOCKBASE
    win = (int(pz)-30, int(px)-30, 60, 60)
    sub = m[win[0]:win[0]+60, win[1]:win[1]+60]
    carve_pool(win, sub, Sk, 5, 6, 3, rim_w=3, seed=62000+i)
    connect(win, prev_mask[win[0]:win[0]+60, win[1]:win[1]+60], S_prev, sub, Sk)
    RIVERB |= m
    REP['출구'].append(dict(단=i+1, 수면=Sk, 칸=int(sub.sum()), 중심=[int(px), int(pz)]))
    prev_mask = m; S_prev = Sk
# 마지막 단 → 본류(Y62): 본류 물 칸 중 가장 가까운 칸 위로 떨어지는 물
riv = water & (fl == 62)
du, iu = nd.distance_transform_edt(~prev_mask, return_indices=True)
cand = np.argwhere(riv[1690:1760, 3700:3900]); best = None
for (a, b) in cand:
    Z, X = a+1690, b+3700
    if best is None or du[Z, X] < best[0]: best = (du[Z, X], Z, X)
if best is not None:
    _, Z, X = best
    win = (Z-40, X-40, 80, 80)
    connect(win, prev_mask[Z-40:Z+40, X-40:X+40], S_prev, riv[Z-40:Z+40, X-40:X+40], 62)
REP['호수'] = dict(수면=S, 면적=area, 원형도=None)
# 원형도·깊이
per = int((lake & ~nd.binary_erosion(lake)).sum())
REP['호수']['원형도'] = round(4*np.pi*area/max(1, per)**2, 3)
dep = np.where(WSA[sl] > -999, WSA[sl]-NG[sl], 0)[lake]
REP['호수']['최대수심'] = int(dep.max()); REP['호수']['수심_중앙'] = int(np.median(dep))
log('호수', REP['호수'], '출구', REP['출구'])
MOD = (NG > -999) | (WSA > -999) | (FT > -999)
NG = np.where(NG > -999, NG, g)
np.savez_compressed(ED/'06-11_설계.npz', NG=NG.astype(np.int16), WS=WSA.astype(np.int16), FT=FT.astype(np.int16), FB=FB.astype(np.int16), KIND=KIND, RIVERB=RIVERB, MOD=MOD)
regs = sorted({f'r.{x//512}.{z//512}.mca' for z, x in np.argwhere(MOD)[::50].tolist()} | {f'r.{x//512}.{z//512}.mca' for z, x in np.argwhere(MOD)[-1:].tolist()})
REP['바뀐열'] = int(MOD.sum()); REP['쓸리전'] = regs
(QA/'06-11_설계.json').write_text(json.dumps(REP, ensure_ascii=False, indent=1, default=int), encoding='utf8')
log('바뀐 열', int(MOD.sum()), regs)
from PIL import Image
def pic(z0, x0, h, w, name):
    gs = g[z0:z0+h, x0:x0+w].astype(np.float32); ns = NG[z0:z0+h, x0:x0+w].astype(np.float32)
    out = []
    for hh, wsrc in ((gs, np.where(water[z0:z0+h, x0:x0+w], fl[z0:z0+h, x0:x0+w], -999)), (ns, WSA[z0:z0+h, x0:x0+w])):
        gy, gx = np.gradient(nd.gaussian_filter(hh, 1)); sh = np.clip(0.55+(-gx-gy)*0.2, 0, 1)
        im = (np.dstack([sh]*3)*255).astype(np.uint8)
        wm = wsrc > -999; im[wm] = (np.array([40, 110, 210])*0.8+im[wm]*0.2).astype(np.uint8)
        if hh is ns: im[FT[z0:z0+h, x0:x0+w] > -999] = [255, 255, 255]
        im[lava[z0:z0+h, x0:x0+w]] = [255, 120, 0]
        out.append(im)
    Image.fromarray(np.concatenate([out[0], np.full((h, 6, 3), 255, np.uint8), out[1]], 1)).resize(((2*w+6)*2, h*2), Image.NEAREST).save(PV/f'06-11_설계_{name}.png')
for sp in SPR:
    bz0, bz1, bx0, bx1 = sp['box']; cz, cx = (bz0+bz1)//2, (bx0+bx1)//2
    pic(cz-130, cx-130, 260, 260, sp['이름'])
pic(1250, 3480, 560, 520, '발원호수')
log('끝')
