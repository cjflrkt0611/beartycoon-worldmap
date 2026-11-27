"""12-1 M15 화산 동쪽 용암 수로를 굳은 현무암 다리 3곳 + 섬 2곳으로 끊기(B안). 가장자리(둑)는 건드리지 않음.
사용: 12-1_M15_용암수로.py [design|apply|verify]"""
import sys, importlib.util, json, collections
from pathlib import Path
import numpy as np
sp = importlib.util.spec_from_file_location('c121', str(Path(__file__).with_name('12-1_공통.py'))); C = importlib.util.module_from_spec(sp); sp.loader.exec_module(C)
from scipy import ndimage as nd
mode = sys.argv[1] if len(sys.argv) > 1 else 'design'
X0, Z0, X1, Z1, Y0, Y1 = 1100, 1050, 1290, 1140, 170, 262
CH = (1125, 1236, 1080, 1113)          # 수로 구간(x0,x1,z0,z1) — 곧은 가장자리 z1082·z1110, x1138–1232
BARS = [(1157, 0.22, 6.5, 11), (1189, -0.30, 8.5, 12), (1213, 0.12, 5.5, 13)]   # (가운데 x, z에 따른 기울기, 평균 두께, 씨앗)
ISLES = [(1172, 1090, 3.2, 21), (1201, 1103, 2.6, 22)]                           # (x, z, 반지름, 씨앗)

def lava_top(V):
    names, kind = C.tables()
    lava = names[V] == 'lava'; ny = V.shape[0]
    lt = ny - 1 - np.argmax(lava[::-1], axis=0); lt[~lava.any(0)] = -1
    return lava, lt

def runs(V):
    """수로 구간 z줄마다 x 방향으로 이어진 용암 열의 가장 긴 길이."""
    lava, lt = lava_top(V)
    col = (lt >= 0)[CH[2] - Z0:CH[3] - Z0, CH[0] - X0:CH[1] - X0]
    out = {}
    for i, row in enumerate(col):
        best = cur = 0
        for v in row:
            cur = cur + 1 if v else 0; best = max(best, cur)
        out[CH[2] + i] = best
    return out

def design(B):
    lava, lt = lava_top(B.V)
    H, W = lt.shape
    zz, xx = np.mgrid[Z0:Z1, X0:X1].astype(np.float32)
    m = np.zeros((H, W), bool); bump = np.zeros((H, W), np.float32)
    for xc, sl, th, seed in BARS:
        n1 = C.noise((H, W), 9, seed, 2); n2 = C.noise((H, W), 7, seed + 100, 2)
        cen = xc + sl * (zz - 1095) + 2.6 * n1
        half = np.clip(th / 2 * (1 + 0.55 * n2), 2.0, None)
        d = np.abs(xx - cen) / half
        m |= d < 1
        bump = np.maximum(bump, np.clip(1 - d, 0, 1) * 2.2)
    for xc, zc, r, seed in ISLES:
        n1 = C.noise((H, W), 5, seed, 2)
        d = np.hypot((xx - xc) / (r * 1.5), (zz - zc) / r) * (1 + 0.35 * n1)
        m |= d < 1
        bump = np.maximum(bump, np.clip(1 - d, 0, 1) * 1.6)
    inch = (xx >= CH[0]) & (xx < CH[1]) & (zz >= CH[2]) & (zz < CH[3])
    m &= inch & (lt >= 0)
    # 높이 혹: 덩어리 노이즈로 0–2칸
    hb = np.rint(bump * (0.6 + 0.5 * C.noise((H, W), 6, 31, 2))).clip(0, 2).astype(int)
    mat = C.noise((H, W), 7, 41, 2)
    return m, hb, mat, lava, lt

B = C.Box(X0, Z0, X1, Z1, Y0, Y1).analyze()
if mode in ('design', 'apply'):
    m, hb, mat, lava, lt = design(B)
    names, kind = C.tables()
    BAS = C.R.get('basalt', axis='y'); SB = C.R.get('smooth_basalt'); BK = C.R.get('blackstone')
    V = B.V; n_l = n_a = 0
    for z, x in zip(*np.nonzero(m)):
        blk = BK if mat[z, x] < -0.35 else (SB if mat[z, x] > 0.30 else BAS)
        colv = V[:, z, x]
        li = np.nonzero(lava[:, z, x])[0]
        colv[li] = blk; n_l += len(li)
        for k in range(1, hb[z, x] + 1):
            if colv[lt[z, x] + k] == C.AIR: colv[lt[z, x] + k] = blk; n_a += 1
    print('막는 열', int(m.sum()), '용암→굳은 돌', n_l, '위에 얹은 칸', n_a)
    r = runs(V); print('수로 줄별 가장 긴 용암 구간(후):', max(r.values()), {k: v for k, v in r.items() if v})
    r0 = runs(B.V0); print('(전)', max(r0.values()))
    # 새는 곳: 용암 칸 옆(4방향)·아래가 공기인 쌍이 새로 생겼는지
    def leaks(Vv):
        nm = names[Vv]; lv = nm == 'lava'; air = kind[Vv] == 0
        c = np.zeros_like(lv)
        c[:, 1:, :] |= lv[:, 1:, :] & air[:, :-1, :]; c[:, :-1, :] |= lv[:, :-1, :] & air[:, 1:, :]
        c[:, :, 1:] |= lv[:, :, 1:] & air[:, :, :-1]; c[:, :, :-1] |= lv[:, :, :-1] & air[:, :, 1:]
        c[1:] |= lv[1:] & air[:-1]
        return c
    l0, l1 = leaks(B.V0), leaks(V)
    print('용암-공기 맞닿은 용암 칸 전', int(l0.sum()), '후', int(l1.sum()), '새로 생긴', int((l1 & ~l0).sum()))
    if max(r.values()) >= 40 or (l1 & ~l0).any(): print('기준 못 맞춤 → 쓰지 않음'); sys.exit(1)
    if mode == 'apply': B.save('M15')
    else:
        from PIL import Image
        Image.fromarray(C.top_image(V[:, 20:70, 20:150], Y0, 5)).save(C.ED / 'M15_설계.png')
elif mode == 'verify':
    S = C.Box(X0, Z0, X1, Z1, Y0, Y1, src=True)
    names, kind = C.tables()
    d = S.V != B.V
    ys, zs, xs = np.nonzero(d)
    print('전후 다른 칸', int(d.sum()), 'x', xs.min() + X0, xs.max() + X0, 'z', zs.min() + Z0, zs.max() + Z0, 'y', ys.min() + Y0, ys.max() + Y0)
    print(' 전', collections.Counter(names[S.V[d]].tolist()), '후', collections.Counter(names[B.V[d]].tolist()))
    r0, r1 = runs(S.V), runs(B.V)
    print('줄별 가장 긴 곧은 용암 구간 전', max(r0.values()), '후', max(r1.values()))
    # 용암 열이 아닌 곳이 바뀌었는지(가장자리 불변)
    lava0, lt0 = lava_top(S.V)
    print('용암 열 밖에서 바뀐 열', int((d.any(0) & (lt0 < 0)).sum()))
    # 새는 곳
    def leaks(Vv):
        nm = names[Vv]; lv = nm == 'lava'; air = kind[Vv] == 0
        c = np.zeros_like(lv)
        c[:, 1:, :] |= lv[:, 1:, :] & air[:, :-1, :]; c[:, :-1, :] |= lv[:, :-1, :] & air[:, 1:, :]
        c[:, :, 1:] |= lv[:, :, 1:] & air[:, :, :-1]; c[:, :, :-1] |= lv[:, :, :-1] & air[:, :, 1:]
        c[1:] |= lv[1:] & air[:-1]
        return c
    l0, l1 = leaks(S.V), leaks(B.V)
    print('용암이 공기와 맞닿은 칸 전', int(l0.sum()), '후', int(l1.sum()), '새로', int((l1 & ~l0).sum()))
    # 불 붙는 블록: 바뀐 칸 5칸 안
    FL = [i for i, n in enumerate(names) if any(k in n for k in ('planks', '_log', '_wood', 'leaves', 'wool', 'hay', 'fence', 'bookshelf', 'carpet')) or C.kind_of(n) == 2]
    near = nd.binary_dilation(d, iterations=5)
    print('바뀐 칸 5칸 안 불 붙는 블록', int((np.isin(B.V, FL) & near).sum()))
    # 뜬 블록: 새 고체 칸 아래가 공기
    newsolid = d & (kind[B.V] >= 4); bel = np.zeros_like(d); bel[1:] = kind[B.V][:-1] < 4
    print('새 고체 칸 중 밑이 빈 것', int((newsolid & bel).sum()))
    hh = collections.Counter()
    lt1 = lava_top(B.V)[1]
    dz, dx = np.nonzero(d.any(0))
    Bn = B.analyze()
    for z, x in zip(dz, dx): hh[int(Bn.g[z, x] - (lt0[z, x] + Y0))] += 1
    print('다리 윗면 − 원래 용암면', sorted(hh.items()))
    rows = []
    a = [C.top_image(b.V[:, 15:75, 15:150], Y0, 5) for b in (S, B)]
    rows.append([(a[0], '전 위에서 x1115–1250 z1065–1125')]); rows.append([(a[1], '후 위에서(같은 범위)')])
    for eye, look in [((1140, 252, 1072), (1215, 205, 1100)), ((1196, 224, 1078), (1180, 224, 1100)), ((1240, 200, 1118), (1195, 220, 1094))]:
        im = [C.eye_image(b.V, X0, Y0, Z0, eye, look, maxd=150) for b in (S, B)]
        rows.append([(im[0], f'전 눈높이 {eye}→{look}'), (im[1], '후 눈높이(같은 시점)')])
    C.compose(rows, C.PV / 'M15_전후.png', 'M15 화산 동쪽 용암 수로 — 굳은 현무암 다리 3 + 섬 2')
    json.dump(dict(전=max(r0.values()), 후=max(r1.values()), 바뀐칸=int(d.sum()), 새는곳=int((l1 & ~l0).sum())), open(C.ED / 'M15_검사.json', 'w', encoding='utf8'), ensure_ascii=False)
