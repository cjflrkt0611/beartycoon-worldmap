"""04-1D 지형 조사: 백업/04-1C r.9.3(04-1C 직전)에서 옛 04-1B C 다리 칸을 백업/04-1 값으로 되돌린 상태의 지면 높이·인공 블록 지도.
r.9.3 안(X 4608–5119, Z 1536–2047)만 읽는다(fallback 끔). 출력: Editing/04-1D_지형.npz, Preview/04-1D_지형조사.png
실행: python -I Source/04-1D_지형.py"""
import sys, json, time
import numpy as np
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from b41_restore import *
from b41_vol import load_box
BX0, BZ0, BX1, BZ1, Y0, Y1 = 4608, 1760, 4900, 2048, 150, 300
V = load_box(BX0, BZ0, BX1, BZ1, Y0, Y1, src=WS/'백업/04-1C', fallback=None)
eo, oldo, _ = load_edits(ED/'04-1B_편집_C다리.npz')
n = 0
for (x, y, z, s), o in zip(eo, oldo):
    if BX0 <= x < BX1 and BZ0 <= z < BZ1 and Y0 <= y < Y1:
        assert V[y-Y0, z-BZ0, x-BX0] == s
        V[y-Y0, z-BZ0, x-BX0] = o; n += 1
P = props()
terr = P['solid'][V] & ~P['plant'][V] & ~P['art'][V]
G = np.where(terr.any(0), Y1-1-np.argmax(terr[::-1], 0), Y0-1)
art = (P['art'][V]).any(0)
wat = P['water'][V].any(0)
np.savez_compressed(ED/'04-1D_지형.npz', G=G, art=art, wat=wat, box=np.array([BX0, BZ0, BX1, BZ1, Y0, Y1]))
print('되돌린 칸', n, 'G범위', G.min(), G.max())
from PIL import Image, ImageDraw
K = 3
def col(g):
    if g >= 241: return (250, 250, 255)
    if g >= 238: return (200, 200, 230)
    if g >= 230: return (150, 170, 200)
    if g >= 222: return (120, 150, 120)
    if g >= 218: return (230, 200, 90)
    if g >= 210: return (160, 120, 60)
    if g >= 200: return (110, 80, 50)
    return (50, 40, 40)
im = Image.new('RGB', ((BX1-BX0)*K, (BZ1-BZ0)*K))
px = im.load()
for z in range(BZ1-BZ0):
    for x in range(BX1-BX0):
        c = col(G[z, x])
        if art[z, x]: c = (255, 0, 0)
        if wat[z, x]: c = (0, 80, 255)
        for a in range(K):
            for b in range(K): px[x*K+a, z*K+b] = c
d = ImageDraw.Draw(im)
for x in range(BX0 - BX0 % 20 + 20, BX1, 20):
    d.line([((x-BX0)*K, 0), ((x-BX0)*K, im.height)], fill=(0, 0, 0)); d.text(((x-BX0)*K+2, 2), str(x), fill=(0, 0, 0))
for z in range(BZ0 - BZ0 % 20 + 20, BZ1, 20):
    d.line([(0, (z-BZ0)*K), (im.width, (z-BZ0)*K)], fill=(0, 0, 0)); d.text((2, (z-BZ0)*K+2), str(z), fill=(0, 0, 0))
im.save(WS/'Preview/04-1D_지형조사.png')
