"""16-0 화산 길 노선(읽기만): 2칸 격자 다익스트라. 비탈 감아 오르기(평균 1:6, 최대 1:3, 정상 가지만 계단 허용),
용암 4칸 안 막음(다리 허용 노선만 용암 건넘을 비싸게 허용), 물·건물·설치물·폐레일·나무 줄기 막음, 가로 경사 벌점, 있는 길 싸게.
출력: 길노선.json(노선별 점), _길노선.png"""
import sys, json, math
import numpy as np
from scipy import ndimage as nd
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
from PIL import Image, ImageDraw
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\화산')
import hc, hv
d = np.load(hc.HERE/'판독.npz'); BX, BZ = [int(v) for v in d['origin']]
keys = json.load(open(hc.HERE/'판독_표.json', encoding='utf8'))
keys = keys['keys'] if 'keys' in keys else keys['열쇠']
AX0, AZ0, AX1, AZ1 = 700, 330, 1900, 1760; K = 2
sl = (slice(AZ0-BZ, AZ1-BZ), slice(AX0-BX, AX1-BX))
HG = d['HG'][sl].astype(np.float32); LN = (d['LN'][sl] > 0) & (d['LTOP'][sl] >= d['HG'][sl]-3); WN = d['WN'][sl] > 0; ARTN = d['ARTN'][sl] > 0; TREEN = d['TREEN'][sl] > 0
TOPB = d['TOPB'][sl]
PATHK = np.array(['dirt_path' in k for k in keys]+[False])
DPATH = PATHK[np.where(TOPB < 0, len(keys), TOPB)]
INB = np.load(hc.HERE/'화산경계.npy')[sl]
# 설치 건물 상자(+2)
BOX = np.zeros_like(LN)
for nm, bid, x0, z0, x1, z1, y0, y1 in json.load(open(hc.HERE/'건물_화산.json', encoding='utf8')):
    BOX[max(z0-2-AZ0, 0):max(z1+3-AZ0, 0), max(x0-2-AX0, 0):max(x1+3-AX0, 0)] = True
# 걷는 물 자리(물 걷은 뒤 높이가 바뀜) — 길이 지나지 않게
lab = np.load(hc.HERE/'물무리_lab.npy')[sl]
DLAVA = nd.distance_transform_edt(~LN)
# 높이를 본 용암 거리: 둘레 r칸 안 용암 윗면이 이 땅보다 6칸 아래보다 높으면 '가까움'(둑길 밑 깊은 용암은 셈 안 함)
LTs = np.where(LN, d['LTOP'][sl].astype(np.float32), -999)
def disk(r): yy, xx = np.mgrid[-r:r+1, -r:r+1]; return (xx*xx+yy*yy) <= r*r
DL3D = np.full(LN.shape, 99.0, np.float32)
for rr in (9, 6, 4, 3, 2, 1, 0):
    M = nd.grey_dilation(LTs, footprint=disk(rr)) if rr else LTs
    DL3D = np.where(M >= HG-6, float(rr), DL3D)
SZ, SX = (AZ1-AZ0)//K, (AX1-AX0)//K
def pool(a, f):
    a = a[:SZ*K, :SX*K].reshape(SZ, K, SX, K); return f(a, axis=(1, 3))
G = pool(HG, np.mean); LAVA = pool(LN, np.any); WAT = pool(WN | (lab > 0), np.any)
ART = pool(nd.binary_dilation(ARTN & ~nd.binary_dilation(DPATH, iterations=2), iterations=1) | BOX, np.any); TREE = pool(TREEN, np.any)
DL = pool(DL3D, np.min); IN = pool(INB, np.mean) > 0.5; OLDP = pool(DPATH, np.any)
# 가로 경사(블록당)
Gs = nd.gaussian_filter(G, 1.2); gz, gx = np.gradient(Gs); GM = np.hypot(gx, gz)/K
rng = np.random.default_rng(1601)
nz = nd.gaussian_filter(rng.standard_normal((SZ, SX)), 10); nz = (nz-nz.min())/(nz.max()-nz.min())
BASE = (1+2.5*np.clip(GM-0.30, 0, 2.0))*(1+0.45*nz)*np.where(IN, 1.0, 1.6)
BASE *= np.where(DL <= 9, 1+(9-DL)/3.0, 1.0)
BASE *= np.where(TREE, 3.0, 1.0)
HARD = WAT | ART | (G < -500)
zz, xx = np.mgrid[0:SZ, 0:SX]; WX, WZ = AX0+xx*K+K//2, AZ0+zz*K+K//2
idx = np.arange(SZ*SX).reshape(SZ, SX)
BRIDGES = [('남동 가는 용암 줄기(순환 턱길)', 1335, 1190, 22)]
BOK = np.zeros((SZ, SX), bool)
for _n, _x, _z, _r in BRIDGES: BOK |= np.hypot(WX-_x, WZ-_z) <= _r
def graph(road, stairs='no', bridge=False):
    rows, cols, vals = [], [], []
    for dz, dx, base in ((0, 1, 1.0), (1, 0, 1.0), (1, 1, 1.414), (1, -1, 1.414)):
        a = idx[0:SZ-dz, max(0, -dx):SX-max(0, dx)].ravel(); b = idx[dz:SZ, max(0, dx):SX+min(0, dx)].ravel()
        s = np.abs(G.ravel()[a]-G.ravel()[b])/(K*base)
        if stairs == 'yes': m = np.select([s <= 0.13, s <= 0.17, s <= 0.25, s <= 0.34, s <= 0.6, s <= 1.0], [1, 2, 6, 14, 30, 60], 1e7)
        elif stairs == 'some': m = np.select([s <= 0.13, s <= 0.17, s <= 0.25, s <= 0.34, s <= 0.45, s <= 1.0], [1, 2, 6, 14, 40, 80], 1e7)
        else: m = np.select([s <= 0.13, s <= 0.17, s <= 0.25, s <= 0.34, s <= 0.45], [1, 2, 6, 14, 40], 1e7)
        c = base*K*m*0.5*(BASE.ravel()[a]+BASE.ravel()[b])
        lv = LAVA.ravel()[a] | LAVA.ravel()[b]; near = (DL.ravel()[a] <= 4) | (DL.ravel()[b] <= 4)
        close = (DL.ravel()[a] <= 2) | (DL.ravel()[b] <= 2)
        bok = BOK.ravel()[a] & BOK.ravel()[b]
        c = np.where(lv | close, np.where(bok & bridge, c*3+30, 1e7), np.where(near, c*3+20, c))
        rd = road.ravel()[a] & road.ravel()[b]; c = np.where(rd, c*0.35, c)
        ok = ~(HARD.ravel()[a] | HARD.ravel()[b]) & (c < 1e6)
        rows += [a[ok], b[ok]]; cols += [b[ok], a[ok]]; vals += [c[ok], c[ok]]
    return csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(SZ*SX, SZ*SX))
def node(x, z, r=12):
    i0, j0 = (z-AZ0)//K, (x-AX0)//K; best = None
    for i in range(i0-r, i0+r+1):
        for j in range(j0-r, j0+r+1):
            if 0 <= i < SZ and 0 <= j < SX and not HARD[i, j] and DL[i, j] > 4:
                q = (i-i0)**2+(j-j0)**2
                if best is None or q < best[0]: best = (q, i, j)
    return best[1], best[2]
ROAD = np.zeros((SZ, SX), bool)
src0 = OLDP & (WX >= 1000) & (WX <= 1120) & (WZ >= 1500) & (WZ <= 1720)
ROAD |= src0
# (이름, x, z, 종류, 계단, 다리)
DEST = [('중턱 성문 동쪽 문 앞(신전)', 1209, 1252, '큰길', 'some', False),
        ('화산 정상(남쪽 테두리)', 1048, 1206, '가지', 'yes', False),
        ('온천3 동쪽 물가(목욕탕 위)', 925, 1470, '가지', 'no', False),
        ('온천2 서쪽 물가', 1300, 1410, '가지', 'no', False),
        ('동쪽 둑길 북쪽 끝(순환 턱길)', 1318, 1012, '가지', 'some', True),
        ('미니화산 북동 둘', 1690, 575, '가지', 'no', False),
        ('온천1 동쪽 물가', 1068, 700, '가지', 'some', False),
        ('미니화산 북', 1123, 430, '가지', 'no', False)]
FROM = {'미니화산 북': (1068, 700)}   # 북쪽 미니화산은 온천1에서 바로 북쪽으로(북동 둘러가기 막음)
paths = []; res = []
for nm, x, z, kind, st, br in DEST:
    GR = graph(ROAD if nm not in FROM else np.zeros_like(ROAD), st, br)
    src = np.nonzero(ROAD.ravel())[0]
    if nm in FROM: src = np.array([idx[node(*FROM[nm])]])
    dist, pred, _ = dijkstra(GR, directed=False, indices=src, min_only=True, return_predecessors=True)
    ti, tj = node(x, z); t = ti*SX+tj
    if not np.isfinite(dist[t]): res.append(dict(이름=nm, 이음=False)); print('못 이음', nm); continue
    p = [t]
    while pred[p[-1]] >= 0: p.append(pred[p[-1]])
    pts = [(q//SX, q % SX) for q in p][::-1]
    new = [q for q in pts if not ROAD[q]]
    for q in pts: ROAD[q] = True
    hs = [float(G[q]) for q in new] or [0]
    lv = sum(1 for q in new if LAVA[q])
    L_ = sum(math.hypot(a[0]-b[0], a[1]-b[1])*K for a, b in zip(new[:-1], new[1:]))
    paths.append(dict(이름=nm, 종류=kind, 계단=st, 점=[(int(WX[q]), int(WZ[q])) for q in pts], 새점=len(new)))
    r = dict(이름=nm, 이음=True, 새길_길이=round(L_), 높이=[round(min(hs)), round(max(hs))], 용암위_점=lv,
             평균경사=f'1:{L_/max(1, max(hs)-min(hs)):.1f}')
    res.append(r); print(r)
json.dump(dict(노선=paths, 결과=res, 격자=K, 상자=[AX0, AZ0, AX1, AZ1]), open(hc.HERE/'길노선.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
# 그림
S = hv.Surf(); im = hv.top_img(S, (AX0, AZ0, AX1, AZ1), 1); dr = ImageDraw.Draw(im)
COLR = {'큰길': (255, 60, 0), '가지': (255, 220, 0)}
for p in paths:
    pts = [(x-AX0, z-AZ0) for x, z in p['점']]
    dr.line(pts, fill=COLR[p['종류']] if p['계단'] != 'yes' else (0, 255, 255), width=4)
    dr.text((pts[-1][0]+6, pts[-1][1]-8), p['이름'], fill='white', font=hv.FS, stroke_width=2, stroke_fill='black')
im.save(hc.HERE/'_길노선.png'); print('그림', im.size)
