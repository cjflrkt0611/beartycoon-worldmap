"""16 B32 검사(QUALITY_BAR): 길 칸 중 양옆 6칸(길에 수직) 자연 지면보다 2칸↑ 높은 칸이 길 따라 16칸↑ 이어진 곳.
길 방향 = 길 마스크 구조 텐서(σ4)의 고유벡터. 양옆 높이 = 수직 5·6·7칸 땅 중앙값(길·물·인공 칸 뺌).
또 한쪽 메움: 한쪽만 3칸↑ 낮고 그쪽 비탈이 1–3칸 안에 급히 떨어지는 곳(옛 기록 FILL 과 겹치는지).
출력 ana16d.npz, ana16d.json"""
import sys, json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import common as CM
D = np.load(HERE/'판독.npz'); OX, OZ = [int(v) for v in D['origin']]
gn = [str(n) for n in D['gnames']]
G = D['G'].astype(np.float32); GB = D['GB']; W = D['W']; ART = D['ART']
A = np.load(HERE/'ana16.npz'); ROAD = A['ROAD']; other = A['other']; bridge_z = A['bridge_z']; REC_FILL = A['REC_FILL']
wet = W > G
dp = np.array([n in ('dirt_path', 'mud_brick_slab') for n in gn]+[False])[GB]
MODE = sys.argv[1] if len(sys.argv) > 1 else '지금'
ROADNOW = dp if MODE == '지금' else (dp | ROAD)   # 지금: 흙길·턱만 / 전체: 옛 길 기록(14-0·14-2·15-0·15-1) 합침
print('모드', MODE, '길 칸', int(ROADNOW.sum()))
m = nd.gaussian_filter(ROADNOW.astype(np.float32), 1.5)
gz, gx = np.gradient(m)
Jxx = nd.gaussian_filter(gx*gx, 4); Jzz = nd.gaussian_filter(gz*gz, 4); Jxz = nd.gaussian_filter(gx*gz, 4)
# 큰 고유값 방향 = 길에 수직(가장자리 기울기 방향)
th = 0.5*np.arctan2(2*Jxz, Jxx-Jzz)
nx, nz = np.cos(th), np.sin(th)
Gx = np.where(nd.binary_dilation(ART, iterations=1) | wet | (G < -900) | ROADNOW, np.nan, G).astype(np.float32)
zs, xs = np.nonzero(ROADNOW & ~wet & ~ART)
h = G[zs, xs]; ux, uz = nx[zs, xs], nz[zs, xs]
def side(sg):
    v = []
    for d in (5, 6, 7):
        zz = np.clip(np.round(zs+sg*uz*d).astype(int), 0, G.shape[0]-1); xx = np.clip(np.round(xs+sg*ux*d).astype(int), 0, G.shape[1]-1)
        v.append(Gx[zz, xx])
    return np.nanmedian(np.stack(v), 0)
import warnings; warnings.simplefilter('ignore')
sa, sb = side(1), side(-1)
da, db = h-sa, h-sb
both = np.minimum(da, db)   # 한쪽이 비면 판정 안 함(NaN 전파)
E = np.full(G.shape, np.nan, np.float32); E[zs, xs] = both
BANK = np.zeros(G.shape, bool); BANK[zs, xs] = np.nan_to_num(both, nan=-9) >= 2
lab, n = nd.label(BANK, structure=np.ones((3, 3)))
objs = nd.find_objects(lab)
rows = []
for k, s in enumerate(objs, 1):
    mm = lab[s] == k
    # 길 따라 길이 = 덩어리 주축 길이
    zz, xx = np.nonzero(mm); X = xx+s[1].start+OX; Z = zz+s[0].start+OZ
    if len(X) < 8: continue
    P = np.stack([X, Z], 1).astype(float); c = P.mean(0); _, sv, vt = np.linalg.svd(P-c, full_matrices=False); t = (P-c)@vt[0]
    ln = float(t.max()-t.min()+1)
    if ln < 16: continue
    cx, cz = int(np.median(X)), int(np.median(Z))
    e = E[s][mm]
    rows.append(dict(번호=k, 칸=int(mm.sum()), 길이=round(ln), 가운데=[cx, cz], x0=int(X.min()), x1=int(X.max()), z0=int(Z.min()), z1=int(Z.max()),
                     높이_평균=round(float(np.nanmean(e)), 2), 높이_최대=float(np.nanmax(e)), 다른상자_마을=round(float(other[s][mm].mean()), 2),
                     다리둘레=round(float(bridge_z[s][mm].mean()), 2), 상자=CM.box_of(cx, cz)))
rows.sort(key=lambda r: -r['칸'])
mine = [r for r in rows if r['다른상자_마을'] < 0.5 and r['다리둘레'] < 0.5]
print('B32 위반(길 따라 16칸↑)', len(rows), '그중 내 몫', len(mine), '칸', sum(r['칸'] for r in mine))
for r in rows: print(r['번호'], r['칸'], '길이', r['길이'], r['가운데'], f"x{r['x0']}-{r['x1']} z{r['z0']}-{r['z1']}", '평균', r['높이_평균'], '최대', r['높이_최대'], r['상자'], '다른', r['다른상자_마을'], '다리', r['다리둘레'])
# 한쪽만 높은 곳(참고): 한쪽 3↑ 낮고 다른 쪽 ≥ -1
one = (np.fmax(da, db) >= 3) & (np.fmin(da, db) < 2) & (np.fmin(da, db) >= -1)
ONE = np.zeros(G.shape, bool); ONE[zs, xs] = np.nan_to_num(one, nan=0) > 0
print('한쪽만 3↑ 낮은 길 칸(다른 쪽은 거의 같은 높이)', int(ONE.sum()), '그중 옛 메움 기록 둘레', int((ONE & nd.binary_dilation(REC_FILL, iterations=4)).sum()))
json.dump(dict(전체=rows, 내몫=mine), open(HERE/f'ana16d_{MODE}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
np.savez_compressed(HERE/f'ana16d_{MODE}.npz', E=E.astype(np.float16), BANK=BANK, ONE=ONE, nx=nx.astype(np.float16), nz=nz.astype(np.float16), origin=np.array([OX, OZ]))
