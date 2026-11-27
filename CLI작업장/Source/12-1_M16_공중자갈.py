"""12-1 M16 중앙 들판 폐허 둘레 공중 자갈 지우기. 사용: 12-1_M16_공중자갈.py [survey|apply|verify]"""
import sys, importlib.util, json, collections
from pathlib import Path
import numpy as np
sp = importlib.util.spec_from_file_location('c121', str(Path(__file__).with_name('12-1_공통.py'))); C = importlib.util.module_from_spec(sp); sp.loader.exec_module(C)
from scipy import ndimage as nd
mode = sys.argv[1] if len(sys.argv) > 1 else 'survey'
X0, Z0, X1, Z1, Y0, Y1 = 2690, 2000, 3170, 2310, 55, 130

def floating_gravel(V):
    """밑이 빈(공기·덮개) 자갈과, 그것이 빠지면 밑이 비게 되는 위쪽 자갈. bool 3D"""
    names, kind = C.tables()
    nm = names[V]; g = nm == 'gravel'
    empty = np.isin(kind[V], [0, 2])
    rem = np.zeros_like(g)
    while True:
        e2 = empty | rem
        below = np.zeros_like(g); below[1:] = e2[:-1]
        new = g & below & ~rem
        if not new.any(): break
        rem |= new
    return rem

B = C.Box(X0, Z0, X1, Z1, Y0, Y1).analyze()
names, kind = C.tables()
rem = floating_gravel(B.V)
lab, n = nd.label(rem, structure=np.ones((3, 3, 3)))
print('밑이 빈 자갈 칸', int(rem.sum()), '덩어리', n)
if mode == 'survey':
    L = B.locks()
    col = rem.any(0)
    for k, m in L.items(): print('  잠금', k, '열 겹침', int((col & m).sum()))
    K = kind[B.V]
    # 그 열 아래에 인공 블록이 있는지(자갈보다 낮은 곳)
    ys, zs, xs = np.nonzero(rem)
    under = collections.Counter()
    for y, z, x in zip(ys, zs, xs):
        colk = B.V[:y, z, x]
        t = np.nonzero(K[:y, z, x] >= 4)[0]
        under[names[colk[t[-1]]] if len(t) else '없음'] += 1
    print('  바로 아래 첫 고체', under.most_common())
    for i in range(1, n + 1):
        ys, zs, xs = np.nonzero(lab == i)
        print(i, 'x', xs.min() + X0, 'y', ys.min() + Y0, 'z', zs.min() + Z0, '칸', len(ys))
    # 자갈 총수
    print('자갈 총', int((names[B.V] == 'gravel').sum()))
    art = collections.Counter(names[B.V][K == 5].tolist()); print('인공 블록', art.most_common(30))
elif mode == 'apply':
    V = B.V
    # 지운 자갈 위에 얹힌 덮개(풀·눈 층)도 같이 지움
    cov = np.zeros_like(rem)
    up = rem.copy()
    for _ in range(3):
        nxt = np.zeros_like(rem); nxt[1:] = up[:-1]
        nxt &= (kind[V] == 2); cov |= nxt; up = nxt
    V[rem] = C.AIR; V[cov] = C.AIR
    print('지운 자갈', int(rem.sum()), '같이 지운 덮개', int(cov.sum()))
    B.save('M16')
elif mode == 'verify':
    S = C.Box(X0, Z0, X1, Z1, Y0, Y1, src=True)
    names, kind = C.tables()
    d = S.V != B.V
    print('전후 다른 칸', int(d.sum()), '전 블록', collections.Counter(names[S.V[d]].tolist()), '후 블록', collections.Counter(names[B.V[d]].tolist()))
    print('전: 밑 빈 자갈', int(floating_gravel(S.V).sum()), ' 후:', int(floating_gravel(B.V).sum()))
    # 새로 뜬 덮개
    K = kind[B.V]; fl = (K == 2); bel = np.zeros_like(fl); bel[1:] = (K[:-1] == 0)
    K0 = kind[S.V]; fl0 = (K0 == 2); bel0 = np.zeros_like(fl0); bel0[1:] = (K0[:-1] == 0)
    print('뜬 덮개 전', int((fl0 & bel0).sum()), '후', int((fl & bel).sum()))
    # 그림: 확대 위 + 눈높이 2곳
    rows = []
    for (cx, cz, r) in [(2840, 2070, 60), (3130, 2230, 60)]:
        a0, c0 = cx - r - X0, cz - r - Z0
        im = [C.top_image(b.V[:, c0:c0 + 2 * r, a0:a0 + 2 * r], Y0, 4) for b in (S, B)]
        # 지운 자리 표시(전 그림에 빨강 테두리)
        m = d.any(0)[c0:c0 + 2 * r, a0:a0 + 2 * r]
        mm = np.repeat(np.repeat(m, 4, 0), 4, 1); ed = mm & ~nd.binary_erosion(mm)
        im[0][ed] = (255, 0, 0)
        rows.append([(im[0], f'전 위에서 ({cx},{cz}) ±{r} · 빨강=지울 자갈'), (im[1], '후 위에서')])
    for eye, look in [((2850, 86, 2062), (2867, 87, 2040)), ((2812, 80, 2100), (2821, 82, 2092)), ((3120, 88, 2290), (3128, 86, 2282))]:
        im = [C.eye_image(b.V, X0, Y0, Z0, eye, look, maxd=90) for b in (S, B)]
        rows.append([(im[0], f'전 눈높이 {eye}→{look}'), (im[1], '후 눈높이(같은 시점)')])
    C.compose(rows, C.PV / 'M16_전후.png', 'M16 중앙 들판 공중 자갈')
    json.dump(dict(전=int(floating_gravel(S.V).sum()), 후=int(floating_gravel(B.V).sum()), 바뀐칸=int(d.sum())), open(C.ED / 'M16_검사.json', 'w', encoding='utf8'), ensure_ascii=False)
