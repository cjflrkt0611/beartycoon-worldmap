from draw import *
from scipy import ndimage as nd
X0, Z0, X1, Z1 = 1552, 2768, 2015, 3231; V, o = box(SNAP, X0, Z0, X1, Z1); B = V.copy(); cl = cells('평야_합친')
for c in cl: B[c['y']+64, c['z']-Z0, c['x']-X0] = ps(c['전'])
d = np.load(HERE/'p1.npz'); hb, hv, D, M, w2 = [d[k] for k in ('hb', 'hv', 'D', 'M', 'w2')]; zi, xi = np.indices(hv.shape); nm = np.array(N)
tv = nm[V[hv+64, zi, xi]]; rock = np.isin(tv, ['stone', 'andesite', 'mossy_cobblestone', 'gravel']) & D; l, n = nd.label(nd.binary_dilation(rock, iterations=2)); print('돌 윗면 무리', [(int((rock & (l == k)).sum()), (np.argwhere(l == k).mean(0)[::-1]+[X0, Z0]).round().tolist()) for k in range(1, n+1)])
near = nd.binary_dilation(w2 | rock, np.ones((3,3)), iterations=3)
def steps(h, ex):
    out = []
    for dz, dx in ((1,0),(0,1)):
        t = np.abs(h-np.roll(h, (-dz,-dx), (0,1))); t[-1] = 0; t[:, -1] = 0; m = (t > 1) & (M | np.roll(M, (-dz,-dx), (0,1))) & ~ex; out += [(int(x+X0), int(h[z,x]), int(z+Z0), int(t[z,x])) for z, x in np.argwhere(m)]
    return out
s = steps(hv, near); print('못·노두 3칸 밖 한 칸 넘는 턱', len(s), s[:10], ' 전', len(steps(hb, np.zeros_like(M))))
wn = nd.binary_dilation(w2); s2 = [q for q in steps(hv, wn) ]; print('물 닿는 열 뺀 한 칸 넘는 턱', len(s2))
# 잔디 밑 돌
for t, W, h, K_ in (('전 바뀐 땅', B, hb, M), ('후 바뀐 땅', V, hv, M), ('둘레', V, hv, nd.binary_dilation(D, iterations=12) & ~D)):
    g = (nm[W[h+64, zi, xi]] == 'grass_block') & K_; b = np.isin(nm[W[h+63, zi, xi]], ['stone', 'andesite', 'tuff', 'granite', 'diorite']); print(t, '잔디 밑이 바로 돌', int((g & b).sum()), round(float((g & b).sum()/g.sum()), 3))
# 옆으로 드러난 돌(노두 밖)
KV = kinds(V); st = lut(lambda n: n in ('stone', 'andesite'))[V]; em = KV == 0; ex = np.zeros(V.shape, bool)
for dz, dx in ((1,0),(-1,0),(0,1),(0,-1)): ex |= st & np.roll(em, (-dz,-dx), (1,2))
y = np.arange(384)[:, None, None]; sf = (y >= hv+64-4); e2 = ex & sf & (D & ~near)[None]; print('노두 밖에서 옆면으로 드러난 돌', int(e2.sum()), [[int(v) for v in q[[2,0,1]]+[X0,-64,Z0]] for q in np.argwhere(e2)[:6]])
# 구릉 높이 요약, 64창 편차
print('창 64 높이 표준편차 중앙 전/후', [round(float(np.median([h[a:a+64, b:b+64].std() for a in range(80, 400-64, 32) for b in range(72, 384-64, 32)])), 2) for h in (hb, hv)])
drop = lut(lambda n: n.endswith(('_leaves', '_log', '_wood', 'vine')) or n in PLANT); 
A_ = [label(Image.fromarray(top(W, dr)[0]).resize((696, 696), 0), t) for W, dr, t in ((B, None, '평야 전'), (V, None, '평야 지금'), (B, drop, '전: 나무·풀 걷음'), (V, drop, '지금: 나무·풀 걷음'))]
grid(A_, 2).save(PRE/'검토1212_평야_위.png')
# 풀 밀도 지도 (잔디 위 풀 있는 칸)
pl = np.isin(nm[V[np.minimum(hv+65, 383), zi, xi]], PLANT); plb = np.isin(nm[B[np.minimum(hb+65, 383), zi, xi]], PLANT); f = lambda m: nd.uniform_filter(m.astype(float), 9)
g1, g2 = [(np.clip(f(m), 0, 1)*255).astype(np.uint8) for m in (plb, pl)]; grid([label(Image.fromarray(g).convert('RGB').resize((696, 696)), t) for g, t in ((g1, '풀 밀도 전(흰 = 빽빽)'), (g2, '풀 밀도 지금'))], 2).save(PRE/'검토1212_평야_풀밀도.png')
cams = [(1760, 3150, 180, 0), (1800, 3040, 180, 0), (1830, 2985, 120, 12), (1925, 3000, 90, 2), (1755, 2990, 100, 5)]; L_ = []
for x, z, yw, p in cams:
    for W_, h, t in ((B, hb, '전'), (V, hv, '지금')):
        yy = int(h[z-Z0, x-X0])+1; L_.append(label(eye(W_, (X0, Z0), (x+.5, yy+1.62, z+.5), yw, p), f'평야 {t} /tp {x} {yy} {z} {yw} {p}'))
grid(L_, 2).save(PRE/'검토1212_평야_눈.png')
