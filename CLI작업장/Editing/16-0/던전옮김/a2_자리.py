"""던전 자리 고르기(읽기만). 본체 상자 안이 모두 꽉 찬 땅속, 물·지은 것·볼거리 자리 없음, 평평함."""
import sys, json, gzip; from pathlib import Path
E0 = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(E0/'검토_1212'))
from walk import *
from scipy import ndimage as nd
SC = Path(r'C:\Users\처리\AppData\Local\Temp\claude\s\471763884332\scratchpad')
NATS = {'grass_block','dirt','podzol','coarse_dirt','rooted_dirt','mud','stone','andesite','diorite','granite','sand','red_sand','gravel','tuff','moss_block','clay','sandstone','red_sandstone','terracotta','calcite','smooth_basalt','basalt'}
_, root = io.parse(gzip.decompress((L.AW/'data/bt_place/command_storage.dat').read_bytes())); BX = []
for e in root['data'][1]['contents'][1]['s'][1]['log'][1][1]:
    for q in ('box', 'ex'):
        if q in e: g = [io.gint(e[q][1], k) for k in ('x1','z1','x2','z2')]; BX.append((q, e['label'][1] if 'label' in e else '', min(g[0],g[2]), min(g[1],g[3]), max(g[0],g[2]), max(g[1],g[3])))
SPOT = np.load(E0/'평야/벼랑자리.npz')['SPOT']; OUT = {}
for nm, (w, l), far in (('사막', (52, 72), [(4742, 3132)]), ('가운데', (84, 76), [(2134, 2722)])):
    d = np.load(SC/f'옮김_{nm}.npz'); H, T, HOL, WAT, TR = (d[k] for k in ('H','T','HOL','WAT','TR')); X0, Z0 = d['org']; n = d['N']; S = H.shape
    bad = WAT | (HOL > 0) | SPOT[Z0:Z0+S[0], X0:X0+S[1]][:S[0], :S[1]]
    nat = np.isin(n[T], list(NATS)); bad |= nd.binary_dilation(~nat & (nd.uniform_filter((~nat).astype(float), 5) > .1), iterations=8)
    for q, lb, a, b, c, e in BX:
        m = 24 if q == 'box' else 2; xa, xb, za, zb = max(0, a-m-X0), c+m+1-X0, max(0, b-m-Z0), e+m+1-Z0
        if xb > 0 and zb > 0: bad[za:zb, xa:xb] = True
    I = np.pad(np.cumsum(np.cumsum(bad.astype(np.int64), 0), 1), ((1,0),(1,0))); cnt = lambda z, x: I[z+l, x+w]-I[z, x+w]-I[z+l, x]+I[z, x]
    mx, mn = nd.maximum_filter(H, (l, w)), nd.minimum_filter(H, (l, w)); tree = nd.uniform_filter(TR.astype(float), (l, w)); r = []
    for z in range(0, S[0]-l, 8):
        for x in range(0, S[1]-w, 8):
            if cnt(z, x): continue
            cz, cx = z+l//2, x+w//2; X, Z = int(cx+X0), int(cz+Z0)
            if nm == '사막' and n[T[cz, cx]] != 'sand': continue
            ds = min(np.hypot(X-a, Z-b) for a, b in far); 
            if ds < 150: continue
            bl = min(np.hypot(max(a-X, 0, X-c), max(b-Z, 0, Z-e)) for q, _, a, b, c, e in BX if q == 'box')
            lb = min((np.hypot(max(a-X, 0, X-c), max(b-Z, 0, Z-e)), t) for q, t, a, b, c, e in BX if q == 'box')
            r.append((int(mx[cz, cx]-mn[cz, cx]), X, Z, int(H[cz, cx]), int(ds), int(bl), lb[1], round(float(tree[cz, cx]), 2), str(n[T[cz, cx]])))
    r.sort(); print(nm, '자리', len(r)); pick = []
    for q in r:
        if all(np.hypot(q[1]-p[1], q[2]-p[2]) > 110 for p in pick): pick.append(q)
    for p in pick[:30]: print('  높낮이차 %d  (%d, %d) Y%d  옛자리 %d칸  가까운 건물 %d칸 %s  나무 %.2f %s' % p)
    OUT[nm] = pick
json.dump(OUT, open('자리후보.json', 'w', encoding='utf8'), ensure_ascii=False)
