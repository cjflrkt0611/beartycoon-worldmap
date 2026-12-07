"""삼각_조사.json + 삼각_시안.json으로 후보 지도만 다시 그림(크기 바꾼 것 반영)."""
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
WS = Path(__file__).resolve().parents[2]
F = lambda s, b=False: ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf' if b else 'C:/Windows/Fonts/malgun.ttf', s)
d = np.load(WS/'Editing/12-2/판독_전체_20261207.npz'); GR = d['ground'].astype(np.int32); FL = d['fluid'].astype(np.int32); GR[GR == GR.min()] = -64
WET = FL > GR; H = np.where(WET, FL, GR)
J = json.load(open(WS/'Editing/15-0/삼각_조사.json', encoding='utf8')); P = json.load(open(WS/'Editing/15-0/삼각_시안.json', encoding='utf8'))
k = 6; Hd = H[::k, ::k].astype(float); gy, gx = np.gradient(Hd); sh = np.clip(0.75 - 0.5 * gx / k - 0.5 * gy / k, 0.25, 1.2)
img = np.zeros(Hd.shape + (3,)); img[...] = (150, 170, 120); img[Hd > 120] = (165, 150, 120); img[Hd > 200] = (220, 220, 225); img *= sh[..., None]; img[WET[::k, ::k]] = (60, 100, 170)
im = Image.fromarray(img.clip(0, 255).astype(np.uint8)); dr = ImageDraw.Draw(im)
RC = [(230, 60, 60), (240, 150, 30), (240, 220, 40), (60, 200, 80), (40, 200, 220), (70, 110, 240), (170, 80, 230), (240, 90, 190), (30, 30, 30)]
for (name, pts), c in zip(J['routes'].items(), RC): dr.line([(x / k, z / k) for x, z in pts], fill=c, width=4)
for g, cv in zip(J['gaps'], J['covered']):
    x, z = g[2] / k, g[3] / k; r = 2 if cv else 3; dr.ellipse([x - r, z - r, x + r, z + r], fill=(255, 255, 160) if cv else (200, 0, 0))
for s_ in J['sights']:
    if s_['id'][0] in 'VL': dr.rectangle([s_['x'] / k - 4, s_['z'] / k - 4, s_['x'] / k + 4, s_['z'] / k + 4], fill=(255, 255, 255), outline=(0, 0, 0))
for p in P:
    r_ = {'대': 14, '중': 10, '소': 7}[p['크기']]; x, z = p['자리'][0] / k, p['자리'][1] / k
    weak = p['no'] in (8, 9, 16, 17)
    dr.polygon([(x, z - r_), (x - r_, z + r_ * 0.8), (x + r_, z + r_ * 0.8)], fill=(150, 150, 150) if weak else (120, 60, 20), outline=(255, 255, 255))
    dr.text((x + r_ + 2, z - 9), f"{p['no']}{p['크기']}", fill=(255, 255, 255), font=F(15, True), stroke_width=2, stroke_fill=(0, 0, 0))
leg = Image.new('RGB', (im.size[0], 124), (20, 20, 20)); dl = ImageDraw.Draw(leg)
for i, ((name, r), c) in enumerate(zip(J['routes'].items(), RC)):
    dl.line([(10 + (i % 5) * 200, 18 + (i // 5) * 26), (40 + (i % 5) * 200, 18 + (i // 5) * 26)], fill=c, width=4); dl.text((46 + (i % 5) * 200, 8 + (i // 5) * 26), name, fill=(255, 255, 255), font=F(14))
cv = sum(J['covered']); n = len(J['gaps']); st = J['st']['지표250']
dl.text((10, 66), f'빨간 점 = 동선 위 320칸 안 볼거리 0(25칸마다, {n - cv}곳 남음)   연노랑 점 = 새 언덕·건물로 보이게 될 곳({cv}곳)', fill=(255, 255, 255), font=F(14))
dl.text((10, 92), f'▲ 후보(갈색, 회색 = 시선 약함)  흰 네모 = 마을·랜드마크   지금 동선 250칸 지점 {st["지점"]}곳 중 새 볼거리 {st["새볼거리"]}곳', fill=(255, 255, 255), font=F(14))
out = Image.new('RGB', (im.size[0], im.size[1] + 124)); out.paste(im, (0, 0)); out.paste(leg, (0, im.size[1])); out.save(WS/'Preview/15-0/삼각_후보지도.png')
