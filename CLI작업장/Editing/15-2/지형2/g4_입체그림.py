"""가운데 들 빈1–4·엘프 고리 제안을 '지금 / 제안' 비스듬히 본 입체 그림으로(세계 쓰기 0, 계산으로 얹은 예시).
python -I -X utf8 g4_입체그림.py [빈1 빈2 빈3 빈4 엘프]"""
import os, sys, json, numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); PV = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Preview\15-2'
FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 20); FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 14)
d = np.load(os.path.join(HERE, '가운데들_지금.npz'), allow_pickle=True)
BX0, BZ0 = int(d['box'][0]), int(d['box'][1]); NAMES = d['names']

# ---------- 공통 ----------
def fbm(shape, seed, scales=(40, 16, 6), amps=(1, .5, .25)):
    g = np.random.default_rng(seed); o = np.zeros(shape)
    for s, a in zip(scales, amps):
        n = nd.gaussian_filter(g.standard_normal(shape), s); o += a * n / (n.std() + 1e-9)
    return o / sum(amps)
def smooth_path(pts, n=400):
    p = np.array(pts, float); t = np.linspace(0, 1, len(p)); tt = np.linspace(0, 1, n)
    from scipy.interpolate import CubicSpline
    return np.stack([CubicSpline(t, p[:, 0])(tt), CubicSpline(t, p[:, 1])(tt)], 1)
def path_field(shape, path, x0, z0):
    """경로까지 거리, 경로 위 위치 s(0–1), 경로 왼쪽(+)/오른쪽(-) 부호"""
    m = np.ones(shape, bool); S = np.zeros(shape); TX = np.zeros(shape); TZ = np.zeros(shape)
    tang = np.gradient(path, axis=0); tang /= np.linalg.norm(tang, axis=1, keepdims=True)
    for i, (px, pz) in enumerate(path):
        ix, iz = int(round(px - x0)), int(round(pz - z0))
        if 0 <= ix < shape[1] and 0 <= iz < shape[0]: m[iz, ix] = False; S[iz, ix] = i / (len(path) - 1); TX[iz, ix], TZ[iz, ix] = tang[i]
    dist, (iz_, ix_) = nd.distance_transform_edt(m, return_indices=True)
    zz, xx = np.mgrid[0:shape[0], 0:shape[1]]
    vx, vz = xx - ix_, zz - iz_
    sign = np.sign(TX[iz_, ix_] * vz - TZ[iz_, ix_] * vx); sign[sign == 0] = 1
    return dist, S[iz_, ix_], sign
def sstep(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def cliff(H, x0, z0, pts, h, w=3.5, L=140, side=1, seed=1, mark=None):
    """굽은 낮은 벼랑. side 쪽 땅을 h만큼 내림(꺼진 단). h는 길이 따라 출렁이고 양 끝에서 0."""
    path = smooth_path(pts); dist, s, sign = path_field(H.shape, path, x0, z0)
    nz = fbm(H.shape, seed)
    hh = h * (0.75 + 0.35 * nz) * np.sin(np.pi * np.clip(s, 0, 1)) ** 0.6
    dd = dist + 4 * fbm(H.shape, seed + 7, (8, 3), (1, .5))
    on = sign == side
    drop = hh * sstep(0, w * (1 + 0.5 * np.abs(nz)), dd) * np.clip((L - dd) / (0.45 * L), 0, 1)
    out = H - np.where(on, drop, 0)
    if mark is not None: mark |= on & (dd < w * 2) & (hh > 3)
    return out
def drumlin(H, x0, z0, cx, cz, ang, a, b, A, seed):
    zz, xx = np.mgrid[0:H.shape[0], 0:H.shape[1]]
    wx = 12 * fbm(H.shape, seed, (25, 8), (1, .4)); wz = 12 * fbm(H.shape, seed + 3, (25, 8), (1, .4))
    u = (xx + x0 + wx - cx) * np.cos(ang) + (zz + z0 + wz - cz) * np.sin(ang)
    v = -(xx + x0 + wx - cx) * np.sin(ang) + (zz + z0 + wz - cz) * np.cos(ang)
    aa = np.where(u < 0, a * 0.7, a)
    r2 = (u / aa) ** 2 + (v / b) ** 2
    return H + A * np.clip(1 - r2, 0, 1) ** 1.4 * (0.85 + 0.3 * fbm(H.shape, seed + 5, (10, 4), (1, .5)))
def gully(H, x0, z0, start, end, D0, D1, w0, w1, seed, floor=None):
    g = np.random.default_rng(seed); p = np.array(start, float); tgt = np.array(end, float); pts = [p.copy()]
    head = np.arctan2(*(tgt - p)[::-1])
    while np.linalg.norm(tgt - p) > 6:
        want = np.arctan2(*(tgt - p)[::-1]); dh = (want - head + np.pi) % (2 * np.pi) - np.pi
        head += 0.12 * dh + g.normal(0, 0.22); p = p + 5 * np.array([np.cos(head), np.sin(head)]); pts.append(p.copy())
        if len(pts) > 400: break
    path = np.array(pts); dist, s, _ = path_field(H.shape, path, x0, z0)
    D = D0 + (D1 - D0) * s; W = (w0 + (w1 - w0) * s) * (1 + 0.3 * fbm(H.shape, seed + 1, (12, 5), (1, .5)))
    cut = D * np.clip(1 - (dist / W) ** 2, 0, 1) ** 0.8
    if floor is not None: floor |= dist < W * 0.45
    return H - cut
def pond(H, x0, z0, cx, cz, R, depth, seed, water):
    zz, xx = np.mgrid[0:H.shape[0], 0:H.shape[1]]
    r = np.hypot(xx + x0 - cx, zz + z0 - cz) / R
    f = 1 - r + 0.35 * fbm(H.shape, seed, (10, 4), (1, .5))
    blob = f > 0
    if not blob.any(): return H
    rim = nd.binary_dilation(blob, iterations=3) & ~blob
    lvl = np.percentile(H[rim], 20) - 1
    newH = np.where(blob, np.minimum(H, lvl - depth * np.clip(f / f.max(), 0, 1) ** 0.5), H)
    water |= blob & (newH < lvl); return np.where(blob, np.minimum(newH, lvl), H)
def rocks(H, x0, z0, cx, cz, n, seed, rock):
    g = np.random.default_rng(seed); zz, xx = np.mgrid[0:H.shape[0], 0:H.shape[1]]; out = H.copy()
    nz = fbm(H.shape, seed, (3, 1.5), (1, .6))
    for _ in range(n):
        px, pz = cx + g.normal(0, 22), cz + g.normal(0, 16); rr = g.uniform(2.5, 7); hh = g.uniform(3, 11)
        r = np.hypot(xx + x0 - px, zz + z0 - pz) / rr + 0.35 * nz
        m = r < 1
        base = np.median(H[m]) if m.any() else 0
        out = np.where(m, np.maximum(out, base + hh * (1 - r ** 3)), out); rock |= m
    return out

# ---------- 색·그리기 ----------
def base_colors(top):
    nm = NAMES[top]
    C = np.zeros(top.shape + (3,)); C[:] = (0.42, 0.62, 0.30)
    def put(cond, col): C[cond] = col
    put(np.char.find(nm.astype(str), 'stone') >= 0, (0.55, 0.55, 0.55)); put(np.isin(nm, ['andesite', 'tuff', 'cobblestone', 'mossy_cobblestone', 'deepslate', 'calcite']), (0.56, 0.56, 0.55))
    put(np.isin(nm, ['sand', 'sandstone']), (0.85, 0.78, 0.52)); put(np.isin(nm, ['gravel']), (0.55, 0.52, 0.49))
    put(np.isin(nm, ['dirt', 'coarse_dirt', 'rooted_dirt', 'dirt_path']), (0.52, 0.40, 0.27)); put(np.isin(nm, ['podzol', 'mud', 'muddy_mangrove_roots']), (0.42, 0.32, 0.22))
    put(np.isin(nm, ['moss_block']), (0.35, 0.50, 0.22)); put(np.isin(nm, ['snow_block', 'snow', 'powder_snow']), (0.93, 0.95, 0.97))
    put(np.isin(nm, ['pale_moss_block']), (0.62, 0.65, 0.58))
    return C
def shade(H, C, water=None, tree=None, rock=None, floor=None, ex=1.0):
    C = C.copy(); gz, gx = np.gradient(H * ex); sl = np.hypot(gx, gz)
    steep = sl > 1.4
    C[steep] = C[steep] * 0.35 + np.array([0.56, 0.55, 0.52]) * 0.65
    if floor is not None: C[floor] = (0.58, 0.53, 0.46)
    if rock is not None: C[rock] = (0.60, 0.60, 0.58)
    if tree is not None: C[tree] = C[tree] * 0.55 + np.array([0.12, 0.30, 0.10]) * 0.45
    n = np.dstack([-gx, -np.ones_like(H) * 1.0, -gz]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    L = np.array([-0.45, -0.75, 0.48]); L /= np.linalg.norm(L)
    lam = np.clip((n * L).sum(2), 0, 1) * 0.75 + 0.35
    C = C * lam[..., None]
    if water is not None: C[water] = np.array([0.22, 0.42, 0.78]) * (0.9 + 0.1 * lam[water, None])
    return np.clip(C, 0, 1)
def oblique(H, C, pitch=38, ex=1.6, hmin=None, top_pad=40):
    hmin = H.min() if hmin is None else hmin
    p = np.radians(pitch); nzr, W = H.shape
    sy = (np.arange(nzr)[:, None] * np.sin(p) - (H - hmin) * ex * np.cos(p))
    sy = sy - sy.min() + top_pad; Hs = int(sy.max()) + 4
    first = np.full((Hs, W), -1, np.int32); xs = np.arange(W)
    for zi in range(nzr):
        first[np.round(sy[zi]).astype(int), xs] = zi
    vis = np.maximum.accumulate(first, axis=0)
    img = np.ones((Hs, W, 3)) * np.array([0.80, 0.87, 0.95])
    ok = vis >= 0; yy, xx = np.nonzero(ok); img[yy, xx] = C[vis[yy, xx], xx]
    fog = np.clip(1 - vis / max(nzr - 1, 1), 0, 1) * 0.25
    img[ok] = img[ok] * (1 - fog[ok, None]) + np.array([0.80, 0.87, 0.95]) * fog[ok, None]
    return Image.fromarray((img * 255).astype(np.uint8))
def crop(x0, z0, x1, z1):
    sl = (slice(z0 - BZ0, z1 - BZ0), slice(x0 - BX0, x1 - BX0))
    return d['hg'][sl].astype(float), d['top'][sl], d['wat'][sl].copy(), d['tree'][sl].copy()
def panel(name, title_now, title_new, note, Hn, Cn_args, Hp, Cp_args, labels=(), ex=1.6, pitch=38):
    Hp = np.round(Hp); hmin = min(Hn.min(), Hp.min())
    A = oblique(Hn, shade(Hn, *Cn_args[:1], **Cn_args[1]), pitch, ex, hmin); B = oblique(Hp, shade(Hp, *Cp_args[:1], **Cp_args[1]), pitch, ex, hmin)
    Wd = A.size[0]; Ht = max(A.size[1], B.size[1])
    can = Image.new('RGB', (Wd * 2 + 24, Ht + 70), 'white'); can.paste(A, (0, 36)); can.paste(B, (Wd + 24, 36))
    dr = ImageDraw.Draw(can); dr.text((6, 6), title_now, fill='black', font=FB); dr.text((Wd + 30, 6), title_new, fill=(170, 0, 0), font=FB)
    for (lx, ly, s) in labels: dr.text((Wd + 24 + lx, 36 + ly), s, fill=(0, 0, 0), font=FS, stroke_width=3, stroke_fill='white')
    dr.text((6, Ht + 42), note, fill=(70, 70, 70), font=FS)
    out = os.path.join(PV, f'제안입체_{name}.png'); can.save(out); print(out)

def run(which):
    if which == '빈1':
        x0, z0, x1, z1 = 3150, 2080, 3720, 2620
        H, top, W, T = crop(x0, z0, x1, z1); C = base_colors(top)
        H2 = H.copy(); W2 = W.copy(); F = np.zeros_like(W); Rk = np.zeros_like(W)
        H2 = cliff(H2, x0, z0, [(3330, 2110), (3420, 2190), (3470, 2300), (3455, 2420), (3380, 2560)], 13, side=1, seed=11, L=170)
        for i, (st, en) in enumerate([((3700, 2110), (3262, 2318)), ((3710, 2440), (3268, 2330)), ((3560, 2610), (3290, 2350))]):
            H2 = gully(H2, x0, z0, st, en, 1.5, 5, 3, 9, 30 + i, F)
        H2 = pond(H2, x0, z0, 3600, 2540, 26, 3, 41, W2)
        H2 = rocks(H2, x0, z0, 3520, 2200, 9, 51, Rk)
        panel('빈1_꺼진땅', '지금: 큰 구멍 동쪽 들 (남쪽에서 북쪽을 봄)', '제안: 마른 골 3갈래 → 큰 구멍, 내려앉은 벼랑, 못',
              '계산으로 얹은 예시(칸 설계 아님). 높이 1.6배 과장. 왼쪽 가장자리가 큰 구멍(3230,2324).',
              H, (C, dict(water=W, tree=T)), H2, (C, dict(water=W2, tree=T & (np.abs(H2 - H) < 1), rock=Rk, floor=F)))
    if which == '빈2':
        x0, z0, x1, z1 = 1960, 1960, 2600, 2470
        H, top, W, T = crop(x0, z0, x1, z1); C = base_colors(top)
        ang = np.arctan2(2088 - 2172, 2740 - 1962); H2 = H.copy(); Rk = np.zeros_like(W)
        for i, (cx, cz, a, b, A) in enumerate([(2130, 2090, 95, 34, 12), (2290, 2210, 120, 42, 17), (2450, 2110, 80, 28, 8), (2240, 2390, 110, 36, 14), (2500, 2300, 70, 26, 7)]):
            H2 = drumlin(H2, x0, z0, cx, cz, ang + (i - 2) * 0.12, a, b, A, 60 + i)
        for i, (cx, cz) in enumerate([(2200, 1990), (2380, 2020), (2560, 2210), (2100, 2300)]): H2 = rocks(H2, x0, z0, cx, cz, 6, 70 + i, Rk)
        panel('빈2_밀려난흙', '지금: 망루 언덕~거인 뼈 사이 들', '제안: 뼈 쪽으로 누운 낮은 구릉 5개 + 바위 무더기',
              '계산으로 얹은 예시(칸 설계 아님). 높이 1.6배 과장. 왼쪽 끝 언덕이 망루 언덕, 오른쪽 밖에 거인 뼈.',
              H, (C, dict(water=W, tree=T)), H2, (C, dict(water=W, tree=T, rock=Rk)))
    if which == '빈3':
        x0, z0, x1, z1 = 1300, 1560, 1920, 1960
        H, top, W, T = crop(x0, z0, x1, z1); C = base_colors(top); H2 = H.copy(); W2 = W.copy(); Rk = np.zeros_like(W)
        for i, (cx, cz, R) in enumerate([(1520, 1720, 40), (1650, 1815, 28), (1810, 1690, 22), (1420, 1860, 18), (1590, 1880, 14)]): H2 = pond(H2, x0, z0, cx, cz, R, 2.5, 80 + i, W2)
        H2 = rocks(H2, x0, z0, 1740, 1610, 5, 90, Rk)
        panel('빈3_젖은들', '지금: 북서 낮은 들', '제안: 습지·작은 못 무리, 동쪽 반은 열린 들로 남김',
              '계산으로 얹은 예시(칸 설계 아님). 높이 1.6배 과장. 못 둘레 갈대·이끼는 칸 설계 때.',
              H, (C, dict(water=W, tree=T)), H2, (C, dict(water=W2, tree=T, rock=Rk)))
    if which == '빈4':
        x0, z0, x1, z1 = 1460, 2420, 2040, 2900
        H, top, W, T = crop(x0, z0, x1, z1); C = base_colors(top); H2 = H.copy(); Rk = np.zeros_like(W)
        H2 = cliff(H2, x0, z0, [(1495, 2470), (1570, 2540), (1650, 2525), (1740, 2600), (1800, 2590), (1880, 2680), (1905, 2760), (1975, 2830)], 11, side=1, seed=21, L=260)
        for i, (cx, cz) in enumerate([(1600, 2700), (1720, 2820), (1850, 2520)]): H2 = rocks(H2, x0, z0, cx, cz, 7, 95 + i, Rk)
        panel('빈4_내려다보는단', '지금: 거상~영묘 사이 들', '제안: 굽은 낮은 벼랑 1줄 + 바위',
              '계산으로 얹은 예시(칸 설계 아님). 높이 1.6배 과장. 벼랑 남동쪽 땅을 6–14칸 내려, 북서쪽 위 단에서 전쟁터(성문·영묘 쪽)를 내려다봄.',
              H, (C, dict(water=W, tree=T)), H2, (C, dict(water=W, tree=T & (np.abs(H2 - H) < 1), rock=Rk)))
    if which == '엘프':
        m = np.load(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-1\모자이크_후.npz')
        cx, cz = 960, 2880; X0, Z0, X1, Z1 = 470, 2400, 1470, 3380; k = 2
        H = m['hg'][Z0:Z1:k, X0:X1:k].astype(float); HF = m['hf'][Z0:Z1:k, X0:X1:k]; TR = m['tree'][Z0:Z1:k, X0:X1:k]
        W = HF > H
        zz, xx = np.mgrid[Z0:Z1:k, X0:X1:k]; R = np.hypot(xx - cx, zz - cz); TH = np.degrees(np.arctan2(zz - cz, xx - cx)) % 360
        ang = np.arange(360); rc = np.zeros(360); fl = np.zeros(360); top = np.zeros(360)
        for a in ang:
            r = np.radians(a); rs = np.arange(150, 421); xs = ((cx + rs * np.cos(r)).astype(int) - X0) // k; zs = ((cz + rs * np.sin(r)).astype(int) - Z0) // k
            h = H[zs.clip(0, H.shape[0] - 1), xs.clip(0, H.shape[1] - 1)]; i = int(np.argmax(h)); rc[a] = rs[i]; top[a] = h[i]
            ri = np.arange(30, 150); fl[a] = np.median(H[((cz + ri * np.sin(r)).astype(int) - Z0) // k, ((cx + ri * np.cos(r)).astype(int) - X0) // k])
        rcs = nd.uniform_filter1d(rc, 21, mode='wrap'); fls = nd.uniform_filter1d(fl, 21, mode='wrap')
        PEAK = [(60, 1.18, 14), (235, 1.16, 16), (290, 1.10, 10)]; SAD = [(110, 0.55, 12), (20, 0.72, 9), (262, 0.70, 8), (318, 0.62, 9)]
        def bump(a0, w): dd = (TH - a0 + 180) % 360 - 180; return np.exp(-0.5 * (dd / w) ** 2)
        f = np.ones_like(H)
        for a0, kk, w in PEAK + SAD: f += (kk - 1) * bump(a0, w)
        rcm = rcs[TH.astype(int) % 360]; flm = fls[TH.astype(int) % 360]
        band = np.exp(-0.5 * ((R - rcm) / 70) ** 2); rel = np.maximum(H - flm, 0)
        H2 = H + rel * (f - 1) * band * (1 + 0.15 * fbm(H.shape, 3))
        # 바깥 가지 능선: 굽은 길 따라 폭이 줄며 낮아지는 등줄기
        for j, (a0, ln) in enumerate([(40, 230), (130, 200), (215, 260), (300, 190), (275, 150)]):
            g = np.random.default_rng(300 + j); t = np.radians(a0); r0 = rcs[a0] - 10; head = t
            pts = []; px, pz = cx + r0 * np.cos(t), cz + r0 * np.sin(t)
            for s_ in np.arange(0, ln, 6): head += g.normal(0, 0.12) - 0.05 * np.sin(head - t); px += 6 * np.cos(head); pz += 6 * np.sin(head); pts.append((px, pz))
            path = np.array(pts); dist, s, _ = path_field(H.shape, (path - [0, 0]) / 1, X0, Z0) if False else (None, None, None)
            pk = (path - [X0, Z0]) / k
            mm = np.ones(H.shape, bool); S = np.zeros(H.shape)
            for i_, (qx, qz) in enumerate(pk):
                ix, iz = int(qx), int(qz)
                if 0 <= ix < H.shape[1] and 0 <= iz < H.shape[0]: mm[iz, ix] = False; S[iz, ix] = i_ / (len(pk) - 1)
            dist, (iz_, ix_) = nd.distance_transform_edt(mm, return_indices=True); dist = dist * k; s = S[iz_, ix_]
            crest = top[a0]; base = np.percentile(H[(R > rcm + ln) & (R < rcm + ln + 80)], 50) if ((R > rcm + ln) & (R < rcm + ln + 80)).any() else fl[a0]
            hh = base + 6 + (crest - 30 - base) * (1 - s) ** 1.4
            wd = (55 - 25 * s) * (1 + 0.25 * fbm(H.shape, 400 + j, (8, 3), (1, .5)))
            ridge = base + (hh - base) * np.clip(1 - (dist / wd) ** 1.5, 0, 1) + 5 * fbm(H.shape, 500 + j, (6, 2.5), (1, .6)) * (dist < wd)
            H2 = np.where((ridge > H2) & (R > rcm - 15) & (dist < wd), ridge, H2)
        keep = ((xx >= 1231) & (xx <= 1390) & (zz >= 2751) & (zz <= 2894)) | (np.hypot(xx - 707, zz - 3005) < 40) | (np.hypot(xx - 1040, zz - 2880) < 210) | W
        wk = np.clip(nd.gaussian_filter(keep.astype(float), 5) * 6, 0, 1)
        chg = np.abs(H2 - H) > 0.5
        H2 = np.where(chg, nd.gaussian_filter(H2, 0.8), H) * (1 - wk) + H * wk
        C = np.zeros(H.shape + (3,)); C[:] = (0.42, 0.62, 0.30)
        panel('엘프고리', '지금: 엘프 고리 (남쪽에서 북쪽을 봄, 2칸을 1점)', '제안: ② 봉우리·안부 + ③ 바깥 가지 능선 5줄',
              '계산으로 얹은 예시(칸 설계 아님). 높이 과장 없음. 오른쪽 파란 물 = 폭포·호수(손대지 않음), 왼쪽 = 이미 열린 서쪽 입구.',
              H, (C, dict(water=W, tree=TR)), H2, (C, dict(water=W, tree=TR & (np.abs(H2 - H) < 1))), ex=1.0 / k * 1.0 if False else 0.5, pitch=40)

for w in (sys.argv[1:] or ['빈1', '빈2', '빈3', '빈4', '엘프']): run(w)
