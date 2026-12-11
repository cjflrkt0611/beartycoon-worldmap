"""고칠 칸 후보 만들기: 벚나무 대각 줄기 잇기, 받침 없는 자갈, 솟은 열 확인."""
import sys, json, collections
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\검토')
import numpy as np
from scipy import ndimage as nd
from common import *
fix = []
# 1) 받침 없는 자갈
g = json.load(open(HERE/'v1_검사.json', encoding='utf8'))['now']['unsup_grav']
V, (X0, Z0) = state_box('now', 500, 470, 540, 500)
for x, y, z, b, bel in g:
    if x < 600:
        fix.append(dict(묶음='화산물', 이유='받침 없는 자갈(밑 공기, 블록 갱신 때 떨어짐)', x=x, y=y, z=z, 전='minecraft:gravel', 후='minecraft:tuff'))
    else:
        fix.append(dict(묶음='화산길', 이유='받침 없는 자갈(밑 공기)', x=x, y=y, z=z, 전='minecraft:gravel', 후='minecraft:smooth_basalt'))
# 2) 벚나무: 면으로 안 붙은 원목 조각 잇기
keys = json.load(open(HERE/'d1_keys.json', encoding='utf8'))
p = np.load(HERE/'d1_16-0_쌍둥이산.npz')
xs, zs = p['x'], p['z']
V, (X0, Z0) = state_box('now', int(xs.min())-3, int(zs.min())-3, int(xs.max())+3, int(zs.max())+3)
N = np.array(io.REG.names); nm_ = N[V]
log = np.isin(nm_, ('cherry_log', 'cherry_wood'))
l6, n6 = nd.label(log)
sizes = np.bincount(l6.ravel())
add = set()
for j in range(1, n6+1):
    m = l6 == j; a, b, c = np.nonzero(m); s = a == a.min()
    y0 = a.min()
    for zz, xx in zip(b[s], c[s]):
        below = nm_[y0-1, zz, xx]
        if below not in AIRS and below not in PLANTS and below != 'cherry_leaves': continue
        # 밑 대각(26이웃)에 다른 덩어리 원목이 있으면 바로 밑 칸을 채워 면으로 잇는다
        for dz in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dz == 0 and dx == 0: continue
                if log[y0-1, zz+dz, xx+dx] and l6[y0-1, zz+dz, xx+dx] != j:
                    add.add((int(xx+X0), int(y0-1-64), int(zz+Z0), below))
for x, y, z, below in sorted(add):
    fix.append(dict(묶음='쌍둥이산', 이유='원목 조각이 밑 조각과 모서리로만 닿음 → 바로 밑 칸을 원목으로 채워 면으로 이음', x=x, y=y, z=z, 전=f'minecraft:{below}', 후='minecraft:cherry_wood[axis=y]'))
print('벚나무 잇는 칸', len(add))
# 3) 솟은 열 두 곳
for (x, z) in ((1345, 1113), (1349, 1187)):
    V, (X0, Z0) = state_box('now', x-2, z-2, x+2, z+2); Vp, _ = state_box('16-0_화산물', x-2, z-2, x+2, z+2)
    N = np.array(io.REG.names)
    def col(VV, xx, zz):
        c = VV[:, zz-Z0, xx-X0]; nz = np.nonzero(~np.isin(N[c], AIRS))[0]; t = nz.max()
        return int(t-64), N[c[t]], N[c[t-1]]
    print((x, z), '지금', col(V, x, z), '전', col(Vp, x, z), '이웃 지금', [col(V, x+dx, z+dz)[0] for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))])
json.dump(fix, open(HERE/'z1_고칠칸_초안.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print('칸', len(fix))
