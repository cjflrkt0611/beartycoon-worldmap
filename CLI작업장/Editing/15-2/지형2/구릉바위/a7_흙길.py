# 16-0 길정리 흙길 자료(읽기만)가 석재 바닥 서쪽 거친 흙 띠(2234–2253, 2155–2220)를 다루는지
from pathlib import Path
import numpy as np
P = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\길정리')
for f in ('흙길.npz', '흙길2.npz'):
    d = np.load(P/f, allow_pickle=True); a = d['P']; print(f, a[:3].tolist(), list(d['names'])[:8])
    for cx, cz in ((0, 1), (0, 2)):
        m = (a[:, cx] >= 2225) & (a[:, cx] <= 2262) & (a[:, cz] >= 2150) & (a[:, cz] <= 2225); print('  열', cx, cz, '띠 안', int(m.sum()), a[m][:3].tolist())
for f in ('바뀐칸_흙길큰무리.npz', '바뀐칸_흙길재질.npz'):
    d = np.load(P/f, allow_pickle=True); x, z = d['x'], d['z']
    m = (x >= 2225) & (x <= 2262) & (z >= 2150) & (z <= 2225); print(f, '띠 안', int(m.sum()), str(d['part']))
    if m.any(): print('  ', list(zip(d['before'][m][:3], d['after'][m][:3])))
