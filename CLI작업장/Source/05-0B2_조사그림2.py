"""05-0B2 조사 그림 2(읽기만): 확대 5곳(1블록=1픽셀 300×300) + 지역 번호·03-1 핵심층·구조물 지도. 출력 Preview/05-0B2_조사_확대.png, 05-0B2_조사_지역.png"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from b50_공통 import *
A, na, ba = load_read('05-0B2_전')
NA = np.array(na, dtype=object)
COL = {'grass_block': (95, 140, 70), 'stone': (140, 140, 140), 'andesite': (235, 235, 235), 'smooth_basalt': (60, 60, 70), 'basalt': (85, 85, 95), 'blackstone': (30, 25, 35),
       'podzol': (150, 70, 190), 'coarse_dirt': (245, 140, 30), 'gravel': (190, 175, 160), 'sand': (230, 215, 150), 'tuff': (110, 115, 95), 'cobblestone': (120, 120, 120),
       'dirt_path': (200, 160, 60), 'calcite': (250, 250, 250), 'dirt': (130, 90, 60), 'moss_block': (60, 120, 40), 'snow_block': (255, 255, 255), 'clay': (150, 160, 190)}
def mat(x0, z0, n=300):
    s = (slice(z0, z0+n), slice(x0, x0+n)); g = A['g'][s].astype(np.float32); gid = NA[A['gid'][s]]; cov = NA[A['cov'][s]]
    img = np.full((n, n, 3), 200, np.float32)
    for k, c in COL.items(): img[gid == k] = c
    img[~np.isin(gid, list(COL))] = (255, 0, 255)
    img[cov == 'snow'] = img[cov == 'snow']*0.3 + 180
    img *= np.clip(1 + 0.04*(np.gradient(g, axis=1) + np.gradient(g, axis=0)), 0.5, 1.4)[..., None]
    fl = A['fl'][s]; img[(fl > A['g'][s]) & ~A['flv'][s]] = (50, 90, 190); img[(fl > A['g'][s]) & A['flv'][s]] = (255, 60, 0)
    im = Image.fromarray(np.uint8(np.clip(img, 0, 255))); ImageDraw.Draw(im).text((3, 3), f'X{x0} Z{z0}', fill=(255, 255, 0)); return im
crops = [(700, 300), (1450, 1400), (250, 1050), (1750, 1500), (100, 650), (1700, 1850)]
c = Image.new('RGB', (3*306, 2*306), (255, 255, 255))
for i, (x, z) in enumerate(crops): c.paste(mat(x, z), ((i % 3)*306, (i//3)*306))
c.save(PV/'05-0B2_조사_확대.png')
RM = region_map()[0][:2560, :2048]
core = np.load(ED/'03-2A_진단.npz')['core31'][:2560, :2048]
pal = {0: (0, 0, 0), 1: (200, 80, 60), 2: (40, 120, 40), 3: (220, 150, 40), 101: (120, 200, 120), 104: (90, 90, 200), 111: (230, 200, 90)}
img = np.zeros(RM.shape+(3,), np.uint8)
for k, v in pal.items(): img[RM == k] = v
img[core] = img[core]//2 + np.array([0, 0, 120], np.uint8)
gid = NA[A['gid'][:2560, :2048]]; cov = NA[A['cov'][:2560, :2048]]
EXC = ('planks', 'slab', 'stairs', 'bricks', 'wall', 'glass', 'concrete', 'polished', 'chiseled', 'cut_', 'smooth_stone', 'hay', 'fence', 'lantern', 'torch', 'door', 'campfire', 'iron_bars', 'chain')
names_ex = [n for n in na if any(k in n for k in EXC)]
st = np.isin(gid, names_ex) | np.isin(cov, names_ex)
img[ndi.binary_dilation(st, iterations=3)] = (255, 0, 255)
im = Image.fromarray(img[::2, ::2]); im.save(PV/'05-0B2_조사_지역.png')
zz, xx = np.nonzero(st)
lab, n = ndi.label(ndi.binary_dilation(st, iterations=8))
objs = ndi.find_objects(lab); sz = np.bincount(lab.ravel())
print('구조물 덩어리', [(s[1].start, s[0].start, s[1].stop, s[0].stop, int(sz[j+1])) for j, s in enumerate(objs) if sz[j+1] > 300][:40])
print('구조물 이름', {k: int(((gid == k) | (cov == k)).sum()) for k in names_ex})
print('core31 칸', int(core.sum()), '화산 안', int((core & (RM == 1)).sum()))
