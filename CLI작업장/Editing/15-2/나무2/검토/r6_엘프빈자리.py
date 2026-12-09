"""독립 검토 6: A(가는 나무 빼기) 뒤 엘프 숲 빈자리 — 수관 덮임 전/후, 새로 트인 땅 무리 크기, 빼는 나무 자리의 줄·격자 모양,
그림(위에서, 1칸=1픽셀, 새로 트인 땅 빨강). 세계 쓰기 0.  python -I -X utf8 r6_엘프빈자리.py"""
import os, json, collections, importlib.util
import numpy as np, scipy.ndimage as nd
from scipy.spatial import cKDTree
from PIL import Image
H = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-2\나무2'; OUT = os.path.join(H, '검토')
sp = importlib.util.spec_from_file_location('s3b', os.path.join(H, 's3b_고목.py')); S = importlib.util.module_from_spec(sp); sp.loader.exec_module(S)
io, L = S.io, S.L
A = json.load(open(os.path.join(H, 'plan_엘프가는나무빼기.json'), encoding='utf8'))['칸']
ax = np.array([c['x'] for c in A]); ay = np.array([c['y'] for c in A]); az = np.array([c['z'] for c in A]); af = [c['후'] for c in A]
X0, Z0, X1, Z1 = int(ax.min()) // 16 * 16, int(az.min()) // 16 * 16, int(ax.max()) // 16 * 16 + 15, int(az.max()) // 16 * 16 + 15
print('범위', X0, Z0, X1, Z1, flush=True)
W, Hh = X1 - X0 + 1, Z1 - Z0 + 1
cov0 = np.zeros((Hh, W), bool); cov1 = np.zeros((Hh, W), bool); img0 = np.zeros((Hh, W, 3), np.uint8); img1 = np.zeros((Hh, W, 3), np.uint8)
aid = np.array([S.pkey(s) for s in af])
for zz in range(Z0, Z1 + 1, 256):
    for xx in range(X0, X1 + 1, 256):
        x2, z2 = min(xx + 255, X1), min(zz + 255, Z1)
        m = (ax >= xx) & (ax <= x2) & (az >= zz) & (az <= z2)
        if not m.any(): continue
        V0, (OX, OZ) = L.read_box(xx, zz, x2, z2); V1 = V0.copy()
        V1[ay[m] + 64, az[m] - OZ, ax[m] - OX] = aid[m]
        K = S.luts(); Hg = S.ground(V0, K)
        yy = np.arange(V0.shape[0])[:, None, None]
        for V, cv, im in ((V0, cov0, img0), (V1, cov1, img1)):
            c = ((K['LF'][V] | K['LOG'][V]) & (yy > Hg[None])).any(0)
            cv[zz - Z0:z2 - Z0 + 1, xx - X0:x2 - X0 + 1] = c[:z2 - zz + 1, :x2 - xx + 1]
            inv = K['A'] | K['SOFT']
            im[zz - Z0:z2 - Z0 + 1, xx - X0:x2 - X0 + 1] = S.top_arr(V, inv)[:z2 - zz + 1, :x2 - xx + 1]
        print('창', xx, zz, flush=True)
mk = np.load(os.path.join(H, '..', '나무', '마스크_엘프.npz')); M = mk['M']; mo = mk['origin']
MM = np.zeros((Hh, W), bool)
a, b = max(X0, mo[0]), min(X1 + 1, mo[0] + M.shape[1]); c, d = max(Z0, mo[1]), min(Z1 + 1, mo[1] + M.shape[0])
MM[c - Z0:d - Z0, a - X0:b - X0] = M[c - mo[1]:d - mo[1], a - mo[0]:b - mo[0]] > 0
res = collections.OrderedDict()
res['엘프범위_수관덮임_전'] = round(float(cov0[MM].mean()), 3); res['엘프범위_수관덮임_후'] = round(float(cov1[MM].mean()), 3)
new = cov0 & ~cov1 & MM
lab, n = nd.label(new); sz = np.bincount(lab.ravel())[1:]
res['새로트인땅_칸'] = int(new.sum()); res['새로트인땅_무리'] = int(n)
res['새로트인땅_무리크기_분위(50,90,99,최대)'] = [float(np.percentile(sz, q)) for q in (50, 90, 99)] + [int(sz.max())] if n else None
# 트인 땅(전후) 큰 무리: 덮이지 않은 땅 무리 중 100칸 넘는 것 수
op0 = ~cov0 & MM; op1 = ~cov1 & MM
l0, n0 = nd.label(op0); l1, n1 = nd.label(op1)
s0 = np.bincount(l0.ravel())[1:]; s1 = np.bincount(l1.ravel())[1:]
res['트인땅무리_200칸넘음_전'] = int((s0 > 200).sum()); res['트인땅무리_200칸넘음_후'] = int((s1 > 200).sum())
res['트인땅무리_최대_전'] = int(s0.max()) if n0 else 0; res['트인땅무리_최대_후'] = int(s1.max()) if n1 else 0
# 64칸 창별 덮임 줄어든 폭
dd = []
for z in range(0, Hh - 63, 64):
    for x in range(0, W - 63, 64):
        m = MM[z:z + 64, x:x + 64]
        if m.sum() < 2000: continue
        dd.append((float(cov0[z:z + 64, x:x + 64][m].mean() - cov1[z:z + 64, x:x + 64][m].mean()), x + X0, z + Z0, float(cov1[z:z + 64, x:x + 64][m].mean())))
dd.sort(reverse=True)
res['64창_덮임줄어듦_큰5'] = [(round(a_, 3), b_, c_, round(d_, 3)) for a_, b_, c_, d_ in dd[:5]]
# 빼는 나무 자리 모양
R = json.load(open(os.path.join(H, '빼는나무.json'), encoding='utf8'))
p = np.array([(q['x'], q['z']) for q in R], float); kt = cKDTree(p); dn, _ = kt.query(p, k=2); nn = dn[:, 1]
res['빼는나무_가까운거리'] = dict(최소=float(nn.min()), 중앙=float(np.median(nn)), 변동계수=round(float(nn.std() / nn.mean()), 3))
pr = kt.query_pairs(float(np.percentile(nn, 75)), output_type='ndarray')
ang = (np.degrees(np.arctan2(p[pr[:, 1], 1] - p[pr[:, 0], 1], p[pr[:, 1], 0] - p[pr[:, 0], 0])) % 180).astype(int)
res['빼는나무_이웃방향(15°칸)'] = np.histogram(ang, bins=12, range=(0, 180))[0].tolist()
xm = p[:, 0] % 128; zm = p[:, 1] % 128
res['빼는나무_창경계4칸안_비율'] = round(float(((np.minimum(xm, 128 - xm) < 4) | (np.minimum(zm, 128 - zm) < 4)).mean()), 3)
json.dump(res, open(os.path.join(OUT, 'r6_결과.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
print(json.dumps(res, ensure_ascii=False, default=str))
# 그림: 후 위 그림에 새로 트인 땅 빨강, 1/2 축소
vis = img1.copy(); vis[new] = (230, 30, 30)
Image.fromarray(vis).resize((W // 2, Hh // 2), Image.BOX).save(os.path.join(OUT, 'r6_엘프_새로트인땅.png'))
# 덮임 가장 줄어든 64창 둘레 확대(전/후)
if dd:
    _, bx, bz, _ = dd[0]; x, z = bx - X0 - 64, bz - Z0 - 64
    x, z = max(x, 0), max(z, 0)
    a0 = img0[z:z + 192, x:x + 192]; a1 = img1[z:z + 192, x:x + 192]
    can = np.full((192, 192 * 2 + 6, 3), 255, np.uint8); can[:, :192] = a0; can[:, 198:] = a1
    Image.fromarray(can).resize((can.shape[1] * 3, 192 * 3), Image.NEAREST).save(os.path.join(OUT, f'r6_엘프_확대_{bx}_{bz}.png'))
print('끝')
