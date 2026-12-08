"""비탈 시작 둘레 바닥 높이 지도(읽기만): 칸마다 땅 위 첫 서는 칸 y(파인 곳은 바닥 위). python -I -X utf8 t_진단2.py 판 구역판 틈번호"""
import sys, json
from pathlib import Path
import numpy as np
OUT = Path(__file__).parent; sys.path.insert(0, str(OUT))
import t_공통 as TC
VER, ZV, CI = sys.argv[1], sys.argv[2], int(sys.argv[3])
AF = TC.After(VER, ZV); P = json.load(open(OUT / f'자리_{VER}.json', encoding='utf8'))
ci = P['틈'][CI]; sx, sy, sz = ci['비탈시작']
R = 12; x0, x1, z0, z1, y0, y1 = sx - R, sx + R, sz - R, sz + R, sy - 20, sy + 8
A0, A1, keys = AF.crop(x0, z0, x1, z1, y0, y1)
nm = np.array([k.split('[')[0].split(':')[-1] for k in keys])
air = np.isin(nm, ['air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'bush', 'leaf_litter', 'short_dry_grass', 'tall_dry_grass', 'dead_bush', 'pale_moss_carpet', 'dandelion', 'poppy', 'red_tulip', 'orange_tulip', 'wildflowers', 'cornflower', 'lantern'])
for which, A in (('전', A0), ('후', A1)):
    S = ~air[A]
    top = (S.shape[0] - 1 - np.argmax(S[::-1], 0)) + y0         # 기둥 가장 높은 단단한 칸
    print(which, '꼭대기 단단한 칸 y −', sy - 1, '(행 z, 열 x)', ci['이름'], '시작', sx, sz)
    print('     ' + ''.join(f'{(x % 100):3d}' for x in range(x0, x1 + 1)))
    for zi in range(top.shape[0]):
        print(f'{z0 + zi:5d}' + ''.join(f'{int(v) - (sy - 1):3d}' for v in top[zi]))
