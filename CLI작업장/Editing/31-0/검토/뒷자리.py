"""지운 자리의 새 이상: 구멍·드러난 흙·밤 어두움·받침 잃은 풀, 숲 상자의 흙기둥(읽기만)"""
import sys, json, collections, time
sys.path.insert(0, '../../26-0')
from 공통 import *
t0 = time.time(); BK = WS/'백업/15-1/31-0_뜬것_전/region'
B = (600, 1420, 2500, 3240, -40, 230); S = np.ones((3, 3, 3), bool)
P = C.load_box(BK, *B); V = C.load_box(Path(L.AR), *B); A = C.load_box(Path('../솎기전'), *B); T = C.tables(); N = np.array(io.REG.names+['?']); n = len(N); g = lambda k: np.resize(T[k], n)
air, pl, fl, tree = g('air'), g('plant'), g('fluid'), g('tree'); D = P != V
print('숲 안 지운 칸', int(D.sum()))
# 1) 지운 칸 바로 아래가 드러난 땅
i = np.argwhere(D); b = V[np.maximum(i[:, 0]-1, 0), i[:, 1], i[:, 2]]; c = collections.Counter(N[b[~air[b]]].tolist()); print('지운 칸 바로 아래 블록(공기 빼고)', c.most_common(12))
q = i[np.isin(N[b], ['dirt', 'coarse_dirt', 'rooted_dirt'])]; print('드러난 흙', [(int(x+B[0]), int(y-1+B[4]), int(z+B[2])) for y, z, x in q][:30])
gr = lambda W: ~(air | pl | fl | tree | np.array([a.endswith(('glass', '_fence', '_planks', 'glowstone')) for a in N]))[W]
def hgt(W): G = gr(W)[:110]; return np.where(G.any(0), 109-np.argmax(G[::-1], 0), 0)
h = hgt(V); near = D.any(0); mn = np.stack([np.roll(h, s, a) for s, a in ((1, 0), (-1, 0), (1, 1), (-1, 1))])
hole = near & (mn.min(0) >= h+1); print('지운 자리에 사방보다 낮은 구멍 열', int(hole.sum()), [(int(x+B[0]), int(h[z, x]+B[4]), int(z+B[2]), int(mn[:, z, x].min()-h[z, x])) for z, x in np.argwhere(hole)][:20])
# 2) 숲 전체: 솎은 나무 자리의 흙기둥(둘레보다 2칸 이상 솟은 1~4열 기둥)·구멍
cut = (tree[A] & ~tree[V])[:110]; ct = ndi.binary_dilation(cut.any(0), np.ones((3, 3), bool)); sm = ndi.median_filter(h, 7); up = (h-sm >= 2) & ct; l, k = ndi.label(up, np.ones((3, 3), bool)); sz = np.bincount(l.ravel()); pil = [(int(sz[j]), tuple(int(v) for v in np.argwhere(l == j).mean(0)[::-1]+[B[0], B[2]]), int((h-sm)[l == j].max())) for j in range(1, k+1) if sz[j] <= 6]
print('솎은 자리 둘레 흙기둥(2칸 이상, 6열 이하)', len(pil)); print(sorted(pil, key=lambda e: -e[2])[:60])
dn = (sm-h >= 2) & ct; l, k = ndi.label(dn, np.ones((3, 3), bool)); sz = np.bincount(l.ravel()); print('솎은 자리 둘레 2칸 넘는 구멍', k, [(int(sz[j]), tuple(int(v) for v in np.argwhere(l == j).mean(0)[::-1]+[B[0], B[2]]), int((sm-h)[l == j].max())) for j in range(1, k+1)][:30])
# 3) 받침 없는 풀·눈·덩굴
NM = lambda *a: np.isin(N, a); hang = NM('vine', 'glow_lichen', 'pale_hanging_moss', 'hanging_roots', 'cobweb', 'spore_blossom', 'cave_vines', 'cave_vines_plant', 'weeping_vines', 'weeping_vines_plant', 'light', 'tripwire', 'ladder', 'fire', 'soul_fire', 'mangrove_roots', 'resin_clump')
pp = (pl & ~hang)[V]; w = pp.copy(); w[1:] &= (air | fl)[V[:-1]]; w &= ~NM('lily_pad', 'kelp', 'seagrass', 'tall_seagrass')[V]; w[0] = 0; print('받침 없는 풀', int(w.sum()), [(N[V[tuple(p)]], int(p[2]+B[0]), int(p[0]+B[4]), int(p[1]+B[2])) for p in np.argwhere(w)[:20]])
so = ~(air | pl | fl); so[-1] = 0; s = so[V]; vv = NM('vine')[V]; ok = np.zeros_like(vv)
PR = io.REG.props; fa = {'north': (-1, 0), 'south': (1, 0), 'west': (0, -1), 'east': (0, 1)}; bad = []
ye, ze, xe = np.nonzero(vv)
for y, z, x in zip(ye, ze, xe):
    p = PR[V[y, z, x]]; good = p.get('up') == 'true' and s[min(y+1, s.shape[0]-1), z, x]
    for f, (dz, dx) in fa.items():
        if p.get(f) == 'true' and 0 <= z+dz < s.shape[1] and 0 <= x+dx < s.shape[2]: good |= s[y, z+dz, x+dx] or (y+1 < s.shape[0] and vv[y+1, z, x] and PR[V[y+1, z, x]].get(f) == 'true')
    if not good: bad.append((int(x+B[0]), int(y+B[4]), int(z+B[2])))
print('덩굴', len(ye), '붙은 면이 비어 있는 덩굴', len(bad), bad[:15])
hd = NM('lantern', 'soul_lantern')[V]; bh = [(int(x+B[0]), int(y+B[4]), int(z+B[2])) for y, z, x in np.argwhere(hd) if (lambda h_: not so[V[y+1 if h_ else y-1, z, x]])(PR[V[y, z, x]].get('hanging') == 'true')]; print('등', int(hd.sum()), '받침·걸 데 없는 등', len(bh), bh[:15])
# 4) 밤빛: 지운 발광석 둘레 걷는 칸
EM = {'glowstone': 15, 'lantern': 15, 'sea_lantern': 15, 'shroomlight': 15, 'ochre_froglight': 15, 'pearlescent_froglight': 15, 'verdant_froglight': 15, 'torch': 14, 'wall_torch': 14, 'campfire': 15, 'soul_lantern': 10, 'end_rod': 14, 'glow_lichen': 7, 'lava': 15, 'jack_o_lantern': 15, 'redstone_lamp': 15, 'soul_campfire': 10, 'candle': 3, 'firefly_bush': 2, 'light': 15, 'magma_block': 3}
em = np.array([EM.get(a, 0) for a in N], np.int8); op = so & ~np.array([a.endswith(('glass', '_leaves', '_fence', '_slab', '_stairs', '_trapdoor', '_pane', '_carpet', '_wall', 'lantern', 'chain', '_door', 'ladder')) for a in N]) & (em == 0)
def light(W):
    q = em[W[:75]].copy(); o = op[W[:75]]
    for _ in range(14):
        m = q.copy()
        for ax in range(3):
            a = np.swapaxes(m, 0, ax); r = np.swapaxes(q, 0, ax); np.maximum(a[1:], r[:-1]-1, out=a[1:]); np.maximum(a[:-1], r[1:]-1, out=a[:-1])
        m[o] = 0; m = np.maximum(m, 0)
        if (m == q).all(): break
        q = m
    return q
L0, L1 = light(P), light(V); st = so[V[:75]]; w = np.zeros_like(st); w[1:-1] = st[:-2] & ~st[1:-1] & ~st[2:]; w &= gr(V[:75])[np.r_[0, 0:74]] | False
yy = np.arange(75)[:, None, None]; w &= yy == h+1
vil = np.zeros(h.shape, bool); zz, xx = np.ogrid[B[2]:B[3], B[0]:B[1]]; vil = np.hypot(xx-1028, zz-2864) < 110
for nm, m in (('숲 상자', np.ones_like(vil)), ('고목 110칸 안', vil)): k = w & m; print(nm, '걷는 땅', int(k.sum()), '밤빛 0인 칸 전', int((k & (L0 == 0)).sum()), '후', int((k & (L1 == 0)).sum()))
road = NM('dirt_path', 'gravel', 'cobblestone', 'mossy_cobblestone', 'stone_bricks', 'mossy_stone_bricks', 'cobblestone_slab', 'mossy_cobblestone_slab', 'cobblestone_stairs', 'andesite'); r = np.zeros_like(w); r[1:] = road[V[:74]]; k = w & r & vil; print('마을 길 위', int(k.sum()), '밤빛 0 전', int((k & (L0 == 0)).sum()), '후', int((k & (L1 == 0)).sum()), '8 미만 전', int((k & (L0 < 8)).sum()), '후', int((k & (L1 < 8)).sum()))
new = k & (L0 > 0) & (L1 == 0); l, j = ndi.label(new.any(0), np.ones((3, 3), bool)); print('새로 0이 된 길 자리', j, [(int(c[1]+B[0]), int(c[0]+B[2])) for c in ndi.center_of_mass(new.any(0), l, range(1, j+1))][:20]); print(round(time.time()-t0), '초')
