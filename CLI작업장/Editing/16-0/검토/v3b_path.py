"""화산 길 이어짐 다시: 설계 노선(ROAD) 열 + 남긴 흙길(DPKEEP) + 원래 매끈한 현무암 윗면을 포함해 걷기 덩어리를 잰다."""
import sys, json, collections
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\검토')
import numpy as np
from scipy import ndimage as nd
from common import *
import pathlib2 as PL
D = np.load(HERE/'v1_판독.npz'); OX, OZ = int(D['OX']), int(D['OZ'])
K = np.array(json.load(open(HERE/'v1_keys.json', encoding='utf8')))
R = np.load(ED/'화산/길칸_B.npz'); ox, oz = [int(v) for v in R['origin']]
print('ROAD origin', ox, oz, R['ROAD'].shape, 'ROAD 열', int(R['ROAD'].sum()), 'DPKEEP', int(R['DPKEEP'].sum()), 'DPCONV', int(R['DPCONV'].sum()))
Hn = D['H_now']; Tn = K[D['TOP_now']]; NZ, NX = Hn.shape
def place(a):
    out = np.zeros((NZ, NX), bool); z0, x0 = oz-OZ, ox-OX
    out[z0:z0+a.shape[0], x0:x0+a.shape[1]] = a; return out
ROAD = place(R['ROAD']); KEEP = place(R['DPKEEP']); CONV = place(R['DPCONV'])
TOPN = np.vectorize(lambda k: k.split('[')[0][10:])(Tn)
PATHN = ('polished_basalt', 'smooth_basalt', 'polished_blackstone_slab', 'polished_blackstone_stairs', 'polished_blackstone')
isp = np.isin(TOPN, PATHN); isdp = np.isin(TOPN, ('dirt_path', 'mud_brick_slab'))
print('ROAD 열 지금 윗면', collections.Counter(TOPN[ROAD].tolist()).most_common(10))
miss = ROAD & ~isp
labm, nm_ = nd.label(miss, np.ones((3, 3)))
mm = []
for i, sl in enumerate(nd.find_objects(labm), 1):
    m = labm[sl] == i; zz, xx = np.nonzero(m)
    mm.append(dict(열=int(m.sum()), x=int(xx.mean()+sl[1].start+OX), z=int(zz.mean()+sl[0].start+OZ), 윗면=collections.Counter(TOPN[sl][m].tolist()).most_common(3)))
mm.sort(key=lambda r: -r['열'])
print('ROAD인데 길 재질 아닌 열', int(miss.sum()), '무리', nm_, mm[:12])
P = ROAD | (KEEP & isdp) | (nd.binary_dilation(ROAD | KEEP, iterations=3) & isdp)
En = PL.eff_height(Hn, Tn)
for thr in (1.0, 0.5):
    lab = PL.links(P, En, thr); c = collections.Counter(lab[lab >= 0].tolist())
    print(f'걷기 덩어리(턱 {thr} 허용)', len(c), '큰 것', [s for _, s in c.most_common(10)], ' 10칸 미만 덩어리', sum(1 for s in c.values() if s < 10))
    if thr == 1.0: lab1, c1 = lab, c
PTS = {'마을 큰길 시작': (1092, 1586), '중턱 성문 앞': (1222, 1251), '정상 길 끝': (1050, 1204), '동쪽 둑길 가운데': (1340, 1080), '온천1 끝': (1072, 701),
       '온천2 끝': (1301, 1411), '온천3 끝': (927, 1471), '미니화산 북 끝': (1131, 433), '미니화산 북동 끝': (1683, 582), '남쪽 굽잇길': (1157, 1359), '정상 위쪽 굽이': (1173, 1181)}
for nmn, (x, z) in PTS.items():
    zi, xi = z-OZ, x-OX; sub = P[zi-4:zi+5, xi-4:xi+5]
    if not sub.any(): print(' ', nmn, '길 없음'); continue
    a, b = np.nonzero(sub); i = np.argmin((a-4)**2+(b-4)**2); zz, xx = zi-4+a[i], xi-4+b[i]
    print(' ', nmn, (int(xx+OX), int(zz+OZ)), '덩어리', int(lab1[zz, xx]), '크기', c1[int(lab1[zz, xx])])
# ROAD 를 따라 덩어리가 바뀌는 자리(끊김) 찾기: ROAD 8이웃 이은 노선 덩어리 안에서 서로 다른 걷기 덩어리가 맞닿는 곳
Rr = ROAD | (KEEP & isdp)
labR, nR = nd.label(Rr | P, np.ones((3, 3)))
print('노선(평면) 덩어리', nR, [int(s) for s in sorted(np.bincount(labR.ravel())[1:], reverse=True)[:8]])
brk = []
for dz, dx in ((0, 1), (1, 0), (1, 1), (1, -1)):
    a = P & np.roll(np.roll(P, -dz, 0), -dx, 1)
    b = lab1 != np.roll(np.roll(lab1, -dz, 0), -dx, 1)
    zz, xx = np.nonzero(a & b)
    for z, x in zip(zz, xx):
        brk.append((int(x+OX), int(z+OZ), float(abs(En[z, x]-En[(z+dz) % NZ, (x+dx) % NX]))))
labb = {}
print('평면으로 붙었는데 걷기 덩어리가 다른 이웃(높이 턱으로 끊김)', len(brk))
B = np.zeros((NZ, NX), bool)
for x, z, d in brk: B[z-OZ, x-OX] = True
lb, nb = nd.label(nd.binary_dilation(B, iterations=2), np.ones((3, 3)))
bl = []
for i, sl in enumerate(nd.find_objects(lb), 1):
    m = (lb[sl] == i) & B[sl]; zz, xx = np.nonzero(m)
    ds = [d for x, z, d in brk if sl[1].start <= x-OX < sl[1].stop and sl[0].start <= z-OZ < sl[0].stop]
    bl.append(dict(x=int(xx.mean()+sl[1].start+OX), z=int(zz.mean()+sl[0].start+OZ), y=int(Hn[sl][m].max()), 쌍=len(ds), 최대턱=max(ds)))
bl.sort(key=lambda r: -r['최대턱'])
print('턱 끊김 자리', len(bl), bl[:20])
# 평면 노선 덩어리끼리 떨어진 틈
json.dump(dict(ROAD밖재질=mm[:40], 끊김자리=bl), open(HERE/'v3b_길.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
np.savez_compressed(HERE/'v3b_길.npz', P=P, ROAD=ROAD, KEEP=KEEP, lab1=lab1, OX=OX, OZ=OZ)
