"""12-1 M12 늪 북쪽 z=3992 곧은 진흙선을 ±3–8칸 물결치게 하고 진흙·풀을 덩어리로 섞는다(높이·물 그대로, 진흙↔잔디 지표만).
서쪽 둑은 실측에서 '고른 2–3칸 흙벽'이 확인되지 않아 적용하지 않는다(survey 가 근거 수치를 찍는다).
사용: 12-1_M12_늪북쪽줄.py [survey|design|apply|verify] [씨앗]"""
import sys, importlib.util, json, collections
from pathlib import Path
import numpy as np
sp = importlib.util.spec_from_file_location('c121', str(Path(__file__).with_name('12-1_공통.py'))); C = importlib.util.module_from_spec(sp); sp.loader.exec_module(C)
from scipy import ndimage as nd
mode = sys.argv[1] if len(sys.argv) > 1 else 'survey'
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 1
X0, Z0, X1, Z1, Y0, Y1 = 1250, 3966, 2350, 4018, 40, 120
ZL = 3992
BAND = (3982, 4003)        # 고치는 줄 범위(끝 미포함)


def trans(B):
    """줄마다 '윗줄(z-1)과 지표 블록이 다른 칸' 수(둘 다 땅일 때)."""
    gn = B.gname; out = {}
    for z in range(Z0 + 1, Z1):
        a, b = gn[z - Z0], gn[z - 1 - Z0]
        out[z] = int(((a != b) & ~B.wet[z - Z0] & ~B.wet[z - 1 - Z0]).sum())
    return out


def straight(B, rows=(3976, 4010), minlen=17):
    """진흙/잔디 경계가 한 줄(z 일정)로 곧게 minlen 칸 이상 이어지는 구간 수와 가장 긴 길이. 세로(x 일정)도 같이."""
    mud = B.gname == 'mud'; land = ~B.wet & np.isin(B.gname, ['mud', 'grass_block'])
    res = []
    r0, r1 = rows[0] - Z0, rows[1] - Z0
    E = (mud[r0 + 1:r1] != mud[r0:r1 - 1]) & land[r0 + 1:r1] & land[r0:r1 - 1]
    for i, row in enumerate(E):
        d = np.diff(np.r_[0, row.astype(np.int8), 0]); st = np.nonzero(d == 1)[0]; en = np.nonzero(d == -1)[0]
        for a, b in zip(st, en):
            if b - a >= minlen: res.append(('가로 z=%d' % (rows[0] + i + 1), int(a + X0), int(b + X0 - 1), int(b - a)))
    Ev = (mud[r0:r1, 1:] != mud[r0:r1, :-1]) & land[r0:r1, 1:] & land[r0:r1, :-1]
    for j in range(Ev.shape[1]):
        col = Ev[:, j]
        d = np.diff(np.r_[0, col.astype(np.int8), 0]); st = np.nonzero(d == 1)[0]; en = np.nonzero(d == -1)[0]
        for a, b in zip(st, en):
            if b - a >= minlen: res.append(('세로 x=%d' % (X0 + j + 1), int(a + rows[0]), int(b + rows[0] - 1), int(b - a)))
    return res


def ratio(t, z): return round(t[z] / max(1.0, (t[z - 1] + t[z + 1]) / 2), 2)


B = C.Box(X0, Z0, X1, Z1, Y0, Y1).analyze()
names, kind = C.tables()
if mode == 'survey':
    t = trans(B)
    print('줄별 재질 바뀜', {z: t[z] for z in range(3986, 3999)}, 'z3992 배율', ratio(t, ZL))
    print('곧은 17칸↑ 진흙 경계', straight(B))
    up = np.take_along_axis(B.V, np.clip(B.gi + 1, 0, B.V.shape[0] - 1)[None], 0)[0]
    print('진흙 위 블록', collections.Counter(names[up[(B.gname == 'mud') & ~B.wet]].tolist()).most_common(10))
    print('잔디 위 블록', collections.Counter(names[up[(B.gname == 'grass_block') & ~B.wet]].tolist()).most_common(12))
    print('진흙 아래', collections.Counter(names[np.take_along_axis(B.V, np.clip(B.gi - 1, 0, None)[None], 0)[0][(B.gname == 'mud') & ~B.wet]].tolist()).most_common(5))
    # 서쪽 둑 실측(읽기만): 늪 수면(Y66) 물가 2칸 안 땅의 (지면 − 수면)
    W = C.Box(1230, 3990, 1420, 4520, 40, 120, src=True).analyze()
    w66 = W.wet & ((W.fi + 40) == 66)
    near = nd.binary_dilation(w66, iterations=2) & ~W.wet
    print('서쪽(x1230–1420 z3990–4520) 늪 물가 2칸 안 땅: 지면−수면 분포', sorted(collections.Counter((W.g - 66)[near].tolist()).items()))
    hi = near & (W.g >= 68)
    lab, n = nd.label(nd.binary_dilation(hi, iterations=2)); sz = [int((hi & (lab == i)).sum()) for i in range(1, n + 1)]
    ext = [(int(np.ptp(np.nonzero(lab == i)[0])) + 1) for i in range(1, n + 1)]
    print('  물가에서 2칸↑ 높은 둑 덩어리', n, '칸 수', sz, '남북 길이', ext)
elif mode in ('design', 'apply'):
    H, W = B.g.shape
    gn = B.gname
    mud = gn == 'mud'; grass = gn == 'grass_block'
    L = B.locks()
    lock = L['건물'] | L['인공'] | L['길'] | L['나무'] | L['유체'] | L['없음']
    zz, xx = np.mgrid[Z0:Z1, X0:X1]
    band = (zz >= BAND[0]) & (zz < BAND[1])
    can = (mud | grass) & ~lock & band
    r = ZL - Z0
    cut = mud[r] & grass[r - 1] & ~B.wet[r] & ~B.wet[r - 1]
    print('z3992 에서 진흙이 곧게 끊긴 열', int(cut.sum()))
    Zx = nd.binary_dilation(cut, iterations=6)
    tp = np.clip(nd.distance_transform_edt(Zx) / 6.0, 0, 1)
    rng = np.random.default_rng(SEED)
    n1 = nd.gaussian_filter1d(rng.standard_normal(W + 400), 7)[200:-200]; n1 /= n1.std()
    w = np.sign(n1) * (3.0 + 5.0 * np.clip(np.abs(n1) / 1.6, 0, 1)) * tp      # 크기 3–8칸, 부호가 바뀌는 곳에서 꺾임
    n2 = C.noise((H, W), 6, SEED + 10, 2)
    zb = ZL + w[None, :] + 1.3 * n2 * tp[None, :]
    new_mud = mud.copy()
    # 남쪽: 경계가 내려간 곳은 진흙을 잔디로
    new_mud &= ~((zz >= ZL) & (zz < zb) & can & Zx[None, :])
    # 북쪽: 경계가 올라간 곳은 거울 줄의 진흙 무늬를 이어 올림
    mir = np.zeros_like(mud)
    for z in range(BAND[0], ZL):
        mz = ZL + (ZL - 1 - z)
        if mz < Z1: mir[z - Z0] = mud[mz - Z0]
    new_mud |= (zz < ZL) & (zz >= zb) & mir & can & grass & Zx[None, :]
    # 덩어리 섞기: 선 둘레 7칸 안에서 덩어리 노이즈로 진흙·풀을 바꿈
    n3 = C.noise((H, W), 6.5, SEED + 20, 2); n3 /= n3.std()
    nearline = (np.abs(zz - ZL) <= 7) & (tp[None, :] > 0.5) & can
    near_mud = nd.binary_dilation(new_mud, iterations=4)
    thr = 1.2 + 0.22 * np.abs(zz - ZL)                      # 선에서 멀수록 드물게(띠 끝에 새 선이 안 생기게)
    new_mud |= nearline & (n3 > thr) & near_mud
    new_mud &= ~(nearline & (n3 < -thr))
    # 12칸 미만 조각 정리(바뀐 칸이 든 것만)
    for _ in range(3):
        chg = new_mud != mud
        for val in (True, False):
            m = (new_mud == val) & (mud | grass) & ~B.wet
            lab, n = nd.label(m)
            if not n: continue
            sizes = nd.sum(m, lab, np.arange(1, n + 1))
            has = nd.maximum(chg, lab, np.arange(1, n + 1))
            small = np.isin(lab, np.nonzero((sizes < 12) & (has > 0))[0] + 1) & can
            new_mud[small] = not val
    new_mud = np.where(can, new_mud, mud)
    to_mud = new_mud & ~mud; to_grass = mud & ~new_mud
    GR = C.R.get('grass_block', snowy='false'); MUD = C.R.get('mud')
    V = B.V; cov = 0
    for z, x in zip(*np.nonzero(to_mud)):
        gi = B.gi[z, x]; V[gi, z, x] = MUD          # 이 세계의 진흙 위에는 고사리·덤불이 그대로 있으므로 덮개는 두고, 꽃만 걷는다
        if names[V[gi + 1, z, x]] in ('blue_orchid', 'allium', 'azure_bluet', 'dandelion', 'firefly_bush'): V[gi + 1, z, x] = C.AIR; cov += 1
    for z, x in zip(*np.nonzero(to_grass)):
        V[B.gi[z, x], z, x] = GR
    print('잔디→진흙', int(to_mud.sum()), '진흙→잔디', int(to_grass.sum()), '걷은 덮개', cov)
    t0 = trans(B)
    B2 = C.Box.__new__(C.Box); B2.__dict__.update(B.__dict__); B2.analyze()
    t1 = trans(B2)
    print('전 줄별', {z: t0[z] for z in range(3984, 4001)})
    print('후 줄별', {z: t1[z] for z in range(3984, 4001)})
    rr = {z: ratio(t1, z) for z in range(3982, 4003)}
    print('z3992 배율 전', ratio(t0, ZL), '후', rr[ZL], '· 후 띠 안 가장 큰 배율', max(rr.values()), max(rr, key=rr.get))
    s0 = straight(B.__class__.__new__(B.__class__)) if False else None
    S0 = C.Box.__new__(C.Box); S0.__dict__.update(B.__dict__); S0.V = B.V0; S0.analyze()
    print('곧은 17칸↑ 경계 전', straight(S0)); st1 = straight(B2); print('곧은 17칸↑ 경계 후', st1)
    r0 = {z: ratio(t0, z) for z in range(3982, 4003)}
    worse = {z: (r0[z], rr[z]) for z in rr if rr[z] >= 1.3 and rr[z] > r0[z]}
    print('배율이 1.3 넘게 나빠진 줄', worse)
    if rr[ZL] >= 1.3 or worse or st1: print('기준 못 맞춤 → 쓰지 않음'); sys.exit(1)
    if mode == 'apply': B.save('M12')
    else:
        from PIL import Image
        a = [C.top_image(v[:, :, 150:520], Y0, 3) for v in (B.V0, B.V)]
        b = [C.top_image(v[:, :, 700:870], Y0, 3) for v in (B.V0, B.V)]
        Image.fromarray(np.concatenate([a[0], a[1]], 0)).save(C.ED / 'M12_설계1.png')
        Image.fromarray(np.concatenate([b[0], b[1]], 0)).save(C.ED / 'M12_설계2.png')
elif mode == 'verify':
    S = C.Box(X0, Z0, X1, Z1, Y0, Y1, src=True).analyze()
    B.analyze(); names, kind = C.tables()
    d = S.V != B.V; ys, zs, xs = np.nonzero(d)
    print('전후 다른 칸', int(d.sum()), '열', int(d.any(0).sum()), 'x', xs.min() + X0, xs.max() + X0, 'z', zs.min() + Z0, zs.max() + Z0)
    print(' 전', collections.Counter(names[S.V[d]].tolist()).most_common(), '\n 후', collections.Counter(names[B.V[d]].tolist()).most_common())
    print('지면 높이 바뀐 열', int((S.g != B.g).sum()), '유체 칸 전', int((kind[S.V] == 1).sum()), '후', int((kind[B.V] == 1).sum()), '젖은 열 변경', int((d.any(0) & S.wet).sum()),
          '물 표면 Y 전', sorted(set((S.fi[S.wet] + Y0).tolist())), '후', sorted(set((B.fi[B.wet] + Y0).tolist())))
    L = S.locks(); lock = L['건물'] | L['인공'] | L['길'] | L['나무'] | L['유체']
    print('잠금 열 변경', int((d.any(0) & lock).sum()))
    t0, t1 = trans(S), trans(B)
    rr = {z: ratio(t1, z) for z in range(3982, 4003)}
    print('z3992 재질 바뀜 전', t0[ZL], '(앞뒤 평균', (t0[ZL - 1] + t0[ZL + 1]) / 2, ') 배율', ratio(t0, ZL), '→ 후', t1[ZL], '(앞뒤 평균', (t1[ZL - 1] + t1[ZL + 1]) / 2, ') 배율', rr[ZL])
    print('후 줄별 배율', rr)
    s0, s1 = straight(S), straight(B)
    print('곧은 16칸 넘는 진흙 경계 전', len(s0), s0, '\n후', len(s1), s1)
    for nm_ in ('mud', 'grass_block'):
        m = (B.gname == nm_) & ~B.wet; lab, n = nd.label(m); sizes = nd.sum(m, lab, np.arange(1, n + 1))
        has = nd.maximum(d.any(0), lab, np.arange(1, n + 1))
        print(nm_, '12칸 미만 조각(바뀐 열 포함)', int(((sizes < 12) & (has > 0)).sum()))
    K = kind[B.V]; fl = (K == 2); bel = np.zeros_like(fl); bel[1:] = (K[:-1] == 0)
    K0 = kind[S.V]; fl0 = (K0 == 2); bel0 = np.zeros_like(fl0); bel0[1:] = (K0[:-1] == 0)
    print('뜬 덮개 전', int((fl0 & bel0).sum()), '후', int((fl & bel).sum()))
    rows = []
    for a0, a1, cap in ((1400, 1700, 'x1400–1700'), (1950, 2250, 'x1950–2250')):
        ims = [C.top_image(b.V[:, :, a0 - X0:a1 - X0], Y0, 3) for b in (S, B)]
        rows.append([(ims[0], f'전 위에서 {cap} z3966–4017 (가운데가 z3992)')]); rows.append([(ims[1], '후 위에서(같은 범위)')])
    for eye, look in [((2050, 71, 3978), (2046, 66, 4010)), ((1474, 70, 3980), (1470, 66, 4008)), ((2085, 71, 3992), (2030, 67, 3993))]:
        ey = (eye[0], int(S.g[eye[2] - Z0, eye[0] - X0]) + 3, eye[2])
        im = [C.eye_image(b.V, X0, Y0, Z0, ey, look, maxd=90) for b in (S, B)]
        rows.append([(im[0], f'전 눈높이 {ey}→{look}'), (im[1], '후 눈높이(같은 시점)')])
    C.compose(rows, C.PV / 'M12_전후.png', 'M12 늪 북쪽 z=3992 곧은 진흙선')
    json.dump(dict(전=t0[ZL], 전배율=ratio(t0, ZL), 후=t1[ZL], 후배율=rr[ZL], 곧은경계전=len(s0), 곧은경계후=len(s1), 바뀐칸=int(d.sum())), open(C.ED / 'M12_검사.json', 'w', encoding='utf8'), ensure_ascii=False)
