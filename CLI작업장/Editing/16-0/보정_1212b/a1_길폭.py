"""16-0 보정: 엘프 고리 길의 한 칸 폭 구간 넓히기(사본만 읽음, 세계 쓰기 0).
한 칸 폭 구간 둘레 칸을 가장 가까운 길 칸의 높이(반블록 포함)로 맞춰 깐다. 깎기 2·메우기 1까지."""
import sys; from pathlib import Path
E0 = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(E0/'검토_1212')); sys.path.insert(0, str(E0/'마을길'))
from walk import *
from scipy import ndimage as nd
import route_lib as R
OUT = Path(__file__).resolve().parent
X0, Z0, X1, Z1 = 688, 2544, 1311, 3151; V, o = box(SNAP, X0, Z0, X1, Z1); V = V.copy(); V0 = V.copy()
d = np.load(E0/'검토_1212/e2.npz'); H, RN, KE = d['H'], d['RN'], d['KE']; A = (RN | KE) & ~np.isnan(H)
b = np.load(E0/'엘프2/b1_판독.npz'); bx, bz = [int(v) for v in b['origin']]
def crop(M, fill=False):
    O = np.full(RN.shape, fill); zz, xx = np.indices(RN.shape); zz = zz+Z0-bz; xx = xx+X0-bx; k = (zz >= 0) & (zz < M.shape[0]) & (xx >= 0) & (xx < M.shape[1]); O[k] = M[zz[k], xx[k]]; return O
FOR = crop(b['ART'] | b['TRK'] | b['WAT'], True) | A; FOR[2791-Z0:2855-Z0, max(0, 1271-X0):1351-X0] = True
def thin(A, RN):
    o2 = np.zeros_like(A); s = A[:-1,:-1] & A[1:,:-1] & A[:-1,1:] & A[1:,1:]
    for p, q in ((0,0),(1,0),(0,1),(1,1)): o2[p:p+s.shape[0], q:q+s.shape[1]] |= s
    return RN & ~o2
def segs(A, RN, mn=3):
    t = thin(A, RN); l, n = nd.label(t, np.ones((3,3))); M = np.zeros_like(A); out = []
    for k in range(1, n+1):
        c = np.argwhere(l == k)
        if len(c) < mn: continue
        z0, x0 = np.maximum(c.min(0)-4, 0); z1, x1 = c.max(0)+5; w = A[z0:z1, x0:x1]; q = l[z0:z1, x0:x1] == k
        if nd.label(w & ~q, np.ones((3,3)))[1] > nd.label(w, np.ones((3,3)))[1]: M[l == k] = True; m = c[len(c)//2]; out.append([len(c), int(m[1]+X0), float(H2[tuple(m)]), int(m[0]+Z0)])
    return M, sorted(out, reverse=True)
H2 = H.copy(); M, o0 = segs(A, RN); print('전 한 칸 구간', len(o0), '합', sum(q[0] for q in o0))
names = np.array(N); soil = {'grass_block','dirt','coarse_dirt','podzol','rooted_dirt','moss_block','mud','stone','andesite','gravel','tuff','mossy_cobblestone','cobblestone'}
def soft(i): n = N[i]; return n in ('air','cave_air') or n in PLANT or n.endswith(('_leaves','_tulip','_sapling','carpet')) or n in ('snow','azalea','flowering_azalea')
def ground(z, x):
    for y in range(135, 55, -1):
        n = N[V0[y+64, z, x]]
        if soft(V0[y+64, z, x]): continue
        return y, n
MC, CO, MSL = ps('minecraft:mossy_cobblestone'), ps('minecraft:cobblestone'), ps('minecraft:mossy_cobblestone_slab[type=bottom,waterlogged=false]'); AIR, DIRT = ps('minecraft:air'), ps('minecraft:dirt')
nz = 0.55*R.noise(A.shape, 3, 4401)+0.25*R.noise(A.shape, 1.2, 4402); mz = R.noise(A.shape, 4, 4403); why = collections.Counter(); NEW = np.zeros_like(A)
def lay(z, x, h):
    """h = 서는 높이(블록 윗면, .5 는 반블록). 되면 True"""
    g = ground(z, x)
    if g is None or g[1] not in soil: why['흙·돌이 아님'] += 1; return False
    g = g[0]; f = int(np.floor(h))-1; half = h % 1 > 0
    if f-g > 1: why['메우기 2↑'] += 1; return False
    if g-f > 2: why['깎기 3↑'] += 1; return False
    top = max(f+3+half, g+1)
    if not all(soft(V0[y+64, z, x]) for y in range(g+1, top+1)): why['머리 위 막힘'] += 1; return False
    if f > g: V[g+64, z, x] = DIRT
    V[f+64, z, x] = CO if mz[z, x] > 1.3 else MC
    for y in range(f+1, top+1): V[y+64, z, x] = AIR
    n = N[V0[top+65, z, x]]; p = io.REG.props[V0[top+65, z, x]]
    if p.get('half') == 'upper' and n in PLANT: V[top+65, z, x] = AIR
    if half: V[f+65, z, x] = MSL
    H2[z, x] = h; NEW[z, x] = True; return True
tried = np.zeros_like(A)
for it in range(4):
    Anow = A | NEW; M, o_ = segs(Anow, RN | NEW, 3 if it == 0 else 2)
    if not M.any(): break
    dist, (iz, ix) = nd.distance_transform_edt(~M, return_indices=True); far = 1.45+nz+0.25*it
    c = np.argwhere((dist > 0) & (dist <= np.maximum(far, 1.0)) & ~FOR & ~NEW & ~tried)
    for z, x in c[np.argsort(dist[c[:, 0], c[:, 1]], kind='stable')]:
        tried[z, x] = True; h = H2[iz[z, x], ix[z, x]]
        nb = [H2[z+a, x+b_] for a, b_ in ((1,0),(-1,0),(0,1),(0,-1)) if (A | NEW)[z+a, x+b_]]
        if nb and max(abs(h-v) for v in nb) > 1: h = float(np.median(nb))
        if nb and max(abs(h-v) for v in nb) > 1: why['이웃과 턱'] += 1; continue
        lay(z, x, h)
A2 = A | NEW; _, o1 = segs(A2, RN | NEW); print('후 한 칸 구간', len(o1), '합', sum(q[0] for q in o1), o1)
# 길에 안 붙은 새 칸 걷기
l, n = nd.label(A2); k = np.unique(l[A]); lone = NEW & ~np.isin(l, k)
for z, x in np.argwhere(lone): V[:, z, x] = V0[:, z, x]; NEW[z, x] = False
A2 = A | NEW
# 검사
step = 0
for a, b_ in ((1,0),(0,1)):
    q = A2 & np.roll(A2, (-a,-b_), (0,1)) & (NEW | np.roll(NEW, (-a,-b_), (0,1))); step += int((np.abs(H2-np.roll(H2, (-a,-b_), (0,1)))[q] > 1.01).sum())
W = Walk(kinds(V[119:199])); cant = [(int(x+X0), float(H2[z, x]), int(z+Z0)) for z, x in np.argwhere(NEW) if W.id[int(np.ceil(H2[z, x]))-1+64-119, z, x] < 0]
D = V != V0; ys, zs, xs = np.nonzero(D); cl = [dict(x=int(x+X0), y=int(y-64), z=int(z+Z0), 전=io.REG.keys[V0[y, z, x]], 후=io.REG.keys[V[y, z, x]]) for y, z, x in zip(ys, zs, xs)]
edge = collections.Counter()     # 길 옆 드러난 턱
for z, x in np.argwhere(NEW):
    for a, b_ in ((1,0),(-1,0),(0,1),(0,-1)):
        if not A2[z+a, x+b_] and ground(z+a, x+b_): edge[int(ground(z+a, x+b_)[0]+1-np.floor(H2[z, x]))] += 1
# 받침 잃은 풀: 바뀐 칸 바로 위
flo = sum(1 for y, z, x in zip(ys, zs, xs) if V[y, z, x] == AIR and N[V[y+1, z, x]] in PLANT and N[V[y+1, z, x]] not in ('vine','glow_lichen'))
st = dict(새길열=int(NEW.sum()), 칸=len(cl), 막힌까닭=dict(why), 한칸구간_전=[len(o0), sum(q[0] for q in o0)], 한칸구간_후=o1, 폭1칸_전=int(thin(A, RN).sum()), 폭1칸_후=int(thin(A2, RN | NEW).sum()), 한칸넘는턱=step, 설수없는칸=cant, 길옆땅높이차=dict(sorted(edge.items())), 받침잃은풀=flo, 걷은잎=int(sum('leaves' in c['전'] for c in cl)), 원목건드림=sum('_log' in c['전'] for c in cl), 리전=sorted({f"r.{c['x']>>9}.{c['z']>>9}.mca" for c in cl}))
json.dump(dict(수치=st, 칸=cl), open(OUT/'길폭_칸.json', 'w', encoding='utf8'), ensure_ascii=False); np.savez_compressed(OUT/'길폭_2d.npz', A=A, NEW=NEW, H2=H2, origin=[X0, Z0]); print(json.dumps(st, ensure_ascii=False))
