"""툰드라 안인데 눈 바이옴이 아닌 구간의 길 칸 찾기(읽기만)."""
import numpy as np, json, collections
from scipy import ndimage as nd
g = np.load(r'..\길지도.npz'); SRC = g['SRC'] > 0; TOP = g['TOP']; BIO = g['BIO']
m = np.load(r'..\..\15-1\모자이크_후.npz'); gb = m['gbio']; bn = [str(b).split(':')[-1] for b in m['bnames']]
SN = np.isin(gb, [i for i, b in enumerate(bn) if b in ('snowy_plains', 'snowy_taiga', 'snowy_slopes', 'frozen_peaks', 'frozen_river', 'grove', 'ice_spikes', 'jagged_peaks', 'snowy_beach')])
terr = nd.binary_closing(SN, structure=np.ones((3, 3)), iterations=25)   # 약 100칸까지 사이 메움
terr = nd.binary_fill_holes(terr)
T4 = np.kron(terr, np.ones((4, 4), bool)); S4 = np.kron(SN, np.ones((4, 4), bool))
tgt = SRC & T4 & ~S4
lab, n = nd.label(tgt, structure=np.ones((3, 3)))
out = []
for i, sl in enumerate(nd.find_objects(lab), 1):
    zz, xx = np.nonzero(lab[sl] == i); zz += sl[0].start; xx += sl[1].start
    b = collections.Counter(bn[gb[z // 4, x // 4]] for z, x in zip(zz, xx)).most_common(2)
    out.append(dict(칸=int(len(zz)), 가운데=[int(xx.mean()), int(zz.mean())], x=[int(xx.min()), int(xx.max())], z=[int(zz.min()), int(zz.max())], 바이옴=b))
out.sort(key=lambda o: -o['칸'])
print('대상 칸', int(tgt.sum()), '덩어리', len(out))
for o in out[:15]: print(o)
np.save(r'대상.npy', np.argwhere(tgt))
