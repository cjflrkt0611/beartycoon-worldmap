"""설계로 새로 생긴 큰 단차(≥10) 위치 점검. python -I Source/03-1A_단차위치.py"""
from pathlib import Path
import collections
import numpy as np
ED = Path(__file__).resolve().parents[1]/'Editing'
z = np.load(ED/'03-1A_현황.npz'); g = z['ground'].astype(int); cls = z['cls']
pres = np.load(ED/'03-1A_보존마스크3.npz')['preserve']
h = np.load(ED/'03-1A_설계높이.npy').astype(int); m = h != g
res = []
for ax in (0, 1):
    d = np.abs(np.diff(h, axis=ax)); d0 = np.abs(np.diff(g, axis=ax))
    mm = (m[1:, :] | m[:-1, :]) if ax == 0 else (m[:, 1:] | m[:, :-1])
    big = (d > np.maximum(d0, 3)) & mm & (d >= 10)
    for zz, xx in zip(*np.nonzero(big)):
        res.append((int(d[zz, xx]), int(xx), int(zz), ax))
res.sort(reverse=True)
print(len(res)); print(res[:30])
print(collections.Counter([(x - x % 20, zc - zc % 20) for _, x, zc, _ in res]).most_common(15))
print(h[1586:1597, 4766:4777]); print(pres[1586:1597, 4766:4777].astype(int)); print(cls[1586:1597, 4766:4777])
