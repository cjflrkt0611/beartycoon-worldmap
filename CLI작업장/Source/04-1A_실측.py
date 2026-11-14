"""04-1A 실측 (읽기 전용). 입력: Editing/04-1A_판독.npz (Source/04-1A_판독.py), 바람 원본 B3/B1 설계 배열.
1) 고원 6개: 정상 Y, 외벽 높이(8방위)
2) 다리 6개 + 진입용 구조물: 인공 블록 덩어리에서 실제 노선·길이·상판 Y
3) 진입로 목록과 지형 변경: 작업장 vs B3(진입로 A/B 포함) vs B1(진입로 공사 전)
4) 보행 시간: 걷기 그래프(한 걸음 오름 ≤1, 내림 ≤3) + 사다리 연결, scipy 최단 경로
출력: QA/04-1A_실측.json, Editing/04-1A_실측.npz(경로·마스크)
실행: python -I Source/04-1A_실측.py
"""
import sys, json, time
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra

WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'; QA = WS/'QA'; ROOT = WS.parent
WIND = ROOT/'바람마을/BearTycoon_B3_Wind/WorldPainter'
OX, OZ, N = 4104, 1054, 1792
WALK, RUN, LADDER = 4.3, 5.6, 2.35
NAMES = {1: 'CENTER(중앙)', 2: 'NW(북서)', 3: 'NE(북동)', 4: 'WEST(서, 고원①)', 5: 'SE(남동, 고원②)', 6: 'SOUTH(남)'}

def L(x, z): return z-OZ, x-OX          # 월드 → [z,x] 로컬
def Wd(z, x): return int(x+OX), int(z+OZ)

def load():
    D = np.load(ED/'04-1A_판독.npz'); nm = json.loads((ED/'04-1A_판독_이름.json').read_text(encoding='utf8'))
    T = np.load(WIND/'terrain_data.npz'); B1 = np.load(WIND/'b1_terrain_data.npz')
    S = json.loads((WIND/'settings.json').read_text(encoding='utf8'))
    return D, nm, T, B1, S

def plateaus(D, T, S):
    g = D['ws_g'].astype(int); r = T['regions']; out = []
    for p in S['plateaus']:
        i = p['id']; m = (r == i) & (g >= 150)
        zz, xx = np.nonzero(m)
        ring = nd.binary_dilation(r == i, iterations=45) & ~nd.binary_dilation(r == i, iterations=6) & (g < 140)
        foot = np.percentile(g[ring], 50) if ring.any() else np.nan
        cz, cx = zz.mean(), xx.mean()
        # 8방위 외벽: 방위별 가장자리 정상 Y 중앙 − 바깥 고리 바닥 중앙
        edge = m & ~nd.binary_erosion(m, iterations=3)
        ez, ex = np.nonzero(edge); rz, rx = np.nonzero(ring)
        sect = {}
        for k, name in enumerate(['N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW']):
            def sel(z, x):
                a = (np.degrees(np.arctan2(x-cx, -(z-cz)))+360) % 360
                return ((a-k*45+22.5) % 360) < 45
            se = sel(ez, ex); sr = sel(rz, rx)
            if se.any() and sr.any():
                sect[name] = int(np.median(g[ez[se], ex[se]])-np.median(g[rz[sr], rx[sr]]))
        out.append(dict(id=i, name=NAMES[i], center=Wd(cz, cx), bbox=[int(xx.min()+OX), int(zz.min()+OZ), int(xx.max()+OX), int(zz.max()+OZ)],
                        summit_median=int(np.median(g[m])), summit_p95=int(np.percentile(g[m], 95)), summit_max=int(g[m].max()),
                        area=int(m.sum()), foot_median=float(foot), wall_median=int(np.median(g[m])-foot), wall_by_dir=sect))
    return out

def art_clusters():
    P = np.load(ED/'04-1A_인공블록.npy').astype(int)
    m = np.zeros((N, N), bool); m[P[:, 2]-OZ, P[:, 0]-OX] = True
    lab, n = nd.label(nd.binary_dilation(m, iterations=4))
    Lb = lab[P[:, 2]-OZ, P[:, 0]-OX]
    cl = []
    for i in range(1, n+1):
        q = P[Lb == i]
        if len(q) < 20: continue
        bc = np.bincount(q[:, 3], minlength=10)
        cl.append(dict(n=len(q), box=[int(q[:, 0].min()), int(q[:, 2].min()), int(q[:, 0].max()), int(q[:, 2].max())], y=[int(q[:, 1].min()), int(q[:, 1].max())],
                       ladder=int(bc[1]), plank=int(bc[2]), fence=int(bc[3]), stonebrick=int(bc[4]), pts=q))
    return cl

def bridge_profiles(D, S, cl):
    """설정 다리 6개 + NW 툰드라 다리: 중심선 상판 Y(작업장 판독 g)."""
    g = D['ws_g'].astype(int); out = []
    for k, b in enumerate(S['bridges'], 1):
        (x0, z0), (x1, z1) = b['start_xz'], b['end_xz']
        x0 += OX; x1 += OX; z0 += OZ; z1 += OZ
        n = int(max(abs(x1-x0), abs(z1-z0)))
        xs = np.linspace(x0, x1, n+1).round().astype(int); zs = np.linspace(z0, z1, n+1).round().astype(int)
        y = g[zs-OZ, xs-OX]
        out.append(dict(id=k, link=f"{NAMES[b['a']].split('(')[0]}–{NAMES[b['b']].split('(')[0]}", axis=b['axis'], start=[int(x0), int(z0)], end=[int(x1), int(z1)],
                        length=n, y_start=int(y[0]), y_min=int(y.min()), y_end=int(y[-1]), y_drop=int(max(y[0], y[-1])-y.min()),
                        walk_s=round(n/WALK, 1), run_s=round(n/RUN, 1)))
    return out

def build_graph(g, fl, ladders, extra_block=None):
    """노드 = 열. 이웃 8방. 오름 ≤1, 내림 ≤3. 물은 느리게(2 b/s). 비용 = 초."""
    H, W = g.shape
    idx = np.arange(H*W).reshape(H, W)
    rows, cols, data = [], [], []
    water = fl > g
    for dz, dx in ((0, 1), (1, 0), (1, 1), (1, -1), (0, -1), (-1, 0), (-1, -1), (-1, 1)):
        zs = slice(max(0, -dz), H-max(0, dz)); xs = slice(max(0, -dx), W-max(0, dx))
        zt = slice(max(0, dz), H+min(0, dz)); xt = slice(max(0, dx), W+min(0, dx))
        a = g[zs, xs]; b = g[zt, xt]
        dh = b-a
        ok = (dh <= 1) & (dh >= -3)
        if extra_block is not None: ok &= ~extra_block[zt, xt] & ~extra_block[zs, xs]
        dist = np.hypot(dz, dx)
        sp = np.where(water[zs, xs] | water[zt, xt], 2.0, WALK)
        c = dist/sp
        rows.append(idx[zs, xs][ok]); cols.append(idx[zt, xt][ok]); data.append(c[ok])
    for (a, b, c) in ladders:
        rows += [np.array([a]), np.array([b])]; cols += [np.array([b]), np.array([a])]; data += [np.array([c]), np.array([c])]
    r = np.concatenate(rows); c = np.concatenate(cols); d = np.concatenate(data)
    return csr_matrix((d, (r, c)), shape=(H*W, H*W))

def ladder_links(D, cl):
    g = D['ws_g'].astype(int); out = []; info = []
    for c in cl:
        if c['ladder'] < 50: continue
        q = c['pts']; lq = q[q[:, 3] == 1]
        lo, hi = lq[:, 1].min(), lq[:, 1].max()
        bot = lq[lq[:, 1] == lo][0]; top = lq[lq[:, 1] == hi][0]
        # 바닥: 사다리 밑 둘레에서 g ≈ lo-1, 꼭대기: 둘레 6칸에서 g ≥ hi-1 인 가장 가까운 칸
        def near(pt, cond):
            x, y, z = pt[0], pt[1], pt[2]
            best = None
            for r in range(1, 9):
                for dz in range(-r, r+1):
                    for dx in range(-r, r+1):
                        zz, xx = z-OZ+dz, x-OX+dx
                        nb = g[zz-1:zz+2, xx-1:xx+2]
                        flat = (np.abs(nb-g[zz, xx]) <= 1).sum() >= 6   # 휴식참 아래 같은 고립 칸 제외
                        if cond(g[zz, xx]) and flat and (best is None or dx*dx+dz*dz < best[0]): best = (dx*dx+dz*dz, zz, xx)
                if best: return best[1], best[2]
        b = near(bot, lambda v: abs(v-(lo-1)) <= 1); t = near(top, lambda v: v >= hi-1 and v <= hi+2)
        rest = c['plank']//15
        secs = (hi-lo+1)/LADDER + rest*1.2
        out.append((b[0]*N+b[1], t[0]*N+t[1], secs))
        info.append(dict(box=c['box'], y=[int(lo), int(hi)], climb=int(hi-lo+1), rest_platforms=int(rest), base=Wd(*b), top=Wd(*t), climb_s=round(secs, 1)))
    return out, info

def path_of(pred, src_i, dst):
    p = []; v = dst
    while v != -9999 and v >= 0:
        p.append(v)
        if v == src_i: break
        v = pred[v]
    return p[::-1]

def main():
    t0 = time.time()
    D, nm, T, B1, S = load()
    res = {}
    res['plateaus'] = plateaus(D, T, S)
    cl = art_clusters()
    res['bridges'] = bridge_profiles(D, S, cl)
    lad, linfo = ladder_links(D, cl)
    res['ladders'] = linfo
    res['art_clusters'] = [{k: v for k, v in c.items() if k != 'pts'} for c in cl]
    g = D['ws_g'].astype(int); fl = D['ws_fl'].astype(int)
    # 다리 상판 끊김: B3 상판(가문비)이 있는데 작업장에서 2칸 넘게 낮은 다리 발자국 칸
    b3g = D['b3_g'].astype(int); nb3 = nm['b3']; spr = np.array(['spruce' in x for x in nb3])
    gap = np.zeros_like(g, bool)
    for b in S['bridges']:
        (x0, z0), (x1, z1) = b['start_xz'], b['end_xz']
        zs, xs = slice(min(z0, z1)-3, max(z0, z1)+4), slice(min(x0, x1)-3, max(x0, x1)+4)
        gap[zs, xs] |= spr[D['b3_gid'][zs, xs]] & (b3g[zs, xs]-g[zs, xs] > 2)
    gl = []
    lab_, n_ = nd.label(gap)
    for i in range(1, n_+1):
        zz, xx = np.nonzero(lab_ == i)
        gl.append(dict(cols=len(zz), box=[int(xx.min()+OX), int(zz.min()+OZ), int(xx.max()+OX), int(zz.max()+OZ)], deck_y_b3=[int(b3g[zz, xx].min()), int(b3g[zz, xx].max())], now_y=[int(g[zz, xx].min()), int(g[zz, xx].max())]))
    res['bridge_deck_gaps'] = gl
    gfix = np.where(gap, b3g, g)
    for variant, gg in (('현재', g), ('상판보수가정', gfix)):
        res['times_'+variant] = times(gg, fl, lad, res, variant)
    (QA/'04-1A_실측.json').write_text(json.dumps(res, ensure_ascii=False, indent=1, default=lambda o: o.tolist() if hasattr(o, 'tolist') else str(o)), encoding='utf8')
    terrain(D, B1, T, res, g)
    print('끝', f'{time.time()-t0:.0f}s')

def times(g, fl, lad, res, variant):
    G = build_graph(g, fl, lad)
    pts = {'R12끝_고원①남서발치': (4337, 2098), 'R10끝_고원②남쪽발치': (5335, 2265), '고원①정상': (4460, 1951), '고원②정상': (5433, 2215),
           '사원': (5039, 1749)}
    for p in res['plateaus']: pts['중심_'+p['name'].split('(')[0]] = tuple(p['center'])
    keys = list(pts); src = [L(*pts[k]) for k in keys]; si = [z*N+x for z, x in src]
    # 시작점이 고립 열이면 가장 가까운 연결 열로
    dist, pred = dijkstra(G, indices=si, return_predecessors=True, limit=3000)
    T_ = {}
    paths = {}
    for a, ka in enumerate(keys):
        for b, kb in enumerate(keys):
            if a >= b: continue
            d = dist[a, si[b]]
            T_[f'{ka} → {kb}'] = None if not np.isfinite(d) else round(float(d), 1)
            if np.isfinite(d):
                pth = path_of(pred[a], si[a], si[b]); zz, xx = np.divmod(np.array(pth), N)
                seg = np.hypot(np.diff(zz), np.diff(xx)).sum()
                paths[f'{ka}|{kb}'] = np.stack([xx+OX, zz+OZ, g[zz, xx]], 1)
                T_[f'{ka} → {kb}'] = dict(walk_s=round(float(d), 1), run_s=round(float(d)*WALK/RUN, 1), horiz_len=int(seg), y_from=int(g[src[a]]), y_to=int(g[src[b]]))
    np.savez_compressed(ED/f'04-1A_경로_{variant}.npz', **{k.replace('|', '__'): v for k, v in paths.items()})
    return T_

def terrain(D, B1, T, res, g):
    # 진입로 지형 변경: 작업장 vs B3 vs B1
    b3 = D['b3_g'].astype(int); b1 = B1['height'].astype(int); r = T['regions']
    near_pl = nd.binary_dilation(r > 0, iterations=60)
    d3 = g-b3; d1 = g-b1
    chg = near_pl & (np.abs(d3) >= 2)
    lab, n = nd.label(nd.binary_closing(chg, iterations=2))
    comps = []
    for i in range(1, n+1):
        m = (lab == i) & chg
        if m.sum() < 150: continue
        zz, xx = np.nonzero(m)
        comps.append(dict(cols=int(m.sum()), box=[int(xx.min()+OX), int(zz.min()+OZ), int(xx.max()+OX), int(zz.max()+OZ)],
                          raised=int((d3[m] > 0).sum()), lowered=int((d3[m] < 0).sum()), d_min=int(d3[m].min()), d_max=int(d3[m].max()),
                          b3_y=[int(b3[m].min()), int(b3[m].max())], ws_y=[int(g[m].min()), int(g[m].max())], vs_b1_same=int((d1[m] == 0).sum())))
    comps.sort(key=lambda c: -c['cols'])
    res['terrain_change_components'] = comps
    res['terrain_change_total'] = dict(near_plateau_cols=int(near_pl.sum()), changed_ge2=int(chg.sum()))
    # B3 자체 진입로 A/B 흔적(B1→B3 변경)과 작업장 상태
    ab = np.abs(b3-b1) >= 2
    res['b3_entrance_cut_cols'] = int((ab & near_pl).sum())
    res['b3_entrance_cut_now_restored_to_b1'] = int((ab & near_pl & (np.abs(d1) <= 1)).sum())
    np.savez_compressed(ED/'04-1A_실측.npz', chg=chg, lab=lab.astype(np.int32), ab=ab)
    (QA/'04-1A_실측.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf8')

if __name__ == '__main__':
    main()
