from field import *
from scipy.spatial import cKDTree
k = sys.argv[1]; V, B, X0, Z0 = load(k); d = np.load(HERE/f'c1_{k}.npz'); hb, hv, D, M = [d[q] for q in ('hb','hv','D','M')]; nm = np.array(N); R = {}
j = json.load(open(E16/f'평야/나무_{k}.json', encoding='utf8')); j = j['나무'] if isinstance(j, dict) else j
W = lut(lambda n: n.endswith(('_log','_wood')))[V]; Lf = lut(lambda n: n.endswith('_leaves'))[V]; new = V != B; pl = []
for t in j:
    z, x = t['z']-Z0, t['x']-X0; h = hv[z, x]
    if (W & new)[h+1:h+4, max(z-1,0):z+2, max(x-1,0):x+2].any(): pl.append(t)
R['설계/선 그루'] = [len(j), len(pl)]; P = np.array([(t['x'], t['z']) for t in pl], float); T = np.array([t['t'] for t in pl]); TR_ = np.array([f"{t['t']}/{t['rot']}" for t in pl])
c = collections.Counter(T); R['모양 가짓수·상위'] = [len(c), c.most_common(6)]; R['방향까지 최다'] = collections.Counter(TR_).most_common(4); R['수종'] = dict(collections.Counter(t['fam'] for t in pl))
tr = cKDTree(P); dd, ii = tr.query(P, k=2); R['간격 최소/중앙'] = [round(float(dd[:,1].min()),1), round(float(np.median(dd[:,1])),1)]; R['가장 가까운 이웃이 같은 모양'] = round(float((T[ii[:,1]]==T).mean()),3); R['20칸 안 같은 모양'] = round(float(np.mean([any(T[q]==T[a] for q in tr.query_ball_point(P[a],20) if q!=a) for a in range(len(P))])),3); R['20칸 안 방향까지 같음'] = round(float(np.mean([any(TR_[q]==TR_[a] for q in tr.query_ball_point(P[a],20) if q!=a) for a in range(len(P))])),3)
v = P[ii[:,1]]-P; an = np.degrees(np.arctan2(v[:,1], v[:,0])) % 180; R['이웃 방향 22.5도 칸(0=동서)'] = np.round(np.bincount(((an+11.25)//22.5).astype(int) % 8, minlength=8)/len(an), 3).tolist()
# 넓은 범위(15~80칸) 쌍 방향 쏠림: 흩어 놓은 것 대비
pr = tr.query_pairs(80, output_type='ndarray'); q = P[pr[:,1]]-P[pr[:,0]]; r = np.hypot(*q.T); a2 = np.degrees(np.arctan2(q[:,1], q[:,0]))[r > 15] % 180; hh = np.bincount(((a2+11.25)//22.5).astype(int) % 8, minlength=8)/len(a2); R['15–80칸 쌍 방향(고르면 0.125)'] = hh.round(3).tolist()
# 줄: 폭 ±2.5, 길이 100 안 나무 수 최다. 견줌 = 나무를 ±8 흔든 20번
def line(P_):
    tr_ = cKDTree(P_); b = (0, None)
    for a in range(len(P_)):
        nb = P_[tr_.query_ball_point(P_[a], 100)]-P_[a]
        for th in np.arange(0, 180, 3):
            u = np.array([np.cos(np.radians(th)), np.sin(np.radians(th))]); s = nb@u; o = np.abs(nb@np.array([-u[1], u[0]])); n = int(((s >= 0) & (o <= 2.5)).sum())
            if n > b[0]: b = (n, (*P_[a].astype(int).tolist(), int(th)))
    return b
rg = np.random.default_rng(0); R['한 줄(폭5 길이100) 최다 나무 / 흔든 것 최다(8번)'] = [line(P), [line(P+rg.uniform(-8,8,P.shape))[0] for _ in range(8)]]
# 수관 덩어리 방향
can = (Lf|W).any(0); l, n = nd.label(nd.binary_closing(can & nd.binary_dilation(D), iterations=3)); o_ = []
for i, s in enumerate(nd.find_objects(l), 1):
    m = l[s] == i
    if m.sum() < 800: continue
    e, w_ = np.linalg.eigh(np.cov(np.argwhere(m).T)); o_.append((int(m.sum()), round(float(np.sqrt(e[1]/e[0])),1), int(np.degrees(np.arctan2(w_[0,1], w_[1,1])) % 180), int(s[1].start+X0), int(s[0].start+Z0), int(m.shape[1]), int(m.shape[0])))
R['숲 무리(칸, 길쭉, 각도, x,z,폭x,폭z)'] = sorted(o_, reverse=True)[:14]; f = [(a, b, c) for a, b, c, *_ in o_ if b >= 1.5]; R['길쭉한 무리 각도'] = sorted(c for _, _, c in f); R['수관 덮개'] = round(float(can[D].mean()), 3)
# 잎·자작·뜸
per = np.array([p.get('persistent') == 'true' for p in io.REG.props]); R['새 잎/사라질 수 있는 새 잎'] = [int((Lf&new).sum()), int((Lf&new&~per[V]).sum())]; R['자작'] = int((lut(lambda n: 'birch' in n)[V] & new).sum())
S = (Lf|W|lut(lambda n: n.endswith(('_fence','vine')))[V]) & new; lt, nt = nd.label(S, np.ones((3,3,3))); so = (kinds(V) == 1) & ~Lf & ~W; be = np.zeros(V.shape, bool); be[1:] = so[:-1]; ok = np.zeros(nt+1, bool); ok[np.unique(lt[be & S])] = True; ok[0] = True; R['새 나무·덤불 덩어리 / 땅에 안 닿음'] = [nt, int((~ok).sum())]
lo = W & new; foot = np.zeros(V.shape, bool); foot[1:] = lo[1:] & ~lo[:-1] & (kinds(V)[:-1] == 0); R['밑동 층에서 밑이 빈 원목(땅 +1칸)'] = int(sum(foot[hv[z,x]+2, z, x] for z, x in np.argwhere(D) if hv[z,x]+2 < NY))
R['바뀐 열 밖으로 나간 새 칸'] = int((new.any(0) & ~D).sum())
# 바닥 덤불·수관이 길·건물 닿음
art = lut(lambda n: n.endswith(('_planks','_stairs','_slab','_bricks','_wall','_door','lantern')) or n in ('dirt_path','cobblestone','bricks')); R['인공 블록 2칸 안 새 나무'] = int((nd.binary_dilation(art[V] & ~new, np.ones((5,5,5))) & S).sum())
json.dump(R, open(HERE/f'c2_{k}_결과.json','w',encoding='utf8'), ensure_ascii=False, indent=1, default=str)
for a, b in R.items(): print(a, ':', b)
