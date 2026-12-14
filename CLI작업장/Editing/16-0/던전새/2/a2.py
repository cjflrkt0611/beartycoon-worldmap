import sys, json; from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; WS = HERE.parents[3]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io
C = json.load(open(HERE.parents[1]/'던전옮김/옮김2_칸.json', encoding='utf8'))['칸']
pre = {(c['x'], c['y'], c['z']): c['전'] for c in C}
import b94_lib as L
V, (ox, oz) = L.read_box(4352, 3584, 4543, 3759)
# 원래 땅(옛 던전 전) 높이: 지금 블록, 옛 칸이면 전
def blk(x, y, z):
    return pre.get((x, y, z)) or io.REG.keys[V[y+64, z-oz, x-ox]]
SOFT = ('air', 'cave_air', 'short_dry_grass', 'tall_dry_grass', 'dead_bush', 'cactus')
def h(x, z):
    for y in range(110, 40, -1):
        if blk(x, y, z).split('[')[0].replace('minecraft:', '') not in SOFT: return y
print('    ' + ' '.join(f'{x%100:3d}' for x in range(4398, 4482, 2)))
for z in range(3620, 3712, 2):
    print(z, ' '.join(f'{h(x, z):3d}' for x in range(4398, 4482, 2)))
# 땅속 빈칸·물·용암(Y20-68)
import collections
c = collections.Counter()
for x in range(4396, 4482):
    for z in range(3620, 3712):
        for y in range(25, 66):
            b = blk(x, y, z).replace('minecraft:', '').split('[')[0]
            if b in ('air', 'cave_air', 'water', 'lava'): c[b] += 1
print(c)
