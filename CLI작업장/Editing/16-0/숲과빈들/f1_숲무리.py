"""19-5 바람 고원 밑 숲 무리: 무리 모양과 밑동 자리(읽기만). → 무리.npz, 무리_수치.json, 그림 Preview/16-0/숲과빈들_고원밑숲_자리.png
구역(16-0 설계시안 19절 5번): 가(고원 사이 남쪽 골)·라(북쪽 고원 사이, 툰드라 가) = 고원 밑 그늘, 다 = 동쪽 해안 띠.
무리 = 벼랑 발치(가·라) 또는 바다에서 20–200칸 띠(다)에 굽은 노이즈를 곱해 문턱을 넘는 곳. 구역 상자 경계는 노이즈로 흐림.
밑동 = 무리 안 포아송 원판(간격 4.5–10, 가운데 촘촘·가장자리 성김) + 무리 둘레 30칸에 드문 외톨이 나무."""
import sys, json, math, collections
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\숲과빈들')
import c0_공통 as C
d = C.load('바람'); G = d['G'].astype(float); SZ, SX = G.shape; X0, Z0 = d['X0'], d['Z0']
ZZ, XX = np.mgrid[Z0:Z0+SZ, X0:X0+SX]
def sstep(t): t = np.clip(t, 0, 1); return t*t*(3-2*t)
def fbm(seed, scales, amps):
    g = np.random.default_rng(seed); o = np.zeros(G.shape)
    for s, a in zip(scales, amps):
        n = nd.gaussian_filter(g.standard_normal(G.shape), s); o += a*n/(n.std()+1e-9)
    return o/sum(amps)
PLAT = nd.binary_opening(G >= 175, iterations=3); lab, n = nd.label(PLAT); szs = nd.sum(PLAT, lab, range(1, n+1)); PLAT = np.isin(lab, 1+np.nonzero(szs > 20000)[0])
dP = nd.distance_transform_edt(~PLAT)
SEA = d['WAT'] & (d['WTOP'] <= 63); lab, n = nd.label(SEA); szs = nd.sum(SEA, lab, range(1, n+1)); SEA = np.isin(lab, 1+np.nonzero(szs > 20000)[0])
dS = nd.distance_transform_edt(~SEA)
GOODTOP = np.isin(d['TOPS'], ['grass_block', 'podzol', 'dirt', 'coarse_dirt', 'moss_block'])
sl3 = nd.maximum_filter(G, 3)-nd.minimum_filter(G, 3)
# 지킬 곳(2D, 밑동 자리 금지). 나무 한 그루 전체 발자국은 심을 때 다시 검사(f2)
BOX, nbox = C.box_mask(X0, Z0, SZ, SX, 8)
ABCD, cnt = C.abcd_mask(X0, Z0, SZ, SX); ABCD8 = nd.binary_dilation(ABCD, np.ones((17, 17), bool))
FALLR = (np.hypot(XX-C.M2[0], ZZ-C.M2[2]) < 40) | (np.hypot(XX-5630, ZZ-1838) < 45)      # 폭포 동굴 입구 ②, 기계 소재(멀리서 보이게)
FORB = (BOX | ABCD8 | FALLR | nd.binary_dilation(d['PATH'], np.ones((9, 9), bool)) | nd.binary_dilation(d['ART'], np.ones((9, 9), bool))
        | nd.binary_dilation(d['WAT'], np.ones((7, 7), bool)) | (G >= 140) | nd.binary_dilation(PLAT, np.ones((5, 5), bool)) | nd.binary_dilation(d['TREE'], np.ones((9, 9), bool)))
OKP = ~FORB & GOODTOP & (sl3 <= 3) & (G >= 63)
# 구역 무게(상자에서 멀어지면 0, 경계는 노이즈로 굽힘)
ZONES = {'가': (4600, 1980, 4900, 2420), '라': (4790, 1250, 5310, 1540), '다': (5540, 1300, 5860, 2350)}
WZ = {}
for i, (k, (a, b, c, e)) in enumerate(ZONES.items()):
    out = np.maximum.reduce([a-XX, XX-c, b-ZZ, ZZ-e, np.zeros(G.shape)])+18*fbm(10+i, (40, 12), (1, .4))
    WZ[k] = sstep(1-out/30)
n1, n2 = fbm(21, (45, 14), (1, .35)), fbm(22, (22, 7), (1, .4))
BANDF = sstep((dP-6)/6)*sstep(1-(dP-25)/(75+45*fbm(23, (50, 15), (1, .3))))         # 벼랑 발치 띠(폭이 들쭉날쭉)
BANDC = sstep((dS-18)/12)*sstep(1-(dS-50)/(150+70*fbm(24, (60, 18), (1, .3))))        # 해안 띠
def afbm(seed, sz_, sx_):
    g = np.random.default_rng(seed); o = nd.gaussian_filter(g.standard_normal(G.shape), (sz_, sx_)); return o/(o.std()+1e-9)
def warp(A, seed, amp):
    wz_, wx_ = amp*fbm(seed, (70, 25), (1, .4)), amp*fbm(seed+1, (70, 25), (1, .4))
    ii, jj = np.mgrid[0:SZ, 0:SX]; return nd.map_coordinates(A, [ii+wz_, jj+wx_], order=1, mode='nearest')
nl = warp(afbm(26, 26, 15)*0.75+fbm(27, (9,), (1,))*0.25, 300, 45)      # 해안을 따라 조금 길쭉, 크게 휘게(평행 띠 안 되게)
SCORE = {'가': BANDF*(0.6+0.4*n1)+0.45*n2, '라': BANDF*(0.45+0.55*fbm(28, (30, 10), (1, .4)))+0.6*fbm(29, (20, 7), (1, .4)), '다': BANDC*(0.5+0.5*nl)+0.5*nl}
TARGET = {'가': 0.24, '라': 0.22, '다': 0.20}           # 구역 낮은 땅 중 숲 무리 비율(열린 들 남김)
LOWZ = {k: WZ[k] > 0.5 for k in ZONES}
CL = np.zeros(G.shape, np.int16); INFO = {}; cid = 0; i_k = 0
OKA = nd.binary_closing(OKP, np.ones((3, 3), bool))
for k in ZONES:
    WZ[k] = warp(WZ[k], 400+i_k, 45); i_k += 1
    S_ = warp(SCORE[k], 310+len(k), 25)*WZ[k]; base = LOWZ[k] & (G < 140) & ~PLAT & ~d['WAT']
    cand = OKA & (WZ[k] > 0.05)
    lo, hi = 0.0, 2.0
    for _ in range(30):
        t = (lo+hi)/2; M = cand & (S_ > t)
        M = nd.binary_opening(M, np.ones((5, 5), bool)); M = nd.binary_closing(M, np.ones((5, 5), bool)) & cand
        lb, nn = nd.label(M); s = nd.sum(M, lb, range(1, nn+1)) if nn else np.zeros(0)
        keep = 1+np.nonzero(s >= 2500)[0]; M = np.isin(lb, keep)
        if M.sum() > TARGET[k]*base.sum(): lo = t
        else: hi = t
    lb, nn = nd.label(M); s = nd.sum(M, lb, range(1, nn+1)); order = np.argsort(-s)
    INFO[k] = dict(낮은땅=int(base.sum()), 숲무리칸=int(M.sum()), 비율=round(float(M.sum()/max(base.sum(), 1)), 3), 무리=[])
    for j in order:
        cid += 1; mm = lb == j+1; CL[mm] = cid
        A = int(mm.sum()); zc, xc = nd.center_of_mass(mm)
        E = int((mm[1:] != mm[:-1]).sum()+(mm[:, 1:] != mm[:, :-1]).sum())
        circ = 4*math.pi*A/((E*math.pi/4)**2+1e-9)      # 원형도 4πA/P², 둘레 = 칸 경계 변 수 × π/4(원이면 1)
        INFO[k]['무리'].append(dict(번호=cid, 칸=A, 가운데=[int(xc+X0), int(zc+Z0)], 원형도=round(circ, 3)))
# 밑동: 포아송 원판
rng = np.random.default_rng(77)
inside = nd.distance_transform_edt(CL > 0)
core = sstep(inside/22)
fringe = (CL == 0) & (nd.distance_transform_edt(CL == 0) < 30) & OKP
pts = []; HC = 12; hashp = collections.defaultdict(list)
def ok_pt(x, z, r):
    gx, gz = int(x//HC), int(z//HC)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for (px, pz, pr) in hashp[(gx+a, gz+b)]:
                if (px-x)**2+(pz-z)**2 < max(r, pr)**2: return False
    return True
cz, cx = np.nonzero((CL > 0) & OKP); od = rng.permutation(len(cz))
grp = sstep(0.5+0.45*fbm(31, (6, 2.5), (1, .5)))          # 작은 나무 떼(몇 그루씩 모임)와 빈 틈
pacc = (0.010+0.030*core)*(0.25+1.5*grp)
for i in od:
    z, x = int(cz[i]), int(cx[i]); c_ = core[z, x]
    if rng.random() > pacc[z, x]: continue
    r = 3.2+1.3*rng.random()
    if not ok_pt(x, z, r): continue
    hashp[(x//HC, z//HC)].append((x, z, r)); pts.append((x, z, float(c_), int(CL[z, x])))
fz, fx = np.nonzero(fringe); od = rng.permutation(len(fz)); nf = 0; nf_t = int(len(fz)/520)
for i in od:
    if nf >= nf_t: break
    z, x = int(fz[i]), int(fx[i])
    if not ok_pt(x, z, 9): continue
    hashp[(x//HC, z//HC)].append((x, z, 9)); pts.append((x, z, -1.0, 0)); nf += 1
P = np.array(pts, float)
# 밑동 배치 검사: Clark–Evans R(1 무작위, 2.15 정육각 격자), 가까운 이웃 거리 변동
from scipy.spatial import cKDTree
tr = cKDTree(P[:, :2]); dd, _ = tr.query(P[:, :2], 2); nn_ = dd[:, 1]
area = float((CL > 0).sum()); dens = (P[:, 2] >= 0).sum()/area
R_ce = float(nn_[P[:, 2] >= 0].mean()/(0.5/math.sqrt(dens)))
# 곧은 줄: 밑동 5개 이상이 1칸 폭 직선 위에 같은 간격(±1)으로 놓인 줄 수
def lines():
    cnt = 0; PP = P[:, :2]; tr2 = cKDTree(PP)
    for i, p in enumerate(PP):
        for j in tr2.query_ball_point(p, 12):
            if j <= i: continue
            v = PP[j]-p; L_ = np.hypot(*v)
            if L_ < 3: continue
            ok = 2
            for m in (2, 3, 4):
                q = p+v*m; k_ = tr2.query(q)[0]
                if k_ <= 1.0: ok += 1
                else: break
            if ok >= 5: cnt += 1
    return cnt
INFO['밑동'] = dict(무리안=int((P[:, 2] >= 0).sum()), 외톨이=int(nf), ClarkEvans_R=round(R_ce, 2), 가까운이웃_중앙=round(float(np.median(nn_)), 1),
                   가까운이웃_변동계수=round(float(nn_.std()/nn_.mean()), 2), 같은간격_곧은줄_5그루=lines())
INFO['지킬곳'] = dict(설치상자=nbox, 고원밑ABCD칸=cnt, 폭포동굴입구=list(C.M2))
INFO['판독시각'] = str(d['when'])
np.savez_compressed(C.HERE/'무리.npz', CL=CL, P=P, origin=np.array([X0, Z0]), FORB=FORB, PLAT=PLAT, ABCD8=ABCD8)
json.dump(INFO, open(C.HERE/'무리_수치.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(INFO, ensure_ascii=False))
# 그림
ex = [(ABCD8, (1, 0.5, 0)), (BOX, (1, 0, 1)), (PLAT, (0.9, 0.8, 0.5)), (CL > 0, (0.05, 0.35, 0.1)), (d['SNOW'], (1, 1, 1))]
im = C.hill(d['G'], d['WAT'], d['TREE'], d['ART'], d['PATH'], ex)
k = 0.6; im = im.resize((int(SX*k), int(SZ*k))); dr = C.grid(im, X0, Z0, k)
for x, z, c_, _ in pts:
    px, pz = (x)*k, (z)*k
    dr.point((px, pz), fill=(0, 60, 0) if c_ >= 0 else (200, 0, 0))
for kz, (a, b, c, e) in ZONES.items():
    dr.rectangle([(a-X0)*k, (b-Z0)*k, (c-X0)*k, (e-Z0)*k], outline=(60, 60, 200)); dr.text(((a-X0)*k+4, (b-Z0)*k+4), kz, fill=(30, 30, 160), font=C.FB)
for kz in ZONES:
    for m in INFO[kz]['무리']:
        dr.text(((m['가운데'][0]-X0)*k, (m['가운데'][1]-Z0)*k), str(m['번호']), fill='yellow', font=C.FB)
im.save(C.PV/'숲과빈들_고원밑숲_자리.png'); print('그림')
