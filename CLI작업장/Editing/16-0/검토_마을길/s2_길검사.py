"""16-0 마을길 정본 검토 2: 정본(지금)과 백업을 읽어 길을 잰다(읽기만). python -I -X utf8 s2_길검사.py <마을>
잼: 머리 위 막힘, 길 밑 빈칸, 떨어지는 자갈·모래, 이웃 높이차, 이어짐(문 → 모임 자리), B32 둑, 곧은 구간, 바뀐 칸 전 블록 분류, 남은 흙길.
결과: s2_<마을>.json, 상자 s2_<마을>.npz(그림용: 지금·전 윗면)"""
import sys, json, collections, re
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
ROOT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵'); WS = ROOT/'CLI작업장'
sys.path.insert(0, str(WS/'Source'))
import b31_io as io
import b94_lib as L
HERE = Path(__file__).resolve().parent
VIL = sys.argv[1]
W = json.load(open(WS/f'QA/16-0/16-0_마을길_{VIL}_write.json', encoding='utf8')); BK = Path(W['백업'])
d = np.load(HERE/f'차이_{VIL}.npz'); A = d['A']; DN = [str(s) for s in d['names']]
for k in DN: pass
# 모임 자리(사용자 지시 + 설계 판독 좌표, 둘 다 세계에서 다시 확인)
GATHER = {'로비': [('분수 광장', 3117, 3219, 34), ('나무 둘레 고리', 3067, 3219, 18)],
          '엘프': [('고목 입구 앞', 1021, 2909, 7)],
          '사막': [('사당 북쪽 빈터', 5208, 3117, 11)],
          '바람': [('북 원판', 5063, 1603, 22), ('남 원판', 5063, 1948, 22), ('서 원판', 4855, 1780, 22), ('동 원판', 5308, 1780, 22)]}[VIL]
M = 40
x0, x1 = int(A[:, 0].min())-M, int(A[:, 0].max())+M; z0, z1 = int(A[:, 2].min())-M, int(A[:, 2].max())+M
ylo, yhi = int(A[:, 1].min())-28, int(A[:, 1].max())+48
def read(base):
    X0, Z0 = x0//16*16, z0//16*16; X1, Z1 = x1//16*16+16, z1//16*16+16
    V = np.full((yhi-ylo, Z1-Z0, X1-X0), io.AIR, np.uint16); cache = {}
    for Z in range(Z0, Z1, 16):
        for X in range(X0, X1, 16):
            f = base/f'r.{X//512}.{Z//512}.mca'
            if not f.exists(): f = L.AR/f.name
            if f not in cache: cache[f] = f.read_bytes() if f.exists() else None
            if cache[f] is None: continue
            p = io.payload(cache[f], (Z % 512//16)*32+X % 512//16)
            if p: V[:, Z-Z0:Z-Z0+16, X-X0:X-X0+16] = io.chunk_volume(io.parse(p)[1])[ylo+64:yhi+64]
    return V, (X0, Z0)
CUR, (X0, Z0) = read(L.AR)
BAK, _ = read(BK)
NZ, NX = CUR.shape[1:]
names = io.REG.names; keys = io.REG.keys
def mk(f): return np.array([bool(f(n, k)) for n, k in zip(names, keys)] + [False]*(65536-len(names)))
PLANT_W = ('grass', 'fern', 'flower', 'tulip', 'sapling', 'leaf_litter', 'carpet', 'vine', 'bush', 'petals', 'dandelion', 'poppy', 'daisy', 'cornflower', 'allium',
           'bluet', 'orchid', 'lily_of', 'sunflower', 'lilac', 'peony', 'rose', 'torch', 'button', 'pressure_plate', 'rail', 'lichen', 'sugar_cane', 'dead_bush',
           'wildflowers', 'eyeblossom', 'roots', 'sprouts', 'mushroom', 'seagrass', 'kelp', 'cactus_flower', 'firefly', 'pitcher', 'spore', 'hanging_moss', 'pale_moss_carpet')
def is_pass(n, k):
    if n in ('air', 'cave_air', 'void_air', 'water', 'light', 'snow', 'structure_void'): return True
    if n.endswith(('_sign', '_banner', 'redstone_wire', 'tripwire', 'string')): return True
    if n in ('grass_block', 'moss_block', 'mushroom_stem', 'red_mushroom_block', 'brown_mushroom_block'): return False
    return any(w in n for w in PLANT_W)
PASS = mk(is_pass)
AIRL = mk(lambda n, k: n in ('air', 'cave_air', 'void_air'))
WATER = mk(lambda n, k: n == 'water' or 'waterlogged=true' in k)
LEAF = mk(lambda n, k: n.endswith('_leaves'))
LOG = mk(lambda n, k: n.endswith(('_log', '_wood', '_stem', 'hyphae')) and 'stripped' not in n and n != 'mushroom_stem')
NATN = {'grass_block', 'dirt', 'coarse_dirt', 'podzol', 'rooted_dirt', 'mud', 'sand', 'red_sand', 'stone', 'andesite', 'diorite', 'granite', 'deepslate', 'tuff', 'gravel',
        'clay', 'moss_block', 'snow_block', 'powder_snow', 'ice', 'packed_ice', 'blue_ice', 'calcite', 'dripstone_block', 'mycelium', 'sandstone', 'red_sandstone',
        'terracotta', 'basalt', 'smooth_basalt', 'blackstone', 'magma_block', 'obsidian', 'bedrock', 'suspicious_sand', 'suspicious_gravel', 'pale_moss_block'}
NAT = mk(lambda n, k: n in NATN or n.endswith(('_ore', '_terracotta')) and 'glazed' not in n or n.startswith('infested'))
PATHMAT = {'로비': ('cobblestone', 'mossy_cobblestone', 'gravel'), '엘프': ('mossy_cobblestone', 'cobblestone', 'moss_block'),
           '사막': ('cut_red_sandstone', 'red_sandstone', 'smooth_sandstone'), '바람': ('gravel', 'cobblestone', 'andesite')}[VIL]
PATHN = set(PATHMAT) | {m+'_slab' for m in PATHMAT} | {m.replace('_cobblestone', '_cobblestone') for m in PATHMAT}
PATHN |= {'cobblestone_slab', 'mossy_cobblestone_slab', 'cut_red_sandstone_slab', 'red_sandstone_slab', 'smooth_sandstone_slab', 'andesite_slab'}
ISPATH = mk(lambda n, k: n in PATHN)
SLABB = mk(lambda n, k: n.endswith('_slab') and 'type=bottom' in k)
FALLS = mk(lambda n, k: n in ('gravel', 'sand', 'red_sand', 'suspicious_sand', 'suspicious_gravel') or n.endswith('concrete_powder'))
ART = ~(PASS | NAT | LEAF | LOG | WATER) & mk(lambda n, k: True)
BIRCH = mk(lambda n, k: 'birch' in n)
iy = lambda y: y-ylo
out = dict(마을=VIL, 상자=[x0, z0, x1, z1, ylo, yhi])
# ---- 바뀐 칸 분류
cls = collections.Counter(); art_before = []; leaf_before = []; birch = 0
for x, y, z, b, a in A:
    nb, na = DN[b].split('[')[0].replace('minecraft:', ''), DN[a].split('[')[0].replace('minecraft:', '')
    if 'birch' in nb or 'birch' in na: birch += 1
    ib = io.REG.idx.get(DN[b])
    if ib is None: ib = io.REG.idx.get(DN[b].split('[')[0], 0)
    kind = 'NAT' if NAT[ib] else 'PASS' if PASS[ib] else 'LEAF' if LEAF[ib] else 'LOG' if LOG[ib] else 'ART'
    cls[kind] += 1
    if kind == 'ART': art_before.append((int(x), int(y), int(z), nb, na))
    if kind in ('LEAF', 'LOG'): leaf_before.append((int(x), int(y), int(z), DN[b].replace('minecraft:', ''), na))
out['전블록분류'] = dict(cls); out['자작'] = birch
out['인공전블록'] = collections.Counter(f'{t[3]}→{t[4]}' for t in art_before).most_common()
out['인공전블록자리'] = art_before[:60]
out['잎줄기전블록'] = leaf_before
out['엘프폭포상자칸'] = int(((A[:, 0] >= 1271) & (A[:, 0] <= 1350) & (A[:, 2] >= 2791) & (A[:, 2] <= 2854)).sum())
# 인공 칸 옆에서 바꾼 칸(같은 높이 ±1, 4이웃) — 건물 벽에 붙은 길
nearart = []
for x, y, z, b, a in A:
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        xx, zz = x+dx-X0, z+dz-Z0
        for dy in (0, 1):
            if 0 <= iy(y+dy) < CUR.shape[0] and ART[BAK[iy(y+dy), zz, xx]] and not ISPATH[BAK[iy(y+dy), zz, xx]]:
                nearart.append((int(x), int(y), int(z), names[BAK[iy(y+dy), zz, xx]])); break
        else: continue
        break
out['인공옆바꾼칸'] = len(nearart); out['인공옆보기'] = collections.Counter(t[3] for t in nearart).most_common(12)
# ---- 길 칸(지금 세계에서 길 재질이 된 칸 중 기둥의 맨 위 길 칸)
P = np.zeros((NZ, NX), bool); PY = np.full((NZ, NX), -999, np.int32)
for x, y, z, b, a in A:
    ia = io.REG.idx.get(DN[a])
    if ia is not None and ISPATH[ia] and CUR[iy(y), z-Z0, x-X0] == ia:
        if y > PY[z-Z0, x-X0]: PY[z-Z0, x-X0] = y; P[z-Z0, x-X0] = True
zz, xx = np.nonzero(P)
blk = CUR[iy(PY[zz, xx]), zz, xx]
H = np.full((NZ, NX), np.nan, np.float32); H[zz, xx] = PY[zz, xx]+np.where(SLABB[blk], 0.5, 1.0)
up1 = CUR[iy(PY[zz, xx])+1, zz, xx]; up2 = CUR[iy(PY[zz, xx])+2, zz, xx]; dn = CUR[iy(PY[zz, xx])-1, zz, xx]
head = ~(PASS[up1] & PASS[up2])
out['길기둥'] = int(P.sum())
out['머리막힘'] = int(head.sum()); out['머리막힘보기'] = [(int(xx[i]+X0), int(PY[zz[i], xx[i]]), int(zz[i]+Z0), names[up1[i]], names[up2[i]]) for i in np.nonzero(head)[0][:20]]
flo = PASS[dn] & ~SLABB[blk] | (PASS[dn] & SLABB[blk] & False)
# 반블록은 밑이 비어도 떨어지진 않지만 공중에 뜬 판 — 밑 칸이 빈 것은 모두 셈
flo = PASS[dn]
out['길밑빈칸'] = int(flo.sum()); out['길밑빈칸보기'] = [(int(xx[i]+X0), int(PY[zz[i], xx[i]]), int(zz[i]+Z0), names[blk[i]], names[dn[i]]) for i in np.nonzero(flo)[0][:30]]
# 떨어지는 자갈·모래(바뀐 칸 전체 + 그 위 칸)
fall = []
for x, y, z, b, a in A:
    ia = io.REG.idx.get(DN[a])
    if ia is not None and FALLS[ia] and PASS[CUR[iy(y-1), z-Z0, x-X0]]: fall.append((int(x), int(y), int(z), names[CUR[iy(y-1), z-Z0, x-X0]]))
# 바뀐 칸 위에 얹힌 자갈·모래(밑을 걷어 떨어질 것)
for x, y, z, b, a in A:
    ia = io.REG.idx.get(DN[a])
    if ia is not None and PASS[ia]:
        ab = CUR[iy(y+1), z-Z0, x-X0]
        if FALLS[ab]: fall.append((int(x), int(y+1), int(z), '밑이 걷힘'))
out['받침없는자갈모래'] = len(fall); out['받침없는보기'] = fall[:30]
# ---- 높이차(4이웃 길-길)
steps = collections.Counter(); jumps = []; breaks = []
for dz_, dx_ in ((0, 1), (1, 0)):
    a_ = H[:NZ-dz_, :NX-dx_]; b_ = H[dz_:, dx_:]
    m = ~np.isnan(a_) & ~np.isnan(b_); dh = np.abs(a_-b_)[m]
    for v, c in zip(*np.unique(dh, return_counts=True)): steps[float(v)] += int(c)
    for zi, xi in zip(*np.nonzero(m & (np.abs(a_-b_) > 1.01))): breaks.append((int(xi+X0), int(zi+Z0), int(xi+dx_+X0), int(zi+dz_+Z0), float(a_[zi, xi]), float(b_[zi, xi])))
    for zi, xi in zip(*np.nonzero(m & (np.abs(a_-b_) > 0.51) & (np.abs(a_-b_) < 1.01))): jumps.append((int(xi+X0), int(zi+Z0), float(a_[zi, xi]), float(b_[zi, xi])))
out['이웃높이차'] = {str(k): v for k, v in sorted(steps.items())}; out['1칸뜀'] = len(jumps); out['1칸뜀보기'] = jumps[:20]; out['2칸이상'] = len(breaks); out['2칸이상보기'] = breaks[:30]
# ---- 지면(자연) 높이와 맨 위 높이
def topof(V, lut):
    m = lut[V]; t = V.shape[0]-1-np.argmax(m[::-1], axis=0); t[~m.any(0)] = -1; return t
GTOP = topof(CUR, NAT)      # 가장 높은 자연 블록(상자 기준 y)
STOP = topof(CUR, ~PASS & ~LEAF)
# B32: 길 칸 윗면 y vs 둘레 6칸(길 아닌 칸) 자연 지면 중앙값
B32 = np.zeros((NZ, NX), bool); B32v = {}; cutv = 0
G = GTOP+ylo
for i in range(len(zz)):
    z_, x_ = zz[i], xx[i]
    sl = (slice(max(0, z_-6), z_+7), slice(max(0, x_-6), x_+7))
    g = G[sl][~P[sl] & (GTOP[sl] >= 0)]
    if len(g) < 8: continue
    med = np.percentile(g, 75); dv = PY[z_, x_]-med     # 둘레 위쪽 4분위보다도 2칸↑ = 양옆 모두보다 높음
    if dv >= 2: B32[z_, x_] = True; B32v[(z_, x_)] = dv
    if dv <= -2: cutv += 1
lab, n = nd.label(B32, structure=np.ones((3, 3)))
runs = []
for k in range(1, n+1):
    m = lab == k; s = int(m.sum()); zk, xk = np.nonzero(m)
    runs.append(dict(칸=s, 중심=[int(xk.mean()+X0), int(zk.mean()+Z0)], 최대높이차=float(max(B32v[(a, b)] for a, b in zip(zk, xk)))))
runs.sort(key=lambda r: -r['칸'])
# 이번 묶음이 높인 칸: 길 윗면 y > 전 지면 윗면 y
GB_ = topof(BAK, NAT)+ylo
raised = P & (PY > GB_)
out['이번에높인길기둥'] = int(raised.sum()); out['이번에높인_2칸이상'] = int((P & (PY >= GB_+2)).sum())
out['B32_이번에높인칸과겹침'] = int((B32 & raised).sum())
out['B32_2칸높은칸'] = int(B32.sum()); out['B32_16칸이상덩어리'] = [r for r in runs if r['칸'] >= 16]; out['B32_덩어리상위'] = runs[:8]; out['둘레보다2칸낮은길칸'] = cutv
# ---- 곧은 구간: 길 칸 안에 온전히 놓이는 가장 긴 곧은 선(각도 2°)
ex = np.zeros((NZ, NX), bool)
for nm_, gx, gz, r in GATHER:
    Zg, Xg = np.ogrid[:NZ, :NX]; ex |= np.hypot(Xg+X0-gx, Zg+Z0-gz) <= r+2
def zs_thin(img):
    I = np.pad(img.astype(np.uint8), 1)
    while True:
        ch = False
        for it in (0, 1):
            p2 = I[:-2, 1:-1]; p3 = I[:-2, 2:]; p4 = I[1:-1, 2:]; p5 = I[2:, 2:]; p6 = I[2:, 1:-1]; p7 = I[2:, :-2]; p8 = I[1:-1, :-2]; p9 = I[:-2, :-2]
            B = p2+p3+p4+p5+p6+p7+p8+p9
            seq = [p2, p3, p4, p5, p6, p7, p8, p9, p2]
            A_ = sum(((seq[k] == 0) & (seq[k+1] == 1)).astype(np.uint8) for k in range(8))
            c1 = (p2*p4*p6 == 0) if it == 0 else (p2*p4*p8 == 0)
            c2 = (p4*p6*p8 == 0) if it == 0 else (p2*p6*p8 == 0)
            m = (I[1:-1, 1:-1] == 1) & (B >= 2) & (B <= 6) & (A_ == 1) & c1 & c2
            if m.any(): I[1:-1, 1:-1][m] = 0; ch = True
        if not ch: break
    return I[1:-1, 1:-1].astype(bool)
SK = zs_thin(P)
Pm = nd.binary_dilation(SK & ~ex, structure=np.ones((3, 3))) & ~ex    # 중심선 ±1칸
pz, px = np.nonzero(SK & ~ex)
best = np.zeros(len(pz), np.float32); bang = np.zeros(len(pz), np.float32)
ts = np.arange(1, 81)*0.5
for ang in np.arange(0, 180, 2.0):
    c, s = np.cos(np.radians(ang)), np.sin(np.radians(ang))
    L_ = np.zeros(len(pz), np.float32)
    for sg in (1, -1):
        qx = np.rint(px[:, None]+sg*ts[None]*c).astype(np.int32); qz = np.rint(pz[:, None]+sg*ts[None]*s).astype(np.int32)
        ok = (qx >= 0) & (qx < NX) & (qz >= 0) & (qz < NZ)
        inside = np.zeros_like(ok); inside[ok] = Pm[qz[ok], qx[ok]]
        first = np.where(inside.all(1), len(ts), np.argmin(inside, axis=1))
        L_ += first*0.5
    upd = L_ > best; best[upd] = L_[upd]; bang[upd] = ang
lab2 = np.zeros((NZ, NX), np.float32); lab2[pz, px] = best
lab2 = nd.grey_dilation(lab2, size=(3, 3)) * P
lm, nl = nd.label(lab2 > 30, structure=np.ones((3, 3)))
st = []
for k in range(1, nl+1):
    zk, xk = np.nonzero(lm == k); j = np.argmax(lab2[zk, xk])
    st.append(dict(길이=float(lab2[zk[j], xk[j]]), 자리=[int(xk[j]+X0), int(zk[j]+Z0)], 각=float(bang[np.argmin(np.abs(pz-zk[j])+np.abs(px-xk[j]))])))
st.sort(key=lambda r: -r['길이'])
out['곧은선최장'] = float(best.max()) if len(best) else 0; out['곧은30초과'] = st[:15]; out['곧은30초과수'] = len(st)
# ---- 이어짐: 길 칸 + 이음 칸(모임 자리 안 윗면, 인공 윗면·다리) 그래프, 높이차 ≤1
TOPB = CUR[np.clip(STOP, 0, None), np.arange(NZ)[:, None], np.arange(NX)[None]]
TH = (STOP+ylo).astype(np.float32)+np.where(SLABB[TOPB], 0.5, 1.0)
okhead = np.ones((NZ, NX), bool)
for dy in (1, 2):
    yy = np.clip(STOP+dy, 0, CUR.shape[0]-1); okhead &= PASS[CUR[yy, np.arange(NZ)[:, None], np.arange(NX)[None]]]
CONN = (ART[TOPB] & ~WATER[TOPB] & okhead & (STOP >= 0)) | (ex & (STOP >= 0) & okhead & ~WATER[TOPB])
NODE = P | CONN
HN = np.where(P, H, TH)
def comps(NODE, HN, diag=False):
    idx = -np.ones((NZ, NX), np.int64); nz_ = np.nonzero(NODE); idx[nz_] = np.arange(len(nz_[0]))
    par = np.arange(len(nz_[0]))
    def f(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    HP = np.pad(HN, 1, constant_values=np.nan); NP_ = np.pad(NODE, 1)
    for dz_, dx_ in ((0, 1), (1, 0)) + (((1, 1), (1, -1)) if diag else ()):
        a_ = NP_[1:-1, 1:-1]; b_ = NP_[1+dz_:NZ+1+dz_, 1+dx_:NX+1+dx_]
        m = a_ & b_ & (np.abs(HP[1:-1, 1:-1]-HP[1+dz_:NZ+1+dz_, 1+dx_:NX+1+dx_]) <= 1.01)
        for zi, xi in zip(*np.nonzero(m)):
            a, b = f(idx[zi, xi]), f(idx[zi+dz_, xi+dx_])
            if a != b: par[a] = b
    C = -np.ones((NZ, NX), np.int64); C[nz_] = [f(i) for i in range(len(nz_[0]))]
    return C
C4 = comps(NODE, HN)
C = comps(NODE, HN, diag=True)
def gather_comps(C):
    g = set()
    for nm_, gx, gz, r in GATHER:
        Zg, Xg = np.ogrid[:NZ, :NX]; m = (np.hypot(Xg+X0-gx, Zg+Z0-gz) <= r) & P
        if not m.any(): m = (np.hypot(Xg+X0-gx, Zg+Z0-gz) <= r+6) & P
        g |= set(np.unique(C[m]).tolist()) - {-1}
    return g
g4 = gather_comps(C4); out['길칸중모임과_변으로이어진비율'] = float(np.isin(C4, list(g4))[P].mean())
# 가는 칸: 2x2 길 네모에 하나도 안 드는 길 칸(1칸 폭·대각 사슬)
sq = P[:-1, :-1] & P[1:, :-1] & P[:-1, 1:] & P[1:, 1:]
cov2 = np.zeros_like(P); cov2[:-1, :-1] |= sq; cov2[1:, :-1] |= sq; cov2[:-1, 1:] |= sq; cov2[1:, 1:] |= sq
thin = P & ~cov2; out['가는칸비율'] = float(thin[P].mean()); out['가는칸'] = int(thin.sum())
lt, nt = nd.label(thin, structure=np.ones((3, 3))); szt = nd.sum(thin, lt, range(1, nt+1)) if nt else []
out['가는칸긴사슬'] = [dict(칸=int(szt[k]), 자리=[int(np.nonzero(lt == k+1)[1].mean()+X0), int(np.nonzero(lt == k+1)[0].mean()+Z0)]) for k in np.argsort(-np.array(szt))[:12]] if nt else []
THIN = thin
gcomp = set()
for nm_, gx, gz, r in GATHER:
    Zg, Xg = np.ogrid[:NZ, :NX]; m = (np.hypot(Xg+X0-gx, Zg+Z0-gz) <= r) & P
    if not m.any(): m = (np.hypot(Xg+X0-gx, Zg+Z0-gz) <= r+6) & P
    gcomp |= set(np.unique(C[m]).tolist()) - {-1}
cs = collections.Counter(C[P].tolist())
GC = np.isin(C, list(gcomp))
out['길칸중모임자리와이어진비율'] = float(GC[P].mean())
orphan = [(c_, n_) for c_, n_ in cs.items() if c_ not in gcomp]
orph = []
for c_, n_ in sorted(orphan, key=lambda t: -t[1]):
    zk, xk = np.nonzero((C == c_) & P)
    # 가장 가까운 모임 이어진 길 칸
    gz_, gx_ = np.nonzero(GC & P)
    dd = np.hypot(gx_[:, None]-xk[None], gz_[:, None]-zk[None]) if len(xk)*len(gx_) < 4e7 else None
    if dd is not None:
        j = np.unravel_index(np.argmin(dd), dd.shape)
        orph.append(dict(칸=n_, 자리=[int(xk[j[1]]+X0), int(PY[zk[j[1]], xk[j[1]]]), int(zk[j[1]]+Z0)], 가까운이어진길=[int(gx_[j[0]]+X0), int(PY[gz_[j[0]], gx_[j[0]]]), int(gz_[j[0]]+Z0)],
                         거리=float(dd[j]), 높이=[float(H[zk[j[1]], xk[j[1]]]), float(H[gz_[j[0]], gx_[j[0]]])]))
    else: orph.append(dict(칸=n_, 자리=[int(xk[0]+X0), int(zk[0]+Z0)]))
out['모임과끊긴길덩어리'] = orph[:40]; out['모임과끊긴길칸합'] = int(sum(n_ for _, n_ in orphan))
# ---- 문: 지금 세계 문(아래 반쪽). 문 밖 칸에서 길(모임 이어진)까지 걸음(자연·길 윗면, 높이차≤1, 최대 12걸음)
FACE = {'north': (0, -1), 'south': (0, 1), 'east': (1, 0), 'west': (-1, 0)}
doors = []
for (yi, zi, xi) in zip(*np.nonzero(mk(lambda n, k: n.endswith('_door') and 'half=lower' in k)[CUR])):
    k_ = keys[CUR[yi, zi, xi]]; f_ = re.search(r'facing=(\w+)', k_).group(1); dx_, dz_ = FACE[f_]
    doors.append((int(xi), int(yi), int(zi), f_, dx_, dz_))
gates = []
if VIL == '바람':
    for (yi, zi, xi) in zip(*np.nonzero(mk(lambda n, k: n.endswith('_fence_gate'))[CUR])): gates.append((int(xi), int(yi), int(zi)))
# 걷기 가능한 윗면 높이(지붕 밑 바닥도 셈): 문 밖에서 시작 — 기둥 맨 위 대신 문 높이 근처 바닥을 찾음
def floor_near(xi, zi, yref):
    for dy in range(0, -5, -1):
        y = yref+dy
        if 0 < y < CUR.shape[0]-2 and not PASS[CUR[y-1, zi, xi]] and PASS[CUR[y, zi, xi]] and PASS[CUR[y+1, zi, xi]]: return y-1
    for dy in range(1, 3):
        y = yref+dy
        if 0 < y < CUR.shape[0]-2 and not PASS[CUR[y-1, zi, xi]] and PASS[CUR[y, zi, xi]] and PASS[CUR[y+1, zi, xi]]: return y-1
    return None
def walk_to_path(xs, zs, ys, maxstep=14):
    """(xs,zs) 바닥 높이 ys(블록 y, 상자 기준)에서 길(모임 이어진)까지 BFS. 돌려줌: 걸음 수 또는 None, 닿은 칸"""
    from collections import deque
    q = deque([(xs, zs, ys, 0)]); seen = {(xs, zs)}
    while q:
        x_, z_, y_, s = q.popleft()
        if P[z_, x_] and GC[z_, x_] and abs((PY[z_, x_]-ylo)-y_) <= 1: return s, (x_+X0, z_+Z0)
        if s >= maxstep: continue
        for dx_, dz_ in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            xn, zn = x_+dx_, z_+dz_
            if not (0 <= xn < NX and 0 <= zn < NZ) or (xn, zn) in seen: continue
            if P[zn, xn]: yn = PY[zn, xn]-ylo
            else: yn = floor_near(xn, zn, y_+1)
            if yn is None or abs(yn-y_) > 1: continue
            # 문 지나기: 문 칸은 PASS 아님 → 바닥 찾기에서 막힘. 문은 시작점 밖이라 괜찮음
            seen.add((xn, zn)); q.append((xn, zn, yn, s+1))
    return None, None
recs = []
for line in open(WS/'Editing/15-1/설치기록_목록.txt', encoding='utf8'):
    t = line.split()
    if len(t) < 8: continue
    nums = [int(v) for v in t[-6:]]
    if nums[2] >= x0 and nums[0] <= x1 and nums[3] >= z0 and nums[1] <= z1: recs.append(dict(i=int(t[0]), 이름=' '.join(t[1:-7]), b=nums))
dres = []
for (xi, yi, zi, f_, dx_, dz_) in doors:
    best_ = None
    for sg in (1, -1):
        xo, zo = xi+sg*dx_, zi+sg*dz_
        if not (0 <= xo < NX and 0 <= zo < NZ): continue
        # 바깥 쪽 = 위가 트인 쪽(12칸 안 막힘 없음)
        col = CUR[yi:yi+14, zo, xo]; sky = bool(PASS[col].all() | (LEAF[col] | PASS[col]).all())
        fy = floor_near(xo, zo, yi)
        if fy is None: continue
        s, hit = walk_to_path(xo, zo, fy)
        cand = (0 if sky else 1, 99 if s is None else s, sky, s, hit, xo, zo)
        if best_ is None or cand[:2] < best_[:2]: best_ = cand
    wx, wy, wz = xi+X0, yi+ylo, zi+Z0
    rec = [r for r in recs if r['b'][0]-2 <= wx <= r['b'][2]+2 and r['b'][1]-2 <= wz <= r['b'][3]+2]
    dres.append(dict(문=[wx, wy, wz], 방향=f_, 건물=(f"{rec[0]['i']} {rec[0]['이름']}" if rec else '기록 없음'), 밖이트임=None if best_ is None else best_[2],
                     길까지걸음=None if best_ is None else best_[3], 닿은길=None if best_ is None or best_[4] is None else list(best_[4])))
out['문수'] = len(dres)
# 건물마다: 문 중 가장 가까운 걸음
byb = collections.defaultdict(list)
for r_ in dres: byb[r_['건물']].append(r_)
bres = {}
for b_, L_ in byb.items():
    ok = [r_ for r_ in L_ if r_['길까지걸음'] is not None]
    bres[b_] = dict(문=len(L_), 이어진문=len(ok), 최소걸음=min([r_['길까지걸음'] for r_ in ok], default=None), 보기문=(min(ok, key=lambda r_: r_['길까지걸음'])['문'] if ok else L_[0]['문']))
out['건물별문'] = bres; out['문목록'] = dres
# 설계 입구(문 없는 건물·울타리 문)도 같은 방식으로: 입구 칸 바닥에서 걸음
ent = json.load(open(WS/f'Editing/16-0/마을길/입구_{VIL}.json', encoding='utf8'))
eres = []
for e in ent:
    best_ = None
    for fr in e['입구']:
        xo, zo = fr['x']-X0, fr['z']-Z0
        if not (0 <= xo < NX and 0 <= zo < NZ): continue
        fy = floor_near(xo, zo, fr['y']-ylo) if fr.get('y') is not None else None
        if fy is None: continue
        s, hit = walk_to_path(xo, zo, fy)
        if s is not None and (best_ is None or s < best_[0]): best_ = (s, fr, hit)
    eres.append(dict(i=e.get('i'), 이름=e['이름'], 걸음=None if best_ is None else best_[0], 입구=None if best_ is None else [best_[1]['x'], best_[1].get('y'), best_[1]['z']], 종류=None if best_ is None else best_[1].get('종류')))
out['설계입구확인'] = eres
# 설계 입구가 실제로 문·틈 옆인지
chk = []
for e in ent:
    for fr in e['입구'][:3]:
        xo, zo = fr['x']-X0, fr['z']-Z0; yv = (fr.get('y') or 0)-ylo
        near = []
        for dx_ in range(-2, 3):
            for dz_ in range(-2, 3):
                for dy in range(0, 3):
                    if 0 <= zo+dz_ < NZ and 0 <= xo+dx_ < NX and 0 <= yv+dy < CUR.shape[0]:
                        n_ = names[CUR[yv+dy, zo+dz_, xo+dx_]]
                        if n_.endswith(('_door', '_fence_gate')) or ART[CUR[yv+dy, zo+dz_, xo+dx_]] and not ISPATH[CUR[yv+dy, zo+dz_, xo+dx_]]: near.append(n_)
        chk.append(dict(이름=e['이름'], 입구=[fr['x'], fr.get('y'), fr['z']], 종류=fr.get('종류'), 둘레인공=collections.Counter(near).most_common(3)))
out['설계입구둘레'] = chk
# ---- 남은 흙길(마을 안 = 길 칸 22칸 둘레)
zone = nd.binary_dilation(P, iterations=22)
TOPB_now = TOPB
dp = (np.array([n == 'dirt_path' for n in names]+[False]*(65536-len(names))))[TOPB_now] & zone
out['마을안남은흙길윗면'] = int(dp.sum())
if dp.any():
    lab3, n3 = nd.label(dp, structure=np.ones((3, 3))); sz = nd.sum(dp, lab3, range(1, n3+1))
    top = np.argsort(-sz)[:10]
    out['남은흙길덩어리'] = [dict(칸=int(sz[k]), 자리=[int(np.nonzero(lab3 == k+1)[1].mean()+X0), int(np.nonzero(lab3 == k+1)[0].mean()+Z0)]) for k in top]
# ---- 엘프 숲 바닥: 덮개만 걷고 길이 아닌 기둥(맨땅 띠)
rm = np.zeros((NZ, NX), bool)
for x, y, z, b, a in A:
    nb = DN[b]; na = DN[a]
    if ('leaf_litter' in nb or 'moss_carpet' in nb or 'grass' in nb.split('[')[0] and 'block' not in nb or 'fern' in nb or 'bush' in nb) and na.endswith('air'): rm[z-Z0, x-X0] = True
bare = rm & ~P
out['덮개걷은기둥'] = int(rm.sum()); out['덮개만걷고길아닌기둥'] = int(bare.sum())
if bare.any():
    lb, nb_ = nd.label(bare, structure=np.ones((3, 3))); sz = nd.sum(bare, lb, range(1, nb_+1))
    out['맨땅덩어리'] = [dict(칸=int(sz[k]), 자리=[int(np.nonzero(lb == k+1)[1].mean()+X0), int(np.nonzero(lb == k+1)[0].mean()+Z0)]) for k in np.argsort(-sz)[:10]]
# 길 둘레 1칸 안 덮개 비율(전/후): 숲 바닥이 길 따라 비었는지
ring = nd.binary_dilation(P, iterations=2) & ~P
def cover_ratio(V):
    t = topof(V, ~AIRL)   # 맨 위 아무 블록
    tb = V[np.clip(t, 0, None), np.arange(NZ)[:, None], np.arange(NX)[None]]
    cov = mk(lambda n, k: n in ('leaf_litter', 'moss_carpet', 'short_grass', 'fern', 'tall_grass', 'large_fern', 'bush') or n.endswith('_leaves'))[tb]
    return float(cov[ring].mean()) if ring.any() else 0
out['길둘레2칸덮개비율_전'] = cover_ratio(BAK); out['길둘레2칸덮개비율_후'] = cover_ratio(CUR)
# 자연 지면 위 설 수 있음(머리 위 큰 나무 가지·처마가 있어도 땅을 걷는 것으로)
_ar = np.arange(NZ)[:, None], np.arange(NX)[None]
GH = (GTOP >= 0) & (GTOP+2 < CUR.shape[0])
for dy in (1, 2):
    yy = np.clip(GTOP+dy, 0, CUR.shape[0]-1); GH &= PASS[CUR[yy, _ar[0], _ar[1]]] & ~WATER[CUR[yy, _ar[0], _ar[1]]]
# ---- 그림용 저장: 윗면 블록·높이 (지금/전)
def tops(V):
    t = topof(V, ~AIRL); tb = V[np.clip(t, 0, None), np.arange(NZ)[:, None], np.arange(NX)[None]]
    g = topof(V, ~PASS & ~LEAF); gb = V[np.clip(g, 0, None), np.arange(NZ)[:, None], np.arange(NX)[None]]
    return t+ylo, tb, g+ylo, gb
tC = tops(CUR); tB = tops(BAK)
np.savez_compressed(HERE/f's2_{VIL}.npz', X0=X0, Z0=Z0, P=P, THIN=THIN, CONN=CONN, HN=HN, CC=C, SK=SK, WALK=(okhead & ~WATER[TOPB] & (STOP >= 0)) | GH, TH=TH, SURF=np.where(GH & ~CONN, GTOP+ylo+1.0, TH), PY=PY, H=H, GC=GC, B32=B32, ST=lab2,
                    tC=tC[0], bC=tC[1], gC=tC[2], gbC=tC[3], tB=tB[0], bB=tB[1], gB=tB[2], gbB=tB[3], names=np.array(names))
json.dump(out, open(HERE/f's2_{VIL}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o))
short = {k: out[k] for k in ('전블록분류', '자작', '엘프폭포상자칸', '인공옆바꾼칸', '길기둥', '머리막힘', '길밑빈칸', '받침없는자갈모래', '이웃높이차', '2칸이상', 'B32_2칸높은칸', '이번에높인길기둥', '이번에높인_2칸이상', 'B32_이번에높인칸과겹침',
                             '곧은선최장', '곧은30초과수', '길칸중모임자리와이어진비율', '길칸중모임과_변으로이어진비율', '가는칸비율', '모임과끊긴길칸합', '문수', '마을안남은흙길윗면', '덮개걷은기둥', '덮개만걷고길아닌기둥',
                             '길둘레2칸덮개비율_전', '길둘레2칸덮개비율_후')}
print(json.dumps(short, ensure_ascii=False, default=str))
