"""12-1 M14 화산 북·서 해안의 회백토·자갈 띠: 해안선이 굽는 곳(만·곶)에만 덩어리로 남기고 나머지는 잔디, 물가 2–4칸은 모래. 높이 그대로.
회백토·자갈을 새로 깔지 않는다(남기는 덩어리는 원래 그 자리 재질).
사용: 12-1_M14_화산해안띠.py [design|apply|verify]"""
import sys, importlib.util, json, collections
from pathlib import Path
import numpy as np
sp = importlib.util.spec_from_file_location('c121', str(Path(__file__).with_name('12-1_공통.py'))); C = importlib.util.module_from_spec(sp); sp.loader.exec_module(C)
from scipy import ndimage as nd
mode = sys.argv[1] if len(sys.argv) > 1 else 'design'
X0, Z0, X1, Z1, Y0, Y1 = 90, 60, 1750, 2100, 56, 74
NKEEP = 13          # 남길 덩어리 수 상한
SPACING = 120       # 덩어리 사이 최소 거리


def fields(B):
    sea = B.wet & ((B.fi + Y0) == 62)
    lab, n = nd.label(sea); sizes = nd.sum(sea, lab, np.arange(1, n + 1)); big = lab == (np.argmax(sizes) + 1)
    dist = nd.distance_transform_edt(~big)
    solid_top = B.gi == B.V.shape[0] - 1
    land = ~B.wet & ~solid_top & B.have
    pg = land & np.isin(B.gname, ['podzol', 'gravel'])
    return big, dist, land, pg


def band_of(pg, dist):
    lab, n = nd.label(pg, structure=np.ones((3, 3)))
    z12 = (dist >= 3) & (dist <= 12)
    touch = np.unique(lab[z12 & pg]); touch = touch[touch > 0]
    sizes = nd.sum(pg, lab, touch)
    return lab, touch, sizes


def ratio(B):
    big, dist, land, pg = fields(B)
    z12 = (dist >= 3) & (dist <= 12) & ~B.wet & B.have
    return round(100 * float((z12 & pg).sum()) / max(1, int(z12.sum())), 2), int(z12.sum()), int((z12 & pg).sum())


def clumps(B):
    """해안(바다 45칸 안)의 회백토·자갈 덩어리마다 (칸, 길이=가장 먼 두 칸 사이 근사, 회백토 칸, 중심)."""
    big, dist, land, pg = fields(B)
    m = pg & (dist <= 45)
    lab, n = nd.label(m, structure=np.ones((3, 3)))
    out = []
    for i, sl in enumerate(nd.find_objects(lab)):
        mm = lab[sl] == i + 1
        zs, xs = np.nonzero(mm)
        ext = int(np.hypot(np.ptp(zs) + 1, np.ptp(xs) + 1)) if len(zs) > 400 else int(max(np.hypot(zs[:, None] - zs[None], xs[:, None] - xs[None]).max() + 1, 1))
        out.append(dict(칸=int(mm.sum()), 길이=ext, 회백토=int((B.gname[sl][mm] == 'podzol').sum()), x=int(xs.mean() + sl[1].start + X0), z=int(zs.mean() + sl[0].start + Z0)))
    return out


B = C.Box(X0, Z0, X1, Z1, Y0, Y1).analyze()
names, kind = C.tables()
if mode in ('design', 'apply'):
    H, W = B.g.shape
    big, dist, land, pg = fields(B)
    lab, touch, sizes = band_of(pg, dist)
    band = np.isin(lab, touch)
    L = B.locks()
    lock = L['건물'] | L['인공'] | L['길'] | L['나무'] | L['유체'] | L['없음']
    band &= ~lock
    r0 = ratio(B); print('전: 3–12칸 띠 재질 비율', r0, '· 띠 칸', int(band.sum()))
    # ---- 굽는 곳(만·곶) 찾기: 바다 비율을 넓게 흐려 0.5 에서 먼 곳
    c = nd.gaussian_filter(big.astype(np.float32), 18)
    shore = land & (dist <= 1.5)
    base = float(np.median(c[shore]))                      # 곧은 해안의 물가 값
    score = np.where(shore & nd.binary_dilation(band, iterations=3), np.abs(c - base), 0)
    print('곧은 해안 기준값', round(base, 3), '물가 굽음 분위 50/90/99', np.percentile(np.abs(c[shore] - base), [50, 90, 99]).round(3).tolist())
    pts = []
    sc = score.copy()
    zz, xx = np.mgrid[0:H, 0:W]
    while len(pts) < NKEEP:
        i = int(np.argmax(sc)); z, x = divmod(i, W)
        if sc[z, x] < 0.02: break
        pts.append((z, x, float(sc[z, x]), '만' if c[z, x] > base else '곶'))
        sc[np.hypot(zz - z, xx - x) < SPACING] = 0
    keep = np.zeros((H, W), bool)
    nzb = C.noise((H, W), 11, 501, 2); nzb /= nzb.std()
    rng = np.random.default_rng(77)
    for k, (z, x, s, kd) in enumerate(pts):
        R = float(rng.uniform(15, 22))
        while True:
            d = np.hypot((zz - z), (xx - x)) * (1 + 0.22 * nzb)
            blob = (d < R) & band
            lb, n = nd.label(blob)
            if n > 1:
                szs = nd.sum(blob, lb, np.arange(1, n + 1)); blob = lb == (np.argmax(szs) + 1)
            zs_, xs_ = np.nonzero(blob)
            ext = np.hypot(np.ptp(zs_) + 1, np.ptp(xs_) + 1) if len(zs_) else 0
            if blob.sum() <= 560 and ext < 56: break
            R -= 1.5
        keep |= blob
        print(f'  남김 {k + 1}: ({x + X0},{z + Z0}) {kd} 굽음 {s:.3f} 반지름 {R:.1f} 칸 {int(blob.sum())} 길이 {ext:.0f} 재질', collections.Counter(B.gname[blob].tolist()).most_common(2))
    # ---- 나머지: 물가 2–4칸 모래(군데군데 끊김), 그 밖은 잔디
    na = C.noise((H, W), 26, 502, 2); na /= na.std()
    nb = C.noise((H, W), 21, 503, 2); nb /= nb.std()
    sw = np.clip(3.0 + 1.0 * na, 2, 4.4)
    sw = np.where(nb < -0.75, 0, sw)
    conv = band & ~keep
    to_sand = conv & (dist <= sw)
    # 새 모래 띠가 60칸 넘게 이어지면 가운데를 끊는다
    for _ in range(40):
        ls, n = nd.label(to_sand, structure=np.ones((3, 3)))
        done = True
        for i, sl in enumerate(nd.find_objects(ls)):
            ext = np.hypot(sl[0].stop - sl[0].start, sl[1].stop - sl[1].start)
            if ext >= 56:
                mm = ls[sl] == i + 1; zs_, xs_ = np.nonzero(mm)
                j = len(zs_) // 2 if (sl[1].stop - sl[1].start) < (sl[0].stop - sl[0].start) else int(np.argsort(xs_)[len(xs_) // 2])
                cz, cx = zs_[j] + sl[0].start, xs_[j] + sl[1].start
                to_sand[np.hypot(zz - cz, xx - cx) * (1 + 0.2 * nzb) < 6.5] = False
                done = False
        if done: break
    # 12칸 미만 모래 조각 정리
    ls, n = nd.label(to_sand | (land & (B.gname == 'sand')))
    szs = nd.sum(np.ones_like(ls), ls, np.arange(1, n + 1))
    to_sand &= ~np.isin(ls, np.nonzero(szs < 12)[0] + 1)
    # 남긴 덩어리에서 떨어져 나온 12칸 미만 조각은 잔디로
    lk, n = nd.label(keep, structure=np.ones((3, 3))); szs = nd.sum(keep, lk, np.arange(1, n + 1))
    keep &= ~np.isin(lk, np.nonzero(szs < 12)[0] + 1)
    conv = band & ~keep
    to_grass = conv & ~to_sand
    GR = C.R.get('grass_block', snowy='false'); DIRT = C.R.get('dirt'); SAND = C.R.get('sand')
    V = B.V; gi = B.gi
    zs_, xs_ = np.nonzero(to_grass)
    V[gi[zs_, xs_], zs_, xs_] = GR
    for k in (1, 2):
        b = V[gi[zs_, xs_] - k, zs_, xs_]; m = np.isin(names[b], ['stone', 'gravel', 'podzol'])
        V[gi[zs_[m], xs_[m]] - k, zs_[m], xs_[m]] = DIRT
    zs_, xs_ = np.nonzero(to_sand)
    V[gi[zs_, xs_], zs_, xs_] = SAND
    up = V[gi[zs_, xs_] + 1, zs_, xs_]; m = kind[up] == 2
    V[gi[zs_[m], xs_[m]] + 1, zs_[m], xs_[m]] = C.AIR
    print('잔디로', int(to_grass.sum()), '모래로', int(to_sand.sum()), '남김', int(keep.sum()), '모래 위 걷은 덮개', int(m.sum()))
    B2 = C.Box.__new__(C.Box); B2.__dict__.update(B.__dict__); B2.analyze()
    r1 = ratio(B2); print('후: 3–12칸 띠 재질 비율', r1)
    cl = clumps(B2); big_cl = [c_ for c_ in cl if c_['칸'] >= 12]
    print('후 해안 덩어리', len(cl), '가장 긴', max(c_['길이'] for c_ in cl), '가장 큰', max(c_['칸'] for c_ in cl), '12칸 미만', sum(1 for c_ in cl if c_['칸'] < 12))
    if r1[0] >= 25 or max(c_['길이'] for c_ in cl) >= 60 or max(c_['칸'] for c_ in cl) >= 600: print('기준 못 맞춤 → 쓰지 않음'); sys.exit(1)
    if mode == 'apply': B.save('M14')
    else:
        from PIL import Image
        Image.fromarray(np.concatenate([C.top_image(B.V0[:, 30:290, 160:1500], Y0, 1), C.top_image(V[:, 30:290, 160:1500], Y0, 1)], 0)).save(C.ED / 'M14_설계_북.png')
        Image.fromarray(np.concatenate([C.top_image(B.V0[:, 450:1680, 0:260], Y0, 1), C.top_image(V[:, 450:1680, 0:260], Y0, 1)], 1)).save(C.ED / 'M14_설계_서.png')
elif mode == 'verify':
    S = C.Box(X0, Z0, X1, Z1, Y0, Y1, src=True).analyze()
    B.analyze(); names, kind = C.tables()
    d = S.V != B.V; ys, zs, xs = np.nonzero(d)
    print('전후 다른 칸', int(d.sum()), '열', int(d.any(0).sum()), 'x', xs.min() + X0, xs.max() + X0, 'z', zs.min() + Z0, zs.max() + Z0, 'y', ys.min() + Y0, ys.max() + Y0)
    u0, c0 = np.unique(S.V[d], return_counts=True); u1, c1 = np.unique(B.V[d], return_counts=True)
    print(' 전', sorted(zip(c0.tolist(), names[u0].tolist()), reverse=True), '\n 후', sorted(zip(c1.tolist(), names[u1].tolist()), reverse=True))
    print('지면 높이 바뀐 열', int((S.g != B.g).sum()), '유체 칸 전', int((kind[S.V] == 1).sum()), '후', int((kind[B.V] == 1).sum()), '젖은 열 변경', int((d.any(0) & S.wet).sum()))
    r0, r1 = ratio(S), ratio(B)
    print('3–12칸 띠 재질 비율 전', r0, '후', r1)
    cl0, cl1 = clumps(S), clumps(B)
    print('해안 덩어리 전', len(cl0), '가장 긴', max(c_['길이'] for c_ in cl0), '가장 큰', max(c_['칸'] for c_ in cl0))
    print('해안 덩어리 후', len(cl1), '가장 긴', max(c_['길이'] for c_ in cl1), '가장 큰', max(c_['칸'] for c_ in cl1), '회백토 가장 큰', max(c_['회백토'] for c_ in cl1), '12칸 미만', sum(1 for c_ in cl1 if c_['칸'] < 12))
    for c_ in sorted(cl1, key=lambda c_: -c_['칸']): print('   ', c_)
    # 새 모래: 조각 길이, 12칸 미만
    ns = (B.gname == 'sand') & (S.gname != 'sand')
    ls, n = nd.label(ns, structure=np.ones((3, 3)))
    exts = [float(np.hypot(sl[0].stop - sl[0].start, sl[1].stop - sl[1].start)) for sl in nd.find_objects(ls)]
    print('새 모래 조각', n, '가장 긴', round(max(exts), 1) if exts else 0, '칸', int(ns.sum()))
    big, dist, land, pg = fields(S)
    print('새 모래의 바다 거리 최대', float(dist[ns].max()) if ns.any() else 0)
    alls = (B.gname == 'sand') & ~B.wet; ls2, n2 = nd.label(alls); sz2 = nd.sum(alls, ls2, np.arange(1, n2 + 1)); has = nd.maximum(ns, ls2, np.arange(1, n2 + 1))
    print('12칸 미만 모래 조각(새 모래 포함)', int(((sz2 < 12) & (has > 0)).sum()))
    K = kind[B.V]; fl = (K == 2); bel = np.zeros_like(fl); bel[1:] = (K[:-1] == 0)
    K0 = kind[S.V]; fl0 = (K0 == 2); bel0 = np.zeros_like(fl0); bel0[1:] = (K0[:-1] == 0)
    print('뜬 덮개 전', int((fl0 & bel0).sum()), '후', int((fl & bel).sum()))
    up = np.take_along_axis(B.V, np.clip(B.gi + 1, 0, B.V.shape[0] - 1)[None], 0)[0]
    print('새 모래 위 식물', int((ns & (kind[up] == 2)).sum()))
    json.dump(dict(전=r0[0], 후=r1[0], 바뀐칸=int(d.sum()), 덩어리후=len(cl1), 가장긴=max(c_['길이'] for c_ in cl1), 가장큰=max(c_['칸'] for c_ in cl1), 덩어리=cl1),
              open(C.ED / 'M14_검사.json', 'w', encoding='utf8'), ensure_ascii=False)
    rows = []
    a = [C.top_image(b.V[:, 30:290, 160:1500], Y0, 1) for b in (S, B)]
    rows.append([(a[0], '전 위에서 북해안 x250–1590 z90–350')]); rows.append([(a[1], '후 위에서(같은 범위)')])
    w = [C.top_image(b.V[:, 450:1680, 0:260], Y0, 1).transpose(1, 0, 2)[::-1] for b in (S, B)]
    rows.append([(np.ascontiguousarray(w[0]), '전 위에서 서해안 x90–350 z510–1740 (왼쪽이 북, 아래가 바다)')]); rows.append([(np.ascontiguousarray(w[1]), '후 위에서(같은 범위)')])
    zc = [C.top_image(b.V[:, 156 - 60 - Z0:156 + 60 - Z0, 904 - 110 - X0:904 + 110 - X0], Y0, 3) for b in (S, B)]
    rows.append([(zc[0], '전 확대 (904,156) 둘레'), (zc[1], '후 확대')])
    for eye, look in [((904, 66, 160), (860, 63, 152)), ((185, 66, 1050), (176, 63, 1110)), ((960, 67, 150), (1010, 63, 138))]:
        ey = (eye[0], int(S.g[eye[2] - Z0, eye[0] - X0]) + 3, eye[2])
        sx0, sz0 = min(ey[0], look[0]) - 140, min(ey[2], look[2]) - 140
        sx1, sz1 = max(ey[0], look[0]) + 140, max(ey[2], look[2]) + 140
        sx0, sz0 = max(sx0, X0), max(sz0, Z0)
        im = [C.eye_image(b.V[:, sz0 - Z0:sz1 - Z0, sx0 - X0:sx1 - X0], sx0, Y0, sz0, ey, look, maxd=130) for b in (S, B)]
        rows.append([(im[0], f'전 눈높이 {ey}→{look}'), (im[1], '후 눈높이(같은 시점)')])
    C.compose(rows, C.PV / 'M14_전후.png', 'M14 화산 북·서 해안 회백토·자갈 띠')
