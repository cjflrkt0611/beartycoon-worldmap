"""화산 기타: 새 용암 둘레(흐를 빈칸·불붙을 것), 바뀐 열 구덩이·솟음, B32 덩어리의 쌓은 높이, 길 4칸↑ 쌓은 자리."""
import sys, json, collections
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\검토')
import numpy as np
from scipy import ndimage as nd
from common import *
keys = json.load(open(HERE/'d1_keys.json', encoding='utf8'))
for k in keys: norm(k)
p = np.load(HERE/'d1_16-0_화산물.npz')
newlava = [(x, y, z) for x, y, z, b, a in zip(p['x'], p['y'], p['z'], p['b'], p['a']) if keys[a].startswith('minecraft:lava')]
xs = [c[0] for c in newlava]; zs = [c[2] for c in newlava]; ys = [c[1] for c in newlava]
print('새 용암', len(newlava), 'x', min(xs), max(xs), 'z', min(zs), max(zs), 'y', min(ys), max(ys))
V, (X0, Z0) = state_box('now', min(xs)-8, min(zs)-8, max(xs)+8, max(zs)+8)
N = io.REG.names
air = np.array([n in AIRS for n in N]); lava = np.array([n == 'lava' for n in N])
flam = np.array([n.endswith('_leaves') or n.endswith('_log') or n.endswith('_wood') or n.endswith('_planks') or n in PLANTS or 'wool' in n or n in ('hay_block', 'bookshelf', 'vine') for n in N])
L3 = np.zeros(V.shape, bool)
for x, y, z in newlava: L3[y+64, z-Z0, x-X0] = True
side_air = 0; below_air = 0
for x, y, z in newlava:
    yy, zz, xx = y+64, z-Z0, x-X0
    if air[V[yy-1, zz, xx]]: below_air += 1
    for dz, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        if air[V[yy, zz+dz, xx+dx]]: side_air += 1
print('새 용암 옆 빈칸', side_air, '밑 빈칸', below_air)
# 용암(전체) 둘레 3칸 안 불붙을 것
LA = lava[V]
near = nd.binary_dilation(L3, iterations=3) & ~L3
fl = collections.Counter(N[i] for i in V[near & flam[V]])
print('새 용암 3칸 안 불붙는 블록', sum(fl.values()), fl.most_common(8))
# 용암 위 빈칸 둘레
top = [(x, y, z) for x, y, z in newlava if air[V[y+65, z-Z0, x-X0]]]
print('윗면 드러난 새 용암', len(top))
D = np.load(HERE/'v1_판독.npz'); OX, OZ = 128, 128
Hn = D['H_now'].astype(int); Hp = D['H_pre'].astype(int)
CH = np.zeros(Hn.shape, bool)
for t in ('16-0_화산물', '16-0_화산지형', '16-0_화산길'):
    q = np.load(HERE/f'd1_{t}.npz'); CH[q['z']-OZ, q['x']-OX] = True
def pits(H):
    nb = np.stack([np.roll(H, 1, 0), np.roll(H, -1, 0), np.roll(H, 1, 1), np.roll(H, -1, 1)])
    return (nb.min(0)-H > 2), (H-nb.max(0) > 2)
pn, sn = pits(Hn); pp, sp = pits(Hp)
print('바뀐 열 구덩이(이웃 넷보다 3↑ 낮음) 전', int((pp & CH).sum()), '후', int((pn & CH).sum()), ' 솟음 전', int((sp & CH).sum()), '후', int((sn & CH).sum()))
zz, xx = np.nonzero(pn & CH & ~pp); print('  새 구덩이', [(int(x+OX), int(Hn[z, x]), int(z+OZ)) for z, x in zip(zz, xx)][:10])
zz, xx = np.nonzero(sn & CH & ~sp); print('  새 솟음', [(int(x+OX), int(Hn[z, x]), int(z+OZ)) for z, x in zip(zz, xx)][:10])
Q = np.load(HERE/'v3_길.npz'); F = Q['F']; up = Q['up']
lab, n = nd.label(F, np.ones((3, 3)))
for i, sl in enumerate(nd.find_objects(lab), 1):
    m = lab[sl] == i
    if m.sum() < 16: continue
    u = up[sl][m]; zz, xx = np.nonzero(m)
    print('B32 덩어리', int(m.sum()), '자리', int(xx.mean()+sl[1].start+OX), int(zz.mean()+sl[0].start+OZ), '쌓은 높이 최대', int(u.max()), '평균', round(float(u.mean()), 2), '2칸↑ 쌓은 열', int((u >= 2).sum()))
