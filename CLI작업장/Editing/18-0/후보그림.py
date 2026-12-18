"""18-0 검수 후보 그림(읽기만): 자리마다 남쪽에서 본 옆모습·위에서 본 모습. 뜬 무리(26방으로 땅에 안 이어진 것, 풀 제외)는 빨강.
python -I -X utf8 후보그림.py <출력.png> "이름|x|y|z|반폭|높이아래|높이위" ..."""
import sys
from pathlib import Path
WS = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WS/'Source'))
import numpy as np, b94_lib as L, b31_io as io, scan151
from scipy import ndimage as ndi
from PIL import Image, ImageDraw, ImageFont
F = ImageFont.truetype('malgun.ttf', 15)
def col(n):
    if n.endswith('leaves'): return (60, 125, 45)
    if n.endswith(('_log', '_wood')): return (105, 80, 50)
    if 'grass_block' in n: return (100, 150, 70)
    if n in ('dirt', 'coarse_dirt', 'rooted_dirt', 'podzol', 'mud'): return (125, 90, 60)
    if 'sand' in n: return (215, 200, 140)
    if n in ('water',): return (60, 100, 200)
    if 'snow' in n: return (240, 240, 245)
    if 'glass' in n: return (150, 210, 240)
    if 'gold' in n: return (240, 200, 40)
    h = abs(hash(n)) % 60; return (120+h, 120+h//2, 115+h//3)
tiles = []
for spec in sys.argv[2:]:
    nm, x, y, z, r, d, u = spec.split('|'); x, y, z, r, d, u = map(int, (x, y, z, r, d, u))
    V, (ox, oz) = L.read_box(x-r, z-r, x+r, z+r); T = scan151.tables()
    sub = V[y-d+64:y+u+65, z-r-oz:z+r-oz+1, x-r-ox:x+r-ox+1]
    solid = ~(T['air'][sub] | T['plant'][sub]); fl = T['fluid'][sub]
    lab, n = ndi.label(solid, np.ones((3, 3, 3)))
    edge = set(np.unique(lab[0])) | set(np.unique(lab[:, 0])) | set(np.unique(lab[:, -1])) | set(np.unique(lab[:, :, 0])) | set(np.unique(lab[:, :, -1]))
    edge |= set(np.unique(lab[fl[:, :, :] & False])); flo = solid & ~np.isin(lab, list(edge))
    names = np.array(io.REG.names)
    H, Z, X = sub.shape; s = max(2, min(8, 360 // max(X, H)))
    front = Image.new('RGB', (X*s, H*s), (235, 240, 245)); dr = ImageDraw.Draw(front)
    for xx in range(X):
        for yy in range(H):
            line = solid[yy, :, xx]
            if not line.any(): continue
            zz = int(np.argmax(line)); c = (230, 30, 30) if flo[yy, :, xx].any() else col(names[sub[yy, zz, xx]])
            dr.rectangle([xx*s, (H-1-yy)*s, xx*s+s-1, (H-1-yy)*s+s-1], fill=c)
    top = Image.new('RGB', (X*s, Z*s), (235, 240, 245)); dt = ImageDraw.Draw(top)
    for zz in range(Z):
        for xx in range(X):
            line = solid[:, zz, xx]
            if not line.any(): continue
            yy = H-1-int(np.argmax(line[::-1])); c = (230, 30, 30) if flo[:, zz, xx].any() else col(names[sub[yy, zz, xx]])
            dt.rectangle([xx*s, zz*s, xx*s+s-1, zz*s+s-1], fill=c)
    w = front.width + top.width + 30; h = max(front.height, top.height) + 26
    t = Image.new('RGB', (w, h), 'white'); ImageDraw.Draw(t).text((4, 3), f'{nm}  /tp 중심 {x} {y} {z}  뜬 칸 {int(flo.sum())}  (왼쪽: 남쪽에서 / 오른쪽: 위에서, 위=북)', fill=(0, 0, 0), font=F)
    t.paste(front, (0, 24)); t.paste(top, (front.width+30, 24)); tiles.append(t)
W = max(t.width for t in tiles); out = Image.new('RGB', (W, sum(t.height+8 for t in tiles)), 'white'); yy = 0
for t in tiles: out.paste(t, (0, yy)); yy += t.height+8
out.save(sys.argv[1]); print(out.size)
