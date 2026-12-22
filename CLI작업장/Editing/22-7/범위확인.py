"""바뀐 열을 고원별로 나눔: 인공(다리) 뺀 높은 땅으로 고원을 갈라, 바뀐 칸이 어느 고원에 가까운지 셈."""
import json, numpy as np; from pathlib import Path; from PIL import Image
from scipy import ndimage as ndi
WS = Path(__file__).resolve().parents[2]; d = np.load(WS/'Editing/15-1/모자이크_1218.npz', allow_pickle=True)
x0, x1, z0, z1 = 4400, 5700, 1300, 2050; h = d['hg'][z0:z1, x0:x1]; art = d['art'][z0:z1, x0:x1] > 0
hi = ndi.binary_opening((h > 100) & ~ndi.binary_dilation(art & (h > 60), iterations=1) | (h > 100) & ndi.binary_opening(h > 100, iterations=12), iterations=4)
lab, n = ndi.label(hi); sz = np.bincount(lab.ravel()); keep = [i for i in range(1, n+1) if sz[i] > 4000]
print([(i, int(sz[i]), [int(v) for v in (np.argwhere(lab == i).mean(0)+[z0, x0])[::-1]]) for i in keep], '가운데 =', lab[1900-z0, 4900-x0])
L2 = np.where(np.isin(lab, keep), lab, 0); dist, (iz, ix) = ndi.distance_transform_edt(L2 == 0, return_indices=True); near = L2[iz, ix]
cnt = np.zeros(h.shape, int); add = np.zeros(h.shape, int); rem = np.zeros(h.shape, int)
for e in json.load(open(WS/'QA/22-7/바람가운데_북.json', encoding='utf8')):
    p = (e['z']-z0, e['x']-x0); cnt[p] += 1
    if e['후'].endswith(':air'): rem[p] += 1
    elif e['전'].endswith(':air'): add[p] += 1
for i in keep:
    m = (near == i) & (cnt > 0)
    if m.any(): zz, xx = np.nonzero(m); print('고원', i, '바뀐 칸', cnt[m].sum(), '열', m.sum(), 'x', xx.min()+x0, xx.max()+x0, 'z', zz.min()+z0, zz.max()+z0)
rgb = np.repeat(np.clip((h[..., None]+20)*1.1, 0, 255), 3, 2).astype(np.uint8)
for i, c in zip(keep, ((255, 60, 60), (60, 160, 255), (255, 200, 0), (200, 0, 255), (0, 220, 120))): rgb[(near == i) & (cnt > 0)] = c
rgb[art] = (150, 90, 60); Image.fromarray(rgb).save(WS/'Editing/22-7/범위확인.png')
