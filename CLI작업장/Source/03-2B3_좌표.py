"""03-2B3 보고용 /tp 좌표 뽑기(읽기만): 새 모래 큰 덩어리, 선인장 군락, 로비 참나무로 바뀐 나무 무리, 바이옴 변경 지점, 남은 단풍 섬.
실행: python -I Source/03-2B3_좌표.py"""
import sys, json
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'; sys.path.insert(0, str(WS/'Source'))
import numpy as np
from scipy import ndimage as ndi
B = np.load(ED/'03-2B3_저장후판독.npz'); g = B['g'].astype(np.int32)
Z = np.load(ED/'03-2B3_설계.npz'); J = json.loads((ED/'03-2B3_설계.json').read_text(encoding='utf8'))
C = np.load(ED/'03-2B3_검수.npz')
tm = Z['typemap']; chg = Z['chg']
def y(x, z): return int(g[z, x])+1
for t, k in (('W6', 1), ('W8', 2)):
    m = chg & (tm == k); lab, n = ndi.label(m, structure=np.ones((3, 3)))
    sz = np.bincount(lab.ravel()); sz[0] = 0
    for i in np.argsort(-sz)[:2]:
        zz, xx = np.nonzero(lab == i); j = len(zz)//2
        print(t, '새 모래 덩어리', int(sz[i]), '/tp @s', int(xx[j]), y(int(xx[j]), int(zz[j])), int(zz[j]))
for t in ('LD', 'WD'):
    cs = [c for c in J['선인장'] if c['유형'] == t]
    xs = np.array([c['x'] for c in cs]); zs = np.array([c['z'] for c in cs])
    d = np.hypot(xs[:, None]-xs[None], zs[:, None]-zs[None]); nn = (d < 40).sum(1); i = int(np.argmax(nn))
    print(t, '선인장 군락', int(nn[i]), '/tp @s', int(xs[i]), y(int(xs[i]), int(zs[i])), int(zs[i]))
sw = np.array([[s['x'], s['z']] for s in J['교체']])
d = np.hypot(sw[:, None, 0]-sw[None, :, 0], sw[:, None, 1]-sw[None, :, 1]); nn = (d < 30).sum(1); i = int(np.argmax(nn))
print('TL 로비 참나무 무리', int(nn[i]), '/tp @s', int(sw[i, 0]), y(int(sw[i, 0]), int(sw[i, 1])), int(sw[i, 1]))
nd = C['newdry']; lab, n = ndi.label(ndi.binary_dilation(nd, iterations=6)); cnt = np.bincount(lab.ravel(), weights=nd.ravel()); cnt[0] = 0; i = int(np.argmax(cnt))
zz, xx = np.nonzero((lab == i) & nd); j = len(zz)//2
print('마른 풀 바뀐 무리', int(cnt[i]), '/tp @s', int(xx[j]), y(int(xx[j]), int(zz[j])), int(zz[j]))
print('남은 단풍 섬 /tp @s 3040', y(3040, 2412), 2412)
print('바람 진입로 E1 잠금 경계 /tp @s 4337', y(4337, 2098), 2098)
