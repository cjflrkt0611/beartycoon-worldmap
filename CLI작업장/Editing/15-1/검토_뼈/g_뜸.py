"""15-1 검토 뼈: 땅 가까이에서 1–2칸 떠 있는 뼈(밑에 빈 틈 띠). 열마다 맨 아래 설계도 고체 칸의 밑 빈 높이."""
import json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw
OUT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-1\검토_뼈')
D = np.load(OUT/'vol.npz'); V, DM = D['V'], D['DM']; Y0 = int(D['Y0']); X0, Z0 = [int(a) for a in D['origin']]
names = json.load(open(OUT/'names.json', encoding='utf8')); bn = [n.split('[')[0].split(':')[-1] for n in names]
NS = np.array([n in ('air', 'cave_air', 'water', 'short_grass', 'fern', 'moss_carpet', 'vine', 'lantern', 'leaf_litter', 'snow', 'tall_grass', 'iron_chain', 'chain') or n.endswith('carpet') for n in bn])
S = ~NS[V]; dm = (DM >= 0) & S
K = V.shape[0]
has = dm.any(0)
low = np.where(has, np.argmax(dm, 0), -1)                       # 열의 맨 아래 설계도 고체
gap = np.full(has.shape, -1)
for i, j in zip(*np.nonzero(has)):
    k = low[i, j]; g = 0
    while k - 1 - g >= 0 and not S[k - 1 - g, i, j]: g += 1
    gap[i, j] = g
touch = has & (gap == 0); hov = has & (gap >= 1) & (gap <= 2)
lab, n = nd.label(hov, structure=np.ones((3, 3)))
near_t = nd.binary_dilation(touch, iterations=2)
res = []
for k, sl in enumerate(nd.find_objects(lab), 1):
    m = lab[sl] == k; a = int(m.sum())
    if a < 15: continue
    tf = float((near_t[sl] & m).mean())
    ij = np.argwhere(m)
    c = ij[len(ij) // 2] + [sl[0].start, sl[1].start]
    res.append(dict(열=a, 닿음근처비율=round(tf, 2), 좌표=[int(X0 + c[1]), int(low[c[0], c[1]] + Y0 - 64), int(Z0 + c[0])], 빈높이=int(gap[c[0], c[1]]),
                    범위=dict(x=[int(X0 + sl[1].start), int(X0 + sl[1].stop - 1)], z=[int(Z0 + sl[0].start), int(Z0 + sl[0].stop - 1)])))
res.sort(key=lambda d: d['닿음근처비율'])
print('열: 설계도', int(has.sum()), '닿음', int(touch.sum()), '1-2칸뜸', int(hov.sum()), '3칸이상(아치)', int((has & (gap >= 3)).sum()))
for r in res: print(r)
json.dump(dict(열=int(has.sum()), 닿음=int(touch.sum()), 뜸1_2=int(hov.sum()), 아치3이상=int((has & (gap >= 3)).sum()), 무리=res), open(OUT/'g_결과.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
# 지도: 닿음=초록, 1–2칸 뜸=빨강, 3칸↑=파랑
x0, x1, z0, z1 = 2660, 2840, 1850, 2310
c = np.full((z1 - z0, x1 - x0, 3), 235, np.uint8)
sub = lambda a: a[z0 - Z0:z1 - Z0, x0 - X0:x1 - X0]
c[sub(touch)] = (60, 150, 60); c[sub(hov)] = (220, 30, 30); c[sub(has & (gap >= 3))] = (70, 110, 220)
im = Image.fromarray(c).resize(((x1 - x0) * 2, (z1 - z0) * 2), Image.NEAREST); dr = ImageDraw.Draw(im)
for zz in range(1900, z1, 50): dr.text((2, (zz - z0) * 2), f'z{zz}', fill=(0, 0, 0))
for xx in range(2700, x1, 50): dr.text(((xx - x0) * 2, 2), f'x{xx}', fill=(0, 0, 0))
dr.text((4, im.size[1] - 14), 'green=touch red=1-2 gap blue=arch(3+)', fill=(0, 0, 0))
im.save(Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Preview\15-1')/'검토_뼈_밑틈지도.png')
