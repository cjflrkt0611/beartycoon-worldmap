# 들끼리·앞서 쓴 들(1c·4·로비 서쪽)과 만나는 곳의 턱
from fld import *
W = np.zeros((6000, 6000), np.uint8); HV = np.full((6000, 6000), -1, np.int16); ids = {}
for i, k in enumerate(F, 1):
    hb, hv, D, M = geo(k); X0, Z0, _, _ = META[k]; s = slice(Z0, Z0+D.shape[0]), slice(X0, X0+D.shape[1]); HV[s] = hv; W[s][D] = i; ids[i] = NAME[k]
for i, f in ((8, '칸_1c'), (9, '칸_4'), (10, None)):
    ids[i] = {8: '1c', 9: '4', 10: '로비 서쪽'}[i]
    if f: q = np.load(E16/f'평야/{f}.npz', allow_pickle=True); x, z = q['x'].astype(int), q['z'].astype(int)
    else: c = json.load(open(E16/'평야/평야시안_합친_칸.json', encoding='utf8')); c = c['칸'] if isinstance(c, dict) else c; x, z = np.array([a['x'] for a in c]), np.array([a['z'] for a in c])
    m = W[z, x] == 0; W[z[m], x[m]] = i
for i in ids:
    for j in ids:
        if j <= i: continue
        a, b = W == i, W == j; zz, xx = np.nonzero(a)
        n = nd.binary_dilation(a[:, :], iterations=1) & b if True else None; k = int(n.sum())
        if not k: continue
        st = 0; mx = 0; ex = []
        for ax in (0, 1): d = np.abs(np.diff(HV.astype(int), axis=ax)); p = (np.delete(a, -1, ax) & np.delete(b, 0, ax)) | (np.delete(b, -1, ax) & np.delete(a, 0, ax)); v = (HV[:-1] if ax == 0 else HV[:, :-1]) >= 0; w = (HV[1:] if ax == 0 else HV[:, 1:]) >= 0; q = p & v & w & (d > 1); st += int(q.sum()); ex += np.argwhere(q)[:3].tolist()
        print(ids[i], '–', ids[j], '맞닿은 열', k, '2칸↑ 턱', st, ex, flush=True)
