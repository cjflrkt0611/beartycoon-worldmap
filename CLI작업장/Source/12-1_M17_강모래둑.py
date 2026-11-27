"""12-1 M17 큰 강 동쪽 모래 둑(x3863–3926 z1890–2095): 굽이 안쪽 넓게·바깥 좁게, 사이는 잔디·자갈. 높이·물 그대로.
사용: 12-1_M17_강모래둑.py [design|apply|verify] [씨앗]"""
import sys, importlib.util, json, collections
from pathlib import Path
import numpy as np
sp = importlib.util.spec_from_file_location('c121', str(Path(__file__).with_name('12-1_공통.py'))); C = importlib.util.module_from_spec(sp); sp.loader.exec_module(C)
from scipy import ndimage as nd
mode = sys.argv[1] if len(sys.argv) > 1 else 'design'
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 7
X0, Z0, X1, Z1, Y0, Y1 = 3800, 1850, 3990, 2135, 40, 100
BX = (3863, 3927, 1890, 2096)       # 고칠 상자 x0,x1,z0,z1 (끝 미포함)


def profile(B):
    """z줄마다 (물가 x, 모래 칸 수). 물가 = x3830–3935 에서 마지막 물 열 다음."""
    out = {}
    for z in range(BX[2], BX[3]):
        wet = B.wet[z - Z0, 3830 - X0:3935 - X0]
        xs = 3830 + int(np.nonzero(wet)[0].max()) + 1
        row = B.gname[z - Z0, xs - X0:xs + 45 - X0]
        out[z] = (xs, int((row == 'sand').sum()))
    return out


def same_run(ws, tol=4):
    """폭이 (최대−최소 ≤ tol = ±2칸) 로 이어지는 가장 긴 구간 길이."""
    best = 0; a = 0
    for b in range(len(ws)):
        while max(ws[a:b + 1]) - min(ws[a:b + 1]) > tol: a += 1
        best = max(best, b - a + 1)
    return best


B = C.Box(X0, Z0, X1, Z1, Y0, Y1).analyze()
names, kind = C.tables()
if mode in ('design', 'apply'):
    H, W = B.g.shape
    zz, xx = np.mgrid[Z0:Z1, X0:X1]
    inbox = (xx >= BX[0]) & (xx < BX[1]) & (zz >= BX[2]) & (zz < BX[3])
    dist = nd.distance_transform_edt(~B.wet)
    p0 = profile(B); zs = np.array(sorted(p0)); xs = np.array([p0[z][0] for z in zs], np.float32); w0 = np.array([p0[z][1] for z in zs], np.float32)
    # 굽이: 물가선이 강 쪽(서쪽)으로 볼록한 곳 = 안쪽(퇴적). 곡률로 잰다
    sm = nd.gaussian_filter1d(xs, 10, mode='nearest'); cur = nd.gaussian_filter1d(np.gradient(np.gradient(sm)), 8, mode='nearest')
    bend = np.clip(cur / max(cur.max(), 1e-6), 0, 1)
    rng = np.random.default_rng(SEED)
    n1 = nd.gaussian_filter1d(rng.standard_normal(len(zs) + 200), 9)[100:-100]; n1 /= n1.std()
    n2 = nd.gaussian_filter1d(rng.standard_normal(len(zs) + 200), 4)[100:-100]; n2 /= n2.std()
    wz = np.clip(7.0 + 11 * bend + 3.4 * n1 + 1.0 * n2, 2, 20)
    # 상자 남북 끝 10칸은 지금 폭으로 이어 붙임
    t = np.clip(np.minimum(zs - BX[2], BX[3] - 1 - zs) / 10.0, 0, 1)
    wz = wz * t + np.minimum(w0, 26) * (1 - t)
    Wf = np.zeros((H, W), np.float32); Wf[BX[2] - Z0:BX[3] - Z0, :] = wz[:, None]
    Wf += 1.3 * C.noise((H, W), 9, SEED + 1, 2)
    L = B.locks()
    lock = L['건물'] | L['인공'] | L['길'] | L['나무'] | L['유체'] | L['없음']
    land = inbox & ~lock
    isS = B.gname == 'sand'; isG = B.gname == 'grass_block'
    cap = np.full((H, W), 17.0, np.float32); cap[BX[2] - Z0:BX[3] - Z0, :] = (17.0 + 12 * (1 - t))[:, None]
    want_sand = (dist <= Wf) & (dist <= cap)
    # 자갈: 폭이 좁은 구간 물가 2–4칸에 덩어리(12칸 이상)
    gn = C.noise((H, W), 22, SEED + 5, 2)
    narrow = np.zeros((H, W), bool); narrow[BX[2] - Z0:BX[3] - Z0, :] = (wz < 7)[:, None]
    gravel = land & narrow & (dist <= 2.5 + 1.5 * (gn > 0.45)) & (gn > 0.25) & (isS | isG)
    gravel = nd.binary_opening(gravel, iterations=1)
    lab, n = nd.label(gravel)
    for i in range(1, n + 1):
        if (lab == i).sum() < 12: gravel[lab == i] = False
    to_grass = land & isS & ~want_sand & ~gravel
    to_sand = land & isG & want_sand & ~gravel
    # 12칸 미만 조각 정리(두 번)
    for _ in range(2):
        after_sand = (isS & ~to_grass & ~gravel) | to_sand
        for val in (True, False):
            m = ((after_sand == val) & ~gravel & ~B.wet) if val else (~after_sand & ~gravel & ~B.wet)
            lab, n = nd.label(m)
            sizes = nd.sum(m, lab, np.arange(1, n + 1))
            small = np.isin(lab, np.nonzero(sizes < 12)[0] + 1) & land
            if val: to_grass |= small & isS; to_sand &= ~small
            else: to_sand |= small & isG; to_grass &= ~small
    # 1칸 폭 모래 가시(곧은 실선) 정리
    after_sand = (isS & ~to_grass & ~gravel) | to_sand
    opened = nd.binary_opening(after_sand | B.wet | gravel | ~inbox, structure=np.ones((3, 3), bool))
    spur = after_sand & ~opened & land
    to_grass |= spur & isS; to_sand &= ~spur
    print('가시 정리', int(spur.sum()))
    GR = C.R.get('grass_block', snowy='false'); DIRT = C.R.get('dirt'); SAND = C.R.get('sand'); GV = C.R.get('gravel')
    V = B.V; cov = [0]

    def paint(mask, top, sub, frm):
        for z, x in zip(*np.nonzero(mask)):
            gi = B.gi[z, x]
            V[gi, z, x] = top
            for k in (1, 2):
                if names[V[gi - k, z, x]] in frm: V[gi - k, z, x] = sub
            for k in (1, 2):
                if kind[V[gi + k, z, x]] == 2: V[gi + k, z, x] = C.AIR; cov[0] += 1
    paint(to_grass, GR, DIRT, ('sand',))
    paint(to_sand, SAND, SAND, ('dirt', 'grass_block'))
    paint(gravel, GV, GV, ('sand', 'dirt'))
    print('모래→잔디', int(to_grass.sum()), '잔디→모래', int(to_sand.sum()), '자갈', int(gravel.sum()), '걷은 덮개', cov[0])
    B2 = C.Box.__new__(C.Box); B2.__dict__.update(B.__dict__); B2.analyze()
    p1 = profile(B2); w1 = [p1[z][1] for z in sorted(p1)]
    print('모래 폭 전', [p0[z][1] for z in range(BX[2], BX[3], 8)]); print('모래 폭 후', [p1[z][1] for z in range(BX[2], BX[3], 8)])
    r0, r1 = same_run([p0[z][1] for z in sorted(p0)]), same_run(w1)
    print('같은 폭(±2) 가장 긴 구간 전', r0, '후', r1, '· 후 폭 범위', min(w1), max(w1))
    if r1 > 40: print('기준 못 맞춤(40칸 넘음) → 쓰지 않음'); sys.exit(1)
    if mode == 'apply': B.save('M17')
    else:
        from PIL import Image
        Image.fromarray(np.concatenate([C.top_image(B.V0[:, 30:255, 40:150], Y0, 4), C.top_image(V[:, 30:255, 40:150], Y0, 4)], 1)).save(C.ED / 'M17_설계.png')
elif mode == 'verify':
    S = C.Box(X0, Z0, X1, Z1, Y0, Y1, src=True).analyze()
    B.analyze(); names, kind = C.tables()
    d = S.V != B.V; ys, zs, xs = np.nonzero(d)
    print('전후 다른 칸', int(d.sum()), '열', int(d.any(0).sum()), 'x', xs.min() + X0, xs.max() + X0, 'z', zs.min() + Z0, zs.max() + Z0)
    print(' 전', collections.Counter(names[S.V[d]].tolist()).most_common(), '\n 후', collections.Counter(names[B.V[d]].tolist()).most_common())
    print('지면 높이 바뀐 열', int((S.g != B.g).sum()), '물 칸 바뀜', int((d & (kind[S.V] == 1)).sum()), '젖은 열 바뀜', int((d.any(0) & S.wet).sum()))
    p0, p1 = profile(S), profile(B)
    w0 = [p0[z][1] for z in sorted(p0)]; w1 = [p1[z][1] for z in sorted(p1)]
    print('같은 폭(±2칸) 가장 긴 구간 전', same_run(w0), '후', same_run(w1), '폭 전', min(w0), max(w0), '후', min(w1), max(w1))
    print('폭 후(4줄마다)', w1[::4])
    for nm_ in ('sand', 'gravel'):
        m = (B.gname == nm_) & ~B.wet; lab, n = nd.label(m); sizes = nd.sum(m, lab, np.arange(1, n + 1))
        chd = d.any(0)
        small = [i + 1 for i, s in enumerate(sizes) if s < 12 and chd[lab == i + 1].any()]
        print(nm_, '12칸 미만 조각(바뀐 열 포함)', len(small))
    K = kind[B.V]; fl = (K == 2); bel = np.zeros_like(fl); bel[1:] = (K[:-1] == 0)
    K0 = kind[S.V]; fl0 = (K0 == 2); bel0 = np.zeros_like(fl0); bel0[1:] = (K0[:-1] == 0)
    print('뜬 덮개 전', int((fl0 & bel0).sum()), '후', int((fl & bel).sum()))
    up = np.take_along_axis(B.V, np.clip(B.gi + 1, 0, B.V.shape[0] - 1)[None], 0)[0]
    bad = (B.gname == 'sand') & np.isin(names[up], ['oxeye_daisy', 'cornflower', 'fern', 'bush', 'leaf_litter', 'poppy']) & d.any(0)
    print('새 모래 위 꽃·고사리', int(bad.sum()))
    rows = []
    a = [C.top_image(b.V[:, 30:255, 40:150], Y0, 3) for b in (S, B)]
    rows.append([(a[0], '전 위에서 x3840–3950 z1880–2105'), (a[1], '후 위에서(같은 범위)')])
    for eye, look in [((3892, 66, 1946), (3880, 63, 1990)), ((3880, 67, 2075), (3872, 63, 2030)), ((3915, 72, 1900), (3890, 62, 1940))]:
        im = [C.eye_image(b.V, X0, Y0, Z0, eye, look, maxd=140) for b in (S, B)]
        rows.append([(im[0], f'전 눈높이 {eye}→{look}'), (im[1], '후 눈높이(같은 시점)')])
    C.compose(rows, C.PV / 'M17_전후.png', 'M17 큰 강 모래 둑')
    json.dump(dict(전=same_run(w0), 후=same_run(w1), 바뀐칸=int(d.sum()), 폭후=[min(w1), max(w1)]), open(C.ED / 'M17_검사.json', 'w', encoding='utf8'), ensure_ascii=False)
