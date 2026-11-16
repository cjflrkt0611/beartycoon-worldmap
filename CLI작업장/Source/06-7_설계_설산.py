"""06-7 설계 ②: 03-1 설산 오르막 두 곳(A (4715,196,982) 사면, B (4723,201,1212) 능선)을 걸어 오르는 1칸 턱 계단으로.
1) 오르는 선(중심선): A*로 찾는다. 매끈한 지면(σ2) 기준 한 칸 기울기 ≤ 0.5(턱 1칸·디딤 2칸↑로 따라갈 수 있게), 잠금(+띠 반폭) 밖, 내리막 없음.
2) 턱 높이표: 중심선 길이 s를 따라 1칸씩 오르는 계단(디딤 2–5칸, 노이즈). 지면 흐름(단조 맞춤)을 따라가게 디딤 길이를 고른다.
3) 띠: 턱 줄 = s_t 같은 값 줄(s_t = 중심선 투영 + 굽힘 노이즈 9·4칸 + 옆 거리 비례 기울임) → 오르막에 직각이되 굽은 줄, 간격 불규칙.
   반폭 2.5–5(전체 5–10)는 턱 그대로, 그 밖 5–9칸은 원래 사면으로 풀림(smoothstep).
4) 잠금: 길 노면(흙길·03-1 경로 좌표) 높이 그대로(옆 칸은 길 높이 ±1로 맞춤), 03-1 정상·패드·탐험 요소(06-6 R31), 얼음 칼날·빙벽(덩어리 5열↑ 또는 세로 3↑)+12,
   낱개 얼음 칸+1, 인공 블록+3, 나무 줄기·잎 열+2, 물+3.
5) 열 다시 쌓기: 원래 열 위 4층(눈 블록·흙 등)과 덮개(눈층·풀)를 새 높이로 옮기고, 올린 곳 사이는 바위 노이즈. 턱 앞(이웃보다 높은 칸) 윗면은 노이즈로 돌·안산암(눈층 덮음).
   추운(눈) 바이옴이 아니면 눈 블록 → 돌, 눈층 없음.
월드 쓰기 없음 → Editing/06-7_편집_설산.npz, Editing/06-7_설산_설계.npz, QA/06-7_설산_설계.json
실행: python -I Source/06-7_설계_설산.py"""
import sys, json, math, time, heapq
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_lib import *
from b31_io import BIO, payload, parse, chunk_biomes
from b41_vol import raw_of
ED = WS/'Editing'; QA = WS/'QA'; BK = WS/'백업/06-7'
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
def ss(t): t = np.clip(t, 0, 1); return t*t*(3-2*t)
SITES = {
    'A': dict(box=(4680, 920, 4850, 1070, 120, 262), start=(4722, 983), goal=(4800, 1000), seed=6701, 이름='A 사면 (4715,196,982)'),
    'B': dict(box=(4690, 1100, 4800, 1280, 120, 262), start=(4752, 1124), goal=(4753, 1174), seed=6702, 이름='B 능선 (4723,201,1212)', dF=3, dP=1),
}
KF = np.load(ED/'06-6_고정잠금.npz')
COLD = {'snowy_plains', 'snowy_slopes', 'snowy_taiga', 'snowy_beach', 'frozen_peaks', 'jagged_peaks', 'grove', 'ice_spikes', 'frozen_river', 'frozen_ocean', 'deep_frozen_ocean'}
OUT = {}
EDITS = []
for key, C in SITES.items():
    x0, z0, x1, z1, y0, y1 = C['box']
    b = Box(key, x0, z0, x1, z1, y0, y1, src=BK)
    P = props()
    nm = np.array(REG.names, dtype=object)
    V = b.V
    terr = P['solid'][V] & ~P['plant'][V] & ~P['art'][V]
    g = np.where(terr.any(0), b.ny-1-np.argmax(terr[::-1], 0)+y0, y0-1).astype(np.int32)
    zi, xi = np.mgrid[0:b.nz, 0:b.nx]
    top = V[g-y0, zi, xi]
    # 바이옴(맨 위 칸 높이)
    bio = np.empty((b.nz, b.nx), object)
    cache = {}
    for z in range(z0, z1):
        for x in range(x0, x1):
            cx, cz = x//16, z//16
            if (cx, cz) not in cache:
                raw = raw_of(BK, f'r.{cx//32}.{cz//32}.mca'); cache[(cx, cz)] = chunk_biomes(parse(payload(raw, 32*(cz % 32)+cx % 32))[1])
            y = int(g[z-z0, x-x0])+1+64
            bb = cache[(cx, cz)][y//16, ((y % 16)//4)*16+((z % 16)//4)*4+(x % 16)//4]
            bio[z-z0, x-x0] = BIO.names[bb].replace('minecraft:', '')
    cold = np.isin(bio, list(COLD))
    # ---------------- 잠금
    def crop6(a): return a[z0:z1, x0-2048:x1-2048]
    path = (nm[top] == 'dirt_path') | crop6(KF['ROUTES'])
    R31 = crop6(KF['R31'])
    ice3 = np.isin(nm[V], ['ice', 'packed_ice', 'blue_ice'])
    ice2 = ice3.any(0)
    lab, n = nd.label(ice2, structure=np.ones((3, 3)))
    big = np.zeros_like(ice2); small = np.zeros_like(ice2)
    for i in range(1, n+1):
        m = lab == i
        ys = np.nonzero(ice3[:, m].any(1))[0]
        (big if (m.sum() >= 5 or ys.max()-ys.min() >= 2) else small)[m] = True
    def dil(m, r): return nd.distance_transform_edt(~m) <= r if m.any() else m.copy()
    art = (P['art'][V] & ~(nm[V] == 'dirt_path')).any(0)
    tree = (P['log'][V] | P['leaf'][V]).any(0)
    wat = P['water'][V].any(0)
    HARD = R31 | dil(big, 12) | dil(small, 1) | dil(art, 3) | dil(tree, 2) | dil(wat, 3)
    HARD[:2] = HARD[-2:] = True; HARD[:, :2] = HARD[:, -2:] = True
    FIX = HARD | path                          # 높이 그대로
    # ---------------- 1) 중심선
    Ts = nd.gaussian_filter(g.astype(float), 2.0)
    dF = nd.distance_transform_edt(~HARD)
    dP = nd.distance_transform_edt(~path)
    sx, sz = C['start'][0]-x0, C['start'][1]-z0; gx, gz = C['goal'][0]-x0, C['goal'][1]-z0
    D8 = [(1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0), (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414)]
    def okc(z, x):
        if not (0 <= z < b.nz and 0 <= x < b.nx): return False
        near_start = math.hypot(x-sx, z-sz) <= 6
        return dF[z, x] >= C.get('dF', 5) and (dP[z, x] >= C.get('dP', 4) or near_start)
    dist = {(sz, sx): 0.0}; prev = {}; pq = [(0.0, 0.0, (sz, sx))]; found = None; nn = 0
    while pq:
        f, d, k = heapq.heappop(pq)
        if d > dist.get(k, 1e18): continue
        nn += 1
        z, x = k
        if math.hypot(x-gx, z-gz) <= 2.5: found = k; break
        for dx, dz, c in D8:
            z2, x2 = z+dz, x+dx
            if not okc(z2, x2): continue
            gr = (Ts[z2, x2]-Ts[z, x])/c
            if gr > 0.5 or gr < -0.15: continue
            cost = c*(1+(3.0*max(0, gr-0.33))**2+0.4*max(0, -gr)*5+(0.6/max(dP[z2, x2], 1.0) if 'dP' in C else 0))
            nd_ = d+cost
            if nd_ < dist.get((z2, x2), 1e18):
                dist[(z2, x2)] = nd_; prev[(z2, x2)] = k
                heapq.heappush(pq, (nd_+math.hypot(x2-gx, z2-gz)*0.9, nd_, (z2, x2)))
    if found is None: raise SystemExit(f'{key}: 오르는 선 없음({nn} 상태)')
    pts = [found]
    while pts[-1] in prev: pts.append(prev[pts[-1]])
    pts = np.array(pts[::-1], float)          # (z, x)
    # 매끈하게(끝점 고정), 촘촘하게
    Pz = pts[:, 0].copy(); Px = pts[:, 1].copy()
    for _ in range(3):
        for arr in (Pz, Px):
            a = arr.copy(); arr[2:-2] = (a[:-4]+a[1:-3]+a[2:-2]+a[3:-1]+a[4:])/5
    seg = np.hypot(np.diff(Px), np.diff(Pz)); s = np.r_[0, np.cumsum(seg)]
    SA = np.arange(0, s[-1], 0.25)
    Qx = np.interp(SA, s, Px); Qz = np.interp(SA, s, Pz)
    L = float(SA[-1])
    Tl = nd.map_coordinates(nd.gaussian_filter(g.astype(float), 1.5), [Qz, Qx], order=1)
    # ---------------- 2) 턱 높이표(단조 맞춤 → 1칸 계단, 디딤 2–5)
    Tm = 0.5*(np.maximum.accumulate(Tl)+np.minimum.accumulate(Tl[::-1])[::-1])
    h_start = int(g[int(round(Qz[0])), int(round(Qx[0]))])
    nzs = noise2(SA, [0.0], 6, C['seed'])[0]/0.5
    prof = np.zeros_like(SA); h = h_start; last = 0.0; risers = []
    rng = np.random.default_rng(C['seed'])
    thr = rng.uniform(0.2, 0.7); mint = rng.uniform(2.0, 3.0)
    for i, si in enumerate(SA):
        tread = si-last
        need = Tm[i]-h
        if tread >= 5.0 or (tread >= mint and need >= thr) or (tread >= 2.0 and need >= 1.6):
            h += 1; last = si; risers.append(round(float(si), 2))
            thr = rng.uniform(0.2, 0.75)+0.15*nzs[i]; mint = float(np.clip(2.0+1.2*rng.random()+0.6*nzs[i], 2.0, 4.0))
        prof[i] = h
    treads = np.diff([0.0]+risers)
    # ---------------- 3) 띠와 풀림
    zz, xx = np.mgrid[0:b.nz, 0:b.nx]
    from scipy.spatial import cKDTree
    tr = cKDTree(np.c_[Qz, Qx])
    dd, ii = tr.query(np.c_[zz.ravel(), xx.ravel()])
    dd = dd.reshape(zz.shape); ii = ii.reshape(zz.shape)
    tx = np.gradient(Qx); tz = np.gradient(Qz); tn = np.hypot(tx, tz)+1e-9; tx /= tn; tz /= tn
    side = np.sign((xx-Qx[ii])*(-tz[ii])*-1+(zz-Qz[ii])*tx[ii]*-1+1e-9)
    n9 = noise2(np.arange(x0, x1, dtype=float), np.arange(z0, z1, dtype=float), 9, C['seed']+1)/0.5
    n4 = noise2(np.arange(x0, x1, dtype=float), np.arange(z0, z1, dtype=float), 4, C['seed']+2)/0.5
    n13 = noise2(np.arange(x0, x1, dtype=float), np.arange(z0, z1, dtype=float), 13, C['seed']+3)/0.5
    s_t = SA[ii]+1.3*n9+0.5*n4+0.18*dd*side*n13            # 굽은 턱 줄(옆으로 갈수록 기울어짐 → 등고선 띠가 아님)
    s_t = np.clip(s_t, 0, L)
    Hb = np.interp(s_t, SA, prof)
    Hb = np.floor(Hb+1e-6)
    Wb = 2.5+2.5*ss(0.5+0.5*noise2(SA, [0.0], 18, C['seed']+4)[0]/0.5)     # 반폭 2.5–5
    Bl = 5.0+4.0*ss(0.5+0.5*noise2(SA, [0.0], 23, C['seed']+5)[0]/0.5)
    wb = Wb[ii]; bl = Bl[ii]
    endfade = ss(np.minimum(SA[ii], L-SA[ii])/3.0+0.0)      # 양 끝 3칸은 둘레와 이음
    endcap = (SA[ii] <= 0.01) | (SA[ii] >= L-0.01)
    core = (dd <= wb) & ~endcap
    w = np.where(dd <= wb, 1.0, ss(1-(dd-wb)/bl))
    w = np.where(endcap & (dd > 1.5), w*0.0, w)
    new = np.round(g+(Hb-g)*w).astype(np.int32)
    new[FIX] = g[FIX]
    # 길 옆 칸 맞춤(길 높이 ±1), 잠금 옆 이음: 고정 칸에서 바깥으로 1칸씩 차이를 1로 묶음(바뀐 칸만)
    chg = (new != g) | core
    for it_ in range(12):
        hi = nd.maximum_filter(np.where(FIX, g, -999), size=3); lo = -nd.maximum_filter(np.where(FIX, -g, -999), size=3)
        adjF = nd.binary_dilation(FIX) & ~FIX
        new2 = np.where(adjF & chg, np.clip(new, lo-1, np.where(hi > -999, hi+1, 9999)), new)
        if (new2 == new).all(): break
        new = new2
    # 띠 안 단 높이 ≤ 1: 띠 칸끼리 2칸↑ 단이 있으면 높은 쪽을 낮춤/낮은 쪽을 올림(번갈아, 고정 칸 제외)
    band = (dd <= wb+1) & ~FIX & ~endcap
    for it_ in range(40):
        mx = nd.maximum_filter(new, footprint=np.array([[0, 1, 0], [1, 0, 1], [0, 1, 0]]))
        bad = band & (mx-new >= 2)
        if not bad.any(): break
        new = np.where(bad, mx-1, new)
    lim = 9
    new = np.clip(new, g-lim, g+lim)
    new[FIX] = g[FIX]
    # 03-1 정상 Y238 유지: 236 초과 새 칸 없음
    new = np.where((new > 236) & (new > g), np.maximum(g, 236), new)
    MOD = new != g
    # ---------------- 4) 열 다시 쌓기
    M = np.full(V.shape, S('stone'), np.int32)
    n1 = noise3(b.X, b.Y, b.Z, 9, C['seed']+7, sy=7); n2 = noise3(b.X, b.Y, b.Z, 4, C['seed']+8)
    M[n1 > 0.42] = S('andesite'); M[n1 < -0.48] = S('tuff'); M[(n2 > 0.7) & (np.abs(n1) < 0.3)] = S('cobblestone')
    SNOWB = S('snow_block'); SNOWL = S('snow', layers='1'); STONE = S('stone'); AND = S('andesite')
    lo4 = np.min(np.stack([np.roll(new, sh, ax) for sh, ax in ((1, 0), (-1, 0), (1, 1), (-1, 1))]), 0)
    riser = MOD & ((new-lo4) == 1)
    nrs = noise2(np.arange(x0, x1, dtype=float), np.arange(z0, z1, dtype=float), 3, C['seed']+9)/0.5
    st = dict(올린열=0, 내린열=0, 옮긴층칸=0, 메운바위칸=0, 걷은칸=0, 턱앞돌=0, 눈층=0, 따뜻한바이옴_눈바꿈=0)
    for z, x in zip(*np.nonzero(MOD)):
        g0_, h1_ = int(g[z, x]), int(new[z, x])
        col = V[:, z, x].copy(); ncol = col.copy()
        k0 = g0_-y0; k1 = h1_-y0
        layers = [col[k0-j] for j in range(4)]          # 맨 위부터 4층
        cover = col[k0+1] if k0+1 < b.ny else AIR
        coverok = P['plant'][cover] and not P['log'][cover] and not P['leaf'][cover]
        # 위 비우기(원래 지면 위 덮개 포함)
        for k in range(min(k0, k1)+1, b.ny):
            if k > max(k0, k1)+2 and not P['plant'][ncol[k]] and not (k <= k0+1): break
            ncol[k] = AIR
        if k1 > k0:
            st['올린열'] += 1
            for k in range(k0+1, k1-3): ncol[k] = M[k, z, x]; st['메운바위칸'] += 1
        else:
            st['내린열'] += 1; st['걷은칸'] += k0-k1
        for j in range(4):
            if k1-j > 0: ncol[k1-j] = layers[j]; st['옮긴층칸'] += 1
        if k1 > k0:
            for k in range(k0+1, k1-3): ncol[k] = M[k, z, x]
        topb = ncol[k1]
        if riser[z, x] and nrs[z, x] > 0.15 and REG.names[topb] in ('snow_block', 'stone', 'andesite', 'gravel', 'cobblestone', 'tuff'):
            ncol[k1] = AND if nrs[z, x] > 0.55 else STONE; st['턱앞돌'] += 1
        if not cold[z, x]:
            if REG.names[ncol[k1]] == 'snow_block': ncol[k1] = STONE; st['따뜻한바이옴_눈바꿈'] += 1
            if coverok and REG.names[cover] != 'snow': ncol[k1+1] = cover
        else:
            if REG.names[cover] == 'snow' or REG.names[ncol[k1]] in ('snow_block', 'stone', 'andesite') or riser[z, x]:
                ncol[k1+1] = SNOWL if REG.names[cover] != 'snow' else cover; st['눈층'] += 1
            elif coverok: ncol[k1+1] = cover
        V[:, z, x] = ncol
    # ---------------- 검사(설계)
    def steps_on_line(hh):
        hl = hh[np.clip(np.round(Qz).astype(int), 0, b.nz-1), np.clip(np.round(Qx).astype(int), 0, b.nx-1)]
        # 중심선 칸 순서(중복 칸 제거)
        cells = []
        for zq, xq in zip(np.round(Qz).astype(int), np.round(Qx).astype(int)):
            if not cells or cells[-1] != (zq, xq): cells.append((zq, xq))
        dh = [int(hh[c2]-hh[c1]) for c1, c2 in zip(cells[:-1], cells[1:])]
        u, c = np.unique(dh, return_counts=True)
        return {int(a): int(b_) for a, b_ in zip(u, c)}, cells
    def walk2d(hh, allow):
        sz0, sx0 = int(round(Qz[0])), int(round(Qx[0])); gz0, gx0 = int(round(Qz[-1])), int(round(Qx[-1]))
        seen = np.zeros(hh.shape, bool); q = [(sz0, sx0)]; seen[sz0, sx0] = True
        while q:
            z, x = q.pop()
            for dx, dz, c in D8:
                z2, x2 = z+dz, x+dx
                if 0 <= z2 < b.nz and 0 <= x2 < b.nx and allow[z2, x2] and not seen[z2, x2]:
                    d_ = hh[z2, x2]-hh[z, x]
                    if d_ <= 1 and d_ >= -3:
                        if c > 1.1 and not (allow[z, x2] and allow[z2, x] and hh[z, x2]-hh[z, x] <= 1 and hh[z2, x]-hh[z, x] <= 1): continue
                        seen[z2, x2] = True; q.append((z2, x2))
        near = np.hypot(zz-gz0, xx-gx0) <= 2.5
        return bool((seen & near).any())
    allow = (dd <= wb) | (np.hypot(zz-Qz[-1], xx-Qx[-1]) <= 3) | (np.hypot(zz-Qz[0], xx-Qx[0]) <= 3)
    sb, cells = steps_on_line(g); sa, _ = steps_on_line(new)
    # 띠 안 단 높이 분포(띠 칸 4이웃)
    def band_steps(hh, m):
        out = {}
        for sh, ax in ((1, 0), (1, 1)):
            d_ = np.abs(hh-np.roll(hh, sh, ax)); mm = m & np.roll(m, sh, ax)
            for a, c in zip(*np.unique(np.clip(d_[mm], 0, 6), return_counts=True)): out[int(a)] = out.get(int(a), 0)+int(c)
        return out
    coreb = (dd <= wb) & ~endcap & ~FIX
    R = dict(이름=C['이름'], 상자=C['box'], 시작=[int(Qx[0])+x0, h_start, int(Qz[0])+z0], 끝=[int(Qx[-1])+x0, int(new[int(round(Qz[-1])), int(round(Qx[-1]))]), int(Qz[-1])+z0],
             중심선길이=round(L, 1), 오름=int(prof[-1]-prof[0]), 평균경사=f'1:{L/max(prof[-1]-prof[0], 1):.2f}', A별상태=nn,
             턱수=len(risers), 디딤분포={int(k): int(v) for k, v in zip(*np.unique(np.clip(np.round(treads), 0, 9), return_counts=True))},
             디딤_최소최대=[round(float(treads.min()), 1), round(float(treads.max()), 1)] if len(treads) else None,
             중심선_단분포_전=sb, 중심선_단분포_후=sa, 띠안_단분포_전=band_steps(g, coreb), 띠안_단분포_후=band_steps(new, coreb),
             걷기_아래에서위_전=walk2d(g, allow), 걷기_아래에서위_후=walk2d(new, allow),
             바뀐열=int(MOD.sum()), 높이변화={int(a): int(c) for a, c in zip(*np.unique(new[MOD]-g[MOD], return_counts=True))}, 고정칸바뀜=int((MOD & FIX).sum()),
             바뀐열_최고=int(new[MOD].max()) if MOD.any() else None, 바뀐열_바이옴={k_: int(v) for k_, v in zip(*np.unique(bio[MOD].astype(str), return_counts=True))},
             잠금칸=dict(길=int(path.sum()), R31=int(R31.sum()), 얼음큰덩어리=int(big.sum()), 낱개얼음=int(small.sum()), 나무=int(tree.sum()), 인공=int(art.sum())),
             쌓기=st, 중심선=[[round(float(x)+x0, 1), round(float(z)+z0, 1), int(p)] for x, z, p in zip(Qx[::8], Qz[::8], prof[::8])])
    log(key, {k_: v for k_, v in R.items() if k_ not in ('중심선',)})
    OUT[key] = R
    np.savez_compressed(ED/f'06-7_설산_설계_{key}.npz', 창=np.array(C['box']), g=g, new=new, MOD=MOD, FIX=FIX, core=coreb, dd=dd, wb=wb, Qx=Qx+x0, Qz=Qz+z0, prof=prof, bio=bio.astype(str), allow=allow)
    e, old = b.edits()
    EDITS.append((e, old))
e = np.concatenate([a for a, _ in EDITS]); old = np.concatenate([o for _, o in EDITS])
np.savez_compressed(ED/'06-7_편집_설산.npz', e=e, old=old, tag=np.full(len(e), 15, np.uint8), keys=np.array(REG.keys, dtype=object), box=np.array([0, 0, 0, 0, 0, 0]))
OUT['편집칸'] = int(len(e))
(QA/'06-7_설산_설계.json').write_text(json.dumps(OUT, ensure_ascii=False, indent=1, default=str), encoding='utf8')
log('끝', len(e))
