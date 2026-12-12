# -*- coding: utf-8 -*-
"""맵 전체 평야 비율: 사본 그대로 / 13절 일곱 들을 얹은 뒤(e1_잠금과 같은 기준)"""
import numpy as np
from pathlib import Path
from scipy import ndimage as nd
H_ = Path(__file__).resolve().parent; d = np.load(H_/'판독_1212d.npz'); G, GB, W, TR = [d[k] for k in ('G', 'GB', 'W', 'TR')]; G = G.copy(); TR = TR.copy(); GB = GB.copy(); NM = [str(n) for n in d['names']]
RK = {'stone', 'andesite', 'gravel', 'cobblestone', 'mossy_cobblestone', 'tuff', 'granite', 'diorite', 'calcite', 'deepslate', 'basalt', 'smooth_basalt', 'blackstone', 'coarse_dirt'}
def ratio():
    q4 = (slice(0, 6000, 4),)*2; g4 = G[q4].astype(np.float32); l4 = ((G > -999) & ~((W > -999) & (W >= G)))[q4]; ix = nd.distance_transform_edt(~l4, return_distances=False, return_indices=True); gl = g4[ix[0], ix[1]]; u = lambda a: nd.uniform_filter(a.astype(np.float32), 16); m1 = u(gl); S = np.sqrt(np.maximum(u(gl*gl)-m1*m1, 0)); gz, gx = np.gradient(nd.uniform_filter(gl, 3)); SL = np.hypot(gx, gz)/4; rk = np.isin(GB[q4], [i for i, n in enumerate(NM) if n in RK])
    return round(float((l4 & (S <= 2.5) & (SL < .2) & (GB[q4] == NM.index('grass_block')) & ~TR[q4] & (u(TR[q4]) < .08) & (u(rk) < .1) & (u(~l4) < .1)).sum()/l4.sum()), 3)
a = ratio()
for f in '2356871':
    s = np.load(H_/f'설계3_{f}.npz'); x, z = s['origin']; h, w = s['G'].shape; q = (slice(z, z+h), slice(x, x+w)); m = s['H'] != s['G']; G[q] = np.where(m, s['H'], G[q]); TR[q] |= s['CAN'] | (s['BU'] > 0); GB[q] = np.where((s['ROCK'] > 0) | (s['WL'] > -999), NM.index('stone'), GB[q])
print('평야 비율', a, '→', ratio())
