"""15-0 넓은 구역 위에서 본 지도(읽기만): 타일로 읽어 맨 위 블록 색 + 높이 음영, 물 파랑. 높이·맨위 블록을 npz로 저장.
실행: python -I CLI작업장/Source/15-0_위지도.py 이름 x0 z0 x1 z1 [축척]"""
import sys, importlib.util
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
spec = importlib.util.spec_from_file_location('g', WS/'Source/09-2_그림.py'); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
nm = sys.argv[1]; x0, z0, x1, z1 = map(int, sys.argv[2:6]); sc = int(sys.argv[6]) if len(sys.argv) > 6 else 1
H = np.zeros((z1-z0+1, x1-x0+1), np.int16); T = np.zeros_like(H, dtype=np.int32); W = np.zeros_like(H, dtype=bool); HW = np.zeros_like(H)
for tz in range(z0, z1+1, 256):
    for tx in range(x0, x1+1, 256):
        bx, bz = min(tx+255, x1), min(tz+255, z1)
        V, (X0, Z0) = L.read_box(tx, tz, bx, bz); N = io.REG.names
        sk = np.array([n in ('air', 'cave_air', 'water', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'seagrass', 'tall_seagrass', 'lily_pad', 'vine', 'leaf_litter') or n.endswith(('_leaves', '_log', '_wood', 'tulip', '_sapling')) or n in ('dandelion', 'poppy', 'allium', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'blue_orchid', 'wildflowers', 'pink_petals', 'sugar_cane', 'kelp', 'kelp_plant') for n in N])
        s = ~sk[V]; top = V.shape[0]-1-np.argmax(s[::-1], 0)
        wat = np.array([n == 'water' for n in N])[V]; wtop = V.shape[0]-1-np.argmax(wat[::-1], 0)
        hasw = wat.any(0) & (wtop > top)
        sz, sx = tz-Z0, tx-X0
        H[tz-z0:bz-z0+1, tx-x0:bx-x0+1] = (top-64)[sz:sz+bz-tz+1, sx:sx+bx-tx+1]
        HW[tz-z0:bz-z0+1, tx-x0:bx-x0+1] = np.where(hasw, wtop-64, top-64)[sz:sz+bz-tz+1, sx:sx+bx-tx+1]
        W[tz-z0:bz-z0+1, tx-x0:bx-x0+1] = hasw[sz:sz+bz-tz+1, sx:sx+bx-tx+1]
        ids = np.take_along_axis(V, top[None], 0)[0]
        T[tz-z0:bz-z0+1, tx-x0:bx-x0+1] = ids[sz:sz+bz-tz+1, sx:sx+bx-tx+1]
names = np.array(io.REG.names)
col, air = g.pal()
c = col[T].copy()
gx = np.gradient(H.astype(np.float32), axis=1); gz = np.gradient(H.astype(np.float32), axis=0)
sh = np.clip(1 + (-gx - gz) * 0.08, 0.55, 1.35); c *= sh[..., None]
dep = np.clip(HW - H, 0, 8)
c[W] = np.stack([40 + 0*dep, 90 + 12*(8-dep), 200 + 0*dep], -1)[W]
im = Image.fromarray(np.clip(c, 0, 255).astype(np.uint8))
if sc > 1: im = im.resize((im.width // sc, im.height // sc), Image.LANCZOS)
d = ImageDraw.Draw(im)
step = 100 if sc <= 1 else 200
for x in range((x0 // step + 1) * step, x1, step): d.line([((x-x0)//sc, 0), ((x-x0)//sc, 6)], fill=(255, 0, 0)); d.text(((x-x0)//sc+2, 2), str(x), fill=(255, 0, 0))
for z in range((z0 // step + 1) * step, z1, step): d.line([(0, (z-z0)//sc), (6, (z-z0)//sc)], fill=(255, 0, 0)); d.text((2, (z-z0)//sc+2), str(z), fill=(255, 0, 0))
im.save(WS/f'Preview/15-0/{nm}_위.png')
np.savez_compressed(WS/f'Editing/15-0/{nm}_지도.npz', H=H, HW=HW, W=W, T=T, keys=np.array(io.REG.keys), origin=np.array([x0, z0]))
print(nm, im.size, '물 비율', round(float(W.mean()), 3))
