"""15-0 A3 게임 확인 두 곳 좌표 판독: 후보 둘레에서 설 수 있는(위 2칸 빈) 자연 지면 중 가장 높은 곳을 찾음.
실행: python -I -X utf8 확인좌표.py"""
import sys
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
C = {'늪 남서 시내': (1490, 4740), '레아 남쪽 자락': (1790, 4985), '레아 서쪽 자락': (1640, 4700)}
for k, (cx, cz) in C.items():
    V, (X0, Z0) = L.read_box(cx - 12, cz - 12, cx + 12, cz + 12); nm = [n.split('[')[0].split(':')[-1] for n in io.REG.names]
    best = None
    for z in range(cz - 12 - Z0, cz + 13 - Z0):
        for x in range(cx - 12 - X0, cx + 13 - X0):
            col = V[:, z, x]
            for y in range(V.shape[0] - 3, 0, -1):
                n = nm[col[y]]
                if n in ('air', 'cave_air', 'short_grass', 'tall_grass', 'fern') or n.endswith('_leaves'): continue
                if n in ('grass_block', 'mud', 'dirt', 'coarse_dirt', 'podzol', 'moss_block') and nm[col[y + 1]] in ('air', 'short_grass', 'tall_grass', 'fern') and nm[col[y + 2]] == 'air':
                    d = abs(x + X0 - cx) + abs(z + Z0 - cz)
                    if best is None or (y, -d) > (best[0], -best[3]): best = (y, x + X0, z + Z0, d, n)
                break
    y, x, z, d, n = best
    print(k, f'/tp @s {x} {y - 64 + 1} {z}', n)
