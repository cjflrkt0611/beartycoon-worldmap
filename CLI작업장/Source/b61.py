"""06-1 공용: 06-0 규칙 6 자동 검사(높이 g 2차원 배열 기준).
- straight_cliffs: 이웃과 높이차 ≥ step 인 낭떠러지 끝 칸이 축/대각 방향으로 곧게 이어진 길이(≥ minlen)
- stamp_edges: 높이차 1–3 단 테두리가 축 방향으로 곧게 이어진 길이(네모 도장 테두리)
- flat_plates: 9×9 같은 높이 판(땅)
- cone_metrics: 봉우리 둘레 16방향 단면 → 방사 대칭 지수(1 = 완벽한 원뿔), 방향별 평균 경사 표준편차
- coast_periodicity: 해안선 오프셋의 자기상관 봉우리(같은 간격 톱니면 큼)
- mirror_windows: 창별 좌우/상하 거울 상관
"""
import numpy as np
from scipy import ndimage as nd

def _runs(mask, dz, dx, cap=600):
    """mask 칸이 (dz,dx) 방향으로 이어진 길이(그 칸까지)."""
    H, W = mask.shape
    R = mask.astype(np.int32)
    for _ in range(cap):
        sh = np.zeros_like(R)
        zs, ze = (dz, H) if dz >= 0 else (0, H+dz)
        if dx >= 0: sh[zs:ze, dx:] = R[zs-dz:ze-dz, :W-dx]
        else: sh[zs:ze, :W+dx] = R[zs-dz:ze-dz, -dx:]
        nR = np.where(mask, sh+1, 0)
        if (nR == R).all(): break
        R = nR
    return R

def _collect(R, minlen, nm, out, X0=0, Z0=0):
    m = R >= minlen
    if not m.any(): return
    lab, n = nd.label(m, structure=np.ones((3, 3)))
    if n == 0: return
    mx = nd.maximum(R, lab, index=np.arange(1, n+1))
    pos = nd.maximum_position(R, lab, index=np.arange(1, n+1))
    for L, (z, x) in zip(mx, pos): out.append((int(L), nm, (int(x)+X0, int(z)+Z0)))

def straight_cliffs(g, sel, step=4, minlen=24, X0=0, Z0=0):
    """낭떠러지(아래쪽으로 step 이상 떨어지는 칸)가 곧게 이어진 줄. 남쪽으로 떨어지는 칸은 동서로, 동쪽으로 떨어지는 칸은 남북으로, 대각 낙차는 대각으로 잰다."""
    g = g.astype(np.int32)
    out = []
    pad = np.pad(g, 1, mode='edge')
    def nb(dz, dx): return pad[1+dz:1+dz+g.shape[0], 1+dx:1+dx+g.shape[1]]
    for (dz, dx, rz, rx, nm) in ((1, 0, 0, 1, '동서(남낙)'), (-1, 0, 0, 1, '동서(북낙)'), (0, 1, 1, 0, '남북(동낙)'), (0, -1, 1, 0, '남북(서낙)'),
                                 (1, 1, 1, -1, '대각/(남동낙)'), (-1, -1, 1, -1, '대각/(북서낙)'), (1, -1, 1, 1, '대각\\(남서낙)'), (-1, 1, 1, 1, '대각\\(북동낙)')):
        drop = (g-nb(dz, dx)) >= step
        top = drop & ((nb(-dz, -dx)-g) < step)              # 절벽 윗가장자리(위쪽 이웃은 낭떠러지가 아님)
        low = nb(dz, dx); foot = ((g-low) >= step)          # 발치: 낮은 쪽 칸 기준
        footc = np.zeros_like(drop)
        # 낮은 칸(이웃 쪽)이 다시 그 너머로 step 이상 떨어지지 않으면 발치
        pad2 = np.pad(g, 2, mode='edge'); nb2 = pad2[2+2*dz:2+2*dz+g.shape[0], 2+2*dx:2+2*dx+g.shape[1]]
        footc = foot & ((low-nb2) < step)
        for m_, kind in ((top & sel, '윗선'), (footc & sel, '발치선')):
            _collect(_runs(m_, rz, rx), minlen, nm+kind, out, X0, Z0)
    return sorted(out, reverse=True)

def stamp_edges(g, sel, lo=1, hi=3, minlen=12, X0=0, Z0=0):
    """높이차 lo–hi 단 테두리(축 방향)가 곧게 이어진 줄. 이웃 줄(같은 쪽 1칸 옆)이 같은 단이면(평탄한 비탈의 등고선) 빼지 않는다 — 도장 테두리는 단 하나."""
    g = g.astype(np.int32)
    pad = np.pad(g, 1, mode='edge'); out = []
    def nb(dz, dx): return pad[1+dz:1+dz+g.shape[0], 1+dx:1+dx+g.shape[1]]
    for (dz, dx, rz, rx, nm) in ((1, 0, 0, 1, '동서'), (-1, 0, 0, 1, '동서'), (0, 1, 1, 0, '남북'), (0, -1, 1, 0, '남북')):
        d = g-nb(dz, dx)
        e = (d >= lo) & (d <= hi) & sel
        # 단 앞뒤가 평평(단 위 칸과 단 아래 칸이 각자 이웃과 같은 높이)한 곳만: 도장 테두리
        up = g-nb(-dz, -dx)
        e &= (np.abs(up) <= 1)
        _collect(_runs(e, rz, rx), minlen, nm, out, X0, Z0)
    return sorted(out, reverse=True)

def stamp_length(g, sel, lo=1, hi=3, minlen=12):
    """곧은 도장 테두리 총 길이(≥ minlen 줄만, 줄마다 최대 길이 합)."""
    return int(sum(L for L, _, _ in stamp_edges(g, sel, lo, hi, minlen)))

def flat_plates(g, land, k=9):
    mx = nd.maximum_filter(g, size=k); mn = nd.minimum_filter(g, size=k)
    fl = (mx == mn) & nd.minimum_filter(land.astype(np.uint8), size=k).astype(bool)
    return fl

def cone_metrics(g, cx, cz, R=110, nd_=16, base=None):
    """(cx,cz) 둘레 16방향 단면. 반환 dict: 방사대칭지수, 방향경사표준편차, 방향경사평균, 높이, 꼭대기 치우침."""
    H, W = g.shape
    sr = 30
    win = g[max(0, cz-sr):cz+sr+1, max(0, cx-sr):cx+sr+1]
    iz, ix = np.unravel_index(np.argmax(win), win.shape); pz, px = iz+max(0, cz-sr), ix+max(0, cx-sr)
    top = float(g[pz, px])
    rs = np.arange(0, R+1, 2.0)
    prof = []
    for k in range(nd_):
        a = 2*np.pi*k/nd_
        xs = np.clip(np.round(px+rs*np.cos(a)).astype(int), 0, W-1); zs = np.clip(np.round(pz+rs*np.sin(a)).astype(int), 0, H-1)
        prof.append(nd.uniform_filter1d(g[zs, xs].astype(float), 3))
    P = np.array(prof)
    if base is None: base = float(np.percentile(P[:, -1], 50))
    relief = max(1.0, top-base)
    mean = P.mean(0)
    # 언덕 발치 안(평균 단면이 높이의 15% 남는 반지름까지)만 잰다: 바깥 평지가 편차를 묽히지 않게
    k15 = int(np.argmax(mean < base+0.15*relief)) if (mean < base+0.15*relief).any() else len(rs)-1
    k15 = max(k15, 4)
    dev = np.sqrt(((P[:, :k15+1]-mean[:k15+1])**2).mean(1)).mean()
    rsi = 1.0-dev/relief
    # 방향별 평균 경사: 꼭대기에서 높이가 relief 의 20% 남을 때까지
    sl = []
    for p in P:
        thr = base+0.2*relief
        k = np.argmax(p < thr) if (p < thr).any() else len(p)-1
        k = max(k, 1)
        sl.append((p[0]-p[k])/(rs[k]))
    sl = np.array(sl)
    # 꼭대기 치우침: 높이 base+0.5relief 등고선 안 무게중심과 꼭대기 거리 / 그 반경
    m = np.zeros_like(g, bool)
    z0, z1, x0, x1 = max(0, pz-R), min(H, pz+R+1), max(0, px-R), min(W, px+R+1)
    sub = g[z0:z1, x0:x1] >= base+0.5*relief
    lab, n = nd.label(sub)
    cid = lab[pz-z0, px-x0]
    if cid > 0:
        zz, xx = np.nonzero(lab == cid); cz_, cx_ = zz.mean()+z0, xx.mean()+x0
        rad = np.sqrt(len(zz)/np.pi); off = float(np.hypot(cz_-pz, cx_-px)/max(rad, 1))
        ev = np.linalg.eigvalsh(np.cov(np.stack([xx-xx.mean(), zz-zz.mean()]))) if len(zz) > 5 else np.array([1, 1])
        elong = float(np.sqrt(max(ev[1], 1e-6)/max(ev[0], 1e-6)))
    else: off = 0.0; elong = 1.0
    # 등고선 동심: 높이 25·50·75% 등고선 안 영역의 무게중심 이동(25% 반경으로 나눔), 타원 맞춤 IoU 평균(완벽한 원뿔은 중심 고정·IoU≈1)
    cents = []; ious = []; r25 = 1.0
    for lv in (0.25, 0.5, 0.75):
        sub = g[z0:z1, x0:x1] >= base+lv*relief
        lab, n = nd.label(sub); cid = lab[pz-z0, px-x0]
        if cid == 0: continue
        zz, xx = np.nonzero(lab == cid)
        if len(zz) < 8: continue
        cz_, cx_ = zz.mean(), xx.mean(); cents.append((cx_, cz_))
        if lv == 0.25: r25 = np.sqrt(len(zz)/np.pi)
        C = np.cov(np.stack([xx-cx_, zz-cz_])); ev, evec = np.linalg.eigh(C)
        a_, b_ = 2*np.sqrt(max(ev[1], 1e-6)), 2*np.sqrt(max(ev[0], 1e-6))
        Zg, Xg = np.mgrid[0:z1-z0, 0:x1-x0]
        u = (Xg-cx_)*evec[0, 1]+(Zg-cz_)*evec[1, 1]; v = (Xg-cx_)*evec[0, 0]+(Zg-cz_)*evec[1, 0]
        ell = (u/a_)**2+(v/b_)**2 <= 1
        m_ = lab == cid
        ious.append(float((ell & m_).sum()/max((ell | m_).sum(), 1)))
    drift = float(np.max([np.hypot(c[0]-cents[0][0], c[1]-cents[0][1]) for c in cents])/max(r25, 1)) if cents else 0.0
    return dict(꼭대기=[int(px), int(pz), int(top)], 바닥=round(base, 1), 높이=round(relief, 1), 방사대칭지수=round(float(rsi), 3),
                등고선중심이동=round(drift, 3), 타원IoU평균=round(float(np.mean(ious)) if ious else 0.0, 3),
                방향경사_평균=round(float(sl.mean()), 3), 방향경사_표준편차=round(float(sl.std()), 3), 방향경사_변동계수=round(float(sl.std()/max(sl.mean(), 1e-3)), 3),
                꼭대기치우침=round(off, 3), 반높이_장단축비=round(elong, 2))

def coast_offset(land, axis_dir):
    """해안 오프셋: axis_dir='N' 이면 열마다 가장 북쪽 땅 칸의 z(바다가 북쪽). 'S' 이면 가장 남쪽 땅 칸의 z."""
    H, W = land.shape
    if axis_dir == 'N':
        has = land.any(0); off = np.argmax(land, axis=0).astype(float)
    else:
        has = land.any(0); off = (H-1-np.argmax(land[::-1], axis=0)).astype(float)
    off[~has] = np.nan
    return off

def coast_periodicity(off, minlag=30, maxlag=400, detrend=600):
    o = off.copy()
    ok = ~np.isnan(o)
    if ok.sum() < 50: return dict(봉우리=0.0, 주기=0)
    idx = np.arange(len(o)); o[~ok] = np.interp(idx[~ok], idx[ok], o[ok])
    tr = nd.gaussian_filter1d(o, detrend/4)
    r = o-tr
    r = r-r.mean()
    n = len(r)
    ac = np.correlate(r, r, 'full')[n-1:]/(np.arange(n, 0, -1))
    ac = ac/ac[0] if ac[0] > 0 else ac
    lo, hi = minlag, min(maxlag, n//2)
    seg = ac[lo:hi]
    # 봉우리: 그 앞에 음수로 내려갔다 다시 오른 최댓값
    first_neg = np.argmax(ac[1:] < 0)+1 if (ac[1:] < 0).any() else lo
    seg2 = ac[max(lo, first_neg):hi]
    if len(seg2) == 0: return dict(봉우리=0.0, 주기=0, 진폭=round(float(r.std()), 2))
    k = int(np.argmax(seg2)); pk = float(seg2[k])
    return dict(봉우리=round(pk, 3), 주기=int(k+max(lo, first_neg)), 진폭=round(float(r.std()), 2))

def mirror_score(h):
    """창 h(2D)의 좌우·상하 거울 상관(평면 빼고)."""
    zz, xx = np.mgrid[0:h.shape[0], 0:h.shape[1]]
    A = np.c_[zz.ravel(), xx.ravel(), np.ones(zz.size)]
    c, *_ = np.linalg.lstsq(A, h.ravel().astype(float), rcond=None)
    r = h-(A@c).reshape(h.shape)
    if r.std() < 2: return 0.0, 0.0
    lr = np.corrcoef(r.ravel(), r[:, ::-1].ravel())[0, 1]; ud = np.corrcoef(r.ravel(), r[::-1].ravel())[0, 1]
    return float(lr), float(ud)

def find_cones(g, sel, win=81, prom=18, R=110):
    """봉우리 후보(창 안 최고, 둘레보다 prom 이상 높음) 중 방사 대칭 지수가 큰 것."""
    mx = nd.maximum_filter(g, size=win)
    pk = (g == mx) & sel
    mn = nd.minimum_filter(g, size=2*R+1)
    pk &= (g-mn) >= prom
    zz, xx = np.nonzero(pk)
    out = []; seen = []
    for z, x in zip(zz, xx):
        if any(abs(z-a) < 40 and abs(x-b) < 40 for a, b in seen): continue
        seen.append((z, x))
        out.append((int(x), int(z)))
    return out
