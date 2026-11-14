"""03-1A 4차: 경사 캡을 누르는 고정 칸(보존 마스크) 찾기. 판독 자료만 읽음."""
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'
z = np.load(ED/'03-1A_현황.npz'); g = z['ground'].astype(float); sea = z['sea']
pm = np.load(ED/'03-1A_보존마스크3.npz'); pres = pm['preserve']; names = list(pm['names'])
H, W = g.shape
for (x, zc) in [(5286, 1470), (5099, 1104), (4925, 1453), (5128, 1414), (5050, 1280)]:
    zs, xs = slice(zc-500, zc+500), slice(x-500, x+500)
    ZZ, XX = np.mgrid[zs, xs]
    d = np.hypot(XX-x, ZZ-zc)
    fx = (pres | sea)[zs, xs]
    v = np.where(fx, g[zs, xs]+d/2.6, 1e9)
    i = np.unravel_index(np.argmin(v), v.shape)
    bx, bz = int(XX[i]), int(ZZ[i])
    which = [n for k, n in enumerate(names) if pm[f'm{k}'][bz, bx]] + (['바다'] if sea[bz, bx] else [])
    print((x, zc), '캡', round(float(v[i]), 1), '고정칸', (bx, bz), 'g', g[bz, bx], which)
