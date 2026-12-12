from fld import *
from scipy.spatial import cKDTree
ALLR = {}
for k in sys.argv[1]:
    V, B, X0, Z0 = load(k); hb, hv, D, M = geo(k); nm = np.array(N); R = {}; KL = kl()
    j = json.load(open(E16/f'평야/나무3_{k}.json', encoding='utf8')); j = j['나무'] if isinstance(j, dict) else j
    WL = lut(lambda n: n.endswith(('_log','_wood'))); LL = lut(lambda n: n.endswith('_leaves')); EL = lut(lambda n: n.endswith(('_fence','vine')) or n in ('bee_nest','azalea','flowering_azalea','cactus')); W, Lf = WL[V], LL[V]; new = V != B; new &= (W | Lf | EL[V]); WN = W & new; pl = []
    for t in j:
        z, x = t['z']-Z0, t['x']-X0; h = hv[z, x]
        if WN[h+1:h+5, max(z-1,0):z+2, max(x-1,0):x+2].any(): pl.append(t)
    P = np.array([(t['x'], t['z']) for t in pl], float); T = np.array([t['t'] for t in pl]); TR = np.array([f"{t['t']}/{t['rot']}" for t in pl]); c = collections.Counter(T)
    R['설계/선 그루'] = [len(j), len(pl)]; R['모양 수·많은 것'] = [len(c), c.most_common(4)]; R['계열'] = dict(collections.Counter(t['fam'] for t in pl))
    tr = cKDTree(P); dd, ii = tr.query(P, k=2); R['간격 최소/중앙'] = [round(float(dd[:,1].min()),1), round(float(np.median(dd[:,1])),1)]
    nb = [tr.query_ball_point(p, 20) for p in P]; R['20칸 안 같은 모양 / 방향까지'] = [round(float(np.mean([any(A[q] == A[a] for q in nb[a] if q != a) for a in range(len(P))])), 3) for A in (T, TR)]
    rg = np.random.default_rng(0)
    def line(Q):
        t_ = cKDTree(Q); b = (0, None)
        for a in range(len(Q)):
            v = Q[t_.query_ball_point(Q[a], 100)]-Q[a]; th = np.radians(np.arange(0, 360, 4)); s = v@np.array([np.cos(th), np.sin(th)]); o = np.abs(v@np.array([-np.sin(th), np.cos(th)])); n = ((s >= 0) & (o <= 2.5)).sum(0); i = n.argmax()
            if n[i] > b[0]: b = (int(n[i]), (*Q[a].astype(int).tolist(), int(i*4)))
        return b
    R['한 줄 최다 / 흔든 것 최다'] = [line(P), [line(P+rg.uniform(-8,8,P.shape))[0] for _ in range(5)]]
    v = P[ii[:,1]]-P; an = np.degrees(np.arctan2(v[:,1], v[:,0])) % 180; R['이웃 방향 8칸'] = np.round(np.bincount(((an+11.25)//22.5).astype(int) % 8, minlength=8)/len(an), 2).tolist()
    # 수관 덮개와 숲 무리
    can = (W | Lf).any(0); R['수관 덮개(바뀐 열)'] = round(float(can[D].mean()), 3); ga = nd.uniform_filter(can.astype(np.float32), 48); ix = np.unravel_index(np.argmax(np.where(D, ga, 0)), ga.shape); R['48창 가장 빽빽'] = [round(float(ga[ix]), 2), int(ix[1]+X0), int(ix[0]+Z0)]
    # 뜬 밑동: 나무마다 가장 낮은 줄기층이 아니라 '땅 +1 층의 모든 원목' 밑이 땅인가
    nat = (KL == 1) & ~LL; fc = set(); ft = []
    for t in pl:
        z, x = t['z']-Z0, t['x']-X0; h = hv[z, x]; n = g_ = 0
        for a in range(max(z-4,0), min(z+5, V.shape[1])):
            for b in range(max(x-4,0), min(x+5, V.shape[2])):
                if not WN[h+1, a, b]: continue
                y = h; g = 0
                while y > h-6 and not nat[V[y, a, b]]: fc.add((int(b+X0), int(y+Y0), int(a+Z0), int(V[y, a, b]), int(V[h+1, a, b]))); y -= 1; g += 1
                n += g > 0; g_ = max(g_, g)
        if n: ft.append((n, g_, t['t'], t['x'], int(h+Y0+1), t['z']))
    R['뜬 밑동 나무·메울 칸·예'] = [len(ft), len(fc), sorted(ft, reverse=True)[:8]]
    # 밑이 빈 원목 중 땅에서 3칸 안(뿌리) : 땅 높이 기준 다시 한번
    lo = W & new; low = np.zeros(hv.shape, bool); zi, xi = np.indices(hv.shape)
    e2 = lo[np.clip(hv+2,0,NY-1), zi, xi] & ~lo[np.clip(hv+1,0,NY-1), zi, xi] & (KL[V[np.clip(hv+1,0,NY-1), zi, xi]] == 0); side = np.zeros(hv.shape, bool)
    for dz, dx in ((1,0),(-1,0),(0,1),(0,-1)): side |= np.roll(lo[np.clip(hv+2,0,NY-1), zi, xi], (dz,dx), (0,1))
    e3 = lo[np.clip(hv+2,0,NY-1), zi, xi] & ~lo[np.clip(hv+1,0,NY-1), zi, xi]; R['땅 위 한 칸 띄운 원목 열'] = [int((e2 & D).sum()), [(int(x+X0), int(hv[z,x]+Y0+2), int(z+Z0)) for z, x in np.argwhere(e2 & D)[:6]]]
    # 덩어리
    S = new & (W | Lf | EL[V]); lb, n = nd.label(S, np.ones((3,3,3))); so = (KL == 1) & ~WL & ~LL & ~EL; be = np.zeros(S.shape, bool); be[1:] = so[V[:-1]]; ok = np.zeros(n+1, bool); ok[np.unique(lb[S & be])] = True; ok[0] = True; R['새 나무·덤불 덩어리/땅에 안 닿음'] = [n, int((~ok).sum())]; sz = np.bincount(lb.ravel())
    # 6방향 원목에서 잎까지 거리(마인크래프트 잎 규칙은 persistent 면 무관)
    per = np.array([p.get('persistent') == 'true' for p in io.REG.props]); R['새 잎/사라질 잎'] = [int((Lf & new).sum()), int((Lf & new & ~per[V]).sum())]
    R['새 자작'] = int((lut(lambda n: 'birch' in n)[V] & (V != B)).sum()); R['나무 블록'] = dict(collections.Counter(nm[V[new]].tolist()).most_common(14))
    json.dump([dict(x=a, y=b, z=c_, 전=K[d], 후='minecraft:'+N[e]+'[axis=y]') for a, b, c_, d, e in sorted(fc)], open(HERE/f'c2_뜬밑동_{k}.json', 'w', encoding='utf8'), ensure_ascii=False); json.dump(R, open(HERE/f'c2_{k}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str); print('#####', k, NAME[k]); [print(a, ':', str(b)[:900]) for a, b in R.items()]; sys.stdout.flush(); del V, B, W, Lf, new, S, lb, lo
