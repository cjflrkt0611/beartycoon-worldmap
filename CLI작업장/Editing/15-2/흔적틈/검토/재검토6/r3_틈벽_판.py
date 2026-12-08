"""재검토6 ③: 틈 벽 모양(읽기만). 정본 → ① → ③ 얹은 뒤 지면(맨 위 단단한 칸) 높이로
- 이웃 열 높이차 분포(판 발자국 + 둘레 1칸), 4칸↑ 차 칸과 이어진 가장 긴 벽(3칸↑ 차 면)
- 가로 단면마다 좌우 벽 폭·기울기 비대칭, 계단 높이·너비 분포(규칙적 계단인지)
- 테두리 낙하 분포와 10칸↑ 자리, 양쪽 판 한 칸 벽 자리
python -I -X utf8 r3_틈벽.py → r3_틈벽.json"""
import sys, json, collections
sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
SRC = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source'); sys.path.insert(0, str(SRC))
import b31_io as io, b94_lib as L
V_, ZV_ = sys.argv[1], sys.argv[2]
HERE = Path(__file__).parent; TT = HERE.parent.parent; ZO = TT.parent / '구역칠'
ZP = json.load(open(ZO / f'plan_구역칠_{ZV_}.json', encoding='utf8'))['칸']
TP = json.load(open(TT / f'plan_흔적틈_{V_}.json', encoding='utf8'))['칸']
PL = json.load(open(TT / f'자리_{V_}.json', encoding='utf8'))
nm = lambda s: s.split('[')[0].split(':')[-1]
NONSOL = {'air', 'cave_air', 'water', 'lava', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'firefly_bush', 'dandelion', 'poppy', 'azure_bluet', 'red_tulip',
          'orange_tulip', 'white_tulip', 'pink_tulip', 'oxeye_daisy', 'cornflower', 'wildflowers', 'pink_petals', 'sunflower', 'lilac', 'rose_bush', 'peony', 'short_dry_grass',
          'tall_dry_grass', 'dead_bush', 'leaf_litter', 'moss_carpet', 'pale_moss_carpet', 'open_eyeblossom', 'closed_eyeblossom', 'allium', 'lily_of_the_valley', 'blue_orchid',
          'lantern', 'brown_mushroom', 'red_mushroom', 'torchflower', 'cactus_flower', 'sweet_berry_bush', 'pale_hanging_moss'}
res = {}
for ci in PL['틈']:
    g = ci['이름']; cl = [c for c in TP if c['왜'] == g]
    xs = [c['x'] for c in cl]; zs = [c['z'] for c in cl]; ys = [c['y'] for c in cl]
    x0, x1, z0, z1 = min(xs) - 6, max(xs) + 6, min(zs) - 6, max(zs) + 6; y0, y1 = min(ys) - 6, max(ys) + 6
    Vb, (X0, Z0) = L.read_box(x0, z0, x1, z1)
    ids = Vb[y0 + 64:y1 + 65, z0 - Z0:z1 - Z0 + 1, x0 - X0:x1 - X0 + 1]
    K = np.array(io.REG.keys, dtype=object); S = K[ids]
    for plan in (ZP, TP):
        for c in plan:
            if x0 <= c['x'] <= x1 and z0 <= c['z'] <= z1 and y0 <= c['y'] <= y1: S[c['y'] - y0, c['z'] - z0, c['x'] - x0] = c['후']
    N = np.vectorize(nm, otypes=[object])(S).astype(str)
    sol = ~np.isin(N, list(NONSOL))
    top = np.where(sol.any(0), sol.shape[0] - 1 - np.argmax(sol[::-1], 0), 0) + y0   # 세계 Y
    fp = np.zeros(top.shape, bool)
    for c in cl:
        if nm(c['후']) == 'air': fp[c['z'] - z0, c['x'] - x0] = True
    fp = fp & (top < np.median(top[~fp]))   # 지면이 내려간 열
    area = nd.binary_dilation(fp)
    # 이웃 높이차
    diffs = []; faces3 = np.zeros(top.shape, bool); big = []
    for dz, dx in ((0, 1), (1, 0)):
        a = top[:top.shape[0] - dz, :top.shape[1] - dx]; b = top[dz:, dx:]
        m = area[:top.shape[0] - dz, :top.shape[1] - dx] | area[dz:, dx:]
        d = np.abs(a - b)[m]; diffs += d.tolist()
        f3 = np.zeros(top.shape, bool); f3[:top.shape[0] - dz, :top.shape[1] - dx] = (np.abs(a - b) >= 3) & m
        faces3 |= f3
        for zz, xx in np.argwhere((np.abs(a - b) >= 4) & m): big.append((int(xx + x0), int(max(a[zz, xx], b[zz, xx]) + 1), int(zz + z0), int(abs(a[zz, xx] - b[zz, xx]))))
    h = collections.Counter(diffs)
    lab, n = nd.label(faces3, structure=np.ones((3, 3)))
    longest = int(np.bincount(lab.ravel())[1:].max()) if n else 0
    # 주축 단면
    pz, px = np.nonzero(fp); P = np.c_[px, pz].astype(float); mu = P.mean(0); _, _, Vt = np.linalg.svd(P - mu, full_matrices=False); ax, pe = Vt[0], Vt[1]
    t = (P - mu) @ ax; ks = np.arange(int(t.min()) + 2, int(t.max()) - 1)
    asym = []; steps = collections.Counter(); runs = collections.Counter(); sides = []
    for k in ks:
        prof = []
        for s in range(-25, 26):
            q = mu + ax * k + pe * s; xi, zi = int(round(q[0])), int(round(q[1]))
            if 0 <= zi < top.shape[0] and 0 <= xi < top.shape[1]: prof.append((s, int(top[zi, xi]), bool(fp[zi, xi])))
        ins = [p for p in prof if p[2]]
        if len(ins) < 4: continue
        lo = min(ins, key=lambda p: p[1]); smin, smax = min(p[0] for p in ins), max(p[0] for p in ins)
        L_, R_ = lo[0] - smin, smax - lo[0]
        if L_ + R_ > 0: asym.append(abs(L_ - R_) / (L_ + R_)); sides.append((L_, R_))
        hs = [p[1] for p in prof if smin - 1 <= p[0] <= smax + 1]
        for i in range(1, len(hs)): steps[abs(hs[i] - hs[i - 1])] += 1
        r = 1
        for i in range(1, len(hs)):
            if hs[i] == hs[i - 1]: r += 1
            else: runs[r] += 1; r = 1
    asym = np.array(asym)
    # 테두리 낙하: 바깥(판 아님) 열 → 붙은 판 열 지면
    drops = []; d10 = []
    for zz, xx in np.argwhere(fp):
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            z2, x2 = zz + b, xx + a
            if 0 <= z2 < top.shape[0] and 0 <= x2 < top.shape[1] and not fp[z2, x2]:
                d = int(top[z2, x2] - top[zz, xx]); drops.append(d)
                if d >= 8: d10.append((int(x2 + x0), int(top[z2, x2] + 1), int(z2 + z0), d))
    dc = collections.Counter(min(d, 12) for d in drops)
    thin = (~fp[1:-1, 1:-1]) & ((fp[1:-1, :-2] & fp[1:-1, 2:]) | (fp[:-2, 1:-1] & fp[2:, 1:-1]))
    thin_xy = [(int(xx + 1 + x0), int(top[zz + 1, xx + 1]), int(zz + 1 + z0)) for zz, xx in np.argwhere(thin)]
    res[g] = dict(판열=int(fp.sum()), 이웃높이차_분포={int(k): v for k, v in sorted(h.items())}, 높이차4이상_면=len(big), 높이차4이상_예=big[:8],
                  높이차3이상_이어진_가장긴벽_칸=longest,
                  단면수=len(asym), 비대칭_중앙=round(float(np.median(asym)), 2), 비대칭_015미만비율=round(float((asym < 0.15).mean()), 2), 좌우폭_예=sides[::8][:8],
                  단면계단높이_분포={int(k): v for k, v in sorted(steps.items())}, 같은높이_연속너비_분포={int(k): v for k, v in sorted(runs.items())},
                  테두리낙하_분포={int(k): v for k, v in sorted(dc.items())}, 테두리낙하_8칸이상=sorted(d10, key=lambda q: -q[3])[:10], 테두리칸=len(drops),
                  양쪽판_한칸벽=thin_xy)
json.dump(res, open(HERE / f'r3_틈벽_{V_}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
for g, r in res.items(): print(g, json.dumps(r, ensure_ascii=False)[:1800])
