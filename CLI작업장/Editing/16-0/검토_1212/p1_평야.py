from draw import *
from scipy import ndimage as nd
X0, Z0, X1, Z1 = 1552, 2768, 2015, 3231
V, o = box(SNAP, X0, Z0, X1, Z1); assert o == (X0, Z0); cl = cells('평야_합친'); B = V.copy()
for c in cl: B[c['y']+64, c['z']-Z0, c['x']-X0] = ps(c['전'])
KV, KB = kinds(V), kinds(B); R = {}
veg = lut(lambda n: n.endswith(('_leaves', '_log', '_wood', '_fence', 'vine')) or n in PLANT)
def ground(W, KW): s = (KW == 1) & ~veg[W]; return W.shape[0]-1-np.argmax(s[::-1], 0)-64
hb, hv = ground(B, KB), ground(V, KV); dh = hv-hb; D = (V != B).any(0); zz, xx = np.nonzero(D)
R['바뀐 열'] = int(D.sum()); R['바뀐 범위'] = [int(xx.min()+X0), int(xx.max()+X0), int(zz.min()+Z0), int(zz.max()+Z0)]; R['지면 높이 변화 최소·최대'] = [int(dh.min()), int(dh.max())]; R['높이 바뀐 열'] = int((dh != 0).sum())
# 테두리: 바뀐 땅 바로 밖과의 높이 차(전/후)
M = dh != 0; edge = []
for dz, dx in ((1,0),(-1,0),(0,1),(0,-1)):
    n_ = np.roll(M, (-dz,-dx), (0,1)); q = M & ~n_; a = np.abs(hv-np.roll(hv, (-dz,-dx), (0,1)))[q]; edge.append(a)
a = np.concatenate(edge); R['바뀐 땅 테두리 높이 차 분포'] = {int(k): int(v) for k, v in zip(*np.unique(a, return_counts=True))}
# 곧은 선: 높이 같은 등고 경계·바뀐 마스크 경계에서 축 방향 곧은 길이
def runs(E):   # 행마다 이어진 True 길이
    o_ = []
    for k in range(E.shape[0]):
        p = np.diff(np.r_[0, E[k].astype(int), 0]); s, e = np.nonzero(p == 1)[0], np.nonzero(p == -1)[0]; o_ += [(int(e_-s_), k, int(s_)) for s_, e_ in zip(s, e)]
    return sorted(o_, reverse=True)
for nm, Q in (('바뀐 열 마스크', D), ('높이 바뀐 마스크', M)):
    h_ = runs(Q[:-1] != Q[1:]); v_ = runs((Q[:, :-1] != Q[:, 1:]).T); R[nm+' 경계 가장 긴 곧은 변(동서/남북)'] = [[(l, s+X0, k+Z0) for l, k, s in h_[:3]], [(l, k+X0, s+Z0) for l, k, s in v_[:3]]]
# 등고선 곧은 변(새로 생긴 것만: 경계가 전에는 없던 것)
st_v = runs((np.abs(hv[:-1]-hv[1:]) >= 1) & M[:-1]); st_h = runs(((np.abs(hv[:, :-1]-hv[:, 1:]) >= 1) & M[:, :-1]).T); sb = runs(np.abs(hb[:-1]-hb[1:]) >= 1); sb2 = runs((np.abs(hb[:, :-1]-hb[:, 1:]) >= 1).T)
R['단 곧은 길이 상위(뒤, 동서/남북)'] = [[(l, s+X0, k+Z0) for l, k, s in st_v[:5]], [(l, k+X0, s+Z0) for l, k, s in st_h[:5]]]; R['단 곧은 길이 상위(전)'] = [[r_[0] for r_ in sb[:5]], [r_[0] for r_ in sb2[:5]]]
R['곧은 16칸↑ 단 수 전/후'] = [sum(r_[0] >= 16 for r_ in sb+sb2), sum(r_[0] >= 16 for r_ in st_v+st_h)]
# 상자 변 겹침: 바뀐 열이 상자 변(1620..1939, 2844..3163)에 붙은 수
R['상자 변 3칸 안 바뀐 열'] = [int(D[:, 1620-X0:1623-X0].sum()), int(D[:, 1937-X0:1940-X0].sum()), int(D[2844-Z0:2847-Z0].sum()), int(D[3161-Z0:3164-Z0].sum())]
# 재질: 맨 위 블록 전/후, 상자 안팎
top_ = lambda W, h: W[h+64, np.arange(h.shape[0])[:, None], np.arange(h.shape[1])[None]]
tb, tv = top_(B, hb), top_(V, hv); R['바뀐 열 윗면 재질'] = dict(collections.Counter(N[i] for i in tv[D]).most_common(12)); R['바뀐 열 윗면 재질(전)'] = dict(collections.Counter(N[i] for i in tb[D]).most_common(8)); ring = nd.binary_dilation(D, iterations=12) & ~D; R['둘레 12칸 윗면'] = dict(collections.Counter(N[i] for i in tv[ring]).most_common(8))
# 윗면 위 식생(풀 덮개)
ab = lambda W, h: np.array([N[i] for i in W[np.minimum(h+65, 383), np.arange(h.shape[0])[:, None], np.arange(h.shape[1])[None]].ravel()]).reshape(h.shape)
av, ab_ = ab(V, hv), ab(B, hb); g = np.isin(av, PLANT); gb = np.isin(ab_, PLANT); gr = lambda t: np.array([n == 'grass_block' for n in N])[t]
R['풀 덮개: 바뀐 땅 뒤/전, 둘레 12칸'] = [round(float(g[M & gr(tv)].mean()), 3), round(float(gb[M & gr(tb)].mean()), 3), round(float(g[ring & gr(tv)].mean()), 3)]
R['풀 종류: 바뀐 땅 / 둘레'] = [dict(collections.Counter(av[M & g]).most_common(6)), dict(collections.Counter(av[ring & g]).most_common(6))]
# 잔디 밑: 바로 밑 블록
bl = V[hv+63, np.arange(hv.shape[0])[:, None], np.arange(hv.shape[1])[None]]; R['잔디 바로 밑 블록(바뀐 땅)'] = dict(collections.Counter(N[i] for i in bl[M & gr(tv)]).most_common(6))
R['드러난 맨 흙 윗면(바뀐 땅, 줄기 밑 뺌)'] = int((M & np.isin(np.array(N)[tv], ['dirt']) & (np.array([1 if n == 'air' else 0 for n in N])[V[hv+65, np.arange(hv.shape[0])[:, None], np.arange(hv.shape[1])[None]]] == 1)).sum())
isg = lut(lambda n: n == 'grass_block'); op = (KV == 1) & ~lut(lambda n: n.endswith('_leaves'))[V]; bur = np.zeros(V.shape, bool); bur[:-1] = isg[V[:-1]] & op[1:] & ~veg[V[1:]]; R['흙·돌에 묻힌 잔디 블록(바뀐 칸 열)'] = int((bur & D[None]).sum()); R['그 가운데 전에도 묻힘'] = 0
b2 = np.zeros(B.shape, bool); ob = (KB == 1) & ~lut(lambda n: n.endswith('_leaves'))[B]; b2[:-1] = isg[B[:-1]] & ob[1:] & ~veg[B[1:]]; R['그 가운데 전에도 묻힘'] = int((b2 & bur & D[None]).sum())
# 뜬·묻힌 풀
pl = lut(lambda n: n in PLANT and n not in ('vine', 'glow_lichen', 'seagrass', 'ladder', 'hanging_roots', 'spore_blossom', 'cave_vines', 'cave_vines_plant'))[V]; soil = lut(lambda n: n in ('grass_block', 'dirt', 'coarse_dirt', 'podzol', 'rooted_dirt', 'moss_block', 'mud', 'farmland', 'gravel', 'sand'))
fl = np.zeros(V.shape, bool); fl[1:] = pl[1:] & ~soil[V[:-1]] & ~pl[:-1]; f2 = fl & D[None]; R['흙 없이 뜬 풀·꽃'] = int(f2.sum()); R['뜬 풀 예'] = [[int(x+X0), int(y-64), int(z+Z0), N[V[y,z,x]], N[V[y-1,z,x]]] for y, z, x in np.argwhere(f2)[:12]]; R['뜬 풀 종류'] = dict(collections.Counter((N[V[y,z,x]]+' / 밑 '+N[V[y-1,z,x]]) for y, z, x in np.argwhere(f2)))
half = [p.get('half') for p in io.REG.props]; up_ = np.array([h == 'upper' and N[i] in PLANT for i, h in enumerate(half)]); lo_ = np.array([h == 'lower' and N[i] in PLANT for i, h in enumerate(half)]); q = np.zeros(V.shape, bool); q[1:] = up_[V[1:]] & ~lo_[V[:-1]]; w_ = np.zeros(V.shape, bool); w_[:-1] = lo_[V[:-1]] & ~up_[V[1:]]; R['반쪽 풀꽃'] = [int((q & D[None]).sum()), int((w_ & D[None]).sum())]
# 뜬 땅
low = V[110:180]; sol = KV[110:180] == 1; lab, n = nd.label(sol | (KV[110:180] == 3) | (KV[110:180] == 2), np.ones((3,3,3))); sz = np.bincount(lab.ravel()); conn = np.unique(lab[0]); fl_ = [k for k in range(1, n+1) if k not in conn and (lab == k)[:, D].any()] if n < 400 else None
R['뜬 덩어리'] = None if fl_ is None else [(int(sz[k]),) for k in fl_][:20]; R['덩어리 수'] = n
# 물: 원천 옆·밑 빈칸
wat = KV == 5; src = wat & np.array([io.REG.props[i].get('level', '0') == '0' for i in range(len(N))])[V]; emp = KV == 0; leak = []
for dy, dz, dx in ((-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)): e = np.roll(emp, (-dy,-dz,-dx), (0,1,2)); leak += [tuple(v) for v in np.argwhere(wat & e & D[None])]
R['새 물 칸'] = int((wat & (KB != 5)).sum()); R['흐르는 물 칸'] = int((wat & ~src & D[None]).sum()); R['샐 자리(옆·밑 빈칸)'] = len(set(leak)); w2 = (wat & D[None]).any(0); wt = np.where(w2, 383-np.argmax(wat[::-1], 0)-64, -99); R['물 윗면 Y'] = {int(k): int(v) for k, v in zip(*np.unique(wt[w2], return_counts=True))}; R['물 바닥'] = dict(collections.Counter(N[i] for i in tv[w2]).most_common(5))
wl, wn = nd.label(w2); R['못 덩어리'] = sorted(np.bincount(wl.ravel())[1:].tolist(), reverse=True)[:6]; sh = nd.binary_dilation(w2) & ~w2; R['물가 땅 - 물 높이'] = {int(k): int(v) for k, v in zip(*np.unique((hv-np.max(wt))[sh], return_counts=True))}; depth = (wt-hv)[w2]; R['물 깊이'] = {int(k): int(v) for k, v in zip(*np.unique(depth, return_counts=True))}
c = np.argwhere(w2); ce = c.mean(0); R['못 가운데'] = (ce[::-1]+[X0, Z0]).round().tolist(); bd = np.argwhere(w2 & ~nd.binary_erosion(w2)); rr = np.hypot(*(bd-ce).T); R['못 반지름 sd/평균'] = round(float(rr.std()/rr.mean()), 3)
# 걷기 턱
st = {}
for nm, h, K_ in (('전', hb, M), ('후', hv, M)):
    s = 0; ex = []
    for dz, dx in ((1,0),(0,1)):
        t = np.abs(h-np.roll(h, (-dz,-dx), (0,1))); t[-1] = 0; t[:, -1] = 0; m = (t > 1) & K_ & ~w2; s += int(m.sum()); ex += [(int(x+X0), int(h[z,x]), int(z+Z0), int(t[z,x])) for z, x in np.argwhere(m)]
    st[nm] = [s, ex[:6]]
R['한 칸 넘는 턱(바뀐 땅)'] = st
# 나무
Lf = lut(lambda n: n.endswith('_leaves'))[V]; Wd = lut(lambda n: n.endswith(('_log', '_wood')))[V]; per = np.array([p.get('persistent') == 'true' for p in io.REG.props]); new = V != B
R['새 잎'] = int((Lf & new).sum()); R['새 잎 persistent=false'] = int((Lf & new & ~per[V]).sum()); R['자작'] = int(lut(lambda n: 'birch' in n)[V][:, D].sum()); R['새 원목 종류'] = dict(collections.Counter(N[i] for i in V[Wd & new]))
lt, nt = nd.label((Lf | Wd | lut(lambda n: n.endswith(('_fence', 'vine')))[V]) & new, np.ones((3,3,3))); nat = (KV == 1) & ~Lf & ~Wd; bel = np.zeros(V.shape, bool); bel[1:] = nat[:-1]; okk = np.unique(lt[bel & (lt > 0)]); hasw = np.unique(lt[Wd & (lt > 0)]); s_ = np.bincount(lt.ravel()); bad = [k for k in range(1, nt+1) if k not in okk]; R['새 나무·덤불 덩어리'] = nt; R['땅에 안 닿은 덩어리'] = [(int(s_[k]), [int(v) for v in (np.argwhere(lt == k)[0][[2,0,1]]+[X0,-64,Z0])]) for k in bad[:12]]; R['잎만인 덩어리(덤불)'] = nt-len(hasw)
R['수관 덮개(바뀐 범위)'] = round(float((Lf | Wd).any(0)[D].mean()), 3)
# 같은 모양
j = json.load(open(E16/'평야/나무_합친.json', encoding='utf8')); j = j['나무'] if isinstance(j, dict) and '나무' in j else j; print(type(j), str(j)[:300])
json.dump(R, open(HERE/'p1_결과.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
for k, v in R.items(): print(k, ':', v)
np.savez_compressed(HERE/'p1.npz', hb=hb, hv=hv, D=D, M=M, w2=w2)
