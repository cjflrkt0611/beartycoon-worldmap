from draw import *
from scipy import ndimage as nd
X0, Z0, X1, Z1 = 928, 784, 1215, 1519; Y0, Y1 = 60, 262; V, o = box(SNAP, X0, Z0, X1, Z1); B = V.copy(); cl = cells('화산동굴2')
for c in cl: B[c['y']+64, c['z']-Z0, c['x']-X0] = ps(c['전'])
A, A0 = V[Y0+64:Y1+64], B[Y0+64:Y1+64]; K1, K0 = kinds(A), kinds(A0); new = A != A0; R = {}
def ix(W, x, y, z):   # 발 높이 y → 자리
    for q in (y-1, y-2, y): 
        i = W.id[q-Y0, z-Z0, x-X0]
        if i >= 0: return int(i)
    return -1
P_ = {'북입구': (1141,149,830), '남입구': (1006,88,1432), '고리 ①전망': (1071,151,1082), '가 계단아래': (1062,151,1064), '가 발판': (1048,179,1089), '나 들머리': (1092,140,1121), '나 바위섬': (1079,133,1111), '다 들머리': (1092,140,1126), '다 결정방': (1098,141,1147), '북방1': (1148,149,867), '북방2': (1103,150,985), '남방1': (994,94,1374), '남방2': (1030,108,1307)}
Wd = {}
for t, K_ in (('전', K0), ('후', K1)):
    W = Walk(K_); G = W.graph(up=1.25, down=1.0); GF = W.graph(up=1.25, down=23.0); ids = {k: ix(W, *v) for k, v in P_.items()}; r = {'자리 설 수 있음': {k: v >= 0 for k, v in ids.items()}}
    s0 = [ids['북입구']]; a = reach(G, s0); r['북입구에서 걸어 닿음'] = {k: bool(v >= 0 and a[v]) for k, v in ids.items()}; r['걸어 닿는 자리 수'] = int(a.sum())
    GT = G.T.tocsr(); bck = reach(GT, s0); r['북입구로 걸어 돌아옴'] = {k: bool(v >= 0 and bck[v]) for k, v in ids.items()}
    f = reach(GF, s0); GFT = GF.T.tocsr(); esc = reach(GFT, [i for i in (ids['북입구'], ids['남입구']) if i >= 0]); trap = f & ~esc; y, z, x = W.pos.T
    sky = np.zeros(W.n, bool); tops = K_.shape[0]-1-np.argmax((K_ != 0)[::-1], 0); sky = y >= tops[z, x]
    tr = trap & ~sky; r['떨어져 닿는 자리'] = int(f.sum()); r['못 나오는 칸(굴 안)'] = int(tr.sum()); r['못 나오는 칸(하늘 트인 밖, 떨어짐 포함)'] = int((trap & sky).sum()); r['예'] = [[int(x[i]+X0), int(y[i]+Y0+1), int(z[i]+Z0)] for i in np.nonzero(tr)[0][:12]]
    up_only = f & ~bck & ~sky; r['떨어지면 걸어서는 북입구로 못 돌아오는 굴 안 칸'] = int(up_only.sum())
    R['걷기_'+t] = r; Wd[t] = (W, a, f, G, ids); print(t, json.dumps(r, ensure_ascii=False), flush=True)
W, a, f, G, ids = Wd['후']
# 최단 걸음 수
def bfs(s, t):
    o_, pr = breadth_first_order(G, s, directed=True, return_predecessors=True); n = 0; i = t
    while i != s and i >= 0: i = pr[i]; n += 1
    return n if i == s else None
R['걸음 수'] = {'북입구→고리①': bfs(ids['북입구'], ids['고리 ①전망']), '남입구→고리①': bfs(ids['남입구'], ids['고리 ①전망']), **{f'고리①→{k}→되돌아': [bfs(ids['고리 ①전망'], ids[k]), bfs(ids[k], ids['고리 ①전망'])] for k in ('가 발판', '나 바위섬', '다 결정방')}}
# 2칸 폭으로도 닿는지: 넓이 1칸 길목 — 서는 자리 중 마그마 위 불가피?
nm = np.array(N); fl = nm[A[tuple(W.pos.T)]]; mg = fl == 'magma_block'; sub = np.nonzero(~mg)[0]; m_ = np.full(W.n, -1); m_[sub] = np.arange(len(sub)); a2 = reach(G[sub][:, sub].tocsr(), [m_[ids['북입구']]]); R['마그마 안 밟고 닿음'] = {k: bool(m_[v] >= 0 and a2[m_[v]]) for k, v in ids.items()}
# 용암
lev = np.array([p.get('level', '0') for p in io.REG.props]); lava = K1 == 4; lv = lev[A]; R['용암 칸 전/후'] = [int((K0 == 4).sum()), int(lava.sum())]; R['용암 level'] = dict(collections.Counter(lv[lava & new]))
emp = (K1 == 0); nearnew = nd.binary_dilation(new, np.ones((3,3,3))); bad = []
for dy, dz, dx in ((-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)):
    e = np.zeros_like(emp); s = [slice(None)]*3; t = [slice(None)]*3
    for i, d_ in enumerate((dy, dz, dx)):
        if d_ == 1: s[i], t[i] = slice(None, -1), slice(1, None)
        if d_ == -1: s[i], t[i] = slice(1, None), slice(None, -1)
    e[tuple(s)] = emp[tuple(t)]; h = lava & e & nearnew
    if dy == 0: # 옆: 원천이거나 떨어지는 용암(밑이 꽉 찼을 때)만 번짐
        below = np.zeros_like(emp); below[1:] = (K1[:-1] == 4); h &= ~(below & (lv != '0'))
    bad += [(int(x+X0), int(y+Y0), int(z+Z0), 'dy%d' % dy, str(lv[y,z,x])) for y, z, x in np.argwhere(h)]
R['용암 번질 자리(바뀐 칸 둘레)'] = len(bad); R['번짐 예'] = bad[:15]; R['물 칸'] = int((K1 == 5).sum()); wn = (K1 == 5) & nd.binary_dilation(lava, iterations=1); R['물·용암 맞닿음'] = int(wn.sum())
# 겉면
T = lambda K_: K_.shape[0]-1-np.argmax(((K_ == 1) | (K_ == 4) | (K_ == 5) | (K_ == 2))[::-1], 0)
VK, BK = kinds(V), kinds(B); tv, tb = T(VK)-64, T(BK)-64; R['겉면 높이 바뀐 열'] = int((tv != tb).sum()); sk = np.zeros(VK.shape, bool); c_ = np.cumsum((BK != 0)[::-1], 0)[::-1]; sk = (c_ == 0); DV = V != B; R['하늘 트인 칸 바뀜'] = int((DV & sk).sum()); ntop = np.zeros(VK.shape, bool); 
newair = DV & (VK == 0); yy, zz, xx = np.nonzero(newair); cov = tb[zz, xx]-(yy-64); R['새 공기 위 덮개 최소(열 겉면까지)'] = int(cov.min()); q = np.argsort(cov)[:5]; R['덮개 얇은 자리'] = [[int(xx[i]+X0), int(yy[i]-64), int(zz[i]+Z0), int(cov[i])] for i in q]
# 옆으로 바깥(비탈)까지 거리: 하늘 빛 칸에서 새 공기까지
out = (np.cumsum((VK != 0)[::-1], 0)[::-1] == 0)[Y0+64:Y1+64]; oldair = (K0 == 0); dd = nd.distance_transform_cdt(~out, metric='chessboard'); na = new & (K1 == 0); vals = dd[na]; R['새 공기–바깥 하늘칸 최소 거리(체스판)'] = int(vals.min()); i = np.argmin(np.where(na, dd, 9999)); u = np.unravel_index(i, dd.shape); R['그 자리'] = [int(u[2]+X0), int(u[0]+Y0), int(u[1]+Z0)]
# 바깥과 새로 통한 곳: 굴 공기 덩어리와 하늘 공기 사이 통로가 입구 말고 생겼나 → 두 공기 사이 접면 칸 전/후
def contact(K_):
    o2 = (np.cumsum((K_ != 0)[::-1], 0)[::-1] == 0); c = (K_ == 0) & ~o2; m = np.zeros(K_.shape, bool)
    for dz, dx in ((1,0),(-1,0),(0,1),(0,-1)): m |= c & np.roll(o2, (dz, dx), (1, 2))
    return m
ca, cb = contact(VK), contact(BK); R['바깥과 맞닿는 굴 칸 전/후·새로'] = [int(cb.sum()), int(ca.sum()), int((ca & ~cb).sum())]
# 뜬 블록·떨어질 블록
sol = (K1 == 1) | (K1 == 2) | (K1 == 3); lab, n = nd.label(sol, np.ones((3,3,3))); sz = np.bincount(lab.ravel()); cand = np.unique(lab[nearnew & sol]); fl_ = [k for k in cand if k and sz[k] < 3000]; R['뜬 덩어리(바뀐 곳 둘레)'] = [(int(sz[k]), [int(v) for v in (np.argwhere(lab == k)[0][[2,0,1]]+[X0,Y0,Z0])]) for k in fl_[:10]]
gv = lut(lambda n: n in ('sand', 'gravel', 'red_sand') or n.endswith('concrete_powder'))[A]; be = np.zeros_like(emp); be[1:] = (K1[:-1] != 1); R['떨어질 블록'] = int((gv & be & nearnew).sum())
am = [i for i, n in enumerate(N) if n == 'amethyst_cluster']; off = {'up': (-1,0,0), 'down': (1,0,0), 'north': (0,1,0), 'south': (0,-1,0), 'east': (0,0,-1), 'west': (0,0,1)}; badc = 0
for y, z, x in np.argwhere(np.isin(A, am)): v = off[io.REG.props[A[y,z,x]]['facing']]; badc += K1[y+v[0], z+v[1], x+v[2]] != 1
R['받침 없는 자수정 송이'] = [int(badc), int(np.isin(A, am).sum())]; R['상자'] = int(lut(lambda n: n == 'chest')[A].sum())
# 빛(근사)
em = np.zeros(len(N), np.int8)
for i, n in enumerate(N): em[i] = 15 if n in ('lava', 'glowstone', 'lantern', 'sea_lantern', 'shroomlight') or n.endswith('froglight') else 3 if n == 'magma_block' else 5 if n == 'amethyst_cluster' else 14 if n == 'torch' else 0
Lt = em[A].copy(); pas = (K1 != 1)
Lt = np.where(out & pas, 15, Lt)
for k in range(15):
    p = np.pad(Lt, 1); m = np.max([p[2:,1:-1,1:-1], p[:-2,1:-1,1:-1], p[1:-1,2:,1:-1], p[1:-1,:-2,1:-1], p[1:-1,1:-1,2:], p[1:-1,1:-1,:-2]], 0)-1; Lt = np.where(pas, np.maximum(Lt, m), Lt)
y, z, x = W.pos.T; feet = Lt[np.minimum(y+1, Lt.shape[0]-1), z, x]; nw = nearnew[y, z, x] & a & (out[y+1, z, x] == 0); R['새 굴 바닥 서는 자리 / 빛0'] = [int(nw.sum()), int((nw & (feet == 0)).sum())]; R['빛0 예'] = [[int(x[i]+X0), int(y[i]+Y0+1), int(z[i]+Z0)] for i in np.nonzero(nw & (feet == 0))[0][:8]]
for k, v in R.items():
    if not k.startswith('걷기'): print(k, ':', v)
json.dump(R, open(HERE/'v1_결과.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str); np.savez_compressed(HERE/'v1.npz', Lt=Lt, na=na)
