"""06-5 쌍둥이산 조사2(읽기만): 보스 바닥 중심·반지름, 고리 벽 방위별 꼭대기 높이, 안부 자리. QA/06-5_쌍둥이산_조사2.json, Preview/06-5_조사_쌍둥이산_고리.png"""
import sys, json, math
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b65_img import shade, panel, grid_of
A = np.load(WS/'Editing/06-5_전판독_서.npz'); NM = json.loads((WS/'Editing/06-5_전이름_서.json').read_text(encoding='utf8'))
X0, Z0, X1, Z1 = A['창']; g = A['g'].astype(np.int32); bl = np.array(NM['블록']); GN = bl[A['gid']]; fl = A['fl']
pav = np.isin(GN, ['smooth_stone', 'chiseled_stone_bricks', 'stone_bricks', 'mossy_stone_bricks', 'cracked_stone_bricks', 'stone_brick_stairs', 'stone_brick_slab']) & (g < 75)
lab, n = nd.label(pav)
sz = np.bincount(lab.ravel()); sz[0] = 0
k = int(np.argmax(sz)); zz, xx = np.nonzero(lab == k)
cx, cz = xx.mean()+X0, zz.mean()+Z0
r_floor = math.sqrt(len(zz)/math.pi)
out = dict(바닥중심=[round(cx, 1), round(cz, 1)], 바닥칸=int(len(zz)), 바닥반지름_면적환산=round(r_floor, 1), 바닥높이=int(np.median(g[zz, xx])),
           바닥상자=[int(xx.min()+X0), int(zz.min()+Z0), int(xx.max()+X0), int(zz.max()+Z0)])
wat = fl > g
# 방위별: 중심에서 바깥으로, 바닥 끝 이후 처음 높아지는 벽 — 반지름 40–110 안 최고 높이와 그 반지름
ring = {}
for a in range(0, 360, 5):
    rs = np.arange(0, 140)
    xs = np.round(cx+rs*math.sin(math.radians(a))).astype(int)-X0; zs = np.round(cz-rs*math.cos(math.radians(a))).astype(int)-Z0
    h = g[zs, xs]
    i0 = 30
    seg = h[i0:110]
    j = int(np.argmax(seg))
    # 벽 안쪽 가장자리: 바닥+10 넘는 첫 반지름
    inner = next((int(r) for r in rs if r > r_floor-5 and h[r] > out['바닥높이']+10), None)
    ring[a] = dict(최고=int(seg[j]), 최고반지름=int(j+i0), 안쪽가장자리=inner, h=[int(v) for v in h[::5]])
out['고리'] = ring
# 정상 둘레 높은 땅이 고리로 이어지는가: 높이 문턱별로 두 정상 같은 덩어리인지와 잇는 자리
P1, P2 = (1748, 3793), (1841, 3789)
conn = {}
for thr in range(240, 140, -10):
    m = g >= thr
    l2, _ = nd.label(m)
    a_, b_ = l2[P1[1]-Z0, P1[0]-X0], l2[P2[1]-Z0, P2[0]-X0]
    conn[thr] = bool(a_ and a_ == b_)
out['높이문턱별_두정상이어짐'] = conn
(WS/'QA/06-5_쌍둥이산_조사2.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
print({k: v for k, v in out.items() if k != '고리'})
print('방위: 최고/반지름/안쪽')
print(' '.join(f"{a}:{v['최고']}/{v['최고반지름']}/{v['안쪽가장자리']}" for a, v in ring.items()))
# 그림: 확대 음영 + 등고선 단계(160·176·200)
x0, z0, x1, z1 = 1640, 3680, 1940, 3980
G = g[z0-Z0:z1-Z0, x0-X0:x1-X0]
img = shade(G, 60, 250)
for thr, col in ((150, (0, 255, 255)), (176, (255, 255, 0)), (200, (255, 0, 255))):
    e = (G >= thr) & ~nd.binary_erosion(G >= thr)
    img[e] = col
img[wat[z0-Z0:z1-Z0, x0-X0:x1-X0]] = (60, 110, 220)
img[pav[z0-Z0:z1-Z0, x0-X0:x1-X0]] = (255, 140, 0)
mk = [(P1[0], P1[1], '서봉 248', (255, 0, 0)), (P2[0], P2[1], '동봉 235', (255, 0, 0)), (int(cx), int(cz), '바닥중심', (0, 0, 0))]
panel(img, '보스 공간 둘레(등고선 150 하늘·176 노랑·200 자홍, 바닥 포장 주황)', 2.5, (x0, z0), mk, 20).save(WS/'Preview/06-5_조사_쌍둥이산_고리.png')
