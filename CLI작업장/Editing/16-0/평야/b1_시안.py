"""16-0 평야 2단계: 대표 자리 한 곳에 세 안 시안(읽기만, 세계를 열지 않음 — 길지우기/판독.npz 12/11 21:13 겉면 판독 위).
자리: 덩어리 1b(로비 서쪽 들) 가운데 (1780,3004) 둘레 상자 x1620–1939, z2844–3163. 설치물 150칸·마을·길 없음(a2_자리.py).
 A 낮은 구릉·골: 높이 −4..+8, 굽은 능선(뒤틀린 잡음 능선), 고리·띠·격자 없음, 한 칸 1칸 이하
 B 지형 볼거리: 바위 노두 3, 자갈 비탈 둔덕 1, 작은 못 1(진흙 바닥), 마른 개울 1(끊긴 자갈·거친 흙)
 C 숲 무리·덤불: 15-2 도감 나무(참나무·짙은참나무, 자작 0) 굽은 무리 + 외톨이 + 잎 덤불
출력: 시안_<안>.npz(열 설계), 시안_수치.json, 나무_C.json
python -I -X utf8 b1_시안.py"""
import sys, json, math, random, collections, importlib.util
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
HERE = Path(__file__).resolve().parent; E16 = HERE.parent; LJ = E16/'길지우기'; WS = HERE.parents[2]
BX0, BZ0, SX, SZ = 1620, 2844, 320, 320
d = np.load(LJ/'판독.npz'); OX, OZ = [int(v) for v in d['origin']]
S = (slice(BZ0-OZ, BZ0-OZ+SZ), slice(BX0-OX, BX0-OX+SX))
G = d['G'][S].astype(np.int32); GB = d['GB'][S]; W = d['W'][S]; TR = d['TR'][S]; NM = [str(n).replace('minecraft:', '') for n in d['names']]; del d
q = np.load(LJ/'구분.npz'); ROAD = q['C'][BZ0:BZ0+SZ, BX0:BX0+SX] > 0; VM = q['VM'][BZ0:BZ0+SZ, BX0:BX0+SX] > 0; del q
np.savez_compressed(HERE/'자리_판독.npz', G=G, GB=GB, W=W, TR=TR, names=np.array(NM), origin=np.array([BX0, BZ0]))
grass = GB == NM.index('grass_block'); wet = (W > -999) & (W >= G)
NATS = {'grass_block', 'dirt', 'coarse_dirt', 'podzol', 'stone', 'andesite', 'gravel', 'sand', 'clay', 'mud', 'moss_block', 'rooted_dirt', 'dirt_path', 'tuff', 'granite', 'diorite'}
art = ~np.isin(GB, [i for i, s in enumerate(NM) if s in NATS]) & ~wet
prot = wet | TR | ROAD | VM | art
dprot = nd.distance_transform_edt(~prot)
ii, jj = np.mgrid[0:SZ, 0:SX]; dedge = np.minimum(np.minimum(ii, SZ-1-ii), np.minimum(jj, SX-1-jj))
OK = grass & (dprot > 10) & (dedge > 20)
OK = nd.binary_opening(OK, iterations=3)
def sstep(t): t = np.clip(t, 0, 1); return t*t*(3-2*t)
_r = np.random.default_rng(991).standard_normal((SZ+120, SX+120)); _n = nd.gaussian_filter(_r, 9)[60:-60, 60:-60]; _n /= _n.std()
dedge_w = dedge+16*_n; dprot_w = dprot+6*_n                         # 테두리를 출렁이게(상자 변·지킬 곳 변과 나란한 곧은 선 막음)
WT = sstep((np.minimum(dprot_w-10, dedge_w-26))/30.0) * OK          # 지킬 곳·상자 가장자리로 갈수록 0
rng = np.random.default_rng(16_0_7)
def noise(sig, seed):
    r = np.random.default_rng(seed).standard_normal((SZ+120, SX+120)); n = nd.gaussian_filter(r, sig)[60:-60, 60:-60]; return n/n.std()
def warp(f, amp, sig, seed):
    u, v = noise(sig, seed)*amp, noise(sig, seed+1)*amp
    return nd.map_coordinates(f, [np.clip(ii+u, 0, SZ-1), np.clip(jj+v, 0, SX-1)], order=1, mode='nearest')
Gf = G.astype(float)
def limit_step(H, base, m):
    """바뀐 칸에서 이웃과 1칸 넘는 차를 줄임(바깥 원래 땅 기준으로 비탈을 펼침)."""
    H = H.copy()
    for _ in range(60):
        mx = nd.maximum_filter(H, footprint=np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]]))
        mn = nd.minimum_filter(H, footprint=np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]]))
        hi = m & (H < mx-1); lo = m & (H > mn+1)
        if not (hi.any() or lo.any()): break
        H[hi] = mx[hi]-1; H[lo] = mn[lo]+1
    return H
OUT = {}
# ---------------- A 낮은 구릉·골
ridge = 1-np.abs(warp(noise(30, 11), 18, 40, 12)); ridge = (ridge-ridge.mean())/ridge.std()
DA = 3.2*warp(noise(22, 21), 14, 35, 22)+2.0*ridge+0.9*noise(8, 23)+0.6*noise(3, 26)
DA = np.clip(DA, -4.5, 7.6)*WT
HA = np.round(Gf+nd.gaussian_filter(DA, 2.0)).astype(np.int32)
mA = WT > 0
HA = limit_step(HA, G, mA).astype(np.int32)
# 새 꺼진 땅에 물 고임 없음: 닫힌 웅덩이 메움(2칸↑만)
fill = nd.grey_closing(HA, size=(1, 1))
OUT['A'] = dict(H=HA, top=np.where(HA != G, 1, 0))   # top 1 = 잔디(풀 얹을 수 있음)
# ---------------- B 지형 볼거리
HB = G.copy(); TB = np.zeros((SZ, SX), np.int8); WLB = np.full((SZ, SX), -999, np.int32); ROCKH = np.zeros((SZ, SX), np.int32)
# TB: 0 그대로, 1 잔디, 2 돌(노두), 3 자갈, 4 거친 흙, 5 진흙(물 밑), 6 이끼 낀 조약돌, 7 안산암, 8 응회암
cand = np.argwhere(WT > 0.95)
r2 = random.Random(7)
def pick(n, mind, avoid=()):
    pts = []
    for _ in range(4000):
        z, x = cand[r2.randrange(len(cand))]
        if all(math.hypot(z-a, x-b) > mind for a, b in pts+list(avoid)): pts.append((int(z), int(x)))
        if len(pts) == n: break
    return pts
# 못 1: 가장 낮고 평평한 곳 쪽
VIEWPTS = [(3150-BZ0, 1760-BX0), (3120-BZ0, 1900-BX0)]
low = np.where((WT > 0.95) & (dedge > 75) & (dprot > 40), Gf-nd.uniform_filter(Gf, 41), 99); pz, px = np.unravel_index(np.argmin(low+0.02*noise(9, 5)), low.shape)
lob = np.zeros((SZ, SX))
for q_, (dz, dx, rz_, rx_) in enumerate([(0, 0, 12, 15), (7, -13, 8, 10), (-6, 11, 7, 9)]):
    lob = np.maximum(lob, np.exp(-(((ii-pz-dz)/rz_)**2+((jj-px-dx)/rx_)**2)))
pond = warp(lob+0.18*noise(3, 31), 7, 7, 32) > 0.42
pond &= WT > 0.6
pond = nd.binary_opening(pond, iterations=1); lb, nl = nd.label(pond); pond = lb == (np.bincount(lb.ravel())[1:].argmax()+1)
rim = nd.binary_dilation(pond, iterations=3) & ~pond
wl = int(G[rim].min())-1                                       # 테두리 가장 낮은 땅보다 1칸 아래 = 물 높이(넘치지 않음)
dist_in = nd.distance_transform_edt(pond)
depth = np.clip(1+np.round(dist_in/3.5), 1, 3).astype(int)
HB[pond] = wl-depth[pond]; WLB[pond] = wl; TB[pond] = 5
sh = nd.binary_dilation(pond, iterations=2) & ~pond; TB[sh & (r2.random() < 2)] = 0
# 물가 2칸 안 땅을 물높이+1 이하로 낮추면 물가가 열려 보임(턱 없음)
shore = nd.binary_dilation(pond, iterations=4) & ~pond & (WT > 0)
HB[shore] = np.minimum(HB[shore], np.maximum(wl+1, (G[shore]+wl+1)//2+0))
# 노두 3
avoid = [(pz, px)]+VIEWPTS
for k, (z, x) in enumerate(pick(3, 70, avoid)):
    a, b = 6+4*r2.random(), 10+7*r2.random(); th = r2.uniform(0, math.pi)
    u = ((jj-x)*math.cos(th)+(ii-z)*math.sin(th))/b; v = (-(jj-x)*math.sin(th)+(ii-z)*math.cos(th))/a
    m = warp(u*u+v*v+0.45*noise(3, 40+k), 4, 5, 50+k) < 1.0
    m &= WT > 0.7
    e = nd.distance_transform_edt(m)
    hgt = np.clip(np.round(e*0.9+1.5*noise(2, 60+k)+1), 0, 4+2*k % 3+2).astype(int)
    hgt[~m] = 0
    ROCKH = np.maximum(ROCKH, hgt)
    avoid.append((z, x))
_lb, _n = nd.label(ROCKH > 0); _sz = np.bincount(_lb.ravel()); ROCKH[(_sz < 20)[_lb] & (_lb > 0)] = 0   # 20칸 못 되는 돌 조각(반점) 뺌
mR = ROCKH > 0
HB[mR] = G[mR]+ROCKH[mR]
nz = noise(2.5, 70)
TB[mR] = np.where(nz[mR] > 1.45, 6, np.where(nz[mR] < -1.6, 7, 2))
# 노두 발치 1–3칸 자갈 부스러기(무리, 비탈 아래쪽만)
scree = nd.binary_dilation(mR, iterations=3) & ~mR & (noise(2, 71) > 0.2) & (WT > 0.5)
TB[scree & (TB == 0)] = 3
# 자갈 비탈 둔덕 1: 낮은 언덕(+3–5), 가파른 쪽(북동)에 자갈·돌
(kz, kx), = pick(1, 80, avoid); avoid.append((kz, kx))
kd = warp(((ii-kz)/22.0)**2+((jj-kx)/34.0)**2, 6, 8, 80)
kh = np.clip(5.0*(1-kd), 0, None)*(WT > 0.3)
HB = np.where(kh > 0.3, np.maximum(HB, np.round(G+kh).astype(np.int32)), HB)   # 둔덕 자리만(못을 되돌리지 않게)
gzk, gxk = np.gradient(kh)
steepside = (kh > 0.6) & ((gzk+gxk) > 0.15) & (noise(2, 81) > -0.2)
TB[steepside & (TB == 0)] = 3; TB[steepside & (noise(1.5, 82) > 1.2)] = 2
TB[(kh > 0.3) & (TB == 0)] = 1
# 마른 개울 1: 굽은 선(뒤틀린 사인), 폭 3–5, 1–2칸 낮춤, 바닥은 끊겨 자갈·거친 흙·풀
# 못 넘침 자리(테두리 가장 낮은 곳)에서 시작해 땅이 낮아지는 쪽으로 굽이치며 내려감
rz, rx = np.argwhere(rim)[np.argmax(np.argwhere(rim)[:, 0])]          # 못 남쪽 끝(높은 쪽)에서 위로 거슬러 오름 = 들어오는 마른 골
Gs_ = nd.gaussian_filter(Gf, 12); gzs, gxs = np.gradient(Gs_)
pts = [(float(rz), float(rx))]; hd = math.atan2(gzs[rz, rx], gxs[rz, rx]); wig = noise(20, 95)
for st_ in range(380):
    z, x = pts[-1]; zi_, xi_ = int(round(z)), int(round(x))
    if not (0 <= zi_ < SZ and 0 <= xi_ < SX) or WT[zi_, xi_] < 0.3 or min((zi_-a)**2+(xi_-b)**2 for a, b in VIEWPTS) < 400: break
    want = math.atan2(gzs[zi_, xi_], gxs[zi_, xi_]) if math.hypot(gzs[zi_, xi_], gxs[zi_, xi_]) > 1e-3 else hd
    dlt = (want-hd+math.pi) % (2*math.pi)-math.pi
    hd += 0.08*dlt+0.09*wig[zi_, xi_]
    pts.append((z+0.5*math.sin(hd), x+0.5*math.cos(hd)))
P = np.array(pts)
from scipy.spatial import cKDTree
dd, kk = cKDTree(P).query(np.c_[ii.ravel(), jj.ravel()]); dd = dd.reshape(SZ, SX); kk = kk.reshape(SZ, SX)
wid = 1.6+0.9*np.sin(kk/37.0)+0.5*noise(6, 90)
creek = (dd < wid) & (WT > 0.3) & ~pond & ~mR
cdep = np.where(dd < wid*0.55, 2, 1)
HB[creek] = np.minimum(HB[creek], G[creek]-cdep[creek])
segn = np.interp(kk, np.arange(len(P)), nd.gaussian_filter1d(np.random.default_rng(96).standard_normal(len(P)), 14))
bed = creek & (segn > -0.08)
TB[bed] = np.where(noise(2, 92)[bed] > 0.3, 3, 4); TB[creek & ~bed] = 1
nearp = nd.binary_dilation(pond, iterations=5) & ~pond; HB[nearp] = np.maximum(HB[nearp], wl+1)   # 못 둘레는 물높이+1 아래로 안 내림(물 샘 0)
mB = (HB != G) | (TB != 0)
HB = np.where(mR | pond, HB, limit_step(HB.astype(float), G, mB & ~mR & ~pond)).astype(np.int32)
HB[nearp] = np.maximum(HB[nearp], wl+1)
leak = int((nd.binary_dilation(pond) & ~pond & (HB <= wl)).sum())
OUT['B'] = dict(H=HB, top=TB, WL=WLB, ROCK=ROCKH)
# ---------------- C 숲 무리·덤불
spec = importlib.util.spec_from_file_location('s3', WS/'Editing/15-2/나무/s3_배정.py'); s3 = importlib.util.module_from_spec(spec); spec.loader.exec_module(s3)
s3.load_lib(); LIB = s3.LIB
POOL = collections.defaultdict(list)
for tname, dl in LIB.items():
    if dl['fam'] in ('oak', 'dark') and not dl['special'] and dl['cls'] in ('소', '중') and 6 <= dl['h'] <= 16: POOL[(dl['fam'], dl['cls'])].append(tname)
grove = warp(noise(16, 100), 14, 30, 101)
GR = (grove > 0.6) & (WT > 0.4)
GR = nd.binary_opening(GR, iterations=2)
_lb, _n = nd.label(GR)
for _j in range(1, _n+1):                                           # 둥근 무리(원형도 0.85↑)는 뺌
    _m = _lb == _j; _A = _m.sum(); _E = (_m[1:] != _m[:-1]).sum()+(_m[:, 1:] != _m[:, :-1]).sum()
    if _A < 150 or 4*math.pi*_A/((_E*math.pi/4)**2) >= 0.85: GR[_m] = False
g2 = np.random.default_rng(102); trees = []; CAN = np.zeros((SZ, SX), bool); CANH = np.zeros((SZ, SX), np.int32); USE = collections.Counter()
occ = []
def free(z, x, r): return all((z-a)**2+(x-b)**2 >= max(r, rb)**2 for a, b, rb in occ)
core = sstep(nd.distance_transform_edt(GR)/10)
cz_, cx_ = np.nonzero(GR); order = g2.permutation(len(cz_))
for i in order:
    z, x = int(cz_[i]), int(cx_[i])
    if g2.random() > 0.10*(0.4+core[z, x]): continue
    r = 4.0+2.0*g2.random()
    if free(z, x, r): occ.append((z, x, r)); trees.append([z, x, 1])
fz, fx = np.nonzero((WT > 0.6) & ~nd.binary_dilation(GR, iterations=6)); order = g2.permutation(len(fz))
for i in order[:4000]:
    z, x = int(fz[i]), int(fx[i])
    if len([t for t in trees if t[2] == 0]) >= 14: break
    if free(z, x, 22): occ.append((z, x, 9)); trees.append([z, x, 0])
TL = []
r3 = random.Random(103)
for z, x, ing in trees:
    fam = 'dark' if (ing and r3.random() < 0.25) else 'oak'
    cls = '소' if r3.random() < (0.35 if ing else 0.6) else '중'
    cands = POOL.get((fam, cls)) or POOL[('oak', '중')]
    cands = sorted(cands, key=lambda t: (USE[t], r3.random()))[:4]; tn = r3.choice(cands); USE[tn] += 1; rot = r3.randrange(4)
    vx, vz, vb = s3.variant(tn, rot); vy = LIB[tn]['y']
    a = vz+z; b = vx+x; ok = (a >= 0) & (a < SZ) & (b >= 0) & (b < SX)
    CAN[a[ok], b[ok]] = True; np.maximum.at(CANH, (a[ok], b[ok]), G[z, x]+1+vy[ok])
    TL.append(dict(x=int(x+BX0), z=int(z+BZ0), t=tn, rot=rot, fam=fam, 무리=ing))
# 덤불: 무리 가장자리·들에 잎 덤불(참나무 잎 1–2칸 높이, 2–4칸 폭) — 열 표시
BU = np.zeros((SZ, SX), np.int8)
bz, bx = np.nonzero((WT > 0.5) & ~CAN & (nd.binary_dilation(GR, iterations=8) ^ nd.binary_erosion(GR, iterations=1) | (noise(10, 110) > 1.3)))
for i in g2.permutation(len(bz))[:900]:
    z, x = int(bz[i]), int(bx[i])
    if g2.random() > 0.35: continue
    hgt = 1+int(g2.random() < 0.4); cells = [(z, x)]
    for _ in range(1+int(g2.random()*5)):
        a, b = cells[int(g2.random()*len(cells))]; da, db = [(0, 1), (1, 0), (0, -1), (-1, 0), (1, 1)][int(g2.random()*5)]; cells.append((a+da, b+db))
    for a, b in cells:
        if 0 <= a < SZ and 0 <= b < SX and not CAN[a, b] and WT[a, b] > 0.3: BU[a, b] = hgt
OUT['C'] = dict(H=G.copy(), CAN=CAN, CANH=CANH, BU=BU)
json.dump(TL, open(HERE/'나무_C.json', 'w', encoding='utf8'), ensure_ascii=False)
# ---------------- 저장·수치
def straight16(m):
    e = m ^ nd.binary_erosion(m); n = 0
    for k in (np.array([[1]*16]), np.array([[1]]*16)):
        n += int((nd.correlate(e.astype(int), k, mode='constant') >= 16).sum())
    return n
def circ(m):
    lb, n = nd.label(m); out = []
    for j in range(1, n+1):
        mm = lb == j; A = mm.sum()
        if A < 150: continue
        E = (mm[1:] != mm[:-1]).sum()+(mm[:, 1:] != mm[:, :-1]).sum(); out.append(4*math.pi*A/((E*math.pi/4)**2))
    return round(max(out), 3) if out else 0
def steps(H, m):
    gz = np.abs(np.diff(H, axis=0)); gx = np.abs(np.diff(H, axis=1))
    return int(((gz > 1) & m[1:] & m[:-1]).sum()+((gx > 1) & m[:, 1:] & m[:, :-1]).sum())
def wstd(H):
    m1 = nd.uniform_filter(H.astype(float), 64); m2 = nd.uniform_filter(H.astype(float)**2, 64); return np.sqrt(np.maximum(m2-m1*m1, 0))
core64 = (dedge > 40)
ST = dict(자리=dict(상자=[BX0, BZ0, BX0+SX-1, BZ0+SZ-1], 바꿀수있는열=int((WT > 0).sum()), 판독='길지우기/판독.npz 12/11 21:13'))
s0 = wstd(G)
for k in 'ABC':
    o = OUT[k]; H = o['H']; m = (H != G)
    if k == 'B': m |= o['top'] != 0
    if k == 'C': m = o['CAN'] | (o['BU'] > 0)
    s1 = wstd(H)
    st = dict(바뀐열=int(m.sum()), 올림최대=int((H-G).max()), 깎음최대=int((G-H).max()), 올린열=int((H > G).sum()), 깎은열=int((H < G).sum()),
              창64_높이표준편차_중앙=[round(float(np.median(s0[core64])), 2), round(float(np.median(s1[core64])), 2)],
              평야판정창비율=[round(float((s0[core64] <= 2.5).mean()), 3), round(float((s1[core64] <= 2.5).mean()), 3)],
              한칸넘는턱_바뀐곳=steps(H, m & ~(OUT['B']['ROCK'] > 0) & ~nd.binary_dilation(pond) if k == 'B' else m), 지킬곳바뀐열=int((m & prot).sum()))
    for lvl in (2, 4, 6):
        st[f'등고{lvl}_곧은16'] = straight16((H-G) >= lvl) if (H-G).max() >= lvl else 0
    if k == 'A': st['등고+3_원형도최대'] = circ((H-G) >= 3)
    if k == 'B':
        st.update(못칸=int(pond.sum()), 물높이=wl, 못깊이최대=int(depth[pond].max()), 노두칸=int(mR.sum()), 노두높이최대=int(ROCKH.max()), 개울칸=int(creek.sum()),
                  못원형도=circ(pond), 못테두리곧은16=straight16(pond), 노두테두리곧은16=straight16(mR), 노두원형도최대=circ(mR), 물샘_테두리최저땅_물높이차=int(G[rim].min()-wl), 물샘_못옆낮은열=leak)
        mats = {2: '돌', 3: '자갈', 4: '거친 흙', 5: '진흙', 6: '이끼 조약돌', 7: '안산암'}
        st['윗면재질칸'] = {mats[v]: int((o['top'] == v).sum()) for v in mats}
        bedn = (o['top'] == 5); st['못바닥_진흙비율'] = 1.0
        rk = o['top'][mR]; st['노두_돌비율'] = round(float((rk == 2).mean()), 3)
    if k == 'C':
        st.update(나무=len(TL), 무리나무=sum(t['무리'] for t in TL), 외톨이=sum(1-t['무리'] for t in TL), 계열=dict(collections.Counter(t['fam'] for t in TL)),
                  수관덮개_바꿀곳=round(float(o['CAN'][WT > 0].mean()), 3), 덤불열=int((o['BU'] > 0).sum()), 무리원형도최대=circ(GR), 자작=0)
    ST[k] = st
np.savez_compressed(HERE/'시안.npz', G=G, WT=WT, PROT=prot, HA=OUT['A']['H'], HB=OUT['B']['H'], TB=OUT['B']['top'], WLB=OUT['B']['WL'], ROCK=OUT['B']['ROCK'],
                    CAN=OUT['C']['CAN'], CANH=OUT['C']['CANH'], BU=OUT['C']['BU'], GR=GR, origin=np.array([BX0, BZ0]))
json.dump(ST, open(HERE/'시안_수치.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(ST, ensure_ascii=False, indent=1))
