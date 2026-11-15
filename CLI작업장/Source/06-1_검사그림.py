"""06-1 자동 검사 그림(읽기만): 전체 음영 위에 곧은 절벽(빨강)·도장 24↑(노랑)·원뿔 후보(분홍 원)·거울 창(하늘)·KEEP(어둡게).
인자: 전|후 [x0 z0 x1 z1 배율 이름]  → Preview/06-1_검사_<이름>_<태그>.png
실행: python -I Source/06-1_검사그림.py 전"""
import sys, json, importlib.util
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'; QA = WS/'QA'; PV = WS/'Preview'
spec = importlib.util.spec_from_file_location('sh', WS/'Source/06-1_음영.py'); sh = importlib.util.module_from_spec(spec); spec.loader.exec_module(sh)
tag = sys.argv[1]
J = json.loads((QA/f'06-1_자동검사_{tag}.json').read_text(encoding='utf8'))
g, water = sh.load(tag)
KEEP = np.load(ED/'06-1_고정잠금.npz')['KEEP']
if len(sys.argv) > 2: x0, z0, x1, z1 = map(int, sys.argv[2:6]); sc = float(sys.argv[6]); nm = sys.argv[7]
else: x0, z0, x1, z1, sc, nm = 0, 0, 4096, 5120, 0.25, '전체'
step = max(1, int(round(1/sc))) if sc < 1 else 1
gg = g[z0:z1:step, x0:x1:step]; ww = water[z0:z1:step, x0:x1:step]
rgb = sh.shade(gg, ww).astype(np.float32)
k = KEEP[z0:z1:step, x0:x1:step]; rgb[k] *= 0.6
im = Image.fromarray(rgb.astype(np.uint8))
if sc > 1: im = im.resize((int((x1-x0)*sc), int((z1-z0)*sc)), Image.NEAREST)
s = sc if sc > 1 else 1/step
d = ImageDraw.Draw(im)
def P(x, z): return ((x-x0)*s, (z-z0)*s)
VEC = {'동서': (1, 0), '남북': (0, 1), '대각/': (-1, 1), '대각\\': (1, 1)}
for c in J['곧은절벽24']['목록']:
    x, z = c['자리']; L = c['길이']; key = [k_ for k_ in VEC if c['방향'].startswith(k_)][0]; vx, vz = VEC[key]
    d.line([P(x, z), P(x-vx*L, z-vz*L)], fill=(255, 30, 30), width=3)
for c in J['도장테두리12']['목록']:
    if c['길이'] < 24: continue
    x, z = c['자리']; L = c['길이']; vx, vz = VEC[c['방향']]
    d.line([P(x, z), P(x-vx*L, z-vz*L)], fill=(255, 230, 0), width=2)
for c in J['원뿔후보']:
    x, z, _ = c['꼭대기']; px, pz = P(x, z); d.ellipse((px-8, pz-8, px+8, pz+8), outline=(255, 80, 200), width=2)
for m in J['거울대칭창']['목록']:
    x, z = m['자리']; px, pz = P(x, z); r = 64*s; d.rectangle((px-r, pz-r, px+r, pz+r), outline=(80, 220, 255), width=1)
im.save(PV/f'06-1_검사_{nm}_{tag}.png')
print(im.size)
