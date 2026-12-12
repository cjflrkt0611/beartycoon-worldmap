# 들 한 곳 읽기(잘라서): V[y-Y0, z, x], Y0=30..149. 전(B)은 칸 목록의 '전'을 거꾸로 얹음
from draw import *
from scipy import ndimage as nd
Y0, NY = 30, 120
BX = {'1c': (1840, 3424, 2895, 4447), '4': (464, 3392, 1615, 4351), '들': (1552, 2768, 2015, 3231)}
TG = {'1c': '평야_1c', '4': '평야_4', '들': '평야_합친_보정'}
VEG = lambda: lut(lambda n: n.endswith(('_leaves', '_log', '_wood', '_fence', 'vine', '_fence_gate')) or n in PLANT or n.endswith('carpet'))
def load(k):
    X0, Z0, X1, Z1 = BX[k]; V = np.zeros((NY, Z1-Z0+1, X1-X0+1), np.int16)
    for z in range(Z0, Z1+1, 256):
        for x in range(X0, X1+1, 256):
            x1, z1 = min(x+255, X1), min(z+255, Z1); v, o = box(SNAP, x, z, x1, z1); V[:, z-Z0:z1-Z0+1, x-X0:x1-X0+1] = v[Y0+64:Y0+64+NY, z-o[1]:z1-o[1]+1, x-o[0]:x1-o[0]+1]
    B = V.copy()
    for t in TAGS[TAGS.index(TG[k]):][::-1]:
        c = cells(t); x, z = c[:, 0]-X0, c[:, 2]-Z0; q = (x >= 0) & (x < V.shape[2]) & (z >= 0) & (z < V.shape[1]); B[c[q, 1]-Y0, z[q], x[q]] = c[q, 3]
    return V, B, X0, Z0
def ground(W): s = (kinds(W) == 1) & ~VEG()[W]; return NY-1-np.argmax(s[::-1], 0)
def at(W, h): zi, xi = np.indices(h.shape); return W[np.clip(h, 0, NY-1), zi, xi]
def runs(E):
    o_ = []
    for k in range(E.shape[0]):
        p = np.diff(np.r_[0, E[k].astype(int), 0]); s, e = np.nonzero(p == 1)[0], np.nonzero(p == -1)[0]; o_ += [(int(b-a), k, int(a)) for a, b in zip(s, e)]
    return sorted(o_, reverse=True)
