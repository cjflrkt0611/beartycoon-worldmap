# 화산 전체 음영도(지면 높이) + 등고선 + 경사 지도 (읽기만)
import sys, json
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\화산')
import hc
D = np.load(hc.HERE/'판독.npz'); X0, Z0 = [int(v) for v in D['origin']]
HG, LN, WN = D['HG'].astype(float), D['LN'], D['WN']
H = np.where(HG < -100, 62, HG)
H = np.where(WN > 0, np.maximum(H, D['WTOP']), H)
gz, gx = np.gradient(H)
sh = (-gx*0.7-gz*0.7+1.0)/np.sqrt(gx*gx+gz*gz+1)
base = np.clip((H-55)/250, 0, 1)
rgb = np.stack([0.35+0.45*base, 0.42+0.40*base, 0.30+0.45*base], -1)*np.clip(sh, 0.25, 1.3)[..., None]
rgb[LN > 0] = (1.0, 0.45, 0.0); rgb[WN > 0] = (0.2, 0.45, 0.9)
# 등고선 10칸
Hi = np.floor(H/10)
cont = (Hi != np.roll(Hi, 1, 0)) | (Hi != np.roll(Hi, 1, 1))
rgb[cont & (LN == 0)] *= 0.55
img = (np.clip(rgb, 0, 1)*255).astype(np.uint8)
FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 14)
for nm, (x0, z0, x1, z1, k) in {'전체': (192, 128, 2048, 2112, 0.55), '본체': (560, 600, 1560, 1600, 1.0)}.items():
    im = Image.fromarray(img[z0-Z0:z1-Z0, x0-X0:x1-X0])
    im = im.resize((int((x1-x0)*k), int((z1-z0)*k)), Image.LANCZOS); d = ImageDraw.Draw(im)
    for g in range(0, 2200, 100):
        if x0 <= g < x1:
            d.line([((g-x0)*k, 0), ((g-x0)*k, 10)], fill='black'); d.text(((g-x0)*k+2, 10), str(g), fill='white', font=FS, stroke_width=2, stroke_fill='black')
        if z0 <= g < z1:
            d.line([(0, (g-z0)*k), (10, (g-z0)*k)], fill='black'); d.text((12, (g-z0)*k-8), str(g), fill='white', font=FS, stroke_width=2, stroke_fill='black')
    im.save(hc.HERE/f'_음영_{nm}.png')
# 경사(1:n) 분포 — 경계 안
REG = np.load(hc.HERE/'화산경계.npy')
sl = np.hypot(gx, gz)
print('경사 >1 (45°↑) 열', int(((sl > 1) & REG).sum()), ' >2', int(((sl > 2) & REG).sum()), ' 경계 안 열', int(REG.sum()))
