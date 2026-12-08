"""15-2 나무 배정: 지역 범위 판독(읽기만). 15-1 모자이크(바이옴 4칸 해상도·땅 높이·나무 칸) + 길 + 설치 상자로 지도 그림.
python -I -X utf8 r0_범위.py <x0> <z0> <x1> <z1> <이름>"""
import sys, json, collections
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장')
HERE = Path(__file__).resolve().parent
x0, z0, x1, z1 = [int(v) for v in sys.argv[1:5]]; nm = sys.argv[5]
d = np.load(WS/'Editing/15-1/모자이크_후.npz')
bn = [str(s) for s in d['bnames']]
g = d['gbio']   # (1500,1500) [z/4, x/4]
hg = d['hg'][z0:z1, x0:x1].astype(np.float32); hf = d['hf'][z0:z1, x0:x1]; tree = d['tree'][z0:z1, x0:x1]; art = d['art'][z0:z1, x0:x1]
B = np.repeat(np.repeat(g[z0//4:z1//4, x0//4:x1//4], 4, 0), 4, 1)[:z1-z0, :x1-x0]
R = np.load(WS/'Editing/15-2/조사/road_all.npy')[z0:z1, x0:x1]
cnt = collections.Counter(B.ravel().tolist())
print('바이옴 칸', [(bn[k] if k >= 0 else '?', v) for k, v in cnt.most_common()])
rng = np.random.RandomState(3)
pal = {}
for k in cnt:
    n = bn[k] if 0 <= k < len(bn) else '?'
    pal[k] = {'beartycoon:maple': (230, 90, 40), 'beartycoon:amber': (240, 170, 40), 'beartycoon:copper': (200, 120, 60), 'beartycoon:russet': (170, 70, 50),
              'beartycoon:olive': (150, 150, 60), 'beartycoon:old_lakebed': (120, 110, 90), 'minecraft:dark_forest': (40, 90, 40), 'minecraft:forest': (70, 140, 60),
              'minecraft:pale_garden': (170, 175, 165), 'minecraft:meadow': (140, 200, 110), 'minecraft:plains': (150, 190, 90), 'minecraft:flower_forest': (190, 120, 200),
              'minecraft:river': (60, 100, 220), 'minecraft:swamp': (80, 110, 70), 'minecraft:cherry_grove': (240, 170, 200), 'minecraft:windswept_hills': (130, 140, 130),
              'minecraft:taiga': (60, 110, 90), 'minecraft:snowy_plains': (235, 240, 245), 'minecraft:snowy_slopes': (220, 225, 235), 'minecraft:stony_peaks': (150, 150, 150),
              'minecraft:sunflower_plains': (210, 210, 80), 'minecraft:grove': (180, 210, 200), 'minecraft:snowy_taiga': (190, 210, 210)}.get(n, tuple(rng.randint(60, 230, 3)))
col = np.array([pal[k] for k in B.ravel().tolist()], np.float32).reshape(B.shape+(3,))
dx = np.gradient(hg, axis=1); dz = np.gradient(hg, axis=0); sh = np.clip(0.75+(-dx-dz)*0.06, 0.4, 1.2)
col *= sh[..., None]
col[hf > hg] = (50, 80, 200)
col[tree] = col[tree]*0.55
col[R] = (255, 230, 0); col[art] = (255, 0, 255)
im = Image.fromarray(np.clip(col, 0, 255).astype(np.uint8))
D = ImageDraw.Draw(im)
for b in json.load(open(WS/'Editing/15-1/나무시안/설치상자.json', encoding='utf8')):
    a, c, e, f = b['box'][:4]
    if e < x0 or a > x1 or f < z0 or c > z1: continue
    D.rectangle([a-x0, c-z0, e-x0, f-z0], outline=(255, 0, 0))
    D.text((a-x0+2, c-z0+2), b['n'], fill=(255, 0, 0))
for gx in range((x0//100+1)*100, x1, 100):
    D.line([gx-x0, 0, gx-x0, 6], fill=(0, 0, 0)); D.text((gx-x0+1, 6), str(gx), fill=(0, 0, 0))
for gz in range((z0//100+1)*100, z1, 100):
    D.line([0, gz-z0, 6, gz-z0], fill=(0, 0, 0)); D.text((8, gz-z0-5), str(gz), fill=(0, 0, 0))
lg = Image.new('RGB', (im.width, 18*((len(cnt)+3)//4)+6), (255, 255, 255)); L = ImageDraw.Draw(lg)
for i, (k, v) in enumerate(cnt.most_common()):
    n = bn[k] if 0 <= k < len(bn) else '?'
    L.rectangle([6+(i % 4)*260, 4+(i//4)*18, 20+(i % 4)*260, 16+(i//4)*18], fill=pal[k]); L.text((24+(i % 4)*260, 4+(i//4)*18), f'{n.split(":")[1] if ":" in n else n} {v}', fill=(0, 0, 0))
out = Image.new('RGB', (im.width, im.height+lg.height), (255, 255, 255)); out.paste(im, (0, 0)); out.paste(lg, (0, im.height))
out.save(HERE/f'범위_{nm}.png'); print(HERE/f'범위_{nm}.png', out.size)
