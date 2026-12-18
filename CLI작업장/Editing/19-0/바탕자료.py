"""19-0 지도 시안 바탕 자료: 12/18 전체 검사 모자이크(6000) → 1500 격자(4칸). 세계는 읽지 않음. 출력 바탕.npz"""
import numpy as np, collections
from pathlib import Path
H = Path(__file__).resolve().parent
d = np.load(H.parent/'15-1/모자이크_1218.npz', allow_pickle=True)
nm = d['names']; sf = d['sf']; hg = d['hg'].astype(np.float32); hf = d['hf']
def ds(a, f=np.mean): return f(a.reshape(1500, 4, 1500, 4), axis=(1, 3))
is_ = lambda f: np.array([bool(f(n)) for n in nm])
wat = is_(lambda n: n in ('water', 'bubble_column', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant', 'ice', 'packed_ice', 'blue_ice') and 'ice' not in n)
lava = is_(lambda n: n in ('lava', 'magma_block'))
W = wat[d['top']] | (hf > d['hg'])
out = dict(h=ds(hg), water=ds(W.astype(np.float32)), lava=ds((lava[d['top']]).astype(np.float32)), tree=ds(d['tree'].astype(np.float32)), art=ds(d['art'].astype(np.float32)), snow=ds(d['snowtop'].astype(np.float32)), hf=ds(hf, np.max), bio=d['gbio'], bn=d['bnames'])
grp = {'grass': ('grass_block', 'podzol', 'moss'), 'sand': ('sand',), 'terra': ('terracotta',), 'ice': ('ice',)}
for k, v in grp.items(): out[k] = ds(is_(lambda n: any(x in n for x in v))[sf].astype(np.float32))
np.savez_compressed(H/'바탕.npz', **out)
c = collections.Counter(d['gbio'].ravel().tolist()); print([(str(d['bnames'][k])[10:], v) for k, v in c.most_common(36)])
from PIL import Image
h = out['h']; gy, gx = np.gradient(h); sh = np.clip(0.75-(gx+gy)*0.06, .3, 1.25)[..., None]
col = np.zeros((1500, 1500, 3))+[150, 180, 100]
for k, cc in (('sand', [225, 205, 150]), ('terra', [200, 110, 60]), ('snow', [240, 245, 250]), ('ice', [170, 210, 240]), ('tree', [60, 110, 50]), ('art', [150, 60, 60]), ('water', [70, 120, 190]), ('lava', [255, 90, 0])):
    a = np.clip(out[k]*1.2, 0, 1)[..., None]; col = col*(1-a)+np.array(cc)*a
Image.fromarray(np.clip(col*sh, 0, 255).astype(np.uint8)).save(H/'_바탕보기.png')
