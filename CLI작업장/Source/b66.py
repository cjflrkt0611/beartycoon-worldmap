"""06-6 공용 검사(높이 g 2차원 배열, 읽기만). b61(곧은 절벽·도장·판) 위에 절벽 면·사면 지표를 더함.
- terrace_ratio: 같은 높이 띠(5×5 같은 높이 + 둘레 σ8 경사 0.25↑) 비율 — 06-3과 같음
- cliff_mask: 절벽 칸(σ1.5 경사 1.2↑ 또는 4방 이웃 낙차 4↑)
- face_curvature: 절벽 칸 등고선 곡률 |div(∇h/|∇h|)| 평균(σ2), 9×9 경사 방향 원형 분산 평균 — 매끈한 평면 면이면 작음
- step_periodicity: 비탈 64칸 타일마다 경사 방향 선을 따라 1칸 단 자리(높이차 ≥1)의 자기상관 봉우리(같은 간격 단이면 1에 가까움)
- break_lines: 사면(σ2 경사 0.35↑)과 평지(0.12↓)가 맞닿는 꺾임 칸이 곧게 24칸↑ 이어진 줄
- rim_flat: 절벽 윗가장자리 칸이 같은 높이로 곧게 16칸↑ 이어진 줄(같은 높이로 잘린 위 가장자리)
- slope_hist: 경사(1칸 기울기) 분위
"""
import numpy as np
from scipy import ndimage as nd
from b61 import _runs, _collect, straight_cliffs, stamp_edges, flat_plates

DIRS8 = ((1, 0, 0, 1), (-1, 0, 0, 1), (0, 1, 1, 0), (0, -1, 1, 0), (1, 1, 1, -1), (-1, -1, 1, -1), (1, -1, 1, 1), (-1, 1, 1, 1))

def nbr(g, dz, dx):
    p = np.pad(g, 1, mode='edge'); return p[1+dz:1+dz+g.shape[0], 1+dx:1+dx+g.shape[1]]

def run_mask(mask, rz, rx):
    f = _runs(mask, rz, rx); b = _runs(mask[::-1, ::-1], rz, rx)[::-1, ::-1]
    return np.where(mask, f+b-1, 0)

def slope_of(h, sig):
    hs = nd.gaussian_filter(h.astype(np.float64), sig) if sig > 0 else h.astype(np.float64)
    gz, gx = np.gradient(hs); return np.hypot(gz, gx), gz, gx

def terrace_ratio(h, sel):
    h = h.astype(np.float64)
    mx = nd.maximum_filter(h, 5); mn = nd.minimum_filter(h, 5)
    s, _, _ = slope_of(h, 8)
    so = (s >= 0.25) & sel
    t = (mx == mn) & so
    return round(float(t.sum()/max(so.sum(), 1)), 4), int(t.sum())

def cliff_mask(h):
    s15, _, _ = slope_of(h, 1.5)
    gi = h.astype(np.int32)
    drop = np.zeros(h.shape, bool)
    for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)): drop |= (gi-nbr(gi, dz, dx)) >= 4
    return (s15 >= 1.2) | drop

def face_curvature(h, sel):
    m = cliff_mask(h) & sel
    if m.sum() < 20: return dict(절벽칸=int(m.sum()), 곡률=0.0, 방향분산=0.0)
    hs = nd.gaussian_filter(h.astype(np.float64), 2.0)
    gz, gx = np.gradient(hs); mag = np.hypot(gz, gx)+1e-6
    nz, nx = gz/mag, gx/mag
    k = np.gradient(nz, axis=0)+np.gradient(nx, axis=1)
    c = nd.uniform_filter(np.cos(np.arctan2(gz, gx)), 9); s_ = nd.uniform_filter(np.sin(np.arctan2(gz, gx)), 9)
    circ = 1-np.hypot(c, s_)
    return dict(절벽칸=int(m.sum()), 곡률=round(float(np.abs(k)[m].mean()), 4), 방향분산=round(float(circ[m].mean()), 4))

def _ac_peak(e, lo=3, hi=24):
    e = e-e.mean(); n = len(e)
    if n < 2*hi or e.std() < 1e-6: return None
    ac = np.correlate(e, e, 'full')[n-1:]/np.arange(n, 0, -1); ac = ac/ac[0]
    fn = np.argmax(ac[1:] < 0)+1 if (ac[1:] < 0).any() else lo
    seg = ac[max(lo, fn):hi]
    return float(seg.max()) if len(seg) else None

def step_periodicity(h, sel, tile=64, X0=0, Z0=0, slo=0.08, shi=0.7):
    """타일 목록 [(x,z,점수,평균경사)] 과 비탈 칸 가중 평균 점수."""
    H, W = h.shape
    s4, gz4, gx4 = slope_of(h, 4)
    out = []
    hf = h.astype(np.float64)
    for z0 in range(0, H-tile+1, tile):
        for x0 in range(0, W-tile+1, tile):
            sl = (slice(z0, z0+tile), slice(x0, x0+tile))
            ss = sel[sl]
            if ss.mean() < 0.7: continue
            ms = float(s4[sl][ss].mean())
            if not (slo <= ms <= shi): continue
            th = np.arctan2(gz4[sl][ss].mean(), gx4[sl][ss].mean())
            ux, uz = np.cos(th), np.sin(th); vx, vz = -uz, ux
            cx, cz = x0+tile/2, z0+tile/2
            t = np.arange(-tile/2, tile/2)
            pk = []
            for off in range(-24, 25, 4):
                xs = np.round(cx+off*vx+t*ux).astype(int); zs = np.round(cz+off*vz+t*uz).astype(int)
                ok = (xs >= 0) & (xs < W) & (zs >= 0) & (zs < H)
                if ok.sum() < tile-2: continue
                xs, zs = xs[ok], zs[ok]
                if not sel[zs, xs].all(): continue
                e = (np.abs(np.diff(hf[zs, xs])) >= 1).astype(float)
                p = _ac_peak(e)
                if p is not None: pk.append(p)
            if len(pk) >= 4: out.append((x0+tile//2+X0, z0+tile//2+Z0, round(float(np.mean(pk)), 3), round(ms, 3)))
    if not out: return out, 0.0, 0.0
    sc = np.array([o[2] for o in out])
    return out, round(float(sc.mean()), 4), round(float((sc >= 0.4).mean()), 4)

def break_lines(h, sel, minlen=24, X0=0, Z0=0):
    s2, _, _ = slope_of(h, 2)
    steep = s2 >= 0.35; flat = s2 <= 0.12
    br = np.zeros(h.shape, bool)
    for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)): br |= steep & nbr(flat, dz, dx)
    br &= sel
    out = []
    for (dz, dx, rz, rx) in ((1, 0, 0, 1), (0, 1, 1, 0), (1, 1, 1, -1), (1, -1, 1, 1)):
        _collect(_runs(br, rz, rx), minlen, '꺾임선', out, X0, Z0)
    return sorted(out, reverse=True), br

def rim_flat(h, sel, minlen=16, X0=0, Z0=0):
    gi = h.astype(np.int32); out = []
    for (dz, dx, rz, rx) in DIRS8[:4]:
        top = ((gi-nbr(gi, dz, dx)) >= 4) & sel
        same = top & (nbr(gi, rz, rx) == gi) & nbr(top, rz, rx)
        _collect(_runs(same, rz, rx), minlen, '같은높이윗선', out, X0, Z0)
    return sorted(out, reverse=True)

def slope_hist(h, m):
    s, _, _ = slope_of(h, 0)
    v = s[m]
    if v.size == 0: return dict(칸=0)
    q = np.percentile(v, [10, 25, 50, 75, 90, 99])
    bins = np.array([0, 0.25, 0.5, 1.0, 2.0, 99])
    hcount = np.histogram(v, bins)[0]
    return dict(칸=int(v.size), 분위_p10_25_50_75_90_99=[round(float(x), 2) for x in q], 구간비율_0_025_05_1_2_이상=[round(float(c/v.size), 3) for c in hcount])

def region_metrics(h, sel, X0, Z0, tag=''):
    cl = straight_cliffs(h, sel, 4, 24, X0=X0, Z0=Z0)
    cl16 = straight_cliffs(h, sel, 4, 16, X0=X0, Z0=Z0)
    tr = terrace_ratio(h, sel)
    fc = face_curvature(h, sel)
    _, sp, sp4 = step_periodicity(h, sel, X0=X0, Z0=Z0)
    bl, _ = break_lines(h, sel, 24, X0, Z0)
    rf = rim_flat(h, sel, 16, X0, Z0)
    st = stamp_edges(h, sel, 1, 3, 24, X0=X0, Z0=Z0)
    return dict(곧은절벽24=len(cl), 곧은절벽16=len(cl16), 같은높이띠비율=tr[0], 절벽면=fc, 단주기성_평균=sp, 단주기성_04이상타일비율=sp4,
                꺾임선24=len(bl), 같은높이윗선16=len(rf), 도장24=len(st), 판9=int(flat_plates(h, sel).sum()), 경사=slope_hist(h, sel))
