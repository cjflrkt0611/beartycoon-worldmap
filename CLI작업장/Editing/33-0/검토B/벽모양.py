"""고원 벽 모양 재기: 처마(밑 빈 바위), 곧은 면, 선반(같은 높이 띠), 좁은 세로 틈 — 전/후"""
import os, sys; os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, '검토B')
from 자동 import *
T = dict(북서=(4590, 4830, 1300, 1660), 가운데서=(4720, 4860, 1640, 1920), 가운데남서=(4730, 5050, 1890, 2040), 가운데남동=(5040, 5330, 1880, 2040), 가운데북동=(5200, 5420, 1640, 1900), 남서=(4870, 5000, 2120, 2370), 남남=(4980, 5230, 2260, 2410), 서=(4270, 4470, 1760, 2110), 남동=(5270, 5400, 2030, 2300), 남동동=(5400, 5620, 2100, 2300), 북동=(5290, 5560, 1350, 1700))
for t in sys.argv[1:] or T:
    x0, x1, z0, z1 = T[t]; V, A, ch, I, aa = two('바람벽', x0, x1, z0, z1, -40, 180); O = (x0, -40, z0)
    s = lambda W: ~(TT['air'] | TT['fluid'] | TT['plant'] | TT['tree'] | TT['art'])[W]
    v, a = s(V), s(A); r = {}
    for n, w in (('전', a), ('후', v)):
        un = np.zeros_like(w); un[1:] = w[1:] & ~w[:-1]          # 밑이 빈 바위
        # 좁은 세로 틈: 폭 1~2칸 빈칸(양옆 바위)이 5칸 넘게 위아래로
        gp = np.zeros_like(w)
        for ax in (1, 2):
            f = np.roll(w, 1, ax) & np.roll(w, -1, ax) & ~w
            f2 = ~w & ~np.roll(w, -1, ax) & np.roll(w, 1, ax) & np.roll(w, -2, ax); gp |= f | f2 | np.roll(f2, 1, ax)
        run = np.zeros(w.shape[1:], int); long = np.zeros(w.shape[1:], bool)
        for y in range(len(w)): run = np.where(gp[y], run+1, 0); long |= run >= 5
        # 곧은 세로 면: 한 방향 겉면이 가로 12칸·세로 8칸 이상 한 평면
        flat = 0; spots = []
        for ax, sg in ((1, 1), (1, -1), (2, 1), (2, -1)):
            f = w & ~np.roll(w, sg, ax); ln = 14
            st = np.ones((8, 1, ln) if ax == 1 else (8, ln, 1)); o = ND.binary_opening(f, st); flat += int(o.sum())
            if n == '후':
                l, k = ND.label(o & ND.binary_dilation(ch, iterations=1)); z = np.bincount(l.ravel()); spots += [(int(z[i]), P3(np.argwhere(l == i).mean(0), O)) for i in np.argsort(-z[1:])[:3]+1 if z[i] >= 112] if k else []
        r[n] = (int(un.sum()), int((un & ch).sum()), int(long.sum()), flat)
        if n == '후':
            lg = long & ch.any(0); l, k = ND.label(ND.binary_dilation(lg, iterations=2)); l = l*lg; z = np.bincount(l.ravel()); gs = [(int(z[i]), (int(np.argwhere(l == i)[0][1]+x0), int(np.argwhere(l == i)[0][0]+z0))) for i in np.argsort(-z[1:])[:4]+1] if k else []
    h, h0 = hmap(V, O), hmap(A, O)
    # 같은 높이 선반: 바뀐 열 중 같은 y 가 폭 2~4칸으로 길게 이어짐(계단꼴)
    c = ch.any(0); print(f'{t}: 밑 빈 바위 전 {r["전"][0]} 후 {r["후"][0]} (바뀐 칸 안 {r["후"][1]}) | 좁은 세로 틈 열 전 {r["전"][2]} 후 {r["후"][2]} | 넓고 곧은 면 칸 전 {r["전"][3]} 후 {r["후"][3]}'); print('    곧은 면 큰 것', sorted(spots, key=lambda q: -q[0])[:5], '틈 큰 것', gs)
    # 높이별 처마 큰 덩이(새로 생긴 것)
    un = np.zeros_like(v); un[3:] = v[3:] & ~v[2:-1] & ~v[1:-2] & ~v[:-3]; ua = np.zeros_like(a); ua[3:] = a[3:] & ~a[2:-1] & ~a[1:-2] & ~a[:-3]; q = un & ~ua & ND.binary_dilation(ch); l, k = ND.label(q, np.ones((3, 3, 3))); z = np.bincount(l.ravel()); print('    새 처마(밑 3칸 빔)', int(q.sum()), [(int(z[i]), P3(np.argwhere(l == i)[0], O)) for i in np.argsort(-z[1:])[:4]+1] if k else []); sys.stdout.flush()
