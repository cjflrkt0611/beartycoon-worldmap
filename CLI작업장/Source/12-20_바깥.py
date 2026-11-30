# -*- coding: utf-8 -*-
"""12-20 동굴 입구 앞 저지가 맵 나머지와 걸어서 이어지는지(높이 지도, 1칸 턱 허용·내림 3칸, 물 위는 헤엄으로 지나감). 읽기만.
사용: 12-20_바깥.py  → Editing\\12-20\\바깥.json"""
import sys, os, json, collections
from pathlib import Path
import numpy as np
ROOT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵')
os.environ['C12_REGION'] = str(ROOT/'output'/'월드정본'/'BearTycoon_W07_건축배치_정본_20261130_1502'/'dimensions'/'minecraft'/'overworld'/'region')
sys.path.insert(0, str(ROOT/'CLI작업장'/'Editing'/'12-2')); sys.path.insert(0, str(ROOT/'CLI작업장'/'Source'))
import c12
c12.ED = ROOT/'CLI작업장'/'Editing'/'12-20'
AREAS = {'C1': ((3900, 1600, 4700, 2350), (4305, 1972)), 'C2': ((5000, 1900, 5900, 2800), (5340, 2262))}
if __name__ == '__main__':
    out = {}
    for name, (box, start) in AREAS.items():
        d = c12.read_box('바깥_'+name, *box)
        x0, z0, x1, z1 = box
        g = d['ground'].astype(int); f = d['fluid'].astype(int)
        h = np.where(f > g, f, g)       # 물이면 수면(헤엄)
        water = f > g
        H, Wd = h.shape
        sx, sz = start[0]-x0, start[1]-z0
        seen = np.zeros(h.shape, bool); seen[sz, sx] = True; q = collections.deque([(sx, sz)])
        while q:
            x, z = q.popleft()
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                a, b = x+dx, z+dz
                if 0 <= a < Wd and 0 <= b < H and not seen[b, a]:
                    dh = h[b, a]-h[z, x]
                    if dh <= 1 and dh >= -3 or (water[b, a] and dh <= 0) or (water[z, x] and dh <= 1):
                        seen[b, a] = True; q.append((a, b))
        zs, xs = np.nonzero(seen)
        edge = int(seen[0].sum()+seen[-1].sum()+seen[:, 0].sum()+seen[:, -1].sum())
        out[name] = dict(상자=box, 출발=[start[0], int(h[sz, sx]), start[1]], 닿은열=int(seen.sum()), 전체열=int(H*Wd),
                         X범위=[int(xs.min()+x0), int(xs.max()+x0)], Z범위=[int(zs.min()+z0), int(zs.max()+z0)], 상자가장자리_닿은열=edge,
                         닿은곳_최고=int(h[seen].max()))
        np.save(c12.ED/f'바깥_{name}_닿음.npy', seen)
        print(name, json.dumps(out[name], ensure_ascii=False), flush=True)
    json.dump(out, open(c12.ED/'바깥.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
