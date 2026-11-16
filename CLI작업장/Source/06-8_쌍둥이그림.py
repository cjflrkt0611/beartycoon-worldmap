"""06-8 쌍둥이산 그림(읽기만): 위에서 높이 음영(06-5 전 / 지금 / 후)·세운 높이, 300블록 실루엣, 눈높이.
후 = 설계 편집(기본) 또는 저장 월드(world 인자)
실행: python -I Source/06-8_쌍둥이그림.py [world]"""
import sys, json, math
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b65_img import shade, panel, grid_of, F
from PIL import Image, ImageDraw
from b68 import X0 as BX0, Z0 as BZ0, X1 as BX1, Z1 as BZ1, Y0 as BY0, Y1 as BY1, C
from b68_img import colors, box
from b41_render import render, label, grid
WORLD = 'world' in sys.argv
SUF = '' if WORLD else '_설계'
A = np.load(WS/'Editing/06-5_전판독_서.npz'); X0, Z0, X1, Z1 = [int(v) for v in A['창']]
Gpre = A['g'].astype(np.int32)
Z = np.load(WS/'Editing/06-8_편집_쌍둥이.npz', allow_pickle=True)
H0 = Z['H0'].astype(np.int32); H1 = Z['H1'].astype(np.int32)
if WORLD:
    from b41_lib import props
    V = box((BX0, BZ0, BX1, BZ1, BY0, BY1), 'world'); P = props()
    t = P['solid'][V] & ~P['plant'][V]; H1 = np.where(t.any(0), V.shape[0]-1-np.argmax(t[::-1], 0), -1)+BY0
sl = (slice(BZ0-Z0, BZ1-Z0), slice(BX0-X0, BX1-X0))
Gnow = Gpre.copy(); Gnow[sl] = H0
Gaft = Gpre.copy(); Gaft[sl] = H1
x0, z0, x1, z1 = 1620, 3690, 1930, 4010
sub = (slice(z0-Z0, z1-Z0), slice(x0-X0, x1-X0))
mk = [(1748, 3792, '서봉', (255, 0, 0)), (1841, 3789, '동봉', (255, 0, 0))]
pans = [panel(shade(Gpre[sub], 60, 250), '06-5 전: 위에서(높이 60–250)', 1.4, (x0, z0), mk, 40),
        panel(shade(Gnow[sub], 60, 250), '지금(06-5 결과)', 1.4, (x0, z0), mk, 40),
        panel(shade(Gaft[sub], 60, 250), '후(06-8)', 1.4, (x0, z0), mk, 40)]
d = (Gaft-Gnow)[sub]
dimg = np.full(d.shape+(3,), 240, np.uint8); tt = np.clip(d/120, 0, 1)
m = d > 0
dimg[m] = np.stack([255*(1-tt[m]), 255*(1-tt[m]*0.6), 255*(1-tt[m]*0.1)], -1).astype(np.uint8)
dimg[d < 0] = (230, 120, 120)
pans.append(panel(dimg, '세운 높이(파랑 진할수록 높게 채움, 최대 120↑) · 빨강 = 걷음', 1.4, (x0, z0), mk, 40))
grid_of(pans, 2).save(WS/f'Preview/06-8_쌍둥이산_위{SUF}.png')
def silhouette(G, cam, look_az, W=640, fov=80, maxd=700):
    cx, cz = cam
    gy = G[int(cz)-Z0, int(cx)-X0]+2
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
    return np.array(prof)
VIEWS = [('남쪽에서(북쪽 보기)', (C[0], C[1]+300), 0), ('북쪽에서(남쪽 보기)', (C[0]+20, C[1]-330), 180), ('동쪽에서(서쪽 보기)', (C[0]+300, C[1]-40), 270), ('서쪽에서(동쪽 보기)', (C[0]-300, C[1]-40), 90)]
ims = []; out = {}
for t_, cam, az in VIEWS:
    W, Hh = 640, 300
    ps = [silhouette(G, cam, az) for G in (Gpre, Gnow, Gaft)]
    img = Image.new('RGB', (W, Hh+24), (255, 255, 255)); dr = ImageDraw.Draw(img)
    def ypix(a): return 24+int(Hh*0.75-a*(Hh/30))
    for i in range(W):
        dr.line([(i, ypix(ps[2][i])), (i, Hh+24)], fill=(90, 120, 90))
        dr.point((i, ypix(ps[0][i])), fill=(200, 40, 40)); dr.point((i, ypix(ps[1][i])), fill=(40, 40, 200))
    dr.text((4, 3), f'{t_} 300블록: 06-5 전(빨강 선)·지금(파랑 선)·후(초록 면)', fill=(0, 0, 0), font=F)
    ims.append(img)
    out[t_] = dict(카메라=list(cam), 최고각=dict(전065=round(float(ps[0].max()), 2), 지금=round(float(ps[1].max()), 2), 후=round(float(ps[2].max()), 2)))
grid_of(ims, 1).save(WS/f'Preview/06-8_쌍둥이산_실루엣{SUF}.png')
# 눈높이(06-5 전 / 지금 / 후)
colors()
bx = (BX0, BZ0, BX1, BZ1, BY0, BY1)
after = 'world' if WORLD else ('06-8', [str(WS/'Editing/06-8_편집_쌍둥이.npz')])
VS = [('06-5 전', box(bx, '06-5')), ('지금', box(bx, '06-8')), ('후', box(bx, after))]
cams = [('보스 바닥 가운데 → 북쪽 위(벽·두 봉우리)', (1768.5, 69.6, 3858.5), (1785, 150, 3770)),
        ('보스 바닥 가운데 → 서쪽 위', (1768.5, 69.6, 3852.5), (1680, 130, 3850)),
        ('서봉 정상 → 보스 바닥', (1748.5, 249.6, 3792.5), (1768, 67, 3852)),
        ('동봉 정상 → 보스 바닥', (1841.5, 236.6, 3789.5), (1768, 67, 3852)),
        ('남쪽 협곡 → 북쪽(V자 틈)', (1789.5, 70.6, 3975.5), (1785, 140, 3790))]
ims = []
from b41_lib import props as _props
for t_, cam, look in cams:
    for nm_, V in VS:
        if '정상' in t_:
            P_ = _props(); ix, iz = int(cam[0])-bx[0], int(cam[2])-bx[1]
            col = P_['solid'][V[:, iz, ix]]
            cam = (cam[0], int(np.nonzero(col)[0].max())+bx[4]+1+1.62+0.4, cam[2])
        ims.append(label(render(V, (bx[0], bx[4], bx[1]), cam, look, W=440, H=300, fov=80, maxd=300), f'{nm_}: {t_}'))
grid(ims, 3).save(WS/f'Preview/06-8_쌍둥이산_눈높이{SUF}.png')
(WS/f'QA/06-8_쌍둥이산_실루엣{SUF}.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
print(out)
