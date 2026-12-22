"""22-8 6번: 피라미드 속 걷는 칸·방까지 걸음 수·미로 정답 길이(읽기만). 가운데 (4968, 3493), 상자 속 하늘 막힌 칸."""
import sys, importlib.util, collections; from pathlib import Path
WS = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WS/'Source')); import numpy as np, b31_io as io, b94_lib as L
sp = importlib.util.spec_from_file_location('W', WS/'Source/12-20_걷기.py'); W = importlib.util.module_from_spec(sp); sp.loader.exec_module(W)
cx, cz = 4968, 3493; x0, z0 = cx-160, cz-160; V, (ox, oz) = L.read_box(x0, z0, cx+160, cz+185); V = V[:190]; T = W.tables(list(io.REG.keys)); N = np.array(T['b'])
pas = T['nocol'][V] | np.array(['door' in n for n in N])[V]; sup = T['support'][V] & ~pas; cl = T['climb'][V]; wat = T['water'][V]
st = np.zeros(V.shape, bool); st[1:-1] = pas[1:-1] & pas[2:] & (sup[:-2] | cl[1:-1] | cl[:-2]) & ~wat[1:-1]; roof = np.cumsum((~pas)[::-1], 0)[::-1] > 0
# 시작: 남문 앞(설치 보고 4968,67,3660 → 80 낮춘 땅)
q = np.argwhere(st[:, 3660-oz, 4968-ox]); s = (int(q[-1][0]), 3660-oz, 4968-ox); D = np.full(V.shape, -1, np.int32); D[s] = 0; Q = collections.deque([s]); nb = [(0, 1), (1, 0), (0, -1), (-1, 0)]
while Q:
    y, z, x = Q.popleft(); d = D[y, z, x]+1
    for a, b in nb:
        zz, xx = z+a, x+b
        if not (0 <= zz < V.shape[1] and 0 <= xx < V.shape[2]): continue
        for e in (0, 1, -1, -2, -3):
            t = y+e
            if 0 < t < V.shape[0]-3 and st[t, zz, xx] and D[t, zz, xx] < 0 and (e != 1 or pas[y+2, z, x]) and (e >= 0 or pas[y+1, zz, xx] and pas[y, zz, xx]): D[t, zz, xx] = d; Q.append((t, zz, xx)); break
    for e in (1, -1):
        t = y+e
        if 0 < t < V.shape[0]-2 and st[t, z, x] and D[t, z, x] < 0 and (cl[y, z, x] or cl[t, z, x]): D[t, z, x] = d; Q.append((t, z, x))
inn = st & roof; print('시작 Y', s[0]-64); lv = collections.Counter((np.argwhere(inn & (D >= 0))[:, 0]-64).tolist()); print('실내 걷는 칸', int((inn & (D >= 0)).sum()), '높이별', sorted(lv.items(), key=lambda t: -t[1])[:12])
f1 = max(((y, c) for y, c in lv.items()), key=lambda t: t[1])[0]
for y in [f1]:
    P = D[y+64, cz-36-oz:cz+37-oz, cx-84-ox:cx-48-ox]; print('미로 층 Y', y, '미로 걷는 칸', int((P >= 0).sum()), '넓이 36x72')
    if (P >= 0).any(): a = np.argwhere(P == P.max())[0]; mn = P[P >= 0].min(); print('미로 들머리까지', int(mn), '걸음, 미로 끝까지 더', int(P.max()-mn), '끝 자리', cx-84+int(a[1]), y, cz-36+int(a[0])); r = (P >= 0); print('\n'.join(''.join('.' if c else '#' for c in row) for row in r[::2]))
ch = [(int(x+ox), int(y-64), int(z+oz)) for y, z, x in np.argwhere(np.array([n in ('chest', 'trapped_chest', 'barrel') for n in N])[V])]
for c in ch:
    y, z, x = c[1]+64, c[2]-oz, c[0]-ox; w = D[max(y-1, 0):y+2, z-1:z+2, x-1:x+2]; w = w[w >= 0]; print('상자', c, '걸음', int(w.min()) if len(w) else '못 닿음')
from PIL import Image
P = D[f1+64]; r = np.where(roof[f1+64], 1, 0); im = np.zeros(P.shape+(3,), np.uint8)+40; im[(P >= 0) & (r == 1)] = (240, 200, 90); im[(P >= 0) & (r == 0)] = (120, 190, 120); im[(P < 0) & pas[f1+64]] = (90, 90, 160); Image.fromarray(im).resize((im.shape[1]*3, im.shape[0]*3), 0).save(WS/'Editing/22-8/피라미드_1층.png')
