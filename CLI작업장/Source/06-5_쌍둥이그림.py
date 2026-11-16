"""06-5 쌍둥이산 그림(읽기만): 위에서 높이 음영 전후, 300블록 거리 실루엣(동·서·남, 북 참고) 전후, 단면 전후.
전 = Editing/06-5_전판독_서.npz g, 후 = 그 위에 설계 H1(또는 world 인자면 저장 월드 판독 06-5_후판독_서.npz)
실행: python -I Source/06-5_쌍둥이그림.py [world]"""
import sys, json, math
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b65_img import shade, panel, grid_of, F
from PIL import Image, ImageDraw
WORLD = 'world' in sys.argv
A = np.load(WS/'Editing/06-5_전판독_서.npz'); X0, Z0, X1, Z1 = A['창']
G0 = A['g'].astype(np.int32)
if WORLD:
    G1 = np.load(WS/'Editing/06-5_후판독_서.npz')['g'].astype(np.int32)
else:
    Z = np.load(WS/'Editing/06-5_편집_쌍둥이.npz', allow_pickle=True); bx = Z['box']
    G1 = G0.copy(); H1 = Z['H1'].astype(np.int32); H0 = Z['H0'].astype(np.int32)
    sl = (slice(bx[1]-Z0, bx[3]-Z0), slice(bx[0]-X0, bx[2]-X0))
    G1[sl] = np.where(H1 != H0, H1, G1[sl])
C = (1768, 3852)
SUF = '' if WORLD else '_설계'
x0, z0, x1, z1 = 1620, 3680, 1960, 4020
sub = (slice(z0-Z0, z1-Z0), slice(x0-X0, x1-X0))
mk = [(1748, 3792, '서봉', (255, 0, 0)), (1841, 3789, '동봉', (255, 0, 0))]
pans = [panel(shade(G0[sub], 60, 250), '전: 위에서(높이 60–250)', 1.6, (x0, z0), mk, 40), panel(shade(G1[sub], 60, 250), '후', 1.6, (x0, z0), mk, 40)]
d = (G1-G0)[sub]
dimg = np.full(d.shape+(3,), 240, np.uint8); t = np.clip(-d/120, 0, 1)
dimg[d < 0] = np.stack([255*(1-t[d < 0]*0.2), 255*(1-t[d < 0]), 255*(1-t[d < 0])], -1).astype(np.uint8)
pans.append(panel(dimg, '깎은 깊이(진할수록 깊음, 최대 120↑)', 1.6, (x0, z0), mk, 40))
grid_of(pans, 3).save(WS/f'Preview/06-5_쌍둥이산_위{SUF}.png')
# 실루엣: 관찰점(눈높이 지면+2)에서 방위 ±40° 각 열의 최대 고도각
def silhouette(G, cam, look_az, W=640, Hh=300, fov=80, maxd=700):
    cx, cz = cam
    gy = G[int(cz)-Z0, int(cx)-X0]+2
    img = Image.new('RGB', (W, Hh), (200, 220, 245)); dr = ImageDraw.Draw(img)
    vf = 22  # 세로 시야 ±도
    prof = []
    for i in range(W):
        az = math.radians(look_az+(i/(W-1)-0.5)*fov)
        best = -90
        for s in np.arange(5, maxd, 1.5):
            x = cx+s*math.sin(az); z = cz-s*math.cos(az)
            ix, iz = int(x)-X0, int(z)-Z0
            if not (0 <= ix < G.shape[1] and 0 <= iz < G.shape[0]): break
            a = math.degrees(math.atan2(G[iz, ix]-gy, s))
            if a > best: best = a
        prof.append(best)
    return np.array(prof), gy
VIEWS = [('동쪽에서(서쪽 보기)', (C[0]+300, C[1]-40), 270), ('서쪽에서(동쪽 보기)', (C[0]-300, C[1]-40), 90), ('남쪽에서(북쪽 보기)', (C[0], C[1]+300), 0), ('북쪽에서(남쪽 보기, 참고)', (C[0], C[1]-350), 180)]
ims = []
out = {}
for t_, cam, az in VIEWS:
    W, Hh = 640, 300
    p0, gy0 = silhouette(G0, cam, az); p1, gy1 = silhouette(G1, cam, az)
    img = Image.new('RGB', (W, Hh+24), (255, 255, 255)); dr = ImageDraw.Draw(img)
    def ypix(a): return 24+int(Hh*0.75-a*(Hh/30))
    for i in range(W):
        dr.line([(i, ypix(p0[i])), (i, Hh+24)], fill=(205, 120, 120))
        dr.line([(i, ypix(p1[i])), (i, Hh+24)], fill=(90, 110, 90))
    dr.text((4, 3), f'{t_} 300블록: 전(빨강 윤곽)·후(초록), 카메라 {cam}', fill=(0, 0, 0), font=F)
    ims.append(img)
    out[t_] = dict(카메라=list(cam), 전최고각=round(float(p0.max()), 2), 후최고각=round(float(p1.max()), 2))
grid_of(ims, 1).save(WS/f'Preview/06-5_쌍둥이산_실루엣{SUF}.png')
# 단면
def sect(G, axis, k, a0, a1):
    vals = [G[k-Z0, i-X0] if axis == 'z' else G[i-Z0, k-X0] for i in range(a0, a1)]
    h = 200; im = np.full((h, len(vals), 3), 245, np.uint8)
    for i, v in enumerate(vals): im[max(0, 255-v):, i] = (110, 100, 90)
    return im
sp = []
for ttl, ax, k, a0, a1 in (('남북 X=1790(협곡 축)', 'x', 1790, 3680, 4020), ('동서 Z=3800(북쪽 고리·두 정상)', 'z', 3800, 1620, 1960), ('동서 Z=3905(남쪽 고리)', 'z', 3905, 1620, 1960)):
    a = sect(G0, ax, k, a0, a1); b_ = sect(G1, ax, k, a0, a1)
    m = (b_ != a).any(-1); a[m] = (230, 150, 150)
    sp.append(panel(np.where(m[..., None], np.array([230, 150, 150], np.uint8), b_), f'{ttl}: 회색=후, 분홍=깎은 곳', 2))
grid_of(sp, 1).save(WS/f'Preview/06-5_쌍둥이산_단면{SUF}.png')
(WS/f'QA/06-5_쌍둥이산_실루엣{SUF}.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
print(out)
