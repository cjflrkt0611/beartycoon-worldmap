r"""11-5 바람 고원 지형·사원 개념도(세계 안 씀): 실제 높이 판독(wind.npz) 위에 안을 겹쳐 그림 → Preview/11-5/바람고원_개념도.png
python -I -X utf8 -B concept.py"""
import json, math
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
WS = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'
A = np.load(WS + r'\Editing\11-5\wind.npz')
X0, Z0 = 4096, 1024
g = A['g'].astype(float); fl = A['fl'].astype(int)
water = fl > g
# 창: 고원 무리 X4300–5700, Z1250–2400
xa, xb, za, zb = 4300, 5700, 1250, 2400
h = g[za - Z0:zb - Z0, xa - X0:xb - X0]; wt = water[za - Z0:zb - Z0, xa - X0:xb - X0]
S = 1.0
hs = nd.gaussian_filter(h, 1.0); gz, gx = np.gradient(hs)
L = np.clip(0.55 + (-gx * 0.6 - gz * 0.6) / np.sqrt(1 + gx * gx + gz * gz), 0, 1)
t = np.clip((h - 120) / 130, 0, 1)
base = np.stack([90 + 80 * t, 130 + 60 * t, 70 + 50 * t], -1)
rgb = base * (0.5 + 0.7 * L[..., None]); rgb[wt] = (60, 100, 200)
im = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).convert('RGBA')
ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
try: F = ImageFont.truetype('malgun.ttf', 20); F2 = ImageFont.truetype('malgun.ttf', 16)
except Exception: F = F2 = None
def P(x, z): return (x - xa, z - za)
# ① 가운데 고원 위 얕은 호수(고원 윗면 3–5칸 낮춘 분지) + 섬 위 새 대사원(수도원 크기 230×170)
cx, cz = 5030, 1745
lake = [P(cx + 215 * math.cos(a) * (1 + 0.06 * math.sin(3 * a)), cz + 165 * math.sin(a) * (1 + 0.08 * math.cos(2 * a))) for a in np.linspace(0, 2 * math.pi, 90)]
d.polygon(lake, fill=(70, 130, 220, 170), outline=(30, 60, 160, 255))
isl = [P(cx + 165 * math.cos(a) * (1 + 0.05 * math.sin(4 * a)), cz + 122 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 60)]
d.polygon(isl, fill=(150, 170, 110, 230), outline=(80, 90, 50, 255))
d.rectangle([P(cx - 115, cz - 85), P(cx + 115, cz + 85)], outline=(140, 20, 20, 255), width=4)
d.text(P(cx - 105, cz - 20), '새 대사원 자리\n230×170 (수도원과 같은 크기)\n섬 위, 높이 ≤ 85', fill=(120, 10, 10, 255), font=F2)
# 둑길 4(축 정렬) — 섬에서 호숫가로
for (dx, dz) in ((0, -1), (0, 1), (-1, 0), (1, 0)):
    x1, z1 = cx + dx * 165, cz + dz * 122; x2, z2 = cx + dx * 225, cz + dz * 175
    d.line([P(x1, z1), P(x2, z2)], fill=(230, 220, 190, 255), width=7)
# 치남파(호숫가 물 위 밭) 띠 + 뗏목 집(황금마을 모티브: 물 위 뗏목 집 + 떠 있는 통나무 길)
for a in np.linspace(0.2, 1.3, 7):
    x, z = cx + 192 * math.cos(a), cz + 146 * math.sin(a)
    d.rectangle([P(x - 7, z - 4), P(x + 7, z + 4)], fill=(90, 160, 60, 255), outline=(60, 40, 20, 255))
for a in np.linspace(3.5, 4.6, 6):
    x, z = cx + 190 * math.cos(a), cz + 144 * math.sin(a)
    d.rectangle([P(x - 5, z - 5), P(x + 5, z + 5)], fill=(160, 110, 60, 255), outline=(80, 50, 20, 255))
pts = [P(cx + 190 * math.cos(a), cz + 144 * math.sin(a)) for a in np.linspace(3.5, 4.6, 6)]
d.line(pts, fill=(120, 80, 40, 255), width=3)
d.text(P(cx + 60, cz + 120), '치남파(물 위 밭)', fill=(20, 70, 10, 255), font=F2)
d.text(P(cx - 260, cz - 110), '뗏목 집 + 통나무 길\n(황금마을 모티브)', fill=(90, 50, 10, 255), font=F2)
# ② 고원 가장자리 계단밭(마야·아즈텍 산지 밭) — 남쪽 두 고원 완만한 면
for (bx, bz, w_, n_) in ((4900, 2160, 120, 6), (5300, 2030, 110, 5)):
    for k in range(n_):
        d.arc([P(bx - w_ + k * 6, bz - 60 + k * 9), P(bx + w_ - k * 6, bz + 60 + k * 9)], 20, 160, fill=(200, 170, 60, 255), width=3)
    d.text(P(bx - 60, bz + 70), '계단밭', fill=(120, 90, 0, 255), font=F2)
# ③ 북동 고원: 하늘기둥 같은 이끼 돌기둥(자연 지형, 정상 Y300 근처)
sx, sz = 5480, 1500
d.ellipse([P(sx - 22, sz - 22), P(sx + 22, sz + 22)], fill=(80, 110, 90, 255), outline=(20, 40, 20, 255), width=3)
d.text(P(sx - 90, sz + 28), '하늘기둥 모티브\n이끼 낀 돌기둥 Y300', fill=(10, 50, 20, 255), font=F2)
# ④ 고원에서 떨어지는 폭포 2(호수 물을 고원 가장자리로)
for (fx, fz) in ((5300, 1880), (4730, 1840)):
    d.line([P(fx, fz), P(fx + 25, fz + 40)], fill=(120, 180, 255, 255), width=5)
d.text(P(5310, 1905), '폭포', fill=(20, 60, 150, 255), font=F2)
# 지울 것 표시: 옛 수도원 자리(지금 작업장 월드엔 없음, 정본은 A 확인)
d.rectangle([P(5039 - 116, 1749 - 84), P(5039 + 116, 1749 + 84)], outline=(255, 255, 255, 200), width=1)
im = Image.alpha_composite(im, ov).convert('RGB')
W, H = im.size
can = Image.new('RGB', (W, H + 70), 'white'); can.paste(im, (0, 70)); dc = ImageDraw.Draw(can)
dc.text((8, 6), '바람 고원 개념도(시안) — 실제 높이 위에 겹쳐 그림. X4300–5700, Z1250–2400, 위 = 북', fill='black', font=F)
dc.text((8, 36), '① 가운데 고원 윗면을 얕게 낮춰 호수 + 섬 위 대사원  ② 남쪽 고원 비탈 계단밭  ③ 북동 고원 하늘기둥 돌기둥  ④ 호수 물 폭포 2', fill=(60, 60, 60), font=F2)
for v in range(xa, xb, 200): dc.text((v - xa + 2, 72), str(v), fill='white', font=F2)
for v in range(za, zb, 200): dc.text((2, v - za + 72), str(v), fill='white', font=F2)
can.save(WS + r'\Preview\11-5\바람고원_개념도.png'); print('그림', can.size)
