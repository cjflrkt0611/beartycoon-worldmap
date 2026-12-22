"""22-7 외벽 다듬기 시안(세계에 안 씀): 한 구간을 메모리에서 고쳐 전후 눈높이 그림.
매끈한 수직 담 → 지층 턱(비스듬), 4–16칸 돌출 기둥·홈(위로 넓어짐), 들쭉날쭉한 마루, 턱 위 풀·이끼, 덩굴, 발치 무너진 바위.
python -X utf8 외벽시안.py <이름> x0 x1 z0 z1 눈x 눈z 보는x 보는z [눈높이더함]"""
import sys, importlib.util, numpy as np; from pathlib import Path; from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi
WS = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WS/'Source'))
spec = importlib.util.spec_from_file_location('C', WS/'Source/12-13_공통.py'); C = importlib.util.module_from_spec(spec); spec.loader.exec_module(C)
import b94_lib as L, b31_io as io
name = sys.argv[1]; x0, x1, z0, z1, ex, ez, tx, tz = map(int, sys.argv[2:10]); UP = int(sys.argv[10]) if len(sys.argv) > 10 else 20
Y0, Y1 = -60, 300
V = C.load_box(Path(L.AR), x0, x1, z0, z1, Y0, Y1); T = C.tables(); R = io.REG
def ids(*n): return [R.get(k) for k in n]
T = C.tables()
solid = ~(T['air'][V] | T['plant'][V] | T['fluid'][V] | T['tree'][V]); art = T['art'][V]
hg = np.where(solid.any(0), solid.shape[0]-1-np.argmax(solid[::-1], 0), 0) + Y0                       # 열마다 맨 위 단단한 칸
top = np.percentile(hg, 90); bot = np.percentile(hg, 10)
if len(sys.argv) > 12: top, bot = float(sys.argv[11]), float(sys.argv[12])
mid = (top+bot)/2
sc = solid[:int(top+25-Y0)]; hg = np.where(sc.any(0), sc.shape[0]-1-np.argmax(sc[::-1], 0), 0) + Y0   # 하늘에 뜬 것 빼고
P = ndi.binary_opening(hg > mid, iterations=2)
d = np.where(P, ndi.distance_transform_edt(P), -ndi.distance_transform_edt(~P)).astype(np.float32)   # +안 / -밖
rng = np.random.default_rng(7); Z, X = np.mgrid[z0:z1, x0:x1]
def nz2(s, a):  return (ndi.gaussian_filter(rng.standard_normal((z1-z0, x1-x0)), s)*s*1.9)*a
# 돌출 기둥·홈 (가로 파장 8–24) + 큰 굽이
col = nz2(4, 5.0) + nz2(10, 5.0)
warp = nz2(14, 1.0)*7; lmask = nz2(6, 1.0)
gully = np.clip(-nz2(4, 1.0)-.8, 0, None)*5                                   # 좁은 홈 자리
loc = {}
ys = np.arange(Y0, Y1)
band = (np.abs(d) < 18)
new = V.copy()
STONE = ids('stone', 'andesite', 'stone', 'tuff', 'stone', 'andesite', 'stone', 'cobblestone', 'stone', 'andesite', 'tuff', 'stone')
GR, MOSS, GRAV, VINE = R.get('grass_block', snowy=False), R.get('moss_block'), R.get('gravel'), None
AIR = R.get('air')
zz, xx = np.nonzero(band)
for k in range(len(zz)):
    z, x = zz[k], xx[k]; dd = d[z, x]
    if art[:, z, x].any(): continue
    g0 = int(min(hg[z, x], bot)); h = top-bot
    for y in range(int(bot)+1, int(min(top+6, Y1-1))):
        t = (y-bot)/h                                                            # 0 밑 → 1 마루
        ph = (y + .18*x + .11*z + warp[z, x])/6.5; strata = np.sin(ph + .6*np.sin(ph*.37))                                  # 비스듬한 지층
        ledge = (2.0*np.clip(strata-.6, 0, None)*3)*(lmask[z, x] > -.2) - 1.0*np.clip(-strata-.7, 0, None)*3
        off = col[z, x]*(.6+.6*t) + ledge - gully[z, x]*(.3+1.2*t)               # 홈은 위로 넓어짐
        foot = max(0, (.22-t))*40                                                 # 발치 비탈(무너진 바위)
        crest = -max(0, t-.93)*90*(.5+np.abs(col[z, x])/6)                       # 마루 들쭉날쭉
        want = dd + off + foot + crest > 0
        iy = y-Y0; cur = V[iy, z, x]; cs = solid[iy, z, x]
        if want and not cs and not T['fluid'][cur]: new[iy, z, x] = STONE[int((y + .18*x + .11*z + warp[z, x])/6.5) % len(STONE)]
        elif not want and cs and dd > -2 and not art[iy, z, x]: new[iy, z, x] = AIR
T = C.tables()
# 면 재질 지층 + 턱 위 풀·이끼 + 발치 자갈
S2 = ~(T['air'][new] | T['plant'][new] | T['fluid'][new] | T['tree'][new])
for k in range(len(zz)):
    z, x = zz[k], xx[k]
    if art[:, z, x].any(): continue
    for y in range(int(bot)+1, int(min(top+4, Y1-1))):
        iy = y-Y0
        if not S2[iy, z, x]: continue
        n = C.io.REG.names[new[iy, z, x]] if hasattr(C, 'io') else io.REG.names[new[iy, z, x]]
        if n not in ('stone', 'andesite', 'tuff', 'cobblestone', 'calcite', 'dirt', 'granite', 'diorite', 'deepslate', 'gravel', 'grass_block', 'coarse_dirt'): continue
        up = not S2[iy+1, z, x]
        side = not (S2[iy, z, max(x-1, 0)] and S2[iy, z, min(x+1, X.shape[1]-1)] and S2[iy, max(z-1, 0), x] and S2[iy, min(z+1, Z.shape[0]-1), x])
        if up and y < top-2 and lmask[z, x] > -.5: new[iy, z, x] = MOSS if (x*7+z*3+y) % 5 == 0 else GR
        elif side: new[iy, z, x] = STONE[int((y + .18*x + .11*z + warp[z, x])/6.5) % len(STONE)]
F = lambda s: ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', s)
gy = int(hg[ez-z0, ex-x0]) if (0 <= ez-z0 < hg.shape[0] and 0 <= ex-x0 < hg.shape[1]) else int(bot)
eye = (ex+.5, gy+1.7+UP, ez+.5); look = (tx, (top+bot)/2, tz)
ims = []
for lab, VV in (('지금', V), ('다듬은 시안', new)):
    im = C.eye_img(VV, (x0, Y0, z0), eye, look, size=(640, 380), fov=80, maxd=300)
    ImageDraw.Draw(im).text((8, 6), f'{name} — {lab}', font=F(20), fill='black', stroke_width=3, stroke_fill='white'); ims.append(im)
out = Image.new('RGB', (1288, 380), 'white'); out.paste(ims[0], (0, 0)); out.paste(ims[1], (648, 0))
out.save(WS/f'Editing/22-7/시안_{name}.png'); print('바뀐 칸', int((new != V).sum()), '마루', top, '밑', bot)
