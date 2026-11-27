"""12-1 M9 툰드라 북쪽 (3740,390) 둘레 Y>240 언덕 꼭대기를 Y240 이하로(최대 8칸 깎기, 237–240으로 흔듦, 지표는 그대로 내려 앉힘).
얼음 결정 조형물(x3644–3723 z336–359, 얼음·꽁꽁 언 얼음, 최고 Y309)은 대상이 아니라 건드리지 않는다.
사용: 12-1_M9_툰드라240.py [design|apply|verify]"""
import sys, importlib.util, json, collections
from pathlib import Path
import numpy as np
sp = importlib.util.spec_from_file_location('c121', str(Path(__file__).with_name('12-1_공통.py'))); C = importlib.util.module_from_spec(sp); sp.loader.exec_module(C)
from scipy import ndimage as nd
mode = sys.argv[1] if len(sys.argv) > 1 else 'design'
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 0
X0, Z0, X1, Z1, Y0, Y1 = 3690, 335, 3800, 450, 190, 300
ICE = ('ice', 'packed_ice', 'blue_ice')


def target(B):
    hi = B.g > 240
    lab, n = nd.label(hi)
    T = np.zeros_like(hi)
    for i in range(1, n + 1):
        m = lab == i
        if np.isin(B.gname[m], ICE).mean() < 0.3: T |= m
    icecol = np.isin(C.tables()[0][B.V], ICE).any(0)
    return T, icecol


def flat_patches(h, mask, limit=16):
    """mask 안에서 같은 높이로 이어진(4방향) 덩어리 중 limit 칸 넘는 것. 반환 (bool 지도, 개수, 가장 큰 크기)"""
    out = np.zeros_like(mask); cnt = 0; big = 0
    for v in np.unique(h[mask]):
        lab, n = nd.label(mask & (h == v))
        if not n: continue
        sizes = nd.sum(np.ones_like(lab), lab, np.arange(1, n + 1))
        for i in np.nonzero(sizes > limit)[0]:
            out |= lab == i + 1; cnt += 1; big = max(big, int(sizes[i]))
    return out, cnt, big


def lone(h, mask):
    """1칸 외톨이 요철: 4방향 이웃이 모두 낮은 칸(돌출)·모두 높은 칸(구멍). mask 안만 센다."""
    big = 10 ** 6
    p = np.pad(h, 1, mode='edge')
    nb = np.stack([p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]])
    return (h > nb.max(0)) & mask, (h < nb.min(0)) & mask, nb


def design(B, base=232, scale=10.0, amp=1.2):
    """2차: 저주파 굴곡. 원래 굴곡을 그대로 눌러 담는다: 후 = base + (전 − base) × 압축비 + 완만한 물결(파장 약 2×scale, 칸마다 난수 아님).
    대상 = base 등고선 안쪽에서 Y>240 꼭대기와 이어진 언덕. 등고선에서 변화 0 이라 둘레와 끊기지 않는다."""
    h = B.g.astype(np.int32); H, W = h.shape
    T, icecol = target(B)
    L = B.locks()
    lock = L['건물'] | L['인공'] | L['길'] | L['나무'] | L['유체'] | L['없음'] | nd.binary_dilation(icecol, iterations=2)
    d = nd.distance_transform_edt(~T)
    lab, n = nd.label((h > base) & ~lock & (d <= 26))
    ids = np.unique(lab[T]); ids = ids[ids > 0]
    R = np.isin(lab, ids)
    hmax = int(h[T].max()); k = (240 - base) / (hmax - base)
    u = C.noise((H, W), scale, 911, 1); u = (np.clip(u / u.std(), -1.5, 1.5) + 1.5) / 3.0          # 0..1 완만한 물결(낮은 쪽으로만 누름)
    e = nd.distance_transform_edt(R)
    fade = np.clip(e / 5.0, 0, 1)
    tgt = base + (h - base) * k - amp * u * fade
    new = np.rint(tgt).astype(np.int32)
    new = np.clip(new, h - 8, np.minimum(h, np.where(T, 240, h)))
    new = np.where(R, new, h)
    assert (new[T] <= 240).all(), int(new[T].max())
    lo = h - 8; up = np.minimum(h, np.where(T, 240, h))

    def tidy(new):
        for _ in range(50):
            zone = nd.binary_dilation(new < h, iterations=1) & ~lock
            bump, pit, nb = lone(new, zone)
            b2 = bump & (nb.max(0) >= lo)
            p2 = pit & (nb.min(0) <= up)
            if not b2.any() and not p2.any(): break
            new = np.where(b2, nb.max(0), new); new = np.where(p2 & ~b2, nb.min(0), new)
        return new
    new = tidy(new)
    # 80칸 넘는 완전 평면은 12칸 이상 덩어리(파장 약 14칸) 단위로 1칸 내리거나 되올려 나눈다(1칸짜리 요철을 만들지 않음)
    for it in range(120):
        fp, cnt, big = flat_patches(new, new < h, 80)
        if not cnt: break
        n2 = C.noise((H, W), 7.0, 400 + it, 1); n2 /= n2.std()
        down = (it % 2 == 0)
        sel = fp & (n2 > 0.35) & R & ((new - 1 >= lo) if down else (new + 1 <= up))
        sel = nd.binary_opening(sel, structure=np.ones((3, 3), bool))
        lb, n = nd.label(sel)
        if n:
            sz = nd.sum(sel, lb, np.arange(1, n + 1)); sel = np.isin(lb, np.nonzero(sz >= 12)[0] + 1)
        new = tidy(np.where(sel, new - 1 if down else new + 1, new))
    return new, h, T, (new < h)


def apply_heights(B, new, h):
    V = B.V; names, kind = C.tables()
    for z, x in zip(*np.nonzero(new < h)):
        d = int(h[z, x] - new[z, x]); gi = int(B.gi[z, x]); col = V[:, z, x]
        top = gi
        while top + 1 < len(col) and kind[col[top + 1]] == 2: top += 1
        seg = col[gi - 3:top + 1].copy()
        col[gi - 3 - d:top + 1 - d] = seg
        col[top + 1 - d:top + 1] = C.AIR


def steps2(h):
    a = np.abs(np.diff(h, axis=0)) >= 2; b = np.abs(np.diff(h, axis=1)) >= 2
    return int(a.sum() + b.sum())


B = C.Box(X0, Z0, X1, Z1, Y0, Y1).analyze()
names, kind = C.tables()
if mode in ('design', 'apply'):
    new, h, T, M = design(B, SEED or 232, float(sys.argv[3]) if len(sys.argv) > 3 else 10.0, float(sys.argv[4]) if len(sys.argv) > 4 else 1.2)
    low = h - new
    print('대상(Y>240, 얼음 조형물 뺌) 열', int(T.sum()), '전 최고', int(h[T].max()), '후 대상 최고', int(new[T].max()), '범위 안 얼음 아닌 곳 최고', int(new[M | T].max()))
    print('깎는 열', int((low > 0).sum()), '깎은 깊이', sorted(collections.Counter(low[low > 0].tolist()).items()))
    print('후 높이 분포(깎은 열)', sorted(collections.Counter(new[low > 0].tolist()).items()))
    fp, cnt, big = flat_patches(new, low > 0); print('깎은 윗면 16칸 넘는 평면', cnt, '가장 큰', big)
    print('2칸↑ 단 쌍(상자 전체) 전', steps2(h), '후', steps2(new))
    apply_heights(B, new, h)
    B2 = C.Box.__new__(C.Box); B2.__dict__.update(B.__dict__); B2.analyze()
    assert (B2.g == new).all(), int((B2.g != new).sum())
    bump, pit, _ = lone(new, low > 0); b0, p0, _ = lone(h, low > 0)
    print('외톨이 돌출·구멍 전', int(b0.sum()), int(p0.sum()), '후', int(bump.sum()), int(pit.sum()))
    fp, cnt, big = flat_patches(new, low > 0, 80); print('80칸 넘는 평면', cnt, '가장 큰 평면', max([0] + [int(x) for x in [big]]))
    if cnt or bump.any() or pit.any() or new[T].max() > 240: print('기준 못 맞춤 → 쓰지 않음'); sys.exit(1)
    if mode == 'apply': B.save('M9')
    else:
        from PIL import Image
        Image.fromarray(np.concatenate([C.top_image(B.V0, Y0, 4), C.top_image(B.V, Y0, 4)], 1)).save(C.ED / 'M9_설계.png')
elif mode == 'restore':
    import shutil
    shutil.copy2(C.SRC / 'r.7.0.mca', C.DST / 'r.7.0.mca')
    print('r.7.0 원본으로 되돌림', C.sha(C.DST / 'r.7.0.mca') == C.sha(C.SRC / 'r.7.0.mca'))
    with open(C.QA / '12-1_시작해시.txt', 'a', encoding='utf8') as f_: f_.write('r.7.0.mca' + chr(9) + C.sha(C.DST / 'r.7.0.mca') + chr(9) + 'M9 2차: 원본에서 다시 복사' + chr(10))
elif mode == 'verify':
    S = C.Box(X0, Z0, X1, Z1, Y0, Y1, src=True).analyze()
    B.analyze(); names, kind = C.tables()
    T, icecol = target(S)
    d = S.V != B.V; ys, zs, xs = np.nonzero(d)
    low = S.g - B.g
    print('전후 다른 칸', int(d.sum()), '열', int(d.any(0).sum()), 'x', xs.min() + X0, xs.max() + X0, 'z', zs.min() + Z0, zs.max() + Z0)
    print('대상 열', int(T.sum()), '전 최고', int(S.g[T].max()), '후 최고(대상)', int(B.g[T].max()), '· 후 얼음 조형물 아닌 지면 최고(상자)', int(B.g[~icecol].max()), '· 얼음 조형물 최고(그대로)', int(B.g[icecol].max()) if icecol.any() else None)
    print('Y>240 남은 열(얼음 아님)', int(((B.g > 240) & ~icecol).sum()), ' 얼음 열 변경', int((d.any(0) & icecol).sum()))
    print('깎은 깊이', sorted(collections.Counter(low[low != 0].tolist()).items()), '바뀐 열 중 높이 그대로', int((d.any(0) & (low == 0)).sum()))
    def biggest(g, m):
        b = 0
        for v in np.unique(g[m]):
            lab, n = nd.label(m & (g == v))
            if n: b = max(b, int(nd.sum(np.ones_like(lab), lab, np.arange(1, n + 1)).max()))
        return b
    fp, cnt, big = flat_patches(B.g, low > 0, 80); big = biggest(B.g, low > 0); print('깎은 윗면 80칸 넘는 완전 평면', cnt, '가장 큰 평면', big, '(같은 칸 전 가장 큰', biggest(S.g, low > 0), ')')
    bump, pit, _ = lone(B.g, low > 0); b0, p0, _ = lone(S.g, low > 0); print('1칸 외톨이 돌출·구멍 후', int(bump.sum()), int(pit.sum()), '(같은 칸 전', int(b0.sum()), int(p0.sum()), ')')
    print('2칸↑ 단 쌍 전', steps2(S.g), '후', steps2(B.g))
    print('지표 재질(깎은 열) 전', collections.Counter(S.gname[low > 0].tolist()).most_common(6), '\n  후', collections.Counter(B.gname[low > 0].tolist()).most_common(6))
    K = kind[B.V]; fl = (K == 2); bel = np.zeros_like(fl); bel[1:] = (K[:-1] == 0)
    K0 = kind[S.V]; fl0 = (K0 == 2); bel0 = np.zeros_like(fl0); bel0[1:] = (K0[:-1] == 0)
    print('뜬 덮개 전', int((fl0 & bel0).sum()), '후', int((fl & bel).sum()), '유체 칸 전', int((K0 == 1).sum()), '후', int((K == 1).sum()))
    rows = []
    a = [C.top_image(b.V, Y0, 4) for b in (S, B)]
    m = np.repeat(np.repeat(T, 4, 0), 4, 1); a[0][m & ~nd.binary_erosion(m)] = (255, 0, 0)
    rows.append([(a[0], '전 위에서 x3690–3800 z335–450 · 빨강=Y>240'), (a[1], '후 위에서')])
    # 높이 띠 그림(236–248)
    def hmap(g):
        v = np.clip((g.astype(np.float32) - 228) / 22, 0, 1)
        im = np.stack([v * 255, v * 255, v * 255], -1).astype(np.uint8)
        im[g > 240] = (230, 60, 40)
        return np.repeat(np.repeat(im, 4, 0), 4, 1)
    rows.append([(hmap(S.g), '전 높이(밝을수록 높음, 빨강=Y>240)'), (hmap(B.g), '후 높이')])
    for eye, look in [((3716, 243, 430), (3742, 240, 392)), ((3741, 250, 392), (3760, 236, 372)), ((3778, 236, 410), (3742, 242, 390))]:
        ey = (eye[0], int(S.g[eye[2] - Z0, eye[0] - X0]) + 3, eye[2])
        im = [C.eye_image(b.V, X0, Y0, Z0, ey, look, maxd=110) for b in (S, B)]
        rows.append([(im[0], f'전 눈높이 {ey}→{look}'), (im[1], '후 눈높이(같은 시점)')])
    C.compose(rows, C.PV / 'M9_전후.png', 'M9 툰드라 북쪽 Y>240 언덕 꼭대기')
    json.dump(dict(대상열=int(T.sum()), 전최고=int(S.g[T].max()), 후최고=int(B.g[T].max()), 평면80넘는=cnt, 가장큰평면=big, 외톨이=int(bump.sum() + pit.sum()), 바뀐칸=int(d.sum()), 얼음조형물최고=int(B.g[icecol].max()) if icecol.any() else None),
              open(C.ED / 'M9_검사.json', 'w', encoding='utf8'), ensure_ascii=False)
