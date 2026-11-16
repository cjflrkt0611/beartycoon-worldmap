"""06-6 설계 확인 그림(읽기만): 전 | 설계 후 | 높이 변화. 인자 없음 → Preview/06-6_설계_<자리>.png
실행: python -I Source/06-6_설계그림.py"""
import sys, json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw
WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'; PV = WS/'Preview'
X0, Z0 = 2048, 0
A = np.load(ED/'06-6_전판독.npz'); D = np.load(ED/'06-6_설계.npz')
g = A['g'].astype(np.int32); fl = A['fl'].astype(np.int32); water = (fl > g) & ~A['flv']
gs = np.where(water, np.maximum(fl, g), g); ng = np.where(D['MOD'], D['NG'].astype(np.int32), gs)
def hill(h):
    hs = h.astype(np.float64); gz, gx = np.gradient(hs)
    L = np.clip(0.55+(-gx*0.7-gz*0.7)/np.sqrt(1+gx*gx+gz*gz)*0.9, 0, 1)
    t = np.clip((h-40)/210, 0, 1)
    base = np.stack([60+150*t, 110+110*t, 60+160*t], -1)
    return np.clip(base*L[..., None]*1.25, 0, 255).astype(np.uint8)
SP = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {
    '03-1턱_마루남쪽': (4700, 850, 5000, 1150), '툰드라_해안절벽': (3700, 150, 4000, 450), '바람_저지_몸체사이': (4900, 1950, 5200, 2250),
    '바람_북서사면': (4300, 1350, 4600, 1650), '로비_고원남쪽절벽': (3000, 3550, 3300, 3850), '로비_북서산록': (2500, 2700, 2800, 3000)}
for nm, (x0, z0, x1, z1) in SP.items():
    sl = (slice(z0-Z0, z1-Z0), slice(x0-X0, x1-X0))
    a = hill(gs[sl]); b = hill(ng[sl])
    d = (ng[sl]-gs[sl]).astype(float)
    c = np.zeros(a.shape, np.uint8); c[..., 0] = np.clip(128+d*12, 0, 255); c[..., 2] = np.clip(128-d*12, 0, 255); c[..., 1] = 128-np.abs(d)*8
    im = np.concatenate([a, np.full((a.shape[0], 6, 3), 255, np.uint8), b, np.full((a.shape[0], 6, 3), 255, np.uint8), c], 1)
    P = Image.fromarray(im).resize((im.shape[1]*2, im.shape[0]*2), Image.NEAREST)
    dr = ImageDraw.Draw(P); dr.text((6, 4), f'{nm} X{x0}-{x1} Z{z0}-{z1}  전 | 설계 후 | 높이 변화(빨강 올림)', fill=(255, 255, 0))
    P.save(PV/f'06-6_설계_{nm}.png')
print('끝')
