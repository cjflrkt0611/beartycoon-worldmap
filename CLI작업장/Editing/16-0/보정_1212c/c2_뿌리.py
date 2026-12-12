"""16-0 두 번째 검토 보정(정본 읽기만, 칸 목록만): 뜬 밑동을 같은 원목으로 채움 + 들 바깥 0–25칸 풀을 옅게 이음.
python -I -X utf8 b1_밑동풀.py [검사]"""
import sys, json, gzip, collections; from pathlib import Path
E0 = Path(__file__).resolve().parent.parent; HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(E0/'검토_1212')); sys.path.insert(0, str(E0/'마을길'))
from walk import *
from scipy import ndimage as nd
import route_lib as R; HERE = Path(__file__).resolve().parent
RAD = int(sys.argv[3]) if len(sys.argv) > 3 else 0; CHK = len(sys.argv) > 1 and sys.argv[1] == '검사'; PL = 'minecraft:'
_, root = io.parse(gzip.decompress((L.AW/'data/bt_place/command_storage.dat').read_bytes())); BX = [[io.gint(e['box'][1], k) for k in ('x1','z1','x2','z2')] for e in root['data'][1]['contents'][1]['s'][1]['log'][1][1]]
def softn(n): return n in ('air','cave_air','water','vine','bee_nest') or n in PLANT or n.endswith(('_leaves','_log','_wood','_fence','carpet','_tulip'))
NATS = ['grass_block','dirt','podzol','coarse_dirt','rooted_dirt','mud','stone','andesite','diorite','granite','sand','red_sand','gravel','tuff','moss_block','clay','sandstone','red_sandstone','terracotta','mossy_cobblestone']
OUT = {}
for k, tf, cf in (('들', '나무_합친', None), ('1c', '나무_1c', '칸_1c'), ('4', '나무_4', '칸_4'), ('2', '나무3_2', '칸3_2'), *((q, f'나무3_{q}', f'칸3_{q}') for q in '356871'), ('아칼라', '../섬나무/나무_아칼라', '섬')):
    if len(sys.argv) > 2 and k not in sys.argv[2].split(','): continue
    T = json.load(open(E0/f'평야/{tf}.json', encoding='utf8')); T = T['나무'] if isinstance(T, dict) else T
    if cf == '섬': GO = slice(None); cx, cz = np.array([t['x'] for t in T]), np.array([t['z'] for t in T])
    elif cf: q = np.load(E0/f'평야/{cf}.npz'); cx, cz = q['x'].astype(int), q['z'].astype(int); GO = ~np.isin(q['후'], [i for i, n in enumerate(q['pal']) if str(n)[10:].split('[')[0] in PLANT]) if k in '356871' else np.ones(len(cx), bool)
    else: GO = slice(None); c = cells('평야_합친'); cx, cz = np.array([a['x'] for a in c]), np.array([a['z'] for a in c])
    X0, Z0 = int(cx.min())-40, int(cz.min())-40; X1, Z1 = int(cx.max())+40, int(cz.max())+40; S = (Z1-Z0+1, X1-X0+1); X1, Z1 = min(X1, 5999), min(Z1, 5999); X0, Z0 = max(X0, 0), max(Z0, 0); S = (Z1-Z0+1, X1-X0+1)
    hv = np.zeros(S, int); top = np.zeros(S, int); a1 = np.zeros(S, int); a2 = np.zeros(S, int); fills = {}; nt = 0; byT = collections.defaultdict(list)
    for t in T: byT[((t['x']-X0)//256, (t['z']-Z0)//256)].append(t)
    for tz in range(0, S[0], 256):
        for tx in range(0, S[1], 256):
            za, zb, xa, xb = max(0, tz-8), min(S[0], tz+264), max(0, tx-8), min(S[1], tx+264); V, (ox, oz) = box(L.AR, X0+xa, Z0+za, X0+xb-1, Z0+zb-1); V = V[:, Z0+za-oz:Z0+zb-oz, X0+xa-ox:X0+xb-ox]
            s = np.array([softn(n) for n in N]); h = 383-np.argmax(~s[V][::-1], 0); zi, xi = np.indices(h.shape); hv[za:zb, xa:xb] = h; top[za:zb, xa:xb] = V[h, zi, xi]; a1[za:zb, xa:xb] = V[h+1, zi, xi]; a2[za:zb, xa:xb] = V[h+2, zi, xi]
            Wd = lut(lambda n: n.endswith(('_log','_wood')))[V]; nat = (kinds(V) == 1) & ~lut(lambda n: n.endswith('_leaves'))[V]
            for t in byT[(tx//256, tz//256)]:
                z, x = t['z']-Z0-za, t['x']-X0-xa; b = h[z, x]
                if not Wd[b+1:b+4, max(0,z-1):z+2, max(0,x-1):x+2].any(): continue
                hit = 0
                Q = RAD or 3
                for p in range(max(0,z-Q), min(h.shape[0], z+Q+1)):
                    for r in range(max(0,x-Q), min(h.shape[1], x+Q+1)):
                        if not Wd[b+1, p, r]: continue
                        y = b; nm_ = N[V[b+1, p, r]]; tmp = {}
                        while y > b-6 and not nat[y, p, r]:
                            tmp[(r+xa+X0, int(y)-64, p+za+Z0)] = (io.REG.keys[V[y, p, r]], f'minecraft:{nm_}[axis=y]'); y -= 1
                        if tmp and (not RAD or len(tmp) <= 2): fills.update(tmp); hit = 1
                nt += hit
    n_ = np.array(N); C = np.zeros(S, bool); C[(cz-Z0)[GO], (cx-X0)[GO]] = True; D2 = nd.binary_fill_holes(nd.binary_closing(C, iterations=3)); ins, out = nd.distance_transform_edt(D2), nd.distance_transform_edt(~D2); cover = np.isin(n_[a1], PLANT)
    an = np.array(['북','동','남','서']); gz, gx = np.gradient(nd.gaussian_filter(D2.astype(float), 12)); side = np.where(np.abs(gx) > np.abs(gz), np.where(gx < 0, 1, 3), np.where(gz < 0, 2, 0)); g_ = n_[top] == 'grass_block'
    def ring(c): return {an[i]: [round(float(c[g_ & (side == i) & (ins > 0) & (ins <= 10)].mean()), 2), round(float(c[g_ & (side == i) & (out > 0) & (out <= 10)].mean()), 2), round(float(c[g_ & (side == i) & (out > 18) & (out <= 28)].mean()), 2)] for i in range(4)}
    cl = [dict(x=int(a[0]), y=int(a[1]), z=int(a[2]), 전=v[0], 후=v[1]) for a, v in sorted(fills.items())]; r0 = ring(cover); add = np.zeros(S, bool)
    if cf and not CHK and not RAD:
        P = np.zeros(S, bool)
        for b in BX:
            xa, xb, za, zb = min(b[0],b[2])-8-X0, max(b[0],b[2])+9-X0, min(b[1],b[3])-8-Z0, max(b[1],b[3])+9-Z0
            if xb > 0 and zb > 0 and xa < S[1] and za < S[0]: P[max(0,za):zb, max(0,xa):xb] = True
        P |= nd.binary_dilation(~np.isin(n_[top], NATS), iterations=2); rng = np.random.default_rng(46+len(cx) % 97); rc = 22+5*R.noise(S, 12, 4603); cm = R.noise(S, 4, 4604); p = {'1c': 0.25, '4': 0.10, '2': 0.24}.get(k, 0)*np.clip(1-out/np.maximum(rc, 8), 0, 1)*np.clip(1+0.6*cm, 0.1, 2)
        add = (out > 0) & g_ & (n_[a1] == 'air') & (n_[a2] == 'air') & ~P & (rng.random(S) < p)
        for z, x in np.argwhere(add): cl.append(dict(x=int(x+X0), y=int(hv[z, x]-63), z=int(z+Z0), 전='minecraft:air', 후='minecraft:short_grass'))
    cov2 = cover | add; OUT[k] = dict(나무=len(T), 뜬밑동나무=nt, 메울칸=len(fills), 메울자리_지금=dict(collections.Counter(v[0].split('[')[0][10:] for v in fills.values()).most_common(6)), 풀더함=int(add.sum()), 풀_변마다_안10_밖10_밖18to28=r0, 풀_뒤=ring(cov2))
    print(k, json.dumps(OUT[k], ensure_ascii=False), flush=True)
    if not CHK: json.dump(dict(수치=OUT[k], 칸=cl), open(HERE/(f'뿌리_{k}_칸.json' if RAD else f'보정_{k}_칸.json'), 'w', encoding='utf8'), ensure_ascii=False)
