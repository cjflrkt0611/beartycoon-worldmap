# 걷기 모형: 설 수 있는 자리 = 꽉 찬 블록(높이 y+1) 또는 아래 반블록(y+0.5) 위 + 머리 2칸. 4방향, 오름 1.25 이하(머리 3칸째 빔), 내림은 인자.
from lib import *
import scipy.sparse as sp
from scipy.sparse.csgraph import connected_components, breadth_first_order
PLANT = ('short_grass','tall_grass','fern','large_fern','dandelion','poppy','blue_orchid','allium','azure_bluet','oxeye_daisy','cornflower','lily_of_the_valley','sunflower','lilac','rose_bush','peony','dead_bush','pink_petals','leaf_litter','wildflowers','bush','short_dry_grass','tall_dry_grass','firefly_bush','brown_mushroom','red_mushroom','sweet_berry_bush','glow_lichen','vine','hanging_roots','spore_blossom','torch','wall_torch','soul_torch','lever','redstone_wire','tripwire','tripwire_hook','rail','ladder','sugar_cane','closed_eyeblossom','open_eyeblossom','cave_vines','cave_vines_plant','cactus_flower','seagrass','string','crimson_roots','warped_roots','nether_sprouts','small_dripleaf','redstone_torch','redstone_wall_torch','repeater')
def kind(i):   # 0 통과 1 꽉참 2 아래반블록 3 높은 것(담·울타리·쇠창살) 4 용암 5 물 6 불·마그마(설 수 있음, 아픔)
    n = N[i]; p = io.REG.props[i]
    if n in ('air','cave_air','void_air') or n in PLANT or n.endswith(('carpet','_tulip','_sapling','_sign','_button','pressure_plate','_banner','_roots','amethyst_bud','amethyst_cluster')) : return 0
    if n == 'snow': return 0 if p.get('layers') in ('1', None) else (2 if int(p['layers']) < 7 else 1)
    if n == 'lava': return 4
    if n in ('water','bubble_column','kelp','kelp_plant','tall_seagrass'): return 5
    if n.endswith('_slab'): return 2 if p.get('type') == 'bottom' else 1
    if n.endswith('_stairs'): return 2 if p.get('half') == 'bottom' else 1
    if n.endswith(('_fence','_wall','_pane','iron_bars')): return 3
    if n.endswith('_fence_gate') or n.endswith('_door'): return 0
    if n == 'dirt_path' or n == 'farmland': return 1
    if n in ('lantern','soul_lantern','iron_chain','chain') or n.endswith(('_trapdoor','_lantern','_chain')): return 0
    return 1
def kinds(V): T = np.array([kind(i) for i in range(len(N))], np.int8); return T[V]
class Walk:
    def __init__(s, KD, up=1.25, down=1.0):
        s.KD = KD; Y = KD.shape[0]; P = KD == 0
        p1 = np.zeros_like(P); p1[:-1] = P[1:]; p2 = np.zeros_like(P); p2[:-2] = P[2:]; s.p3 = np.zeros_like(P); s.p3[:-3] = P[3:]
        s.ST = ((KD == 1) | (KD == 2)) & p1 & p2
        s.id = np.full(KD.shape, -1, np.int32); s.n = int(s.ST.sum()); s.id[s.ST] = np.arange(s.n); s.pos = np.argwhere(s.ST); s.h = s.pos[:, 0]+np.where(KD[s.ST] == 2, 0.5, 1.0)
        s.P = P; s.P2 = None
    def edges(s, up=1.25, down=1.0):
        E = []; KD, P = s.KD, s.P; Y, Z, X = KD.shape; y, z, x = s.pos.T
        for dz, dx in ((1,0),(-1,0),(0,1),(0,-1)):
            zz, xx = z+dz, x+dx; ok0 = (zz >= 0) & (zz < Z) & (xx >= 0) & (xx < X)
            dmin = -int(np.ceil(down))-1
            clear = ok0.copy()     # 내려갈 때 옆 열 머리 공간
            for d in range(2, dmin-1, -1):
                yy = y+d; ok = ok0 & (yy >= 0) & (yy < Y); t = np.full(s.n, -1); t[ok] = s.id[yy[ok], zz[ok], xx[ok]]; m = t >= 0
                dh = np.zeros(s.n); dh[m] = s.h[t[m]]-s.h[m]
                m &= (dh <= up) & (dh >= -down)
                climb = m & (dh > 0.5); m &= ~climb | s.p3[y, z, x]
                for q in range(d+3, 3):       # 옆 열에서 도착 자리 머리 위 ~ 지금 머리 높이까지 비어야 함
                    k = np.nonzero(m)[0]; yq = np.clip(y[k]+q, 0, Y-1); m[k] &= P[yq, zz[k], xx[k]]
                E.append(np.c_[np.nonzero(m)[0], t[m]])
        return np.vstack(E)
    def graph(s, **k): e = s.edges(**k); return sp.csr_matrix((np.ones(len(e), np.int8), (e[:, 0], e[:, 1])), shape=(s.n, s.n))
def reach(G, starts):
    seen = np.zeros(G.shape[0], bool); f = np.unique(np.asarray(starts)); seen[f] = True
    while len(f):
        idx = np.concatenate([G.indices[G.indptr[a]:G.indptr[a+1]] for a in f]) if len(f) < 4000 else np.unique(G[f].indices)
        idx = np.unique(idx); f = idx[~seen[idx]]; seen[f] = True
    return seen
