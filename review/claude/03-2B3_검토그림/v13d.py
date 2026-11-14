import os, sys, pickle, numpy as np
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__))
out = pickle.load(open(os.path.join(D, 'b3_cols.pkl'), 'rb'))
X0, X1, Z0, Z1 = 2048, 6144, 1536, 4608
def grid(tag, k):
    A = np.full((Z1-Z0, X1-X0), '', object) if k < 3 else np.zeros((Z1-Z0, X1-X0), np.int16)
    for (t, f), v in out.items():
        if t != tag: continue
        rx, rz = map(int, f.split('.')[1:3]); x, z = rx*512-X0, rz*512-Z0
        if 0 <= x < A.shape[1] and 0 <= z < A.shape[0]: A[z:z+512, x:x+512] = v[k]
    return A
BC = {'plains': (110, 180, 80), 'sunflower_plains': (130, 190, 80), 'forest': (60, 130, 50), 'desert': (215, 195, 120), 'badlands': (190, 110, 60), 'eroded_badlands': (200, 100, 50),
      'savanna': (180, 175, 90), 'savanna_plateau': (170, 165, 85), 'snowy_taiga': (120, 170, 160), 'taiga': (80, 140, 110), 'windswept_hills': (120, 150, 130), 'meadow': (140, 200, 120),
      'river': (60, 90, 200), 'ocean': (40, 70, 170), 'beach': (230, 220, 170), 'maple': (210, 70, 40), 'copper': (190, 100, 50), 'amber': (220, 150, 40), 'russet': (160, 60, 40), 'olive': (150, 150, 60),
      'old_lakebed': (140, 120, 90), 'cherry_grove': (240, 170, 200), 'dark_forest': (30, 80, 30), 'pale_garden': (170, 170, 165), 'swamp': (80, 100, 60), 'bamboo_jungle': (80, 200, 60),
      'sparse_jungle': (100, 190, 60), 'jungle': (60, 170, 40), 'stony_shore': (130, 130, 130), 'lukewarm_ocean': (50, 120, 190), 'warm_ocean': (60, 150, 200), 'birch_forest': (120, 170, 90),
      'flower_forest': (120, 180, 110), 'cold_ocean': (40, 60, 150), 'deep_ocean': (30, 50, 140), 'grove': (150, 190, 180), 'snowy_plains': (230, 235, 240), 'wooded_badlands': (170, 120, 60), 'windswept_savanna': (190, 170, 100)}
unk = set()
def bcol(n):
    if n in BC: return BC[n]
    unk.add(n); return (255, 0, 255)
def bimg(bio, H, step):
    b = bio[::step, ::step]; h = H[::step, ::step].astype(float)
    rgb = np.array([[bcol(x) if x else (0, 0, 0) for x in r] for r in b], float)
    sh = np.clip(1 + 0.05*(-np.gradient(h, axis=1) - np.gradient(h, axis=0)), 0.6, 1.3)
    return Image.fromarray(np.clip(rgb*sh[..., None], 0, 255).astype(np.uint8))
ba, bb, Ha = grid('a', 2), grid('b', 2), grid('a', 3)
ga, gb = grid('a', 1), grid('b', 1); ta, tb = grid('a', 0), grid('b', 0)
step = 4
A, Bm = bimg(ba, Ha, step), bimg(bb, Ha, step)
d = ((ba != bb) | (ga != gb) | (ta != tb))[::step, ::step]
w, h = A.size
o = Image.new('RGB', (w*2+10, h+20), (0, 0, 0)); o.paste(A, (0, 20)); o.paste(Bm, (w+10, 20))
dr = ImageDraw.Draw(o)
for k in range(0, X1-X0, 512):
    for img_x in (0, w+10):
        dr.line([(img_x+k//step, 20), (img_x+k//step, h+20)], fill=(0, 0, 0))
dr.text((5, 2), f'B3 before (biome)  X{X0}-{X1} Z{Z0}-{Z1}  1px={step}', fill=(255, 255, 255)); dr.text((w+15, 2), 'after', fill=(255, 255, 255))
o.save(os.path.join(D, 'b3_biome_overview.png'))
print('unknown biomes', unk, 'size', o.size)
np.savez_compressed(os.path.join(D, 'b3_grids.npz'), Ha=Ha)
pickle.dump(dict(ba=ba, bb=bb, ga=ga, gb=gb, ta=ta, tb=tb), open(os.path.join(D, 'b3_grids.pkl'), 'wb'))
