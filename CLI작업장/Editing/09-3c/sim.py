"""둘레 정리 곡선 후보를 잰 높이(ana.py npz)로 흉내 내 비교: sim.py <이름> <G> [제외상자...]"""
import sys, numpy as np
Q = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\QA\09-3c'
z_ = np.load(Q + rf'\{sys.argv[1]}_h.npz'); ha, hb, D, X1, Z1 = z_['ha'], z_['hb'], z_['D'], int(z_['X1']), int(z_['Z1'])
G = int(sys.argv[2]); EXC = [tuple(map(int, s.split(','))) for s in sys.argv[3:]]
zz, xx = np.mgrid[Z1:Z1 + D.shape[0], X1:X1 + D.shape[1]]
ex = np.zeros(D.shape, bool)
for (e1, f1, e2, f2) in EXC: ex |= (xx >= e1) & (xx <= e2) & (zz >= f1) & (zz <= f2)
def prof(name, u):
    if name == 'smooth': return 3 * u * u - 2 * u ** 3
    if name == 'lin': return u
    if name == 'mix': return 0.5 * u + 0.5 * (3 * u * u - 2 * u ** 3)
    if name == 'cos': return (1 - np.cos(np.pi * u)) / 2
    raise ValueError
def run(pname, k, amin, amax, SL=25, raise_lim=6):
    h = ha.copy(); t = h.copy()
    df = h - G
    yard = (D >= 1) & (D <= 5)
    t[yard] = G
    rg = (D >= 6) & (D <= SL)
    ad = np.clip(np.abs(df) * k, amin, amax)
    u = (D - 5) / np.maximum(ad, 1)
    s = prof(pname, np.clip(u, 0, 1))
    tt = G + np.floor(df * s + 0.5).astype(int)
    m = rg & (u < 1)
    t[m] = tt[m]
    # 높이기 6칸 넘으면 그대로
    up = (t > h) & ((t - h) > raise_lim)
    t[up] = h[up]
    t[(D == 0) | ex | (D > SL)] = h[(D == 0) | ex | (D > SL)]
    ok = (D > 0) & ~ex
    def steep(H):
        n = 0; c = 0
        for dz, dx in ((0, 1), (1, 0)):
            o = ok[:ok.shape[0] - dz, :ok.shape[1] - dx] & ok[dz:, dx:] & (D[:D.shape[0] - dz, :D.shape[1] - dx] <= 26)
            a = np.abs(H[:H.shape[0] - dz, :H.shape[1] - dx] - H[dz:, dx:]) > 2
            yield o, a
    new = 0; mx = 0
    for (dz, dx), (o, a), (o2, b) in zip(((0, 1), (1, 0)), steep(ha), steep(t)):
        nn = o & b & ~a; new += int(nn.sum())
        if SHOW:
            for z, x in list(zip(*np.nonzero(nn)))[:12]:
                print('   ', x + X1, z + Z1, 'd', D[z, x], D[z + dz, x + dx], '전', ha[z, x], ha[z + dz, x + dx], '후', t[z, x], t[z + dz, x + dx])
    # 최대 이웃 차(새로 생긴 것 중)
    bord = int(((t != ha) & (D >= 26)).sum())
    return new, bord, int((t != ha).sum())
SHOW = True
print('smooth', run('smooth', 2, 4, 20)); print('mix', run('mix', 2, 4, 20))
SHOW = False
for p in ('smooth', 'lin', 'mix', 'cos'):
    for k, amin, amax in ((2, 4, 20), (3, 4, 20), (2.5, 4, 20), (4, 4, 20)):
        print(p, k, amin, amax, '새 급경사·테두리·바뀐칸', run(p, k, amin, amax))
print('현재 실제 결과(서버) 새 급경사는 steep.py 참고')
