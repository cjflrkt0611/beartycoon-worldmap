"""황혼 일대 가문비 덩어리를 바이옴별로 나누고 지도에 찍기(읽기만). python -I -X utf8 a5_가문비지도.py"""
import os, json, collections
import numpy as np
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); WS = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'
R = json.load(open(os.path.join(H, '가문비_황혼.json'), encoding='utf8'))['덩어리']
d = np.load(os.path.join(WS, 'Editing', '15-1', '모자이크_후.npz')); bn = [str(s) for s in d['bnames']]; g = d['gbio']; hg = d['hg']
X0, Z0, X1, Z1 = 1950, 780, 3620, 2060
for r in R: r['바이옴'] = bn[g[r['z'] // 4, r['x'] // 4]]
TW = {'maple', 'amber', 'copper', 'russet', 'olive', 'old_lakebed'}
c = collections.Counter((r['바이옴'], '줄기' if r['줄기'] else '잎만') for r in R)
print(sorted(c.items(), key=lambda kv: -kv[1]))
cc = collections.Counter(r['바이옴'] for r in R if r['줄기'] and r['칸'] >= 30)
print('줄기 있고 30칸↑(나무 한 그루 꼴)', cc.most_common())
sz = [r['칸'] for r in R if r['줄기']]; print('줄기 덩어리 칸 분위', np.percentile(sz, [10, 50, 90, 99]).tolist())
json.dump(R, open(os.path.join(H, '가문비_황혼_바이옴.json'), 'w', encoding='utf8'), ensure_ascii=False)
# 그림
h = hg[Z0:Z1, X0:X1].astype(np.float32); sh = np.clip(128 + (np.gradient(h, axis=1) - np.gradient(h, axis=0)) * 40, 40, 230)
B = np.repeat(np.repeat(g[Z0 // 4:Z1 // 4 + 1, X0 // 4:X1 // 4 + 1], 4, 0), 4, 1)[:Z1 - Z0, :X1 - X0]
istw = np.isin(B, [i for i, n in enumerate(bn) if n.split(':')[-1] in TW])
img = np.stack([sh * 0.8, sh * 0.85, sh * 0.8], -1); img[istw] = img[istw] * np.array([1.1, 0.85, 0.6])
im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)); dr = ImageDraw.Draw(im)
for r in R:
    x, z = r['x'] - X0, r['z'] - Z0
    if r['줄기'] and r['칸'] >= 30: col = (20, 60, 200) if r['바이옴'].split(':')[-1] in TW else (200, 0, 200); rr = 4
    elif r['줄기']: col = (0, 160, 255); rr = 2
    else: col = (0, 120, 0); rr = 1
    dr.ellipse([x - rr, z - rr, x + rr, z + rr], fill=col)
f = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 22)
dr.rectangle([0, 0, 1100, 64], fill=(255, 255, 255))
dr.text((6, 4), f'황혼 일대 가문비 x{X0}–{X1} z{Z0}–{Z1} (주황 = 단풍 바이옴 6종)', fill=(0, 0, 0), font=f)
dr.text((6, 32), '파랑 큰 점 = 단풍 바이옴 안 가문비 나무, 보라 = 바깥 바이옴, 하늘 = 작은 줄기 조각, 초록 = 잎만(참나무 속 가문비 잎)', fill=(0, 0, 0), font=ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 16))
p = os.path.join(WS, 'Preview', '15-2', '나무2_황혼_가문비지도.png'); im.save(p); print(p)
