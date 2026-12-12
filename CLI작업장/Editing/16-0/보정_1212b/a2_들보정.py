"""16-0 보정: 로비 서쪽 들 — 잔디 밑 돌 2–3칸을 흙으로 + 테두리 바깥 풀 옅게 잇기 + 안쪽 풀 빈터(사본만 읽음)."""
import sys; from pathlib import Path
E0 = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(E0/'검토_1212')); sys.path.insert(0, str(E0/'마을길'))
from walk import *
from scipy import ndimage as nd
import route_lib as R, gzip
OUT = Path(__file__).resolve().parent; X0, Z0 = 1552, 2768; V, o = box(SNAP, X0, Z0, 2015, 3231); V = V.copy(); V0 = V.copy(); assert o == (X0, Z0)
d = np.load(E0/'검토_1212/p1.npz'); hv, D, M = d['hv'], d['D'], d['M']; S = hv.shape; zi, xi = np.indices(S); nm = np.array(N)
ROCK = ['stone','andesite','tuff','granite','diorite']; DIRT, SG, AIR = ps('minecraft:dirt'), ps('minecraft:short_grass'), ps('minecraft:air')
top, und = nm[V[hv+64, zi, xi]], nm[V[hv+63, zi, xi]]; s = (top == 'grass_block') & M & np.isin(und, ROCK); dep = np.where(R.noise(S, 5, 4501) > 0, 3, 2); n1 = 0
for z, x in np.argwhere(s):
    for k in range(1, dep[z, x]+1):
        y = hv[z, x]+64-k
        if nm[V[y, z, x]] not in ROCK: break
        V[y, z, x] = DIRT; n1 += 1
# 풀 잇기
D2 = nd.binary_fill_holes(nd.binary_closing(D, iterations=3)); ins, out = nd.distance_transform_edt(D2), nd.distance_transform_edt(~D2); a1, a2 = nm[V[hv+65, zi, xi]], nm[V[hv+66, zi, xi]]
_, root = io.parse(gzip.decompress((SNAP/'command_storage.dat').read_bytes())); BX = [[io.gint(e['box'][1], k) for k in ('x1','z1','x2','z2')] for e in root['data'][1]['contents'][1]['s'][1]['log'][1][1]]
P = np.zeros(S, bool)
for b in BX:
    xa, xb, za, zb = min(b[0], b[2])-4-X0, max(b[0], b[2])+5-X0, min(b[1], b[3])-4-Z0, max(b[1], b[3])+5-Z0
    if xb > 0 and zb > 0 and xa < S[1] and za < S[0]: P[max(0, za):max(0, zb), max(0, xa):max(0, xb)] = True
nat = np.isin(top, ['grass_block','dirt','podzol','coarse_dirt','mud','stone','andesite','sand','gravel','tuff','moss_block']); P |= nd.binary_dilation(~nat & (top != 'water'), iterations=2)
rng = np.random.default_rng(4502); reach = 22+5*R.noise(S, 12, 4503); cl = R.noise(S, 4, 4504); p = 0.34*np.clip(1-out/np.maximum(reach, 8), 0, 1)*np.clip(1+0.6*cl, 0.1, 2)
add = (out > 0) & (top == 'grass_block') & (a1 == 'air') & (a2 == 'air') & ~P & (rng.random(S) < p); zz, xx = np.nonzero(add); V[hv[zz, xx]+65, zz, xx] = SG
q = R.noise(S, 6, 4505); bare = (ins > 5) & (q > np.quantile(q[ins > 5], 0.84)) & (a1 == 'short_grass') & (rng.random(S) < 0.85); zz, xx = np.nonzero(bare); V[hv[zz, xx]+65, zz, xx] = AIR
def ring(W_): 
    pl = np.isin(nm[W_[hv+65, zi, xi]], PLANT) ; return [round(float(pl[(ins > 0) & (ins <= 10)].mean()), 3)]+[round(float(pl[(out > a) & (out <= a+6)].mean()), 3) for a in range(0, 30, 6)]
C = V != V0; ys, zs, xs = np.nonzero(C); c = [dict(x=int(x+X0), y=int(y-64), z=int(z+Z0), 전=io.REG.keys[V0[y, z, x]], 후=io.REG.keys[V[y, z, x]]) for y, z, x in zip(ys, zs, xs)]
u2 = nm[V[hv+63, zi, xi]]; st = dict(흙으로=n1, 돌밑잔디_전=int(s.sum()), 돌밑잔디_후=int(((top == 'grass_block') & M & np.isin(u2, ROCK)).sum()), 풀더함=int(add.sum()), 풀걷음=int(bare.sum()), 풀덮개_전_안10_밖6씩=ring(V0), 풀덮개_후=ring(V), 칸=len(c), 지킴열=int(P.sum()), 리전=sorted({f"r.{k['x']>>9}.{k['z']>>9}.mca" for k in c}))
json.dump(dict(수치=st, 칸=c), open(OUT/'들보정_칸.json', 'w', encoding='utf8'), ensure_ascii=False); print(json.dumps(st, ensure_ascii=False))
np.savez_compressed(OUT/'들보정_2d.npz', g0=np.isin(nm[V0[hv+65, zi, xi]], PLANT), g1=np.isin(nm[V[hv+65, zi, xi]], PLANT), D2=D2, hv=hv)
