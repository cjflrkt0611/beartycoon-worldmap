"""12-1 M2 로비 동쪽 산록(x3600–3800 z3000–3150) 2칸 줄무늬 턱: 턱 모서리를 1칸씩 깎아 완만하게(낮추기만, 칸마다 최대 2칸).
사용: 12-1_M2_산록턱.py [survey|design|apply|verify]
턱·들판 정의는 12-0 지형A 보고와 같다: 턱 = 4방향 이웃과의 선 자리 높이 차 중 가장 큰 값(1.5–2 = 2칸 턱, 2.5↑ = 3칸 이상),
들판 = 64×64 창 평균 높이의 기울기 ≤0.3, 창 안 물 <50%, 인공 블록 4칸 밖."""
import sys, importlib.util, json, collections
from pathlib import Path
import numpy as np
sp = importlib.util.spec_from_file_location('c121', str(Path(__file__).with_name('12-1_공통.py'))); C = importlib.util.module_from_spec(sp); sp.loader.exec_module(C)
from scipy import ndimage as nd
mode = sys.argv[1] if len(sys.argv) > 1 else 'survey'
BX = (3600, 3801, 3000, 3151)
MG = 48
X0, Z0, X1, Z1, Y0, Y1 = BX[0] - MG, BX[2] - MG, BX[1] + MG, BX[3] + MG, 30, 230


def step_grade(h, wet):
    """칸마다 4방향 이웃과의 높이 차 최대(물 칸·물 이웃은 뺌)."""
    hf = h.astype(np.float32); big = np.zeros_like(hf)
    for ax, sl_a, sl_b in ((0, np.s_[1:, :], np.s_[:-1, :]), (1, np.s_[:, 1:], np.s_[:, :-1])):
        d = np.abs(hf[sl_a] - hf[sl_b]); ok = ~(wet[sl_a] | wet[sl_b]); d = np.where(ok, d, 0)
        big[sl_a] = np.maximum(big[sl_a], d); big[sl_b] = np.maximum(big[sl_b], d)
    return big


def field_mask(B):
    h = B.g.astype(np.float32)
    gy, gx = np.gradient(nd.uniform_filter(h, 64, mode='nearest')); msl = np.hypot(gx, gy)      # 64×64 창 평균 높이의 기울기
    mw = nd.uniform_filter(B.wet.astype(np.float32), 64, mode='nearest')
    L = B.locks()
    art = nd.binary_dilation(L['인공'] | L['길'], iterations=4)
    return (msl <= 0.3) & (mw < 0.5) & ~art & ~B.wet, L


def ratio(B, fm=None):
    if fm is None: fm, _ = field_mask(B)
    g = step_grade(B.g, B.wet)
    zz, xx = np.mgrid[Z0:Z1, X0:X1]
    inb = (xx >= BX[0]) & (xx < BX[1]) & (zz >= BX[2]) & (zz < BX[3])
    f = fm & inb
    n = int(f.sum())
    return dict(들판=n, 턱2=int((f & (g >= 1.5) & (g <= 2)).sum()), 턱3=int((f & (g > 2)).sum()), 턱1=int((f & (g == 1)).sum()),
                비율2=round(100 * float((f & (g >= 1.5) & (g <= 2)).sum()) / max(n, 1), 2)), g, f


def design(B):
    fm, L = field_mask(B)
    h = B.g.astype(np.int32)
    H, W = h.shape
    zz, xx = np.mgrid[Z0:Z1, X0:X1]
    inb = (xx >= BX[0]) & (xx < BX[1]) & (zz >= BX[2]) & (zz < BX[3])
    lock = L['건물'] | nd.binary_dilation(L['인공'] | L['길'], iterations=2) | L['나무'] | nd.binary_dilation(B.wet, iterations=2) | L['없음']
    # 1-립시츠 아래 덮개(이웃 차 ≤1 이 되도록 낮추기만 할 때의 높이)
    env = h.copy()
    for _ in range(400):
        m = env.copy()
        m[1:] = np.minimum(m[1:], env[:-1] + 1); m[:-1] = np.minimum(m[:-1], env[1:] + 1)
        m[:, 1:] = np.minimum(m[:, 1:], env[:, :-1] + 1); m[:, :-1] = np.minimum(m[:, :-1], env[:, 1:] + 1)
        if (m == env).all(): break
        env = m
    need = h - env
    cliff = (need > 2)        # 절벽 영향권은 그대로 둠
    can = inb & fm & ~lock & ~cliff
    new = np.where(can, env, h)
    # 가운데 단 폭 흔들기: 같은 원래 높이의 깎인 칸 옆 칸을 덩어리 노이즈가 큰 곳에서 한 칸 더 깎음(1–3칸 폭)
    nz = C.noise((H, W), 14, 202, 2)
    for it in range(2):
        low1 = (h - new) == 1
        cand = can & (new == h) & (nz > (0.15 if it == 0 else 0.75))
        nb = np.zeros_like(cand)
        for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            sh = np.roll(np.roll(low1, dz, 0), dx, 1); hs = np.roll(np.roll(h, dz, 0), dx, 1)
            nb |= sh & (hs == h)
        new = np.where(cand & nb, h - 1, new)
    # 새로 생긴 2칸 턱 되돌리기: 이웃과의 차가 원래보다 커져 2 이상이 된 칸
    for _ in range(200):
        bad = np.zeros((H, W), bool)
        for sa, sb in ((np.s_[1:, :], np.s_[:-1, :]), (np.s_[:, 1:], np.s_[:, :-1])):
            d1 = np.abs(new[sa] - new[sb]); d0 = np.abs(h[sa] - h[sb])
            w = (d1 >= 2) & (d1 > d0)
            # 낮춰진 쪽을 되돌린다
            a_low = new[sa] < new[sb]
            bad[sa] |= w & a_low & (new[sa] < h[sa]); bad[sb] |= w & ~a_low & (new[sb] < h[sb])
        if not bad.any(): break
        new = np.where(bad, np.minimum(new + 1, h), new)
    return new, h, fm, can


def apply_heights(B, new, h):
    """깎는 열: 지면 위 덮개와 지표 4겹을 깎은 만큼 그대로 내려 앉힌다."""
    V = B.V; n = 0
    names, kind = C.tables()
    for z, x in zip(*np.nonzero(new < h)):
        d = int(h[z, x] - new[z, x]); gi = int(B.gi[z, x])
        col = V[:, z, x]
        top = gi
        while top + 1 < len(col) and kind[col[top + 1]] == 2: top += 1      # 덮개까지
        seg = col[gi - 3:top + 1].copy()
        col[gi - 3 - d:top + 1 - d] = seg
        col[top + 1 - d:top + 1] = C.AIR
        n += 1
    return n


B = C.Box(X0, Z0, X1, Z1, Y0, Y1).analyze()
names, kind = C.tables()
if mode == 'survey':
    r, g, f = ratio(B); print('전', r)
    L = B.locks()
    for k, m in L.items(): print(' 잠금', k, int(m[MG:-MG, MG:-MG].sum()))
    print('지면', collections.Counter(B.gname[MG:-MG, MG:-MG].ravel().tolist()).most_common(10))
    print('Y 범위', int(B.g[MG:-MG, MG:-MG].min()), int(B.g[MG:-MG, MG:-MG].max()))
    print('인공', collections.Counter(names[B.V][kind[B.V] == 5].tolist()).most_common(12))
    print('나무', collections.Counter(names[B.V][kind[B.V] == 3].tolist()).most_common(8))
    print('덮개', collections.Counter(names[B.V][kind[B.V] == 2].tolist()).most_common(12))
elif mode in ('design', 'apply'):
    r0, g0, f0 = ratio(B); print('전', r0)
    new, h, fm, can = design(B)
    low = h - new
    print('깎는 열', int((low > 0).sum()), '1칸', int((low == 1).sum()), '2칸', int((low == 2).sum()), '최대', int(low.max()))
    n = apply_heights(B, new, h)
    B2 = C.Box.__new__(C.Box); B2.__dict__.update(B.__dict__); B2.analyze()
    assert (B2.g == new).all(), ('높이 불일치', int((B2.g != new).sum()))
    r1, g1, f1 = ratio(B2, fm); print('후(같은 들판 칸)', r1)
    if r1['비율2'] >= 5: print('기준 못 맞춤 → 쓰지 않음'); sys.exit(1)
    if mode == 'apply': B.save('M2')
    else:
        from PIL import Image
        a = C.top_image(B.V0[:, MG:-MG, MG:-MG], Y0, 3); b = C.top_image(B.V[:, MG:-MG, MG:-MG], Y0, 3)
        for im, g in ((a, g0), (b, g1)):
            m = np.repeat(np.repeat((g[MG:-MG, MG:-MG] >= 1.5) & (g[MG:-MG, MG:-MG] <= 2) & fm[MG:-MG, MG:-MG], 3, 0), 3, 1)
            im[m] = (im[m] * 0.4 + np.array([255, 120, 0]) * 0.6).astype(np.uint8)
        Image.fromarray(np.concatenate([a, b], 1)).save(C.ED / 'M2_설계.png')
elif mode == 'verify':
    S = C.Box(X0, Z0, X1, Z1, Y0, Y1, src=True).analyze()
    B.analyze(); names, kind = C.tables()
    fm, L = field_mask(S)
    r0, g0, f0 = ratio(S, fm); r1, g1, f1 = ratio(B, fm)
    print('전', r0); print('후', r1)
    d = S.V != B.V; ys, zs, xs = np.nonzero(d)
    print('전후 다른 칸', int(d.sum()), '열', int(d.any(0).sum()), 'x', xs.min() + X0, xs.max() + X0, 'z', zs.min() + Z0, zs.max() + Z0)
    low = S.g - B.g
    print('높이 변화: 올라간 열', int((low < 0).sum()), '1칸 깎음', int((low == 1).sum()), '2칸', int((low == 2).sum()), '3칸↑', int((low > 2).sum()))
    ch = d.any(0)
    lock = L['건물'] | L['인공'] | L['길'] | L['나무'] | S.wet
    print('잠금 열 변경', int((ch & lock).sum()), '바뀐 열 중 높이 그대로', int((ch & (low == 0)).sum()))
    print('지표 재질 전(깎은 열)', collections.Counter(S.gname[low > 0].tolist()).most_common(6), '후', collections.Counter(B.gname[low > 0].tolist()).most_common(6))
    K = kind[B.V]; fl = (K == 2); bel = np.zeros_like(fl); bel[1:] = (K[:-1] == 0)
    K0 = kind[S.V]; fl0 = (K0 == 2); bel0 = np.zeros_like(fl0); bel0[1:] = (K0[:-1] == 0)
    print('뜬 덮개 전', int((fl0 & bel0).sum()), '후', int((fl & bel).sum()))
    print('유체 칸 수 전', int((K0 == 1).sum()), '후', int((K == 1).sum()))
    # 새로 드러난 유체(깎은 칸 이웃)
    airn = (K == 0) & d
    fl_adj = np.zeros_like(airn)
    f1_ = K == 1
    fl_adj[:, 1:, :] |= f1_[:, :-1, :]; fl_adj[:, :-1, :] |= f1_[:, 1:, :]; fl_adj[:, :, 1:] |= f1_[:, :, :-1]; fl_adj[:, :, :-1] |= f1_[:, :, 1:]; fl_adj[:-1] |= f1_[1:]
    print('새 공기 칸 옆 유체', int((airn & fl_adj).sum()))
    # 줄무늬가 새 띠로 바뀌었는지: 들판 1칸 턱 비율과, 곧은/나란한 정도는 그림으로
    rows = []
    a = [C.top_image(b.V[:, MG:-MG, MG:-MG], Y0, 3) for b in (S, B)]
    for im, g in ((a[0], g0), (a[1], g1)):
        m = np.repeat(np.repeat((g[MG:-MG, MG:-MG] >= 1.5) & (g[MG:-MG, MG:-MG] <= 2) & fm[MG:-MG, MG:-MG], 3, 0), 3, 1)
        im[m] = (im[m] * 0.35 + np.array([255, 110, 0]) * 0.65).astype(np.uint8)
    rows.append([(a[0], f'전 위에서 x3600–3800 z3000–3150 · 주황=들판 2칸 턱 {r0["비율2"]}%')]); rows.append([(a[1], f'후 · 들판 2칸 턱 {r1["비율2"]}%')])
    for eye, look in [((3700, 81, 3059), (3730, 76, 3035)), ((3690, 84, 3020), (3740, 76, 3050)), ((3760, 80, 3040), (3720, 80, 3070))]:
        ey = (eye[0], int(S.g[eye[2] - Z0, eye[0] - X0]) + 3, eye[2])
        im = [C.eye_image(b.V, X0, Y0, Z0, ey, look, maxd=110) for b in (S, B)]
        rows.append([(im[0], f'전 눈높이 {ey}→{look}'), (im[1], '후 눈높이(같은 시점)')])
    C.compose(rows, C.PV / 'M2_전후.png', 'M2 로비 동쪽 산록 2칸 줄무늬 턱')
    json.dump(dict(전=r0, 후=r1, 바뀐칸=int(d.sum()), 깎은열=int((low > 0).sum())), open(C.ED / 'M2_검사.json', 'w', encoding='utf8'), ensure_ascii=False)
