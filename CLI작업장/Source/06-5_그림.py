"""06-5 그림(읽기만, 저장 월드): 선인장 전후 지도·최근접 분포, 쌍둥이산 눈높이 전후.
실행: python -I Source/06-5_그림.py"""
import sys, json, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_lib import *
from b41_vol import load_box, clear_cache
from b41_render import render, label, grid
from b65_img import panel, grid_of, shade, patch_colors, F
QA = WS/'QA'; PV = WS/'Preview'; BK = WS/'백업/06-5'
# ---------------- 선인장
J0 = json.loads((QA/'06-5_선인장_전.json').read_text(encoding='utf8')); J1 = json.loads((QA/'06-5_선인장_후.json').read_text(encoding='utf8'))
A0 = np.load(WS/'Editing/06-5_전판독_동.npz'); N0 = np.array(json.loads((WS/'Editing/06-5_전이름_동.json').read_text(encoding='utf8'))['블록'])
A1 = np.load(WS/'Editing/06-5_후판독_동.npz'); N1 = np.array(json.loads((WS/'Editing/06-5_후이름_동.json').read_text(encoding='utf8'))['블록'])
WX0, WZ0 = int(A0['창'][0]), int(A0['창'][1])
x0, z0, x1, z1 = 4040, 2640, 5900, 4080
def basemap(A, N):
    g = A['g'][z0-WZ0:z1-WZ0, x0-WX0:x1-WX0]; gn = N[A['gid'][z0-WZ0:z1-WZ0, x0-WX0:x1-WX0]]
    im = shade(g, 60, 140)
    sand = np.isin(gn, ['sand', 'red_sand']); im[sand] = (im[sand]*0.4+np.array([230, 210, 150])*0.6).astype(np.uint8)
    return im
def dots(im, pts, col, sc):
    out = Image.fromarray(im).resize((int(im.shape[1]*sc), int(im.shape[0]*sc)), Image.NEAREST); d = ImageDraw.Draw(out)
    for (x, z) in pts:
        px, pz = (x-x0)*sc, (z-z0)*sc; d.ellipse([px-2.5, pz-2.5, px+2.5, pz+2.5], fill=col)
    return np.array(out)
sc = 0.5
p0 = dots(basemap(A0, N0), [(c['x'], c['z']) for c in J0['기둥']], (220, 0, 0), sc)
p1 = dots(basemap(A1, N1), [(c['x'], c['z']) for c in J1['기둥']], (0, 140, 0), sc)
s0, s1 = J0['요약'], J1['요약']
pans = [panel(p0, f"전: 선인장 {s0['기둥']}개(빨강), 모래 섬 위 {s0['모래섬위_모래7_25미만']}, 정확히 5칸 이웃 {s0['5칸간격이웃있음']}", 1),
        panel(p1, f"후: {s1['기둥']}개(초록), 모래 섬 위 {s1['모래섬위_모래7_25미만']}, 정확히 5칸 이웃 {s1['5칸간격이웃있음']}", 1)]
# 최근접 분포 막대
def hist(S, title):
    W, H = 520, 200; im = Image.new('RGB', (W, H+30), (255, 255, 255)); d = ImageDraw.Draw(im)
    h = {int(k): v for k, v in S['최근접분포'].items()}; mx = max(h.values())
    for k in range(3, 27):
        v = h.get(k, 0); x = 20+(k-3)*20
        d.rectangle([x, H-int(v/mx*(H-30)), x+14, H], fill=(200, 60, 60) if k == 5 else (90, 120, 90))
        d.text((x, H+4), str(k) if k < 26 else '26↑', fill=(0, 0, 0), font=F); d.text((x, H-int(v/mx*(H-30))-14), str(v), fill=(0, 0, 0), font=F)
    d.text((6, 4), title, fill=(0, 0, 0), font=F)
    return np.array(im)
pans += [panel(hist(s0, '전: 최근접 거리 분포(빨강 = 5칸)'), '', 1), panel(hist(s1, '후: 최근접 거리 분포'), '', 1)]
grid_of(pans, 2).save(PV/'06-5_선인장_전후.png')
# 선인장 눈높이(새 무리 2곳)
patch_colors()
SC = json.loads((QA/'06-5_선인장_설계.json').read_text(encoding='utf8'))['새자리']
ims = []
for c in (SC[5], SC[len(SC)//2]):
    bx = (c['x']-60, c['z']-60, c['x']+60, c['z']+60, 50, 130)
    V0 = load_box(*bx, src=BK); clear_cache(); V1 = load_box(*bx, src=REGION, fallback=None)
    cam = (c['x']+9.5, c['y']+1.62, c['z']+6.5); look = (c['x'], c['y']+1, c['z'])
    for nm_, V in (('전', V0), ('후', V1)):
        ims.append(label(render(V, (bx[0], 50, bx[1]), cam, look, W=520, H=300, fov=75, maxd=110), f'{nm_}: 선인장 자리 ({c["x"]},{c["z"]})'))
grid(ims, 2).save(PV/'06-5_선인장_눈높이.png')
# ---------------- 쌍둥이산 눈높이
bx = (1660, 3730, 1900, 3970, 55, 256)
V0 = load_box(*bx, src=BK); clear_cache(); V1 = load_box(*bx, src=REGION, fallback=None)
cams = [('협곡 입구 길 위 → 남쪽 보스 공간', (1797.5, 68.6, 3765.5), (1775, 90, 3850)),
        ('보스 바닥 가운데 → 북쪽(협곡·두 봉우리 사이)', (1768.5, 68.6, 3860.5), (1790, 130, 3740)),
        ('보스 바닥 가운데 → 동쪽(동봉)', (1768.5, 68.6, 3852.5), (1880, 120, 3830)),
        ('남쪽 협곡 길 → 북쪽(V자 틈)', (1789.5, 70.6, 3965.5), (1785, 140, 3790))]
ims = []
for t, cam, look in cams:
    for nm_, V in (('전', V0), ('후', V1)):
        ims.append(label(render(V, (bx[0], 55, bx[1]), cam, look, W=520, H=320, fov=80, maxd=260), f'{nm_}: {t}'))
grid(ims, 2).save(PV/'06-5_쌍둥이산_눈높이.png')
print('ok')
