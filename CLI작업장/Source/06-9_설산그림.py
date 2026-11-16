"""06-9 설산 A 그림(읽기만): 위에서 높이 음영 전/후, 높이 변화, 경사 전/후, 단(2칸↑) 지도. 후 = 설계(기본) 또는 저장 월드(world).
실행: python -I Source/06-9_설산그림.py [world]"""
import sys
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b65_img import shade, panel, grid_of
WORLD = 'world' in sys.argv
D = np.load(WS/'Editing/06-9_설산_설계.npz', allow_pickle=True)
X0, Z0, X1, Z1, Y0, Y1 = [int(v) for v in D['창']]
g = D['g'].astype(np.int32); new = D['new'].astype(np.int32); path = D['path']; FIX = D['FIX']; inR = D['inR']
if WORLD:
    from b41_lib import props
    from b41_vol import load_box, REGION
    from b31_io import REG
    V = load_box(X0, Z0, X1, Z1, Y0, Y1, src=REGION); P = props()
    t = P['solid'][V] & ~P['plant'][V] & ~P['art'][V]
    new = np.where(t.any(0), V.shape[0]-1-np.argmax(t[::-1], 0)+Y0, Y0-1)
SUF = '' if WORLD else '_설계'
mk = [(4600, 1000, '4600,1000', (255, 0, 0)), (4722, 983, 'A 아래', (255, 0, 255)), (4797, 1001, 'A 위', (255, 0, 255)), (4827, 920, '정상', (255, 0, 0))]
def ov(img):
    im = img.copy(); im[path] = (im[path]*0.4+np.array([220, 120, 30])*0.6).astype(np.uint8)
    e = inR & ~nd.binary_erosion(inR); im[e] = (255, 0, 0); return im
def slope_img(h):
    Gs = nd.gaussian_filter(h.astype(float), 1.0); gy_, gx_ = np.gradient(Gs); s = np.hypot(gx_, gy_)
    c = np.zeros(s.shape+(3,), np.uint8)
    for lo, hi, col in ((0, 0.2, (200, 235, 200)), (0.2, 0.45, (90, 190, 90)), (0.45, 0.7, (240, 220, 80)), (0.7, 1.0, (240, 140, 50)), (1.0, 99, (200, 30, 30))):
        c[(s >= lo) & (s < hi)] = col
    return c
def step_img(h):
    d = np.maximum.reduce([np.abs(h-np.roll(h, s_, a_)) for s_, a_ in ((1, 0), (-1, 0), (1, 1), (-1, 1))])
    c = np.full(h.shape+(3,), 245, np.uint8); c[d == 1] = (200, 200, 200); c[d == 2] = (240, 170, 60); c[d == 3] = (230, 90, 40); c[d >= 4] = (150, 0, 0); return c
d = new-g
dimg = np.full(d.shape+(3,), 240, np.uint8)
tp = np.clip(d/20, 0, 1); tn = np.clip(-d/20, 0, 1)
dimg[d > 0] = np.stack([255*(1-tp[d > 0]), 255*(1-tp[d > 0]*0.6), 255*np.ones((d > 0).sum())], -1).astype(np.uint8)
dimg[d < 0] = np.stack([255*np.ones((d < 0).sum()), 255*(1-tn[d < 0]*0.7), 255*(1-tn[d < 0]*0.7)], -1).astype(np.uint8)
pans = [panel(ov(shade(g, 110, 240)), '전: 높이 음영 110–240 (주황=길, 빨강 테=대상)', 1.8, (X0, Z0), mk, 40),
        panel(ov(shade(new, 110, 240)), '후', 1.8, (X0, Z0), mk, 40),
        panel(ov(slope_img(g)), '경사 전 (연초록<0.2 초록0.2–0.45 노랑–0.7 주황–1 빨강>1)', 1.8, (X0, Z0), mk, 40),
        panel(ov(slope_img(new)), '경사 후', 1.8, (X0, Z0), mk, 40),
        panel(ov(step_img(g)), '단 전 (회색1 주황2 빨강3 진빨강4↑)', 1.8, (X0, Z0), mk, 40),
        panel(ov(step_img(new)), '단 후', 1.8, (X0, Z0), mk, 40),
        panel(dimg, '높이 변화 (파랑=올림 20↑ 진함, 빨강=내림)', 1.8, (X0, Z0), mk, 40)]
grid_of(pans, 2).save(WS/f'Preview/06-9_설산_위{SUF}.png')
print('그림', f'Preview/06-9_설산_위{SUF}.png')
