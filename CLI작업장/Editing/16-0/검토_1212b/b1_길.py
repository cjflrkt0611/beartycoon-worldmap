from draw import *
from scipy import ndimage as nd
X0, Z0 = 688, 2544; V, o = box(SNAP, X0, Z0, 1311, 3151); B = before('엘프고리길_폭보정', V, o); d = np.load(HERE.parent/'검토_1212/e2.npz'); RN0, KE, H0 = d['RN'], d['KE'], d['H']; c = cells('엘프고리길_폭보정')
road = lut(lambda n: n in ('mossy_cobblestone', 'cobblestone', 'mossy_cobblestone_slab', 'cobblestone_slab')); nw = np.zeros_like(RN0); nw[c[road[c[:, 4]], 2]-Z0, c[road[c[:, 4]], 0]-X0] = True; add = nw & ~RN0 & ~KE; RN = RN0 | nw; A = RN | KE
print('넓힌 열', int(nw.sum()), '새로 길이 된 열', int(add.sum()), '전 블록', collections.Counter((N[a], N[b]) for a, b in c[:, 3:]).most_common(30))
KD = kinds(V)[119:199]; W = Walk(KD); H = np.where(KE | RN0, H0, np.nan); sid = np.full(A.shape, -1); bad = []
mat = lut(lambda n: n in ('mossy_cobblestone', 'cobblestone', 'mossy_cobblestone_slab', 'cobblestone_slab', 'moss_block'))
for z, x in np.argwhere(A):
    y = [q for q in range(0, 45) if W.id[q, z, x] >= 0 and mat[V[q+119, z, x]]]
    if y: sid[z, x] = W.id[y[-1], z, x]; H[z, x] = W.h[sid[z, x]]+55
    else: bad.append((int(x+X0), int(z+Z0)))
print('설 수 없는 길 열', len(bad), bad[:5])
def thin_(A, RN):
    s = A[:-1,:-1] & A[1:,:-1] & A[:-1,1:] & A[1:,1:]; o2 = np.zeros_like(A)
    for a, b in ((0,0),(1,0),(0,1),(1,1)): o2[a:a+s.shape[0], b:b+s.shape[1]] |= s
    t = RN & ~o2; l, n = nd.label(t, np.ones((3,3))); out = []
    for k in range(1, n+1):
        q = np.argwhere(l == k); z0, x0 = np.maximum(q.min(0)-4, 0); z1, x1 = q.max(0)+5; w = A[z0:z1, x0:x1]
        if nd.label(w & ~(l[z0:z1, x0:x1] == k), np.ones((3,3)))[1] > nd.label(w, np.ones((3,3)))[1]: m = q[len(q)//2]; out.append((len(q), int(m[1]+X0), int(np.nan_to_num(H[tuple(m)])), int(m[0]+Z0)))
    return int(t.sum()), sorted(out, reverse=True)
print('전', thin_(RN0 | KE, RN0)); print('후', thin_(A, RN)); l4 = nd.label(A)[1]; print('앞뒤좌우 조각 전/후', nd.label(RN0 | KE)[1], l4, '여덟 방향', nd.label(A, np.ones((3,3)))[1])
pin = [(int(x+X0), int(z+Z0)) for dx in (1,-1) for z, x in np.argwhere(A[:-1, 1:-1]) for x in [x+1] if A[z+1, x+dx] and not A[z, x+dx] and not A[z+1, x] and nd.label(A)[0][z, x] != nd.label(A)[0][z+1, x+dx] and (RN[z, x] or RN[z+1, x+dx])] if l4 < 60 else []; print('새 길에서 모서리로만 닿는 곳', len(pin), pin[:20])
st = collections.Counter(); big = []
for dz, dx in ((1,0),(0,1)):
    q = np.abs(H-np.roll(H, (-dz,-dx), (0,1))); m = A & np.roll(A, (-dz,-dx), (0,1)) & (nd.binary_dilation(nw)); 
    for v, k in zip(*np.unique(q[m], return_counts=True)): st[float(v)] += int(k)
    big += [(int(x+X0), float(H[z,x]), int(z+Z0)) for z, x in np.argwhere(m & (q > 1))]
print('넓힌 둘레 이웃 높이 차', dict(sorted(st.items())), big[:6])
# 길 옆 땅과 턱: 넓힌 길 바깥 이웃 지면과의 높이 차 전/후
solid = (kinds(V) == 1) & ~lut(lambda n: n.endswith(('_leaves', '_log', '_wood')))[V]; sb = (kinds(B) == 1) & ~lut(lambda n: n.endswith(('_leaves', '_log', '_wood')))[B]
g = lambda S: 135-np.argmax(S[119:199][::-1], 0)-1
gv, gb = g(solid), g(sb); r = {}
for t, q in (('전', gb), ('후', gv)):
    n_ = 0; e = []
    for dz, dx in ((1,0),(-1,0),(0,1),(0,-1)):
        m = nw & ~np.roll(A, (dz,dx), (0,1)); dd = np.abs(q-np.roll(q, (dz,dx), (0,1))); n_ += int((m & (dd > 1)).sum()); e += [(int(x+X0), int(q[z,x]), int(z+Z0), int(dd[z,x])) for z, x in np.argwhere(m & (dd > 1))]
    r[t] = (n_, e[:6])
print('넓힌 칸과 길 밖 땅의 2칸↑ 차', r)
pl = lut(lambda n: n in PLANT or n.endswith('carpet')); f = [(int(a[0]), int(a[1]), int(a[2])) for a in c if not pl[a[4]] and pl[V[a[1]+65, a[2]-Z0, a[0]-X0]]]; print('넓힌 길 위에 남은 풀', len(f), f[:5])
G = W.graph(up=1.25, down=1.25); ids = np.unique(sid[sid >= 0]); sub = G[ids][:, ids]; nc, lab = connected_components(sub, connection='strong'); print('길 칸만 밟는 덩어리', nc, np.sort(np.bincount(lab))[::-1][:8])
drop = lut(lambda n: n.endswith(('_leaves', '_log', '_wood', 'vine')) or n in PLANT or n.endswith(('stained_glass', 'froglight')) or n in ('glowstone', 'sea_lantern', 'shroomlight')); ims = []
for n_, x, y, z in [(15,1151,73,2849),(14,1051,76,2764),(12,1160,71,2920),(12,897,71,2841),(11,931,70,2784),(10,1065,72,2989),(8,907,69,2780),(5,880,70,2850)]:
    for W_, AA, t in ((B, RN0 | KE, '전'), (V, A, '후')):
        T = top(W_[:, z-Z0-20:z-Z0+20, x-X0-20:x-X0+20], drop)[0]; T[AA[z-Z0-20:z-Z0+20, x-X0-20:x-X0+20]] = (T[AA[z-Z0-20:z-Z0+20, x-X0-20:x-X0+20]]*.3+np.array([255, 70, 60])*.7).astype(np.uint8); ims.append(label(Image.fromarray(T).resize((320, 320), 0), f'{x},{z} {t}'))
grid(ims, 4).save(PRE/'검토1212b_길_위.png'); L_ = []
for x, y, z, yw in ((1151,73,2849,0),(1051,76,2764,90),(897,71,2841,0),(1065,72,2989,90)):
    for W_, t in ((B, '전'), (V, '후')): L_.append(label(eye(W_, (X0, Z0), (x+.5, y+1.62+1, z+.5), yw, 18), f'{t} /tp {x} {y} {z} {yw} 18'))
grid(L_, 2).save(PRE/'검토1212b_길_눈.png')
