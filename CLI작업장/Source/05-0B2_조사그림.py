"""05-0B2 조사 그림(읽기만): B2 창 X0–2048 Z0–2560 바닥 재질·구조물·용암·길·눈 지도(1픽셀=2블록). 출력 Preview/05-0B2_조사_재질.png"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from PIL import Image, ImageDraw
from b50_공통 import *
from b50_그림 import label
A, na, ba = load_read('05-0B2_전')
NA = np.array(na, dtype=object)
W = (slice(0, 2560), slice(0, 2048))
g = A['g'][W].astype(np.int32); fl = A['fl'][W]; flv = A['flv'][W]
gid = NA[A['gid'][W]]; cov = NA[A['cov'][W]]
COL = {'grass_block': (95, 140, 70), 'stone': (140, 140, 140), 'andesite': (235, 235, 235), 'smooth_basalt': (60, 60, 70), 'basalt': (85, 85, 95), 'blackstone': (30, 25, 35),
       'podzol': (150, 70, 190), 'coarse_dirt': (245, 140, 30), 'gravel': (190, 175, 160), 'sand': (230, 215, 150), 'tuff': (110, 115, 95), 'cobblestone': (120, 120, 120),
       'dirt_path': (200, 160, 60), 'calcite': (250, 250, 250), 'dirt': (130, 90, 60), 'moss_block': (60, 120, 40), 'snow_block': (255, 255, 255)}
img = np.full(g.shape+(3,), 200, np.float32)
for k, c in COL.items(): img[gid == k] = c
other = ~np.isin(gid, list(COL))
img[other] = (255, 0, 255)
img[cov == 'snow'] = (240, 250, 255)
sh = np.clip(1 + 0.03*(np.gradient(g.astype(np.float32), axis=1) + np.gradient(g.astype(np.float32), axis=0)), 0.6, 1.3)[..., None]
img *= sh
wat = (fl > g) & ~flv; img[wat] = (50, 90, 190); img[(fl > g) & flv] = (255, 60, 0)
im = Image.fromarray(np.uint8(np.clip(img, 0, 255))[::2, ::2])
d = ImageDraw.Draw(im)
for x in range(0, 2049, 512): d.line([(x//2, 0), (x//2, 1280)], fill=(255, 255, 0))
for z in range(0, 2561, 512): d.line([(0, z//2), (1024, z//2)], fill=(255, 255, 0))
for x in range(0, 2048, 256):
    for z in range(0, 2560, 256): d.text((x//2+2, z//2+2), f'{x},{z}', fill=(255, 255, 0))
im.save(PV/'05-0B2_조사_재질.png')
v, c = np.unique(gid[other], return_counts=True)
print(sorted(zip(c, v), reverse=True)[:30])
