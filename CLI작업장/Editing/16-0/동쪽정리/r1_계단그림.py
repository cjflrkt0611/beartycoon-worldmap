"""19-2 계단 줄 전후 그림(읽기만): 위에서 본 전/후(두 줄로 나눔), 눈높이 전/후.
python r1_계단그림.py [전부|조각]"""
import sys, json, importlib.util
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import numpy as np, b94_lib as L, b31_io as io
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
FT = ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', 15)
HERE = Path(__file__).parent; PV = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Preview\16-0')
spec = importlib.util.spec_from_file_location('v0', HERE.parent/'설계시안/v0_눈높이.py'); v0 = importlib.util.module_from_spec(spec); spec.loader.exec_module(v0)
MODE = sys.argv[1] if len(sys.argv) > 1 else '조각'
tag = '' if MODE == '전부' else '_조각'
cells = json.load(open(HERE/f'계단_칸{tag}.json', encoding='utf8'))['칸']
XA, ZA, XB, ZB = 4300, 2380, 5400, 2660
V, (X0, Z0) = L.read_box(XA, ZA, XB, ZB)
Vn = V.copy()
for c in cells: Vn[c['y']+64, c['z']-Z0, c['x']-X0] = io.REG.get(c['후'].split('[')[0])
NM = io.REG.names
COL = {'grass_block': (95, 150, 60), 'sand': (219, 207, 163), 'red_sand': (190, 102, 33), 'terracotta': (152, 94, 67), 'gravel': (136, 126, 120), 'stone': (125, 125, 125), 'andesite': (136, 136, 136),
       'dirt': (134, 96, 67), 'coarse_dirt': (119, 85, 59), 'podzol': (91, 63, 24), 'stone_brick_stairs': (235, 235, 235), 'water': (50, 90, 190), 'snow_block': (240, 245, 250)}
def maps(V):
    soft = np.array([n in ('air', 'cave_air', 'void_air', 'water') or n in ('short_grass', 'tall_grass', 'fern', 'large_fern', 'leaf_litter', 'bush', 'firefly_bush', 'short_dry_grass', 'tall_dry_grass', 'dead_bush', 'snow') or n.endswith(('tulip', 'flower')) or n in ('dandelion', 'poppy', 'cornflower', 'oxeye_daisy', 'azure_bluet') for n in io.REG.names])
    wat = np.array([n == 'water' for n in io.REG.names])
    t = 383-np.argmax(~soft[V][::-1], 0); T = np.take_along_axis(V, t[None], 0)[0]
    w = wat[V]; wt = np.where(w.any(0), 383-np.argmax(w[::-1], 0), -999+64)
    nm = np.array(io.REG.names)[T]; rgb = np.zeros(T.shape+(3,), float)+(150, 150, 120)
    for k, c in COL.items(): rgb[nm == k] = c
    return (t-64).astype(int), rgb, (wt-64).astype(int), nm
H0, C0, W0, N0 = maps(V); H1, C1, W1, N1 = maps(Vn)
def top_img(H, C, x0, x1, z0, z1, sc=2):
    h = H[z0-Z0:z1-Z0, x0-X0:x1-X0].astype(float); c = C[z0-Z0:z1-Z0, x0-X0:x1-X0].copy()
    gx = np.zeros_like(h); gx[:, 1:] = h[:, 1:]-h[:, :-1]; gz = np.zeros_like(h); gz[1:] = h[1:]-h[:-1]
    c *= np.clip(1+0.10*(gx+gz), 0.55, 1.5)[..., None]
    im = Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)).resize(((x1-x0)*sc, (z1-z0)*sc), Image.NEAREST)
    dr = ImageDraw.Draw(im)
    for x in range((x0//50+1)*50, x1, 50): dr.line(((x-x0)*sc, 0, (x-x0)*sc, 6), fill=(0, 0, 0)); dr.text(((x-x0)*sc+2, 6), str(x), fill=(0, 0, 0))
    for z in range((z0//20+1)*20, z1, 20): dr.line((0, (z-z0)*sc, 6, (z-z0)*sc), fill=(0, 0, 0)); dr.text((8, (z-z0)*sc-5), str(z), fill=(0, 0, 0))
    return im
# 위: 4380-4860, 4850-5330 두 토막, 각 전/후 위아래
segs = [(4380, 4860), (4850, 5330)]; z0, z1 = 2480, 2580; sc = 2
ims = []
for a, b in segs:
    for H, C, lab in ((H0, C0, '전'), (H1, C1, '후')):
        im = top_img(H, C, a, b, z0, z1, sc); ImageDraw.Draw(im).text((im.width-150, 4), f'{lab} {a}-{b}', fill=(0, 0, 0), font=FT); ims.append(im)
W = max(i.width for i in ims); out = Image.new('RGB', (W, sum(i.height+6 for i in ims)), (255, 255, 255)); y = 0
for i in ims: out.paste(i, (0, y)); y += i.height+6
out.save(PV/f'동쪽정리_계단줄_위{tag}.png')
# 눈높이: 줄 남쪽 들에서 북동으로 줄을 비스듬히 봄 / 서쪽 끝에서 동쪽으로 줄을 따라 봄
views = [((4560, None, 2590), -60, '남쪽 들에서 북동'), ((5040, None, 2572), -158, '동쪽 토막 남쪽에서 서북서(줄을 따라)')]
pane = []
for (cx, _, cz), yaw, lab in views:
    cy = H0[cz-Z0, cx-X0]+1.62+1
    row = []
    for H, C, W_, nm in ((H0, C0, W0, '전'), (H1, C1, W1, '후')):
        im = v0.render(H, C, W_, (X0, Z0), (cx+0.5, cy, cz+0.5), yaw, pitch=-6, size=(760, 420), R=240, fog=360)
        ImageDraw.Draw(im).text((8, 8), f'{nm} · {lab} · 눈 ({cx},{int(cy)},{cz})', fill=(0, 0, 0), font=FT); row.append(im)
    r = Image.new('RGB', (1530, 420), (255, 255, 255)); r.paste(row[0], (0, 0)); r.paste(row[1], (770, 0)); pane.append(r)
out = Image.new('RGB', (1530, 850), (255, 255, 255)); out.paste(pane[0], (0, 0)); out.paste(pane[1], (0, 430))
out.save(PV/f'동쪽정리_계단줄_눈높이{tag}.png'); print('그림 끝')
