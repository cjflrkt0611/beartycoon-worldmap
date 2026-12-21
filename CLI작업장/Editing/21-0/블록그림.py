"""블록 상자 비스듬히 본 그림(잎·풀 숨김). 고칠 목록을 얹은 '후'와 나란히. 
python 블록그림.py 출력.png 목록.json x0 z0 x1 z1 y0 y1 [방향 0-3] [표시]"""
import sys, json; from pathlib import Path
WS = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WS/'Source'))
import numpy as np, b94_lib as L, b31_io as io, scan151; from PIL import Image, ImageDraw, ImageFont
out, lst = sys.argv[1], sys.argv[2]; x0, z0, x1, z1, y0, y1 = map(int, sys.argv[3:9]); rot = int(sys.argv[9]) if len(sys.argv) > 9 else 0; mark = len(sys.argv) > 10
V, (ox, oz) = L.read_box(x0, z0, x1, z1); T = scan151.tables(); NM = np.array(io.REG.names).astype(str); V = V[y0+64:y1+65, z0-oz:z1-oz+1, x0-ox:x1-ox+1]
FX = json.load(open(lst, encoding='utf8')) if lst != '-' else []
def col(n, NM=None):
    if n.endswith(('_log', '_wood')): return (96, 70, 44)
    if n == 'grass_block': return (98, 160, 70)
    if n in ('podzol',): return (120, 92, 50)
    if n in ('moss_block', 'moss_carpet'): return (90, 130, 50)
    if n == 'rooted_dirt': return (150, 105, 80)
    if 'dirt' in n or n == 'mud': return (134, 96, 66)
    if n in ('water', 'bubble_column'): return (64, 110, 210)
    if 'snow' in n: return (235, 240, 245)
    if n == 'bone_block': return (226, 218, 190)
    if n == 'calcite': return (240, 240, 232)
    if n == 'dripstone_block': return (150, 118, 96)
    if n == 'tuff': return (110, 112, 100)
    if n == 'vine': return (60, 120, 40)
    if n in ('clay',): return (160, 166, 180)
    if n == 'gravel': return (140, 132, 128)
    if 'sand' in n: return (220, 205, 150)
    return (128, 128, 128)
def draw(V, newm):
    T = scan151.tables(); NM = np.array(io.REG.names).astype(str); hide = (T['air'] | T['plant'] | T['leaf']) & ~np.char.startswith(NM, 'vine'); H = hide[V]; ny, nz, nx = V.shape
    V = np.rot90(V, rot, (1, 2)); H = np.rot90(H, rot, (1, 2)); NW = np.rot90(newm, rot, (1, 2)); ny, nz, nx = V.shape
    s = 6; W = (nx+nz)*s+20; Hh = (nx+nz)*s//2+ny*s+20; im = Image.new('RGB', (W, Hh), (200, 222, 240)); d = ImageDraw.Draw(im)
    P = np.pad(H, 1, constant_values=True)
    vis = ~H & (P[2:, 1:-1, 1:-1] | P[1:-1, 2:, 1:-1] | P[1:-1, 1:-1, 2:])
    ys, zs, xs = np.nonzero(vis); o = np.lexsort((ys, xs+zs)); cache = {}
    for i in o:
        y, z, x = ys[i], zs[i], xs[i]; c = cache.get(V[y, z, x]) or cache.setdefault(V[y, z, x], col(str(io.REG.names[V[y, z, x]])))
        if mark and NW[y, z, x]: c = (240, 200, 40)
        px = (x-z)*s+nz*s+10; py = (x+z)*s//2-y*s+ny*s+10
        top = [(px, py), (px+s, py+s//2), (px, py+s), (px-s, py+s//2)]
        d.polygon(top, fill=c)
        d.polygon([(px-s, py+s//2), (px, py+s), (px, py+2*s), (px-s, py+s+s//2)], fill=tuple(int(q*.72) for q in c))
        d.polygon([(px, py+s), (px+s, py+s//2), (px+s, py+s+s//2), (px, py+2*s)], fill=tuple(int(q*.86) for q in c))
    return im
nm = np.zeros(V.shape, bool); A = draw(V, nm); W2 = V.copy()
for f in FX:
    y, z, x = f['y']-y0, f['z']-z0, f['x']-x0
    if 0 <= y < V.shape[0] and 0 <= z < V.shape[1] and 0 <= x < V.shape[2]:
        k = f['후']; nmk = k if '[' in k else k
        W2[y, z, x] = io.REG.get(nmk.split('[')[0]); nm[y, z, x] = f['후'] != 'minecraft:dirt' or True
B = draw(W2, nm); w, h = A.size; C = Image.new('RGB', (w*2+10, h+30), 'white'); C.paste(A, (0, 30)); C.paste(B, (w+10, 30))
f = ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', 22); dd = ImageDraw.Draw(C); dd.text((10, 2), '지금', fill='black', font=f); dd.text((w+20, 2), '다듬은 뒤' + (' (새 흙 노랑)' if mark else ''), fill='black', font=f)
C.save(out); print(C.size)
