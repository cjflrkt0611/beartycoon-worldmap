"""지면의 곧은 단차(같은 줄에서 3칸↑ 턱이 14칸↑ 이어짐) 찾기: 전에 없던 것만"""
import sys; from 공통 import *
def lines(G, th=3, ln=14):
    o = []
    for ax in (1, 0):
        d = np.abs(np.diff(G, axis=ax)) >= th; d = d if ax == 1 else d.T
        for j in range(d.shape[1]):
            c = np.r_[0, d[:, j].astype(int), 0]; e = np.diff(c); a, b = np.nonzero(e == 1)[0], np.nonzero(e == -1)[0]
            for p, q in zip(a, b):
                if q-p >= ln: o.append(('x', j+1440, p+3440, q+3440) if ax == 1 else ('z', j+3440, p+1440, q+1440))
    return o
if __name__ == '__main__':
    V0 = snap('쌍둥이'); V = load(sys.argv[1])[0]; G0, G = ground(V0), ground(V); m = (G0 != G)
    a = lines(G0); b = lines(G); print('지금', len(a), '새', len(b)); 
    for q in b:
        s = np.s_[q[2]-3440:q[3]-3440, q[1]-1440] if q[0] == 'x' else np.s_[q[1]-3440, q[2]-1440:q[3]-1440]; print(q, '바뀐 자리' if m[s].mean() > .5 else '원래 땅', 'Y', int(np.median(G[s]))-40)
