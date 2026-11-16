"""06-5 쌍둥이산 조사(읽기만): 높이 음영·단면·봉우리·안부·보스 바닥(인공 포장)·해자. Preview/06-5_조사_쌍둥이산*.png, QA/06-5_쌍둥이산_조사.json
실행: python -I Source/06-5_쌍둥이조사.py"""
import sys, json, math
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b65_img import shade, panel, grid_of
A = np.load(WS/'Editing/06-5_전판독_서.npz'); NM = json.loads((WS/'Editing/06-5_전이름_서.json').read_text(encoding='utf8'))
X0, Z0, X1, Z1 = A['창']
g = A['g'].astype(np.int32); top = A['top'].astype(np.int32); gid = A['gid']; fl = A['fl']
bl = np.array(NM['블록'])
CX, CZ = 1785, 3800
x0, z0, x1, z1 = 1500, 3420, 2100, 4100
sub = (slice(z0-Z0, z1-Z0), slice(x0-X0, x1-X0))
G = g[sub]; T = top[sub]; GN = bl[gid[sub]]; FL = fl[sub]
out = {}
# 봉우리: 지역 최대
mx = nd.maximum_filter(G, size=61)
pk = np.argwhere((G == mx) & (G > 150))
peaks = sorted({(int(p[1]+x0), int(p[0]+z0), int(G[p[0], p[1]])) for p in pk}, key=lambda t: -t[2])
out['봉우리'] = peaks[:10]
# 인공 칸(포장)
art_kw = ('brick', 'polished', 'smooth_stone', 'stairs', 'slab', 'chiseled', 'tiles', 'cut_', 'wall', 'path')
art = np.isin(GN, [n for n in set(GN.ravel().tolist()) if any(k in n for k in art_kw)])
out['인공지면_종류'] = {n: int((GN == n).sum()) for n in set(GN[art].ravel().tolist())}
wat = FL > G
# 중심에서 방위별 단면: 반지름 0..200 높이
prof = {}
for a in range(0, 360, 15):
    r = np.arange(0, 220)
    xs = (CX+r*math.sin(math.radians(a))).astype(int)-x0; zs = (CZ-r*math.cos(math.radians(a))).astype(int)-z0
    ok = (xs >= 0) & (xs < G.shape[1]) & (zs >= 0) & (zs < G.shape[0])
    prof[a] = [int(G[zs[i], xs[i]]) if ok[i] else None for i in range(0, 220, 5)]
out['방위단면_5칸마다'] = prof
# 두 봉우리 사이 안부: 두 정상 잇는 선 위 최저 + 그 둘레 최소 경로(최대 높이 최소 경로 = 안부 높이)
if len(peaks) >= 2:
    p1 = peaks[0]
    p2 = next(p for p in peaks[1:] if math.hypot(p[0]-p1[0], p[1]-p1[1]) > 80)
    out['두정상'] = [p1, p2]
    # 안부 = 두 정상을 잇는 경로들 중 가장 낮은 '최고 높이 최저' (minimax) — 높이 문턱을 내리며 이어지는지
    for thr in range(min(p1[2], p2[2]), 60, -1):
        lab, n = nd.label(G >= thr)
        if lab[p1[1]-z0, p1[0]-x0] == lab[p2[1]-z0, p2[0]-x0] and lab[p1[1]-z0, p1[0]-x0] > 0:
            out['안부높이_minimax'] = thr; break
    # 두 정상 잇는 직선 단면
    n_ = int(math.hypot(p2[0]-p1[0], p2[1]-p1[1]))
    line = [(int(p1[0]+(p2[0]-p1[0])*t/n_), int(p1[1]+(p2[1]-p1[1])*t/n_)) for t in range(n_+1)]
    lh = [int(G[z-z0, x-x0]) for x, z in line]
    i = int(np.argmin(lh)); out['정상잇는선_최저'] = dict(자리=line[i], 높이=lh[i])
(WS/'QA/06-5_쌍둥이산_조사.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
print(json.dumps({k: v for k, v in out.items() if k != '방위단면_5칸마다'}, ensure_ascii=False))
# 그림
img = shade(G, 60, 250)
img[wat] = (60, 110, 220); img[art] = (255, 120, 0)
mk = [(p[0], p[1], f'{p[2]}', (255, 0, 0)) for p in peaks[:6]]+[(CX, CZ, '보스중심', (255, 255, 0))]
p1_ = panel(img, '쌍둥이산 높이 음영(60–250) 물=파랑 인공=주황', 1.3, (x0, z0), mk, 50)
# 단면 그림: 남북(X=CX) / 동서(Z=CZ) / 두 정상 잇는 선
def sect(vals, title, ymin=55, ymax=260, sc=1.3):
    h = ymax-ymin; w = len(vals)
    im = np.full((h, w, 3), 245, np.uint8)
    for i, v in enumerate(vals):
        if v is None: continue
        im[max(0, ymax-v):, i] = (110, 100, 90)
    im = im[::1]
    return panel(im, title, sc)
ns = [int(G[z-z0, CX-x0]) for z in range(z0, z1)]
ew = [int(G[CZ-z0, x-x0]) for x in range(x0, x1)]
grid_of([p1_, sect(ns, f'남북 단면 X={CX} (Z{z0}→{z1}, 왼쪽=북)'), sect(ew, f'동서 단면 Z={CZ} (X{x0}→{x1}, 왼쪽=서)')], 1).save(WS/'Preview/06-5_조사_쌍둥이산.png')
print('ok')
