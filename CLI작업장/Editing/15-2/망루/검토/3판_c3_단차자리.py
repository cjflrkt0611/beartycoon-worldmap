"""새 단차 자리 /tp(낮은 쪽 칸 위) 목록과 비탈 끝(잔디 윗칸) 각도 범위. 세계 쓰기 0."""
import json, math, collections
from pathlib import Path
import numpy as np
OUT = Path(__file__).parent/'3판'; CX, CZ = 1962, 2172
d = np.load(OUT/'후세계.npz'); B = d['B']; X0, Y0, Z0 = d['origin'].tolist()
ALL = json.load(open(OUT/'후세계_키.json', encoding='utf8'))
nm = lambda s: s.split('[')[0].replace('minecraft:', '')
pairs = json.load(open(OUT/'새단차.json'))
sk = [p for p in pairs if nm(ALL[B[p[4]-Y0, p[1]-Z0, p[0]-X0]]) in ('grass_block', 'mossy_cobblestone')]
rb = [p for p in pairs if p not in sk]
print('비탈끝(잔디·이끼조약돌 윗칸)', len(sk), '각도', sorted(p[8] for p in sk))
print('반지름', sorted(p[7] for p in sk))
print('높이차', collections.Counter(p[4]-p[5] for p in sk))
print('잔해 가장자리', len(rb), collections.Counter(p[4]-p[5] for p in rb))
for p in sorted(sk, key=lambda q: -(q[4]-q[5]))[:6]:
    print(f'/tp {p[2]} {p[5]+1} {p[3]}  (턱 {p[4]-p[5]}칸, 위칸 {p[0]},{p[4]},{p[1]}, r{p[7]}, {p[8]}도)')
