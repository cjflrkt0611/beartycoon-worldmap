r"""입구 자리 찾기(읽기만): 문 앞뒤 칸(폭 W, 깊이 D)에서 땅 모양이 좌우 거울로 똑같고 줄기 없는 곳. python -I -X utf8 입구찾기.py"""
import json, numpy as np
from pathlib import Path
HERE = Path(__file__).resolve().parent
d = np.load(HERE / '판독_6.npz'); V, X0, Z0 = d['V'], int(d['X0']), int(d['Z0'])
K = json.load(open(HERE / 'names_6.json', encoding='utf8')); B = [k.split('[')[0].replace('minecraft:', '') for k in K]
SOFTK = ('air', 'grass', 'fern', 'snow', 'leaf_litter', 'flower', 'bush', 'dry_grass', 'tulip', 'poppy', 'dandelion', 'vine', 'moss_carpet')
soft = np.array([any(k in b for k in SOFTK) for b in B]); logm = np.array([b.endswith(('_log', '_wood')) for b in B])
built = np.array([any(k in b for k in ('brick', 'planks', 'stairs', 'slab', 'fence', 'glass', 'lantern', 'cobble', 'door', 'chain')) for b in B])
import sys
Y0, Y1 = 70, 86; S = soft[V[Y0 + 64:Y1 + 64]]; LG = (logm | built)[V[Y0 + 64:Y1 + 64]]
W, D = int(sys.argv[1]), int(sys.argv[2]); res = []
for zc in range(2690, 2800):
    for xc in range(505, 605):
        for fac in 'NSEW':
            if fac in 'NS':   # 문이 남/북을 봄: 거울 축 x=xc
                xs = range(xc - W // 2, xc + W // 2 + 1); zs = range(zc, zc + D) if fac == 'S' else range(zc - D + 1, zc + 1)
                a = S[:, zs[0] - Z0:zs[-1] + 1 - Z0, xs[0] - X0:xs[-1] + 1 - X0]; ok = (a == a[:, :, ::-1]).mean()
                lg = LG[:, zs[0] - Z0:zs[-1] + 1 - Z0, xs[0] - X0:xs[-1] + 1 - X0].any()
            else:
                zs = range(zc - W // 2, zc + W // 2 + 1); xs = range(xc, xc + D) if fac == 'E' else range(xc - D + 1, xc + 1)
                a = S[:, zs[0] - Z0:zs[-1] + 1 - Z0, xs[0] - X0:xs[-1] + 1 - X0]; ok = (a == a[:, ::-1, :]).mean()
                lg = LG[:, zs[0] - Z0:zs[-1] + 1 - Z0, xs[0] - X0:xs[-1] + 1 - X0].any()
            if not lg and ok >= .995: res.append((round(float(ok), 4), xc, zc, fac))
res.sort(reverse=True); print(len(res))
for r in res[:60]: print(r)
