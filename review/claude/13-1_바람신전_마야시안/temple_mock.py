"""13-1 시안 ②: 바람신 대신전 — 고원 윤곽을 따라 겹겹이 오르는 석축 계단 성역(마추픽추) + 꼭대기 마야 피라미드 + 둘레 물가.
고원(지면 240↑) 넓이의 약 65%를 신전 기단이 차지. 위에서 본 그림(실제 크기) + 1/3 축소 블록 모형 등각 그림.

구성(실제 크기 기준)
- 맨 아래: 신전 기단 둘레 물가(해자, 폭 8, 깊이 3) — 기단 가장자리를 따라 굽게 돈다
- 계단 성역 5단: 단마다 높이 6, 안으로 14칸 들임. 석축(돌을 쌓은 벽, 회색 화강암 결) + 윗면 풀밭·돌길. 2단 윗면엔 물길과 반사 연못
- 꼭대기 단: 마야 피라미드(밑변 120, 9단, 단 높이 6, 가파른 가운데 큰 계단 서·동 두 곳) + 꼭대기 사당(지붕 볏) — 서쪽(다리 착지 쪽)에서 오른다
- 사당 꼭대기 높이 = 고원 + 5단×6 + 9단×6 + 사당 14 ≈ 고원 위 98칸
실행: python -I temple_mock.py → out/대신전_위.png, out/대신전_모형.png, out/대신전.json
"""
import json, math, os, sys
import numpy as np
from scipy import ndimage as ndi
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'review', 'claude', '07-2_마을건축'))
sys.path.insert(0, os.path.join(ROOT, 'review', 'claude', '07-1_경유구조물'))
H = np.load(os.path.join(ROOT, 'CLI작업장', 'Editing', '13-0', 'H.npy'))
X0, Z0 = 4200, 1000
lab, n = ndi.label(H >= 240)
big = 1 + int(np.argmax(ndi.sum(np.ones_like(H), lab, range(1, n + 1))))
P = ndi.binary_fill_holes(lab == big)
area = int(P.sum())
dist = ndi.distance_transform_edt(P)
r0 = 0
while (dist > r0).sum() > 0.65 * area:
    r0 += 1
T_STEP, T_H, NT = 14, 8, 5
PYR, PYR_T, PYR_H = 150, 9, 7
# 높이장(고원 윗면 기준 상대 높이) + 재질 칸
lvl = np.full(H.shape, -1, np.int16)             # -1 = 성역 밖
for k in range(NT):
    lvl[dist > r0 + k * T_STEP] = k
moat = (dist > r0 - 12) & (dist <= r0) & P
top = lvl == NT - 1
zs, xs = np.nonzero(top)
cz, cx = int(zs.mean()), int(xs.mean())
yy, xx = np.mgrid[0:H.shape[0], 0:H.shape[1]]
cheb = np.maximum(abs(xx - cx), abs(yy - cz))
# 2단 윗면 물길(단 가장자리 안쪽 3–5칸 띠)
canal = (lvl == 1) & (dist > r0 + T_STEP + 3) & (dist <= r0 + T_STEP + 5)
# 위에서 본 그림
img = np.zeros(H.shape + (3,), np.uint8)
a = np.clip((H - 150) / 100, 0, 1)
img[:] = np.stack([a * 90 + 30, a * 100 + 40, a * 80 + 30], -1).astype(np.uint8)
img[P] = [120, 140, 95]
shade = [(150, 150, 140), (165, 165, 155), (180, 178, 168), (195, 192, 182), (208, 205, 195)]
for k in range(NT):
    img[lvl == k] = shade[k]
    edge = (lvl == k) & ~ndi.binary_erosion(lvl >= k, iterations=2)
    img[edge] = [110, 110, 105]
img[moat] = [60, 120, 190]; img[canal] = [70, 140, 210]
for t in range(PYR_T):
    s = PYR // 2 - t * 5
    img[cheb <= s] = [214 - t * 3, 206 - t * 3, 180 - t * 2] if t % 2 == 0 else [200 - t * 3, 192 - t * 3, 170 - t * 2]
img[(cheb <= PYR // 2) & (abs(yy - cz) <= 5) & (xx != cx)] = [236, 232, 214]   # 동서 큰 계단
img[(cheb <= 10)] = [150, 60, 50]                                                  # 꼭대기 사당
im = Image.fromarray(img).crop((450, 450, 1300, 1100))
im = im.resize((im.width * 2, im.height * 2), Image.NEAREST)
d = ImageDraw.Draw(im)
try:
    f = ImageFont.truetype('malgun.ttf', 16)
except OSError:
    f = ImageFont.load_default()
inside = int((lvl >= 0).sum())
d.rectangle([0, 0, im.width, 30], fill=(20, 20, 20))
d.text((8, 6), f'바람신 대신전 시안(위에서) — 신전 기단 {inside:,}칸 = 고원의 {inside / area * 100:.0f}%, 계단 성역 5단 + 마야 피라미드(밑변 {PYR}) + 둘레 물가·2단 물길',
       fill=(255, 255, 255), font=f)
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
im.save(os.path.join(HERE, 'out', '대신전_위.png'))

# ---- 1/3 축소 블록 모형(등각)
from kit2 import Build, stairs, slab, st
from kit import render
import schemlib as _sl
_sl.COL.update({'polished_andesite': (150, 152, 150), 'andesite': (136, 136, 136), 'stone_bricks': (124, 122, 120),
                'tuff_bricks': (98, 104, 96), 'chiseled_tuff_bricks': (98, 104, 96), 'grass_block': (110, 150, 70),
                'moss_block': (90, 120, 50), 'smooth_stone': (165, 165, 160), 'calcite': (226, 224, 218),
                'red_terracotta': (150, 64, 50), 'water': (60, 110, 200), 'mud_bricks': (138, 104, 78), 'hay_block': (200, 170, 50),
                'cobblestone': (122, 122, 122), 'mossy_stone_bricks': (104, 122, 96), 'gold_block': (240, 200, 60),
                'lime_terracotta': (104, 118, 52), 'green_terracotta': (76, 84, 42)})
S = 3
b = Build('대신전 모형', 1)
zmin, zmax, xmin, xmax = np.nonzero(P)[0].min(), np.nonzero(P)[0].max(), np.nonzero(P)[1].min(), np.nonzero(P)[1].max()
for z in range(zmin, zmax + 1, S):
    for x in range(xmin, xmax + 1, S):
        if not P[z, x]:
            continue
        X, Z = (x - cx) // S, (z - cz) // S
        b.b[(X, -1, Z)] = 'grass_block[snowy=false]'
        if moat[z, x]:
            b.b[(X, -1, Z)] = 'water[level=0]'
            continue
        k = lvl[z, x]
        if k < 0:
            continue
        h = (k + 1) * T_H // S
        edge = not all(lvl[min(zz, H.shape[0] - 1), min(xx_, H.shape[1] - 1)] >= k for zz, xx_ in ((z + S, x), (z - S, x), (z, x + S), (z, x - S)))
        for y in range(0, h):
            b.b[(X, y, Z)] = ('mossy_stone_bricks' if (X + y + Z) % 7 == 0 else 'polished_andesite' if (X * 3 + y + Z) % 4 else 'andesite') if edge else 'cobblestone'
        cb = max(abs(X), abs(Z))
        pool = (k == NT - 1 and PYR // 2 // S + 2 < cb <= PYR // 2 // S + 7 and not (abs(X) <= 2 or abs(Z) <= 2))   # 피라미드 둘레 반사 연못(둑길 4곳)
        top_ = 'water[level=0]' if (canal[z, x] or pool) else ('smooth_stone' if (abs(X) <= 2 or abs(Z) <= 2) else
                ('moss_block' if (X * 7 + Z * 3) % 11 == 0 else 'polished_andesite' if (X + Z) % 2 else 'stone_bricks'))
        b.b[(X, h, Z)] = top_
        if canal[z, x]:
            b.b[(X, h - 1, Z)] = 'polished_andesite'
base_h = NT * T_H // S
ph = PYR // S
for t in range(PYR_T):
    s = (PYR // 2 - t * 5) // S
    for X in range(-s, s + 1):
        for Z in range(-s, s + 1):
            for y in range(base_h + t * PYR_H // S, base_h + (t + 1) * PYR_H // S):
                edge = max(abs(X), abs(Z)) == s
                b.b[(X, y, Z)] = ('calcite' if (y % 2) else 'smooth_stone') if edge else 'stone_bricks'
ytop = base_h + PYR_T * PYR_H // S
L_ = ytop - base_h                                                    # 동·서 큰 계단: 피라미드 앞으로 튀어나온 가파른 계단(1칸에 1단)
for side in (-1, 1):
    for k in range(L_ + 1):
        X = side * (3 + L_ - k)
        y = base_h + k
        for Z in range(-2, 3):
            b.b[(X, y, Z)] = stairs('smooth_stone', 'east' if side < 0 else 'west') if abs(Z) < 2 else 'calcite'
            for yy_ in range(base_h, y):
                b.b[(X, yy_, Z)] = 'stone_bricks'
            for yy_ in range(y + 1, y + 4):
                if abs(Z) < 2:
                    b.b.pop((X, yy_, Z), None)
for X in range(-3, 4):                                               # 꼭대기 사당 + 지붕 볏
    for Z in range(-3, 4):
        for y in range(ytop, ytop + 4):
            if max(abs(X), abs(Z)) == 3:
                b.b[(X, y, Z)] = 'red_terracotta' if y == ytop + 3 else 'calcite'
        b.b[(X, ytop + 4, Z)] = 'stone_bricks'
for y in range(ytop + 5, ytop + 9):
    for Z in range(-2, 3):
        if (y + Z) % 2 == 0 or y == ytop + 8:
            b.b[(0, y, Z)] = 'calcite'
b.b[(0, ytop + 1, 3)] = None; b.b[(0, ytop, 3)] = None
b.b = {k: v for k, v in b.b.items() if v is not None}
render(b.b, os.path.join(HERE, 'out', '대신전_모형.png'), '바람신 대신전 1/3 축소 모형(석축 5단 성역 + 마야 피라미드 + 물가)', a=3)
near = {k: v for k, v in b.b.items() if abs(k[0]) <= 48 and abs(k[2]) <= 40}
render(near, os.path.join(HERE, 'out', '대신전_모형_가운데.png'), '바람신 대신전 1/3 축소 모형 — 가운데 가까이(피라미드·연못·석축 단)', a=9)
json.dump(dict(고원넓이=area, 신전기단=inside, 비율=round(inside / area, 3), 중심=(cx + X0, cz + Z0), 들임=r0,
               단=NT, 단높이=T_H, 피라미드밑변=PYR, 꼭대기높이_고원위=NT * T_H + PYR_T * PYR_H + 14),
          open(os.path.join(HERE, 'out', '대신전.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok', inside, area, cx + X0, cz + Z0)
