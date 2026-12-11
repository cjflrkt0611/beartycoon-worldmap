# 판독_전체.npz 로 위에서 본 바탕 지도(1점 = 2칸, x −512..6143, z −512..6143)를 그린다(읽기만).
import sys, numpy as np
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent
ROOT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵'); sys.path.insert(0, str(ROOT/'CLI작업장'/'Source')); sys.path.insert(0, str(ROOT/'CLI작업장'/'Editing'/'12-2'))
from c12 import color_of, shade
D = np.load(HERE/'판독_전체.npz'); names = [str(s) for s in D['names']]; bn = [str(s) for s in D['biomes']]
S = 2
def ds(a, f=np.max): h, w = a.shape; return a[:h//S*S, :w//S*S].reshape(h//S, S, w//S, S)[:, 0, :, 0]
top = ds(D['top']).astype(np.float32); gnd = ds(D['ground']).astype(np.float32); fl = ds(D['fluid']).astype(np.float32)
tn = ds(D['topname']); bi = ds(D['biome']); lava = ds(D['lava'])
GR = {'plains': (145, 189, 89), 'forest': (121, 192, 90), 'dark_forest': (80, 122, 50), 'meadow': (131, 187, 109), 'sparse_jungle': (100, 199, 63), 'jungle': (89, 201, 60), 'swamp': (106, 112, 57),
      'badlands': (144, 129, 77), 'wooded_badlands': (144, 129, 77), 'savanna': (191, 183, 85), 'desert': (191, 183, 85), 'pale_garden': (119, 130, 114), 'cherry_grove': (182, 219, 97), 'beach': (145, 189, 89)}
FIX = {'water': (63, 118, 228), 'lava': (230, 100, 20), 'snow': (240, 245, 250), 'cherry_leaves': (232, 165, 196), 'spruce_leaves': (62, 98, 62), 'birch_leaves': (86, 112, 57)}
GRASSY = {'grass_block', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush'}; FOLI = {'oak_leaves', 'dark_oak_leaves', 'jungle_leaves', 'acacia_leaves', 'mangrove_leaves', 'vine', 'azalea_leaves'}
lut = np.array([FIX.get(n) or color_of(n) for n in names]+[(30, 30, 34)], np.float32)
rgb = lut[np.where(tn < 0, len(names), tn)]
gb = np.array([GR.get(b, (121, 170, 90)) for b in bn]+[(121, 170, 90)], np.float32)[np.where(bi < 0, len(bn), bi)]
isg = np.isin(tn, [names.index(n) for n in GRASSY if n in names]); rgb[isg] = gb[isg]*0.85
isf = np.isin(tn, [names.index(n) for n in FOLI if n in names]); rgb[isf] = gb[isf]*0.62
wet = (fl >= top) & ~lava & (fl > gnd)
s = shade(np.where(wet, 62, top)); out = rgb*(0.50+0.72*s[..., None])
dep = np.clip(fl-gnd, 0, 36)/36
wc = np.stack([40+60*(1-dep), 110+90*(1-dep), 200+40*(1-dep)], -1)
out = np.where(wet[..., None], wc, out)
out[top <= -64] = (28, 26, 32)
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(HERE/'_바탕_반.png')
print('바탕 지도', out.shape)
