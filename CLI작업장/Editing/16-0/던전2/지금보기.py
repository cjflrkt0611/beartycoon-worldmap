"""(임시) 기계 1 둘레 위에서 본 지금 모습 + 지은 것 높이. → 지금_위.png"""
import os, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
d = np.load(os.path.join(HERE, '판독_d2.npz')); V = d['V']; X0, Z0 = int(d['X0']), int(d['Z0'])
K = json.load(open(os.path.join(HERE, 'names_d2.json'), encoding='utf8')); B = [k.split('[')[0].replace('minecraft:', '') for k in K]
x0, x1, z0, z1 = 4700, 4790, 3075, 3190; s = 9
FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 11)
im = Image.new('RGB', ((x1 - x0 + 1) * s + 60, (z1 - z0 + 1) * s + 40), 'white'); dr = ImageDraw.Draw(im)
COL = {'sand': (225, 205, 150), 'oxidized_copper': (80, 160, 130), 'oxidized_cut_copper': (70, 140, 115), 'weathered_copper': (110, 150, 110), 'deepslate_tiles': (50, 50, 55),
       'polished_deepslate': (75, 75, 80), 'polished_blackstone_bricks': (40, 35, 40), 'vine': (40, 120, 40), 'moss_carpet': (90, 140, 50), 'cobblestone': (130, 130, 130),
       'black_stained_glass': (20, 20, 20), 'chest': (200, 140, 30), 'dead_bush': (150, 110, 60), 'cactus': (60, 140, 60), 'terracotta': (160, 90, 60), 'water': (60, 120, 220)}
for x in range(x0, x1 + 1):
    for z in range(z0, z1 + 1):
        col = V[:, z - Z0, x - X0]
        nz = [i for i in range(len(col)) if B[col[i]] not in ('air', 'cave_air')]
        y = max(nz); b = B[col[y]]
        c = COL.get(b, (255, 0, 255)); sh = (y - 64 - 60) * 6
        c = tuple(max(0, min(255, v + sh)) for v in c)
        dr.rectangle([30 + (x - x0) * s, 20 + (z - z0) * s, 30 + (x - x0 + 1) * s - 1, 20 + (z - z0 + 1) * s - 1], fill=c)
        if b not in ('sand',) and (x + z) % 2 == 0 and (x - x0) % 3 == 0 and (z - z0) % 3 == 0:
            pass
for x in range(x0, x1 + 1, 10): dr.text((30 + (x - x0) * s, 4), str(x), fill='black', font=FS)
for z in range(z0, z1 + 1, 10): dr.text((0, 20 + (z - z0) * s), str(z), fill='black', font=FS)
dr.rectangle([30 + (4716 - x0) * s, 20 + (3084 - z0) * s, 30 + (4764 - x0) * s, 20 + (3124 - z0) * s], outline=(255, 0, 0), width=2)
im.save(os.path.join(HERE, '지금_위.png'))
# 지면 높이 표(기계 북쪽 끝)
for z in range(3120, 3150):
    row = []
    for x in range(4730, 4760):
        col = V[:, z - Z0, x - X0]; nz = [i for i in range(len(col)) if B[col[i]] not in ('air', 'cave_air')]; y = max(nz)
        row.append(f'{y-64:2d}{B[col[y]][:2]}')
    print(z, ' '.join(row))
