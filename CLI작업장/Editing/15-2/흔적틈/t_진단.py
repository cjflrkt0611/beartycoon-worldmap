"""틈에서 밖으로 못 나오는 자리 찾기(읽기만). python -I -X utf8 t_진단.py 판 구역판"""
import sys, json, collections
from pathlib import Path
import numpy as np
OUT = Path(__file__).parent; sys.path.insert(0, str(OUT))
import t_공통 as TC
VER, ZV = sys.argv[1], sys.argv[2]
AF = TC.After(VER, ZV); P = json.load(open(OUT / f'자리_{VER}.json', encoding='utf8'))
PASS = {'air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'leaf_litter', 'short_dry_grass', 'tall_dry_grass', 'dead_bush', 'lantern', 'pale_moss_carpet',
        'dandelion', 'poppy', 'red_tulip', 'orange_tulip', 'wildflowers', 'cornflower', 'oxeye_daisy', 'azure_bluet', 'firefly_bush'}
for ci in P['틈']:
    rx, ry, rz = ci['방중심']; sx, sy, sz = ci['비탈시작']
    x0, x1 = min(rx, sx) - 40, max(rx, sx) + 40; z0, z1 = min(rz, sz) - 40, max(rz, sz) + 40; y0, y1 = ci['바닥최저'] - 4, sy + 12
    A0, A1, keys = AF.crop(x0, z0, x1, z1, y0, y1)
    nm = np.array([k.split('[')[0].split(':')[-1] for k in keys]); pas = np.isin(nm, list(PASS))[A1]; sol = ~pas & ~np.isin(nm, ['water', 'lava'])[A1]
    stand = np.zeros(A1.shape, bool); stand[1:-1] = pas[1:-1] & pas[2:] & sol[:-2]
    # 시작: 방 중심 기둥에서 서는 칸 중 방 바닥 높이 가까운 것
    Yn, Zn, Xn = A1.shape
    st = [(y, rz - z0, rx - x0) for y in range(Yn) if stand[y, rz - z0, rx - x0]]
    print(ci['이름'], '방 기둥 서는 칸 y', [s[0] + y0 for s in st])
    seen = np.zeros(A1.shape, bool); q = collections.deque()
    for p in st:
        if abs(p[0] + y0 - ci['바닥최저']) <= 3: seen[p] = True; q.append(p)
    while q:
        y, z, x = q.popleft()
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for dy in (1, 0, -1, -2, -3):
                yy, zz, xx = y + dy, z + b, x + a
                if 1 <= yy < Yn - 1 and 0 <= zz < Zn and 0 <= xx < Xn and stand[yy, zz, xx] and not seen[yy, zz, xx]:
                    if dy == 1 and not pas[y + 2, z, x]: continue
                    seen[yy, zz, xx] = True; q.append((yy, zz, xx))
    ys = np.nonzero(seen.any((1, 2)))[0]
    print('  닿은 칸', int(seen.sum()), '최고 y', int(ys.max() + y0) if len(ys) else None, '땅(비탈시작) y', sy)
    # 가장 높이 닿은 칸들 주변 기둥 단면
    top = np.argwhere(seen); t = top[top[:, 0] == top[:, 0].max()][:3]
    for y, z, x in t:
        print('  꼭대기', x + x0, y + y0, z + z0)
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            col = ''.join('#' if sol[yy, z + b, x + a] else ('.' if pas[yy, z + b, x + a] else 'w') for yy in range(max(0, y - 2), min(Yn, y + 5)))
            print('    옆', a, b, '아래→위', col, 'y부터', y - 2 + y0)
