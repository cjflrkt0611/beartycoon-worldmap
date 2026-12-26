"""새_<이름>.npz ↔ 지금 정본 상자 차이를 22-7_배열쓰기 목록으로. 목록.py <대상> <이름> <항목>"""
import sys; from 공통 import *
nm, d, tag = sys.argv[1:]; V0 = snap(nm); V = load(d)[0]; x0, x1, z0, z1, y0, y1 = BOX[nm]; y, z, x = np.nonzero(V != V0); u, i = np.unique(np.r_[V0[y, z, x], V[y, z, x]], return_inverse=True); n = len(y)
np.savez_compressed(ED/f'{tag}.npz', c=np.c_[x+x0, y+y0, z+z0].astype(np.int32), b=i[:n].astype(np.int32), a=i[n:].astype(np.int32), keys=np.array([io.REG.keys[k] for k in u])); print(tag, n, [io.REG.keys[k] for k in u if any(w in io.REG.names[k] for w in ('chest', 'campfire', 'sign', 'spawner', 'banner'))])
