"""16-0 평야 합친 안(체크 27절 ★): 같은 자리(x1620–1939, z2844–3163)에 A 구릉 → B 볼거리 2곳(못 1·노두 1) → C 숲 무리·덤불,
트인 들 30–40%는 굽은 덩어리로 남김. 정본을 지금 다시 읽어(게임 꺼짐 확인) 설계한다. 세계 쓰기 0.
python -I -X utf8 b3_합친.py   → 시안_합친.npz, 나무_합친.json, 합친_수치.json"""
import sys, json, math, random, subprocess, importlib.util, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
HERE = Path(__file__).resolve().parent; LJ = HERE.parent/'길지우기'; WS = HERE.parents[2]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
if b'javaw.exe' in subprocess.run(['tasklist', '/FI', 'IMAGENAME eq javaw.exe', '/NH'], capture_output=True).stdout.lower(): sys.exit('게임이 켜져 있어 읽지 않음')
BX0, BZ0, SX, SZ = 1620, 2844, 320, 320
spec = importlib.util.spec_from_file_location('s3', WS/'Editing/15-2/나무/s3_배정.py'); s3 = importlib.util.module_from_spec(spec); spec.loader.exec_module(s3)
V, (X0, Z0) = L.read_box(BX0, BZ0, BX0+SX-1, BZ0+SZ-1); K = s3.luts(); N = io.REG.names
v = V[:, BZ0-Z0:BZ0-Z0+SZ, BX0-X0:BX0-X0+SX]
gy = 383-np.argmax(K['G'][v][::-1], 0); G = (gy-64).astype(np.int32)
top = np.take_along_axis(v, gy[None], 0)[0]
yy = np.arange(384)[:, None, None]
TR = ((K['LOG'] | K['LF'])[v] & (yy > gy[None])).any(0)
wet = (K['WAT'][v] & (yy >= gy[None])).any(0)
grass = np.array([n == 'grass_block' for n in N])[top]
art = ~K['NATL'][top] & ~wet
ART2 = (~(K['A'] | K['LOG'] | K['LF'] | K['SOFT'] | K['NATL'] | K['WAT'] | K['EX'])[v] & (yy > gy[None]-3) & (yy < gy[None]+12)).any(0)
del V, v
q = np.load(LJ/'구분.npz'); ROAD = q['C'][BZ0:BZ0+SZ, BX0:BX0+SX] > 0; VM = q['VM'][BZ0:BZ0+SZ, BX0:BX0+SX] > 0; del q
prot = wet | TR | ROAD | VM | art | ART2
dprot = nd.distance_transform_edt(~prot)
ii, jj = np.mgrid[0:SZ, 0:SX]; dedge = np.minimum(np.minimum(ii, SZ-1-ii), np.minimum(jj, SX-1-jj))
def sstep(t): t = np.clip(t, 0, 1); return t*t*(3-2*t)
def noise(sig, seed):
    r = np.random.default_rng(seed).standard_normal((SZ+120, SX+120)); n = nd.gaussian_filter(r, sig)[60:-60, 60:-60]; return n/n.std()
def warp(f, amp, sig, seed):
    u, w_ = noise(sig, seed)*amp, noise(sig, seed+1)*amp
    return nd.map_coordinates(f, [np.clip(ii+u, 0, SZ-1), np.clip(jj+w_, 0, SX-1)], order=1, mode='nearest')
CROSS = np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]])
def limit_step(H, m):
    H = H.astype(float).copy()
    for _ in range(80):
        mx = nd.maximum_filter(H, footprint=CROSS); mn = nd.minimum_filter(H, footprint=CROSS)
        hi = m & (H < mx-1); lo = m & (H > mn+1)
        if not (hi.any() or lo.any()): break
        H[hi] = mx[hi]-1; H[lo] = mn[lo]+1
    return H.astype(np.int32)
OK = grass & (dprot > 10) & (dedge > 20); OK = nd.binary_opening(OK, iterations=3)
_n = noise(9, 991); WT = sstep(np.minimum(dprot+6*_n-10, dedge+16*_n-26)/30.0)*OK
Gf = G.astype(float)
# ---------------- 트인 들(30–40%): 굽은 덩어리
o = warp(noise(26, 201), 18, 34, 202)+0.12*noise(5, 203)
base = WT > 0.5
t = np.quantile(o[base], 1-0.36)
OPEN = (o > t) & (WT > 0.3)
OPEN = (nd.gaussian_filter(OPEN.astype(float), 4) > 0.5) & (WT > 0.3)        # 반복 모폴로지는 곧은 변을 만듦 → 흐려 자름
lb, n = nd.label(OPEN)
for j in range(1, n+1):
    m = lb == j; A = m.sum(); E = (m[1:] != m[:-1]).sum()+(m[:, 1:] != m[:, :-1]).sum()
    if A < 400 or 4*math.pi*A/((E*math.pi/4)**2) >= 0.85: OPEN[m] = False
OPEN = ((nd.gaussian_filter(OPEN.astype(float), 3)+0.22*noise(2.5, 204)) > 0.5) & (WT > 0.3)   # 테두리 잔물결(곧은 변 깨기)
OPEN = nd.binary_fill_holes(OPEN) & (WT > 0.3); _l, _k = nd.label(OPEN); _z = np.bincount(_l.ravel()); OPEN &= (_z >= 400)[_l]
OPS = nd.gaussian_filter(OPEN.astype(float), 8)
# ---------------- A 구릉(트인 들 안은 낮게 부드럽게)
ridge = 1-np.abs(warp(noise(30, 11), 18, 40, 12)); ridge = (ridge-ridge.mean())/ridge.std()
def _st16(m):
    e = m ^ nd.binary_erosion(m); return sum(int((nd.correlate(e.astype(int), k, mode='constant') >= 16).sum()) for k in (np.ones((1, 16), int), np.ones((16, 1), int)))
for SEED in range(26, 60):                                   # 등고 테두리 곧은 16칸 0 이 되는 잔물결 씨앗
    DA = 3.2*warp(noise(22, 21), 14, 35, 22)+2.0*ridge+0.9*noise(8, 23)+0.6*noise(3, SEED)
    DA = np.clip(DA, -4.5, 7.6)*WT*(1-0.6*OPS)
    H = limit_step(np.round(Gf+nd.gaussian_filter(DA, 2.0)), WT > 0)
    if all(_st16((H-G) >= l) == 0 for l in (2, 3, 4, 6)): break
print('잔물결 씨앗', SEED)
TB = np.zeros((SZ, SX), np.int8); WL = np.full((SZ, SX), -999, np.int32); ROCK = np.zeros((SZ, SX), np.int32)
VIEWPTS = [(3150-BZ0, 1760-BX0), (3060-BZ0, 1905-BX0)]
Hf = H.astype(float)
# ---------------- B1 못: A 기복의 낮은 우묵한 곳
low = np.where((WT > 0.95) & (dedge > 75) & (dprot > 40), Hf-nd.uniform_filter(Hf, 41), 99)
pz, px = np.unravel_index(np.argmin(low+0.02*noise(9, 5)), low.shape)
lob = np.zeros((SZ, SX))
for (dz, dx, rz_, rx_) in [(0, 0, 11, 14), (7, -12, 7, 9), (-6, 10, 6, 8)]:
    lob = np.maximum(lob, np.exp(-(((ii-pz-dz)/rz_)**2+((jj-px-dx)/rx_)**2)))
pond = (warp(lob+0.18*noise(3, 31), 7, 7, 32) > 0.42) & (WT > 0.6)
pond = nd.binary_opening(pond, iterations=1); lb, _ = nd.label(pond); pond = lb == (np.bincount(lb.ravel())[1:].argmax()+1)
rim = nd.binary_dilation(pond, iterations=3) & ~pond
wl = int(H[rim].min())-1
depth = np.clip(1+np.round(nd.distance_transform_edt(pond)/3.5), 1, 3).astype(int)
H[pond] = np.minimum(H[pond], wl-depth[pond]); WL[pond] = wl; TB[pond] = 5
shore = nd.binary_dilation(pond, iterations=4) & ~pond & (WT > 0)
H[shore] = np.minimum(H[shore], np.maximum(wl+1, (H[shore]+wl+1)//2))
# ---------------- B2 노두: A 능선 높은 곳(못에서 80칸↑)
hi_ = np.where((WT > 0.95) & (dedge > 60) & (np.hypot(ii-pz, jj-px) > 80) & (np.min([np.hypot(ii-a, jj-b) for a, b in VIEWPTS], 0) > 40), Hf-nd.uniform_filter(Hf, 41), -99)
rz0, rx0 = np.unravel_index(np.argmax(hi_+0.02*noise(9, 6)), hi_.shape)
th = 0.7; u = ((jj-rx0)*math.cos(th)+(ii-rz0)*math.sin(th))/15.0; w_ = (-(jj-rx0)*math.sin(th)+(ii-rz0)*math.cos(th))/8.0
mR = (warp(u*u+w_*w_+0.45*noise(3, 41), 4, 5, 51) < 1.0) & (WT > 0.7)
lb, _ = nd.label(mR); mR = lb == (np.bincount(lb.ravel())[1:].argmax()+1)
e = nd.distance_transform_edt(mR)
ROCK = np.where(mR, np.clip(np.round(e*0.9+1.5*noise(2, 61)+1), 1, 6), 0).astype(np.int32)
nz = noise(2.5, 70); TB[mR] = np.where(nz[mR] > 1.45, 6, np.where(nz[mR] < -1.6, 7, 2))
scree = nd.binary_dilation(mR, iterations=3) & ~mR & (noise(2, 71) > 0.2) & (WT > 0.5) & ~pond
TB[scree] = 3
nearp = nd.binary_dilation(pond, iterations=5) & ~pond
H[nearp] = np.maximum(H[nearp], wl+1)
H = np.where(pond, H, limit_step(H, (WT > 0) & ~pond))
H[nearp] = np.maximum(H[nearp], wl+1)
H[mR] = H[mR]+ROCK[mR]                                       # 노두는 땅을 다 다듬은 뒤 얹음(둘레를 끌어올리지 않게)
leak = int((nd.binary_dilation(pond) & ~pond & (H <= wl)).sum())
# ---------------- C 숲 무리·덤불(트인 들·못·노두 밖, 북향 비탈·골 바닥에 더)
s3.load_lib(); LIB = s3.LIB
POOL = collections.defaultdict(list)
for tn, dl in LIB.items():
    if dl['fam'] in ('oak', 'dark') and not dl['special'] and dl['cls'] in ('소', '중') and 6 <= dl['h'] <= 16: POOL[(dl['fam'], dl['cls'])].append(tn)
Hs = nd.gaussian_filter(H.astype(float), 6); gzz, gxx = np.gradient(Hs)
north = sstep(gzz*4)                                   # 북쪽(−z)으로 내려가는 비탈
valley = sstep(-(H-nd.uniform_filter(H.astype(float), 31))/3)
keepout = OPEN | nd.binary_dilation(pond, iterations=6) | nd.binary_dilation(mR, iterations=5)
gn = warp(noise(14, 100), 12, 28, 101)
GR = (gn+0.8*north+0.5*valley > 0.55) & ~keepout & (WT > 0.4)
GR = nd.binary_opening(GR, iterations=2)
lb, n = nd.label(GR)
for j in range(1, n+1):
    m = lb == j; A = m.sum(); E = (m[1:] != m[:-1]).sum()+(m[:, 1:] != m[:, :-1]).sum()
    if A < 150 or 4*math.pi*A/((E*math.pi/4)**2) >= 0.85: GR[m] = False
g2 = np.random.default_rng(102); occ = []; trees = []
def free(z, x, r): return all((z-a)**2+(x-b)**2 >= max(r, rb)**2 for a, b, rb in occ)
core = sstep(nd.distance_transform_edt(GR)/10)
cz_, cx_ = np.nonzero(GR)
for i in g2.permutation(len(cz_)):
    z, x = int(cz_[i]), int(cx_[i])
    if g2.random() > 0.10*(0.4+core[z, x]): continue
    r = 4.5+2.0*g2.random()
    if free(z, x, r): occ.append((z, x, r)); trees.append([z, x, 1])
fz, fx = np.nonzero((WT > 0.6) & ~keepout & ~nd.binary_dilation(GR, iterations=6)); nl = 0
for i in g2.permutation(len(fz)):
    if nl >= 16: break
    z, x = int(fz[i]), int(fx[i])
    if free(z, x, 24): occ.append((z, x, 10)); trees.append([z, x, 0]); nl += 1
r3 = random.Random(103); USE = collections.Counter(); TL = []; CAN = np.zeros((SZ, SX), bool); CANH = np.zeros((SZ, SX), np.int32)
for z, x, ing in trees:
    fam = 'dark' if (ing and r3.random() < 0.25) else 'oak'; cls = '소' if r3.random() < (0.35 if ing else 0.6) else '중'
    cands = sorted(POOL.get((fam, cls)) or POOL[('oak', '중')], key=lambda t_: (USE[t_], r3.random()))[:4]; tn = r3.choice(cands); USE[tn] += 1; rot = r3.randrange(4)
    vx, vz, vb = s3.variant(tn, rot); vy = LIB[tn]['y']; a = vz+z; b = vx+x; ok = (a >= 0) & (a < SZ) & (b >= 0) & (b < SX)
    CAN[a[ok], b[ok]] = True; np.maximum.at(CANH, (a[ok], b[ok]), H[z, x]+1+vy[ok])
    TL.append(dict(x=int(x+BX0), z=int(z+BZ0), t=tn, rot=rot, fam=fam, 무리=ing))
BU = np.zeros((SZ, SX), np.int8)
edge = (nd.binary_dilation(GR, iterations=7) & ~nd.binary_erosion(GR, iterations=1)) | (nd.binary_dilation(OPEN, iterations=4) & ~OPEN)
bz, bx = np.nonzero((WT > 0.5) & ~CAN & edge & ~nd.binary_dilation(pond, iterations=2) & ~mR)
for i in g2.permutation(len(bz))[:1100]:
    z, x = int(bz[i]), int(bx[i])
    if g2.random() > 0.35: continue
    hgt = 1+int(g2.random() < 0.4); cells = [(z, x)]
    for _ in range(1+int(g2.random()*5)):
        a, b = cells[int(g2.random()*len(cells))]; da, db = [(0, 1), (1, 0), (0, -1), (-1, 0), (1, 1)][int(g2.random()*5)]; cells.append((a+da, b+db))
    for a, b in cells:
        if 0 <= a < SZ and 0 <= b < SX and not CAN[a, b] and WT[a, b] > 0.3 and not OPEN[a, b] or (0 <= a < SZ and 0 <= b < SX and OPEN[a, b] and g2.random() < 0.15): BU[a, b] = hgt
BU[pond | mR] = 0
# ---------------- 수치
def straight16(m):
    e = m ^ nd.binary_erosion(m); n_ = 0
    for k in (np.ones((1, 16), int), np.ones((16, 1), int)): n_ += int((nd.correlate(e.astype(int), k, mode='constant') >= 16).sum())
    return n_
def circ(m, amin=150):
    lb_, n_ = nd.label(m); out = []
    for j in range(1, n_+1):
        mm = lb_ == j; A = mm.sum()
        if A < amin: continue
        E = (mm[1:] != mm[:-1]).sum()+(mm[:, 1:] != mm[:, :-1]).sum(); out.append(4*math.pi*A/((E*math.pi/4)**2))
    return round(max(out), 3) if out else 0
def steps(Hh, m):
    gz = np.abs(np.diff(Hh, axis=0)); gx = np.abs(np.diff(Hh, axis=1))
    return int(((gz > 1) & m[1:] & m[:-1]).sum()+((gx > 1) & m[:, 1:] & m[:, :-1]).sum())
def wstd(Hh):
    a = nd.uniform_filter(Hh.astype(float), 64); b = nd.uniform_filter(Hh.astype(float)**2, 64); return np.sqrt(np.maximum(b-a*a, 0))
core64 = dedge > 40
INNER = nd.binary_erosion(WT > 0.4, iterations=3)
def _inner16(m):
    e = (m ^ nd.binary_erosion(m)) & INNER; return sum(int((nd.correlate(e.astype(int), k, mode='constant') >= 16).sum()) for k in (np.ones((1, 16), int), np.ones((16, 1), int)))
chg = (H != G) | (TB != 0)
def plain(Hh, tree):
    gz, gx = np.gradient(nd.uniform_filter(Hh.astype(float), 3)); sl = np.hypot(gz, gx)
    trw = nd.uniform_filter(tree.astype(float), 64)
    return (wstd(Hh) <= 2.5) & (sl < 0.2) & ~tree & (trw < 0.08)
P0 = plain(G, TR) & grass & ~wet; P1 = plain(H, TR | CAN | (BU > 0)) & grass & ~wet & ~pond & ~mR & ~nd.binary_dilation(TB == 3)
s0, s1 = wstd(G), wstd(H)
ST = dict(판독='정본 지금 다시 읽음', 상자=[BX0, BZ0, BX0+SX-1, BZ0+SZ-1], 바꿀수있는열=int((WT > 0).sum()),
          트인들=dict(비율_바꿀곳=round(float(OPEN[WT > 0.5].mean()), 3), 덩어리=int(nd.label(OPEN)[1]), 원형도최대=circ(OPEN, 400), 곧은16_바꿀곳안쪽=_inner16(OPEN), 곧은16_숲무리안쪽=_inner16(GR)),
          땅=dict(바뀐열=int(chg.sum()), 올림최대=int((H-G)[~mR].max()), 깎음최대=int((G-H).max()), 등고곧은16={l: straight16(((H-G) >= l) & ~mR) for l in (2, 4, 6)},
                 등고3원형도최대=circ(((H-G) >= 3) & ~mR), 한칸넘는턱_못노두밖=steps(H, chg & ~mR & ~nd.binary_dilation(pond))),
          못=dict(칸=int(pond.sum()), 물높이=wl, 깊이최대=int(depth[pond].max()), 원형도=circ(pond), 곧은16=straight16(pond), 물샘_못옆낮은열=leak, 가운데=[int(px+BX0), int(pz+BZ0)]),
          노두=dict(칸=int(mR.sum()), 높이최대=int(ROCK.max()), 원형도=circ(mR, 50), 곧은16=straight16(mR), 가운데=[int(rx0+BX0), int(rz0+BZ0)], 돌비율=round(float((TB[mR] == 2).mean()), 3)),
          숲=dict(설계나무=len(TL), 무리=sum(t_['무리'] for t_ in TL), 외톨이=sum(1-t_['무리'] for t_ in TL), 계열=dict(collections.Counter(t_['fam'] for t_ in TL)),
                 수관덮개_바꿀곳=round(float(CAN[WT > 0].mean()), 3), 수관_트인들안=round(float(CAN[OPEN].mean()), 3), 덤불열=int((BU > 0).sum()), 무리원형도최대=circ(GR), 자작=0),
          평야=dict(창64높이표준편차_중앙=[round(float(np.median(s0[core64])), 2), round(float(np.median(s1[core64])), 2)],
                  평야판정창비율=[round(float((s0[core64] <= 2.5).mean()), 3), round(float((s1[core64] <= 2.5).mean()), 3)],
                  평야칸비율=[round(float(P0[core64].mean()), 3), round(float(P1[core64].mean()), 3)]),
          지킬곳바뀐열=int((chg & prot).sum()), 나무덤불_지킬곳=int(((CAN | (BU > 0)) & prot & ~TR).sum()))
np.savez_compressed(HERE/'시안_합친.npz', G=G, H=H, TB=TB, WL=WL, ROCK=ROCK, CAN=CAN, CANH=CANH, BU=BU, OPEN=OPEN, GR=GR, WT=WT, PROT=prot, origin=np.array([BX0, BZ0]))
json.dump(TL, open(HERE/'나무_합친.json', 'w', encoding='utf8'), ensure_ascii=False)
json.dump(ST, open(HERE/'합친_수치.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(ST, ensure_ascii=False))
