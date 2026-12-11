# 화산 본체 비탈의 평평한 턱(나선 턱길?) 찾기 (읽기만)
import sys
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\화산')
import hc
D = np.load(hc.HERE/'판독.npz'); X0, Z0 = [int(v) for v in D['origin']]
HG = D['HG'].astype(float); LN = D['LN']; WN = D['WN']
H = nd.uniform_filter(HG, 3)
gz, gx = np.gradient(H)
sl = np.hypot(gx, gz)
big = nd.uniform_filter(sl, 25)          # 둘레 25칸 평균 경사
flat = (sl < 0.2) & (big > 0.45)         # 가파른 비탈 속 평평한 칸
x0, z0, x1, z1 = 520, 560, 1600, 1640
sub = (slice(z0-Z0, z1-Z0), slice(x0-X0, x1-X0))
h = HG[sub]
img = np.stack([np.clip((h-55)/250, 0, 1)*180+50]*3, -1)
img[flat[sub]] = (255, 40, 40)
img[LN[sub] > 0] = (255, 150, 0); img[WN[sub] > 0] = (60, 120, 255)
im = Image.fromarray(img.astype(np.uint8)); d = ImageDraw.Draw(im)
FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 14)
for g in range(600, 1600, 100):
    d.text(((g-x0), 2), str(g), fill='yellow', font=FS); d.text((2, (g-z0)), str(g), fill='yellow', font=FS)
im.save(hc.HERE/'_턱길.png')
# 턱 칸 높이 표본(각도별)
cx, cz = 1060, 1100
zz, xx = np.nonzero(flat & (np.hypot(*np.mgrid[0:HG.shape[0], 0:HG.shape[1]][::-1]) >= 0))
X = xx+X0; Z = zz+Z0; r = np.hypot(X-cx, Z-cz); a = (np.degrees(np.arctan2(Z-cz, X-cx))+360) % 360
sel = (r > 150) & (r < 480)
for a0 in range(0, 360, 20):
    s = sel & (a >= a0) & (a < a0+20)
    if s.sum() < 20: continue
    rr = r[s]; hh = HG[zz[s], xx[s]]
    hist = np.histogram(rr, bins=range(150, 490, 20))[0]
    print(a0, '턱 칸', int(s.sum()), '반지름 봉우리', [150+20*i for i in np.argsort(-hist)[:3]], '높이 중앙', int(np.median(hh)))
