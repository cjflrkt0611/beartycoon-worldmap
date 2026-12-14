"""툰드라 던전 새 자리 후보(읽기만). 정본 땅 읽기 → 본체 80x80 아래가 꽉 찬 땅, 물·지은 것·동굴 없음."""
import sys, json, gzip; from pathlib import Path
E0 = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(E0/'검토_1212'))
from walk import *
from scipy import ndimage as nd
SC = Path(r'C:\Users\처리\AppData\Local\Temp\claude\s\471763884332\scratchpad'); f = SC/'새_툰드라.npz'
X0, Z0, X1, Z1 = 3584, 256, 4864, 1280
if not f.exists():
    S = (Z1-Z0, X1-X0); H = np.zeros(S, np.int16); T = np.zeros(S, np.int32); HOL = np.zeros(S, np.int16); WAT = np.zeros(S, bool); TR = np.zeros(S, bool)
    for z in range(Z0, Z1, 256):
        for x in range(X0, X1, 256):
            V, o = box(L.AR, x, z, x+255, z+255); V = V[:, z-o[1]:z-o[1]+256, x-o[0]:x-o[0]+256]
            soft = lut(lambda n: n in ('air','cave_air','water','vine','bush','leaf_litter','snow','powder_snow') or n in PLANT or n.endswith(('_leaves','_log','_wood','_fence','carpet','_tulip')))[V]; ai = lut(lambda n: n in ('air','cave_air','water','lava'))[V]; w = lut(lambda n: n in ('water','ice','packed_ice','blue_ice'))[V]; tr = lut(lambda n: n.endswith(('_log','_wood','_leaves')))[V]
            h = 383-np.argmax(~soft[::-1], 0); zi, xi = np.indices(h.shape); s = slice(z-Z0, z-Z0+256), slice(x-X0, x-X0+256); H[s] = h-64; T[s] = V[h, zi, xi]; WAT[s] = w[h, zi, xi] | w[h+1, zi, xi]; TR[s] = tr[100:].any(0)
            c = np.cumsum(ai, 0); HOL[s] = np.clip(c[h-5, zi, xi]-c[np.maximum(h-60, 0), zi, xi], 0, 999)
    np.savez_compressed(f, H=H, T=T, HOL=HOL, WAT=WAT, TR=TR, N=np.array(N)); print('읽음', flush=True)
d = np.load(f); H, T, HOL, WAT, TR = (d[k] for k in ('H','T','HOL','WAT','TR')); n = d['N']; S = H.shape
NATS = {'grass_block','dirt','podzol','coarse_dirt','stone','andesite','diorite','granite','gravel','tuff','snow_block','powder_snow','calcite','deepslate','packed_ice','ice','clay','mud','moss_block','cobblestone'}
_, root = io.parse(gzip.decompress((L.AW/'data/bt_place/command_storage.dat').read_bytes())); BX = []
for e in root['data'][1]['contents'][1]['s'][1]['log'][1][1]:
    for q in ('box', 'ex'):
        if q in e: g = [io.gint(e[q][1], k) for k in ('x1','z1','x2','z2')]; BX.append((q, e['label'][1] if 'label' in e else '', min(g[0],g[2]), min(g[1],g[3]), max(g[0],g[2]), max(g[1],g[3])))
bad = WAT | (HOL > 0); nat = np.isin(n[T], list(NATS)); bad |= nd.binary_dilation(~nat & (nd.uniform_filter((~nat).astype(float), 5) > .1), iterations=8)
for q, lb, a, b, c, e in BX:
    m = 24 if q == 'box' else 2; xa, xb, za, zb = max(0, a-m-X0), c+m+1-X0, max(0, b-m-Z0), e+m+1-Z0
    if xb > 0 and zb > 0: bad[max(za,0):zb, xa:xb] = True
w = l = 80; I = np.pad(np.cumsum(np.cumsum(bad.astype(np.int64), 0), 1), ((1,0),(1,0))); cnt = lambda z, x: I[z+l, x+w]-I[z, x+w]-I[z+l, x]+I[z, x]
mx, mn = nd.maximum_filter(H, (l, w)), nd.minimum_filter(H, (l, w)); tree = nd.uniform_filter(TR.astype(float), (l, w)); r = []
for z in range(0, S[0]-l, 8):
    for x in range(0, S[1]-w, 8):
        if cnt(z, x): continue
        cz, cx = z+l//2, x+w//2; X, Z = int(cx+X0), int(cz+Z0)
        ds = np.hypot(X-4530, Z-917)
        bl = min((np.hypot(max(a-X, 0, X-c), max(b-Z, 0, Z-e)), t) for q, t, a, b, c, e in BX if q == 'box')
        r.append((int(mx[cz, cx]-mn[cz, cx]), X, Z, int(H[cz, cx]), int(ds), int(bl[0]), bl[1], round(float(tree[cz, cx]), 2), str(n[T[cz, cx]])))
r.sort(); pick = []
for q in r:
    if all(np.hypot(q[1]-p[1], q[2]-p[2]) > 160 for p in pick) and q[4] > 200: pick.append(q)
print('자리', len(r))
for p in pick[:12]: print('  높낮이차 %d  (%d, %d) Y%d  지금 3호에서 %d칸  가까운 건물 %d칸 %s  나무 %.2f %s' % p)
json.dump(pick[:12], open(E0/'던전새/툰드라자리.json', 'w', encoding='utf8'), ensure_ascii=False)
np.save(SC/'새_툰드라_bad.npy', bad)
