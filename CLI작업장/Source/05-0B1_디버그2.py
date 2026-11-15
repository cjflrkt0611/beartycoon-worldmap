"""05-0B1 디버그2(읽기만): 좌표 범위의 전 바닥 재질·잠금·설계 바닥을 글자로 찍음. 실행: python -I Source/05-0B1_디버그2.py X0 X1 Z0 Z1 [step]"""
import sys, json
from pathlib import Path
import numpy as np
ED = Path(__file__).resolve().parents[1]/'Editing'
Z = np.load(ED/'05-0B1_설계.npz'); d = json.loads((ED/'05-0B1_설계.json').read_text(encoding='utf8')); w = d['창']
S = np.load(ED/'05-0B1_전판독.npz'); names = json.loads((ED/'05-0B1_전블록이름.json').read_text(encoding='utf8'))
Z = {k: Z[k] for k in ('LOCK', 'NT')}; S = {k: S[k] for k in ('gid', 'fl', 'g')}
x0, x1, z0, z1 = map(int, sys.argv[1:5]); st = int(sys.argv[5]) if len(sys.argv) > 5 else 2
AB = {'grass_block': '.', 'coarse_dirt': 'c', 'podzol': 'p', 'mud': 'm', 'dirt_path': '=', 'gravel': 'g', 'sand': 's', 'stone': 'S', 'andesite': 'a', 'dirt': 'd', 'moss_block': 'o', 'water': '~'}
keys = d['KEYS']
for z in range(z0, z1, st):
    a = ''; b = ''
    for x in range(x0, x1, st):
        zz, xx = z - w['z0'], x - w['x0']
        n = names[S['gid'][z, x]] if S['fl'][z, x] <= S['g'][z, x] else 'water'
        c = AB.get(n, '#')
        a += c.upper() if (Z['LOCK'][zz, xx] and c.isalpha()) else ('L' if Z['LOCK'][zz, xx] and c == '.' else c)
        nt = Z['NT'][zz, xx]
        b += AB.get(keys[nt].replace('minecraft:', '').split('[')[0], '#') if nt >= 0 else ('L' if Z['LOCK'][zz, xx] else ' ')
    print(z, a, '|', b)
