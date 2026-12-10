"""3판 가지 능선 독립 검토 1: 설계.npz·판독.npz·디버그_줄.json만 읽어 직접 잰다(세계 읽기·쓰기 0)."""
import json, collections, shutil
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); E = WS/'Editing/15-2/지형2/가지'; OUT = E/'검토'
# 같은 판을 보도록 사본을 떠 둠(설계 스크립트가 다시 돌면 덮일 수 있음)
for f in ('설계.npz', '판독.npz', '디버그_줄.json', '디버그.npz'):
    if not (OUT/('사본_'+f)).exists(): shutil.copy2(E/f, OUT/('사본_'+f))
s = np.load(OUT/'사본_설계.npz'); d = np.load(OUT/'사본_판독.npz'); dbg = np.load(OUT/'사본_디버그.npz')
lines = json.load(open(OUT/'사본_디버그_줄.json'))
BX0, BZ0 = map(int, s['origin']); G = s['G'].astype(int); NEW = s['NEW'].astype(int); PROT = s['PROT']
WAT, WTOP, ART, TREE, TOPN, names = d['WAT'], d['WTOP'], d['ART'], d['TREE'], d['TOPN'], d['names']
SZ, SX = G.shape; ZZ, XX = np.mgrid[BZ0:BZ0+SZ, BX0:BX0+SX]; CX, CZ = 960, 2880
R = np.hypot(XX-CX, ZZ-CZ); TH = np.degrees(np.arctan2(ZZ-CZ, XX-CX)) % 360
D = NEW-G; CHG = D != 0; edt = lambda m: nd.distance_transform_edt(~m)
res = {}
# 가지별 영역: 바뀐 칸을 8연결로 묶고 각 덩어리를 가장 가까운 등줄기에 붙임
lab, nl = nd.label(CHG, np.ones((3, 3), bool))
szs = nd.sum(np.ones(G.shape), lab, range(1, nl+1))
SP = {}
for ln in lines:
    a0 = ln['a0']; m = np.zeros(G.shape, bool)
    for b in ln['b']:
        for (px, pz, hh) in b:
            zi, xi = int(round(pz))-BZ0, int(round(px))-BX0
            if 0 <= zi < SZ and 0 <= xi < SX: m[zi, xi] = True
    SP[a0] = m
spd = {a: edt(m) for a, m in SP.items()}
stack = np.stack([spd[a] for a in SP]); near_sp = np.array(list(SP))[np.argmin(stack, 0)]
OWN = {a: CHG & (near_sp == a) for a in SP}
res['0_가지별_바뀐열'] = {str(a): int(OWN[a].sum()) for a in SP}
res['0_덩어리'] = dict(수=int(nl), 크기=sorted(map(int, szs), reverse=True)[:10])
# ---------------------------------------------------------------- 1a 곧은 턱(3칸↑ 턱이 가로·세로·대각 16칸 곧게)
def straight(H, m, th=3, L=16):
    step = np.zeros(H.shape, bool)
    for ax in (0, 1):
        dd = np.abs(np.diff(H, axis=ax)) >= th
        if ax == 0: step[1:] |= dd; step[:-1] |= dd
        else: step[:, 1:] |= dd; step[:, :-1] |= dd
    step &= m; tot = np.zeros(H.shape, bool)
    for k in (np.ones((1, L)), np.ones((L, 1)), np.eye(L), np.fliplr(np.eye(L))):
        c = nd.convolve(step.astype(int), k.astype(int), mode='constant') >= L
        tot |= nd.binary_dilation(c, k.astype(bool)) & step
    return tot
zone = nd.binary_dilation(CHG, np.ones((9, 9), bool))
t0 = straight(G, zone); t1 = straight(NEW, zone); new_t = t1 & ~t0
res['1a_곧은턱3칸16칸'] = dict(전=int(t0.sum()), 후=int(t1.sum()), 새로생김=int(new_t.sum()),
                            가지별_새로생김={str(a): int((new_t & nd.binary_dilation(OWN[a], np.ones((9, 9), bool))).sum()) for a in SP})
lb, k = nd.label(new_t, np.ones((3, 3), bool))
if k:
    sz = nd.sum(np.ones(G.shape), lb, range(1, k+1)); top = np.argsort(sz)[::-1][:8]
    cm = nd.center_of_mass(np.ones(G.shape), lb, [int(i)+1 for i in top])
    res['1a_새곧은턱_큰덩어리'] = [dict(칸=int(sz[i]), x=int(BX0+c[1]), z=int(BZ0+c[0]), 새Y=int(NEW[int(c[0]), int(c[1])])) for i, c in zip(top, cm)]
# 2칸 기준도(앞 검토와 같은 잣대)
t0b = straight(G, zone, 2); t1b = straight(NEW, zone, 2)
res['1a_곧은턱2칸16칸_참고'] = dict(전=int(t0b.sum()), 후=int(t1b.sum()), 새로생김=int((t1b & ~t0b).sum()))
# ---------------------------------------------------------------- 1b 바뀐 곳 테두리(변화 0/1 경계)의 곧은 선: 임의 방향
def contour_pts(mask):
    """테두리 칸을 이웃 따라 이은 점 목록들(간단한 무어 이웃 추적)."""
    m = np.pad(mask, 1); b = m & ~nd.binary_erosion(m, np.ones((3, 3), bool))
    seen = np.zeros_like(b); out = []
    nb = [(-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1)]
    for z0, x0 in zip(*np.nonzero(b)):
        if seen[z0, x0]: continue
        path = [(z0, x0)]; seen[z0, x0] = True; cz, cx = z0, x0
        while True:
            for dz, dx in nb:
                nz, nx = cz+dz, cx+dx
                if b[nz, nx] and not seen[nz, nx]:
                    seen[nz, nx] = True; path.append((nz, nx)); cz, cx = nz, nx; break
            else: break
        if len(path) >= 20: out.append(np.array(path)-1)
    return out
def straight_runs(paths, W=20, tol=0.75):
    hits = []
    for p in paths:
        p = p.astype(float)
        for i in range(0, len(p)-W, 4):
            a, b = p[i], p[i+W]; v = b-a; L = np.hypot(*v)
            if L < 16: continue
            q = p[i:i+W+1]-a; dist = np.abs(q[:, 0]*v[1]-q[:, 1]*v[0])/L
            if dist.max() <= tol: hits.append((int(BX0+(a[1]+b[1])/2), int(BZ0+(a[0]+b[0])/2), round(float(L), 1), round(float(np.degrees(np.arctan2(v[0], v[1])) % 180), 0)))
    return hits
DS = nd.gaussian_filter(D.astype(float), 0)
res['1b_테두리곧은선'] = {}
for lvl in (1, 3, 10):
    hits = straight_runs(contour_pts(D >= lvl))
    # 같은 자리 겹친 창은 하나로(8칸 안)
    uniq = []
    for h in hits:
        if all(abs(h[0]-u[0]) + abs(h[1]-u[1]) > 12 for u in uniq): uniq.append(h)
    res['1b_테두리곧은선'][f'바뀐양≥{lvl}'] = dict(곧은창수=len(hits), 자리수=len(uniq), 자리=uniq[:12])
# ---------------------------------------------------------------- 1c 가로 단면: 식빵·평행벽·폭 변화, 1d 골짜기 간격
def sample(H, x, z):
    xi = np.clip(np.round(x).astype(int)-BX0, 0, SX-1); zi = np.clip(np.round(z).astype(int)-BZ0, 0, SZ-1); return H[zi, xi]
xsec = {}; prof = {}; widths = {}
for ln in lines:
    a0 = ln['a0']; sp = np.array(ln['b'][0]); n = len(sp)
    xsec[a0] = []; ws = []
    for q in (0.2, 0.35, 0.5, 0.65, 0.8):
        i = int(n*q); i0, i1 = max(i-3, 0), min(i+3, n-1)
        tx, tz = sp[i1, 0]-sp[i0, 0], sp[i1, 1]-sp[i0, 1]; L = np.hypot(tx, tz); tx, tz = tx/L, tz/L
        nxv, nzv = -tz, tx; off = np.arange(-90, 91)
        xs, zs = sp[i, 0]+off*nxv, sp[i, 1]+off*nzv
        hn, hg = sample(NEW, xs, zs), sample(G, xs, zs); dd = hn-hg
        top = dd.max()
        if top < 3: xsec[a0].append(dict(q=q, 높이=int(top))); continue
        ic = int(np.argmax(dd))
        def width(fr):
            m = dd >= top*fr; l = ic; r = ic
            while l > 0 and m[l-1]: l -= 1
            while r < len(m)-1 and m[r+1]: r += 1
            return l, r
        l90, r90 = width(0.9); l50, r50 = width(0.5); l10, r10 = width(0.1)
        # 옆 비탈 기울기: 50%→10% 구간 평균, 좌우 따로 / 가장 가파른 4칸
        sl_l = (dd[l50]-dd[l10])/max(l50-l10, 1); sl_r = (dd[r50]-dd[r10])/max(r10-r50, 1)
        dmax = np.abs(np.diff(hn[l10:r10+1])).max() if r10 > l10 else 0
        # 비탈 곧음: 각 옆면 10–90% 구간을 직선에 맞춘 잔차(작으면 판판한 경사판)
        def lin(a, b):
            seg = dd[a:b+1]
            if len(seg) < 4: return None
            t = np.arange(len(seg)); c = np.polyfit(t, seg, 1); return round(float(np.abs(seg-np.polyval(c, t)).mean()), 2)
        xsec[a0].append(dict(q=q, 자리=[int(sp[i, 0]), int(sp[i, 1])], 올림최대=int(top), 폭10=int(r10-l10), 폭50=int(r50-l50), 폭90=int(r90-l90),
                             윗판비=round((r90-l90)/max(r10-l10, 1), 2), 좌기울기=round(float(sl_l), 2), 우기울기=round(float(sl_r), 2),
                             좌우비대칭=round(float(max(sl_l, sl_r)/max(min(sl_l, sl_r), 0.05)), 2), 이웃최대차=int(dmax),
                             좌비탈직선잔차=lin(l10, l90), 우비탈직선잔차=lin(r90, r10)))
        ws.append(r50-l50)
    widths[a0] = ws
    # 세로 단면: 등줄기를 따라 + 안쪽(마루 쪽)으로 60칸 더
    t = np.radians(a0); back = np.array([[sp[0, 0]-k*np.cos(t), sp[0, 1]-k*np.sin(t)] for k in range(60, 0, -2)])
    path = np.r_[back, sp[:, :2]]
    hn, hg = sample(NEW, path[:, 0], path[:, 1]), sample(G, path[:, 0], path[:, 1])
    up = np.diff(hn)            # 바깥으로 가며 오르면 +
    # 등줄기 끝 너머 40칸(땅에 닿는가)
    v = sp[-1, :2]-sp[-6, :2]; v = v/np.hypot(*v); ext = np.array([sp[-1, :2]+v*k for k in range(2, 42, 2)])
    he, ge = sample(NEW, ext[:, 0], ext[:, 1]), sample(G, ext[:, 0], ext[:, 1])
    prof[a0] = dict(시작Y_마루쪽60=int(hn[0]), 등줄기시작Y=int(hn[30]), 끝Y=int(hn[-1]), 끝_원래Y=int(hg[-1]), 끝올림=int(hn[-1]-hg[-1]),
                    끝너머40_최대올림=int((he-ge).max()), 바깥으로오르는곳_2칸이상=int((up >= 2).sum()), 바깥으로오르는곳_최대=int(up.max()),
                    세로최대이웃차=int(np.abs(up).max()), 경로점=len(path),
                    세로단면_10점=[int(v) for v in hn[::max(len(hn)//10, 1)]], 원래_10점=[int(v) for v in hg[::max(len(hg)//10, 1)]])
res['1c_가로단면'] = {str(a): v for a, v in xsec.items()}
res['1c_폭50_변동'] = {str(a): dict(폭=w, 변동계수=round(float(np.std(w)/max(np.mean(w), 1)), 2)) for a, w in widths.items() if len(w) > 1}
res['2_세로단면'] = {str(a): v for a, v in prof.items()}
# 1d 골짜기: 디버그 T(텐트)와 S(깎은 뒤) 차이 ≥1.5 = 물길. 가지별 물길 줄 수·깊이·간격
T_, S_ = dbg['T'], dbg['S']; cut = (T_-S_) >= 1.5
lbv, kv = nd.label(cut & CHG, np.ones((3, 3), bool))
vs = nd.sum(np.ones(G.shape), lbv, range(1, kv+1)); dep = nd.maximum(T_-S_, lbv, range(1, kv+1))
big = [i+1 for i in range(kv) if vs[i] >= 30]
cmv = nd.center_of_mass(np.ones(G.shape), lbv, big)
gv = collections.defaultdict(list)
for i, c in zip(big, cmv):
    a = near_sp[int(c[0]), int(c[1])]; gv[int(a)].append((int(BX0+c[1]), int(BZ0+c[0]), int(vs[i-1]), round(float(dep[i-1]), 1)))
def spacing(pts):
    if len(pts) < 3: return None
    P = np.array([p[:2] for p in pts], float); dm = np.hypot(*(P[:, None]-P[None]).transpose(2, 0, 1)); np.fill_diagonal(dm, 1e9); nn = dm.min(1)
    return dict(최근접평균=round(float(nn.mean()), 1), 변동계수=round(float(nn.std()/nn.mean()), 2))
res['1d_물길'] = {str(a): dict(줄수=len(v), 최대깊이=max(p[3] for p in v) if v else 0, 간격=spacing(v), 자리=v[:8]) for a, v in sorted(gv.items())}
res['1d_물길_전체'] = dict(깎인칸_1점5이상=int((cut & CHG).sum()), 최대깎임=round(float((T_-S_)[CHG].max()), 1))
# 1e 외딴 혹·뾰족 봉우리: 바뀐 곳 안의 국소 최고(9×9)로 둘레 9칸 고리 평균보다 4칸↑ 높은 곳
mx = nd.maximum_filter(NEW, 9) == NEW
ring = np.ones((19, 19)); ring[5:14, 5:14] = 0; ring /= ring.sum()
rm = nd.convolve(NEW.astype(float), ring, mode='nearest')
pk = mx & CHG & ((NEW-rm) >= 4)
pk0 = (nd.maximum_filter(G, 9) == G) & CHG & ((G-nd.convolve(G.astype(float), ring, mode='nearest')) >= 4)
lbp, kp = nd.label(pk); cp = nd.center_of_mass(pk, lbp, range(1, kp+1))
res['1e_뾰족혹'] = dict(후=int(kp), 전_같은자리=int(nd.label(pk0)[1]),
                      자리=[dict(x=int(BX0+c[1]), z=int(BZ0+c[0]), Y=int(NEW[int(c[0]), int(c[1])]), 둘레보다=round(float(NEW[int(c[0]), int(c[1])]-rm[int(c[0]), int(c[1])]), 1),
                               올림=int(D[int(c[0]), int(c[1])]), 등줄기까지=round(float(min(spd[a][int(c[0]), int(c[1])] for a in SP)), 1)) for c in cp][:20])
# 1f 홈·웅덩이: 채워 메운 높이 - 지면(닫힌 오목) ≥2 칸, 전후 비교(바뀐 곳 + 8칸)
def pits(H):
    Hf = H.astype(float); seed = Hf.copy(); seed[1:-1, 1:-1] = Hf.max()
    from scipy.ndimage import grey_erosion
    # 형태 재구성(침식) 반복
    prev = None; cur = seed
    for _ in range(400):
        cur = np.maximum(grey_erosion(cur, size=(3, 3)), Hf)
        if prev is not None and np.array_equal(cur, prev): break
        prev = cur
    return cur-Hf
win = nd.find_objects(nd.binary_dilation(CHG, np.ones((61, 61), bool)).astype(int))[0]
p0 = pits(G[win]); p1 = pits(NEW[win]); z8 = nd.binary_dilation(CHG, np.ones((17, 17), bool))[win]
newpit = (p1 >= 2) & z8 & ~((p0 >= 2))
lbq, kq = nd.label(newpit, np.ones((3, 3), bool)); qs = nd.sum(np.ones(newpit.shape), lbq, range(1, kq+1)); qd = nd.maximum(p1, lbq, range(1, kq+1))
cq = nd.center_of_mass(np.ones(newpit.shape), lbq, range(1, kq+1))
res['1f_새웅덩이홈'] = dict(칸=int(newpit.sum()), 덩어리=int(kq), 전_2이상칸=int(((p0 >= 2) & z8).sum()), 후_2이상칸=int(((p1 >= 2) & z8).sum()),
                         큰것=sorted([dict(x=int(BX0+win[1].start+c[1]), z=int(BZ0+win[0].start+c[0]), 칸=int(q), 깊이=round(float(dd), 1))
                                    for c, q, dd in zip(cq, qs, qd)], key=lambda t: -t['칸'])[:10])
# 절벽과 만나는 곳: 등줄기 시작 ±40칸 안, 가지 옆면과 원래 절벽 사이 골(가로로 보면 V)
# ---------------------------------------------------------------- 1g 원·부채꼴: 가지별 바뀐 영역 원형도·볼록도
def shape_stats(m):
    a = m.sum(); per = (m & ~nd.binary_erosion(m)).sum()
    z, x = np.nonzero(m); P = np.c_[x, z].astype(float)
    from scipy.spatial import ConvexHull
    h = ConvexHull(P); return dict(넓이=int(a), 원형도=round(float(4*np.pi*a/per**2), 3), 볼록도=round(float(a/h.volume), 2))
res['1g_가지모양'] = {str(a): shape_stats(OWN[a]) for a in SP if OWN[a].sum() > 50}
# ---------------------------------------------------------------- 3 지킬 곳·물·건물·폭포·길
res['3_지킬곳'] = dict(PROT바뀐열=int((CHG & PROT).sum()), 물바뀐열=int((CHG & WAT).sum()), 인공바뀐열=int((CHG & ART).sum()),
                     물까지최소=round(float(edt(WAT)[CHG].min()), 1), 인공까지최소=round(float(edt(ART)[CHG].min()), 1))
leak4 = leak8 = 0
for dz_ in (-1, 0, 1):
    for dx_ in (-1, 0, 1):
        if dz_ == dx_ == 0: continue
        wl = np.roll(np.roll(np.where(WAT, WTOP, -999), dz_, 0), dx_, 1)
        kk = int((~WAT & (wl > -999) & (NEW < wl) & (G >= wl)).sum()); leak8 += kk; leak4 += kk if (dz_ == 0 or dx_ == 0) else 0
res['3_물샘'] = dict(네방향=leak4, 여덟방향=leak8, 깎인칸=int((D < 0).sum()))
# 물이 바뀐 칸 쪽으로 흘러들 자리: 물 옆 30칸 안 바뀐 칸이 새로 막는 물길(물보다 낮던 칸이 물보다 높아짐)
FALLS = (XX >= 1271) & (XX <= 1350) & (ZZ >= 2791) & (ZZ <= 2854)
res['3_폭포'] = dict(바뀐열=int((CHG & FALLS).sum()), 바뀐칸까지_최소=round(float(edt(FALLS)[CHG].min()), 1))
ROAD = np.load(WS/'Editing/15-2/길지도.npz')['SRC'][BZ0:BZ0+SZ, BX0:BX0+SX] > 0
dR = edt(ROAD)
def nbmax(H):
    a = np.zeros(H.shape, int)
    for ax in (0, 1):
        dd = np.abs(np.diff(H, axis=ax))
        if ax == 0: a[1:] = np.maximum(a[1:], dd); a[:-1] = np.maximum(a[:-1], dd)
        else: a[:, 1:] = np.maximum(a[:, 1:], dd); a[:, :-1] = np.maximum(a[:, :-1], dd)
    return a
nb0, nb1 = nbmax(G), nbmax(NEW)
res['3_길'] = dict(바뀐열=int((CHG & ROAD).sum()), 바뀐칸까지_최소=round(float(dR[CHG].min()), 1),
                  거리별_최대올림=[[r_, int(D[(dR > r_-5) & (dR <= r_)].max())] for r_ in (5, 10, 15, 20, 25, 30, 40)],
                  길30칸안_바뀐칸_이웃차3이상_전후=[int(((dR <= 30) & CHG & (nb0 >= 3)).sum()), int(((dR <= 30) & CHG & (nb1 >= 3)).sum())])
boxes = json.load(open(WS/'Editing/15-2/나무2/설치상자_지금.json', encoding='utf8')); bl = []
for b in boxes:
    x1, z1, x2, z2 = b['box'][:4]; xa, xb, za, zb = min(x1, x2), max(x1, x2), min(z1, z2), max(z1, z2)
    if xb < BX0 or xa >= BX0+SX or zb < BZ0 or za >= BZ0+SZ: continue
    m = (XX >= xa) & (XX <= xb) & (ZZ >= za) & (ZZ <= zb); dd = edt(m)
    if CHG.any():
        dm = float(dd[CHG].min())
        rg = (dd > 0) & (dd <= 20)
        bl.append(dict(이름=b.get('label', b.get('name')), 상자=[xa, za, xb, zb], 바뀐칸까지=round(dm, 1), 둘레20칸_최대올림=int(D[rg].max()) if rg.any() else 0,
                       둘레20칸_이웃차3이상_전후=[int((rg & (nb0 >= 3)).sum()), int((rg & (nb1 >= 3)).sum())]))
res['3_건물상자'] = sorted(bl, key=lambda t: t['바뀐칸까지'])[:8]
res['3_건물상자_수'] = len(bl)
# ---------------------------------------------------------------- 4 높이
zn = nd.binary_dilation(CHG, np.ones((3, 3), bool))
def nbr(H):
    a = np.abs(np.diff(H, axis=0))[(zn[1:] | zn[:-1])]; b = np.abs(np.diff(H, axis=1))[(zn[:, 1:] | zn[:, :-1])]
    v = np.r_[a, b]; c = collections.Counter(np.clip(v, 0, 10).tolist()); return {k: c[k] for k in range(11)}
res['4_높이'] = dict(새최고=int(NEW.max()), 바뀐칸새최고=int(NEW[CHG].max()), 올림최대=int(D.max()), 깎음최대=int(-D.min()), 이웃차_전=nbr(G), 이웃차_후=nbr(NEW))
# 얹기 규칙(중심차 steep: ≤2 풀, 3 풀/거친흙, ≥4 돌)과 같은 계산으로 윗면 재질 비율
steep = np.zeros(G.shape, int)
steep[1:-1, :] = np.abs(NEW[2:]-NEW[:-2]); st2 = np.zeros(G.shape, int); st2[:, 1:-1] = np.abs(NEW[:, 2:]-NEW[:, :-2]); steep = np.maximum(steep, st2)
res['4_윗면재질_바뀐칸'] = {'풀_중심차2이하': int((CHG & (steep <= 2)).sum()), '풀또는거친흙_3': int((CHG & (steep == 3)).sum()), '돌_4이상': int((CHG & (steep >= 4)).sum()),
                           '가지별_돌비율': {str(a): round(float((OWN[a] & (steep >= 4)).sum()/max(OWN[a].sum(), 1)), 3) for a in SP},
                           '가지별_올림20이상곳_돌비율': {str(a): round(float((OWN[a] & (D >= 20) & (steep >= 4)).sum()/max((OWN[a] & (D >= 20)).sum(), 1)), 3) for a in SP}}
# ---------------------------------------------------------------- 5 걸어 오르기: 가지 끝 땅에서 등줄기 시작(마루 탁자)까지 이웃차 ≤1로 가는 길
from collections import deque
def walk(a0):
    ln = [l for l in lines if l['a0'] == a0][0]; sp = np.array(ln['b'][0])
    x0w, x1w, z0w, z1w = ln['sl']; x0w, z0w = max(x0w, BX0), max(z0w, BZ0)
    H = NEW[z0w-BZ0:z1w-BZ0, x0w-BX0:x1w-BX0]; h, w = H.shape
    goal = (int(round(sp[0, 1]))-z0w, int(round(sp[0, 0]))-x0w); gY = H[goal]
    # 출발: 등줄기 끝에서 30칸 안 원래 땅(바뀌지 않은 칸)
    ez, ex = int(round(sp[-1, 1]))-z0w, int(round(sp[-1, 0]))-x0w
    C = CHG[z0w-BZ0:z1w-BZ0, x0w-BX0:x1w-BX0]
    zz, xx = np.mgrid[0:h, 0:w]; st = (~C) & (np.hypot(zz-ez, xx-ex) < 40)
    out = {}
    for lim in (1, 2):
        seen = np.zeros(H.shape, bool); q = deque(zip(*np.nonzero(st))); seen[st] = True
        while q:
            z, x = q.popleft()
            for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nz, nx = z+dz, x+dx
                if 0 <= nz < h and 0 <= nx < w and not seen[nz, nx] and abs(int(H[nz, nx])-int(H[z, x])) <= lim:
                    seen[nz, nx] = True; q.append((nz, nx))
        # 닿은 가장 높은 곳(바뀐 칸 안)
        hm = H[seen & C].max() if (seen & C).any() else None
        out[f'이웃차≤{lim}'] = dict(마루탁자닿음=bool(seen[goal]), 등줄기시작Y=int(gY), 닿은최고Y=int(hm) if hm is not None else None)
    return out
res['5_걸어오르기'] = {str(a): walk(a) for a in SP}
json.dump(res, open(OUT/'k1_재기.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
np.savez_compressed(OUT/'k1_표.npz', new_t=new_t, pk=pk, newpit_win=newpit, win=np.array([win[0].start, win[0].stop, win[1].start, win[1].stop]), near_sp=near_sp)
print(json.dumps(res, ensure_ascii=False, indent=1))
