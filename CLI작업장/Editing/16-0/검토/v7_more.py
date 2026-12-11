import sys, json, collections
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\검토')
import numpy as np
from scipy import ndimage as nd
import pathlib2 as PL
D = np.load('v1_판독.npz'); OX, OZ = 128, 128
LAB = np.zeros(D['H_now'].shape, np.int32); LAB[0:1984, 64:64+1856] = np.load(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\화산\물무리_lab.npy')
Hn, Hp = D['H_now'].astype(int), D['H_pre'].astype(int); WTp = D['WT_pre']; WCp = D['WC_pre']
for g in (6, 7):
    m = (LAB == g) & (WCp > 0); dep = (WTp - Hn)[m]
    print(g, '옛 수면-지금 땅 깊이 분포', collections.Counter(np.clip(dep, -3, 12).tolist()).most_common(), '옛 바닥 깊이', collections.Counter(np.clip((WTp-Hp)[m], 0, 15).tolist()).most_common(6))
    openm = m & (Hn < WTp); se = PL.straight_edges(openm, 16)
    print('  곧은 가장자리', sorted([(s[0], int(s[2]+OX), int(s[1]+OZ), s[3]) for s in se], reverse=True)[:5])
# 새 4단↑ 턱 자리
CH = np.zeros(Hn.shape, bool)
src = {}
for t in ('16-0_화산물', '16-0_화산지형', '16-0_화산길'):
    q = np.load(f'd1_{t}.npz'); CH[q['z']-OZ, q['x']-OX] = True
NEW = np.zeros(Hn.shape, bool)
for dz, dx in ((0, 1), (1, 0)):
    a, b = Hn[:Hn.shape[0]-dz, :Hn.shape[1]-dx], Hn[dz:, dx:]; ap, bp = Hp[:Hn.shape[0]-dz, :Hn.shape[1]-dx], Hp[dz:, dx:]
    m = (np.abs(a-b) >= 4) & (np.abs(ap-bp) < 4) & (CH[:Hn.shape[0]-dz, :Hn.shape[1]-dx] | CH[dz:, dx:])
    NEW[:Hn.shape[0]-dz, :Hn.shape[1]-dx] |= m
lab, n = nd.label(nd.binary_dilation(NEW, iterations=2), np.ones((3, 3))); rows = []
for i, sl in enumerate(nd.find_objects(lab), 1):
    m = (lab[sl] == i) & NEW[sl]; zz, xx = np.nonzero(m)
    rows.append((int(m.sum()), int(xx.mean()+sl[1].start+OX), int(Hn[sl][m].max()), int(zz.mean()+sl[0].start+OZ)))
rows.sort(reverse=True); print('새 4단↑ 턱 쌍 무리', n, rows[:15])
gl = {}
for r in rows:
    zi, xi = r[3]-OZ, r[1]-OX; gl[r] = int(LAB[zi, xi])
print('  물무리 번호', [gl[r] for r in rows[:15]])
