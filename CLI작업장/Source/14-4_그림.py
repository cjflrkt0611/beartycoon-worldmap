"""14-4 전후 그림: 다시 읽은 높이(높이.npz=전, 높이_후.npz=후)로 위에서 본 음영과 남쪽에서 비스듬히 내려다본 그림.
실행: python -I -X utf8 Source/14-4_그림.py"""
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
WS = Path(__file__).resolve().parents[1]
A = np.load(WS/'Editing/14-4/높이.npz', allow_pickle=True); B = np.load(WS/'Editing/14-4/높이_후.npz', allow_pickle=True)
X0 = int(A['X0']); Z0 = int(A['Z0']); names = A['names']
COL = {'grass_block': (104, 150, 70), 'stone': (128, 128, 128), 'andesite': (138, 140, 138), 'snow_block': (236, 240, 244), 'coarse_dirt': (120, 88, 60), 'gravel': (130, 125, 120),
       'cobblestone': (110, 110, 110), 'podzol': (100, 72, 40), 'tuff': (108, 110, 100), 'dirt': (134, 96, 67), 'water': (60, 90, 200), 'calcite': (220, 220, 214)}
def colors(d):
    lut = np.array([COL.get(str(n).split('[')[0], (150, 140, 110)) for n in names], np.float32)
    return lut[d['T']]
def oblique(H, C, x0, z0, x1, z1, k=0.55, s=1.0, px=3):
    H = H[z0 - Z0:z1 - Z0, x0 - X0:x1 - X0].astype(np.float32); C = C[z0 - Z0:z1 - Z0, x0 - X0:x1 - X0]
    gz, gx = np.gradient(H); sh = np.clip(0.75 + 0.18 * gz - 0.12 * gx, 0.4, 1.2)
    hmin = H.min(); nz, nx = H.shape
    yt = (np.arange(nz)[:, None] * k - (H - hmin) * s); off = -yt.min() + 5
    Himg = int((nz * k - 0 + off) * px) + 10
    img = np.full((Himg, nx * px, 3), 225, np.uint8)
    for z in range(nz):
        top = ((yt[z] + off) * px).astype(int); bot = int(((z * k) + off + 4) * px)
        for x in range(nx):
            c = (C[z, x] * sh[z, x]).clip(0, 255)
            img[top[x]:max(top[x] + px, bot), x * px:(x + 1) * px] = c
            img[top[x]:top[x] + 1, x * px:(x + 1) * px] = (c * 1.1).clip(0, 255)
    return Image.fromarray(img)
f = ImageFont.truetype('malgun.ttf', 22)
crops = [((4650, 1930, 5000, 2120), '남쪽 덩이 사이'), ((4418, 1621, 4768, 1821), '서쪽 덩이 사이'), ((5380, 1778, 5730, 1978), '동쪽 덩이 둘레'), ((4809, 1354, 5159, 1554), '북쪽 덩이 사이')]  # 모두 남쪽에서 북쪽을 봄
CA, CB = colors(A), colors(B)
rows = []
for (x0, z0, x1, z1), t in crops:
    rows.append((oblique(A['H'], CA, x0, z0, x1, z1), oblique(B['H'], CB, x0, z0, x1, z1), f'{t}  x{x0}–{x1}, z{z0}–{z1}'))
W = max(r[0].width for r in rows)
can = Image.new('RGB', (W * 2 + 20, sum(max(r[0].height, r[1].height) + 40 for r in rows) + 44), 'white'); dr = ImageDraw.Draw(can)
dr.text((8, 8), '14-4 바람 고원 하단 잔물결 다듬기 — 왼쪽 전(정본), 오른쪽 후(작업본), 비스듬히 내려다봄(높이 1칸 = 3화소)', fill='black', font=f)
y = 44
for a, b, t in rows:
    dr.text((8, y), t, fill='black', font=f); can.paste(a, (0, y + 32)); can.paste(b, (W + 20, y + 32)); y += max(a.height, b.height) + 40
can.save(WS/'Preview/14-4/다듬기_전후_비스듬.png')
def shade(H):
    H = np.where(H > -999, H, 70).astype(float); gy, gx = np.gradient(H); sh = np.clip(0.6 + 0.35 * (-gx - gy) / np.sqrt(1 + gx ** 2 + gy ** 2), 0, 1)
    hn = np.clip((H - 60) / 200, 0, 1); return (np.stack([90 + 150 * hn, 120 + 110 * hn, 80 + 80 * hn], -1) * sh[..., None]).clip(0, 255).astype(np.uint8)
a = Image.fromarray(shade(A['H'])); b = Image.fromarray(shade(B['H']))
full = Image.new('RGB', (a.width * 2 + 20, a.height + 40), 'white'); full.paste(a, (0, 40)); full.paste(b, (a.width + 20, 40))
ImageDraw.Draw(full).text((8, 6), '위에서 본 땅 음영 — 왼쪽 전, 오른쪽 후 (x4192–5807, z1200–2415, 위 = 북)', fill='black', font=f)
full.save(WS/'Preview/14-4/다듬기_전후_위.png'); print('저장')
