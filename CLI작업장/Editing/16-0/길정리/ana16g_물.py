"""16 길 둑 여러 거리 띠 검사: 길 칸마다 수직 양옆을 (3–5), (5–7), (8–12) 칸 띠로 재고 양쪽 다 낮은 정도(min)를 띠별로.
길 = 지금 흙길·턱 ∪ 옛 길 기록. 길 따라 이어진 길이(주축)로 덩어리 정리. 출력 ana16g_물.json, ana16g_물.npz"""
import sys, json, warnings
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import common as CM
warnings.simplefilter('ignore')
D = np.load(HERE/'판독.npz'); OX, OZ = [int(v) for v in D['origin']]
gn = [str(n) for n in D['gnames']]
G = D['G'].astype(np.float32); GB = D['GB']; W = D['W']; ART = D['ART']
A = np.load(HERE/'ana16.npz'); ROADH = A['ROAD']; other = A['other']; bridge_z = A['bridge_z']
wet = W > G
dp = np.array([n in ('dirt_path', 'mud_brick_slab') for n in gn]+[False])[GB]
ROADM = dp | ROADH
m = nd.gaussian_filter(ROADM.astype(np.float32), 1.5); gz, gx = np.gradient(m)
Jxx = nd.gaussian_filter(gx*gx, 4); Jzz = nd.gaussian_filter(gz*gz, 4); Jxz = nd.gaussian_filter(gx*gz, 4)
th = 0.5*np.arctan2(2*Jxz, Jxx-Jzz); nx, nz = np.cos(th), np.sin(th)
Gx = np.where(nd.binary_dilation(ART, iterations=1) | (G < -900) | ROADM, np.nan, np.where(wet, W, G)).astype(np.float32)   # 물 칸은 수면을 땅으로
zs, xs = np.nonzero(ROADM & ~wet & ~ART & (G > -900))
h = G[zs, xs]; ux, uz = nx[zs, xs], nz[zs, xs]
def side(sg, ds):
    v = []
    for d in ds:
        zz = np.clip(np.round(zs+sg*uz*d).astype(int), 0, G.shape[0]-1); xx = np.clip(np.round(xs+sg*ux*d).astype(int), 0, G.shape[1]-1); v.append(Gx[zz, xx])
    return np.nanmedian(np.stack(v), 0)
BANDS = {'가까이3-5': (3, 4, 5), '6칸5-7': (5, 6, 7), '멀리8-12': (8, 10, 12), '아주멀리14-24': (14, 18, 24)}
out = {}
for k, ds in BANDS.items():
    e = np.minimum(h-side(1, ds), h-side(-1, ds)); E = np.full(G.shape, np.nan, np.float32); E[zs, xs] = e; out[k] = E
    print(k, '양쪽 2↑ 칸', int(np.nansum(e >= 2)), '1.5↑', int(np.nansum(e >= 1.5)), '3↑', int(np.nansum(e >= 3)))
EM = np.fmax(np.fmax(np.nan_to_num(out['가까이3-5'], nan=-9), np.nan_to_num(out['6칸5-7'], nan=-9)), np.nan_to_num(out['멀리8-12'], nan=-9))
EFAR = np.nan_to_num(out['아주멀리14-24'], nan=-9)
BANK = EM >= 2
lab, n = nd.label(nd.binary_closing(BANK, np.ones((3, 3))) & ROADM, structure=np.ones((3, 3)))
rows = []
for k, s in enumerate(nd.find_objects(lab), 1):
    mm = (lab[s] == k) & BANK[s]
    if mm.sum() < 10: continue
    zz, xx = np.nonzero(mm); X = xx+s[1].start+OX; Z = zz+s[0].start+OZ
    P = np.stack([X, Z], 1).astype(float); c = P.mean(0); _, sv, vt = np.linalg.svd(P-c, full_matrices=False); t = (P-c)@vt[0]; ln = float(t.max()-t.min()+1)
    if ln < 12: continue
    cx, cz = int(np.median(X)), int(np.median(Z))
    rows.append(dict(번호=k, 칸=int(mm.sum()), 길이=round(ln), 가운데=[cx, cz], x0=int(X.min()), x1=int(X.max()), z0=int(Z.min()), z1=int(Z.max()),
                     높이_평균=round(float(EM[s][mm].mean()), 2), 높이_최대=float(EM[s][mm].max()),
                     띠별={b: round(float(np.nanmean(out[b][s][mm])), 2) for b in BANDS}, 다른상자_마을=round(float(other[s][mm].mean()), 2),
                     다리둘레=round(float(bridge_z[s][mm].mean()), 2), 상자=CM.box_of(cx, cz)))
rows.sort(key=lambda r: -r['칸']*min(r['높이_평균'], 6))
mine = [r for r in rows if r['다른상자_마을'] < 0.5 and r['다리둘레'] < 0.5]
print('덩어리', len(rows), '내 몫', len(mine))
for r in mine: print(r['번호'], r['칸'], '길이', r['길이'], r['가운데'], '평균', r['높이_평균'], '최대', r['높이_최대'], r['띠별'])
print('뺀 것'); [print(' ', r['번호'], r['칸'], r['가운데'], r['높이_평균'], r['상자'], r['다른상자_마을'], r['다리둘레']) for r in rows if r not in mine]
json.dump(dict(내몫=mine, 전체=rows), open(HERE/'ana16g_물.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
np.savez_compressed(HERE/'ana16g_물.npz', EM=EM.astype(np.float16), BANK=BANK, lab=lab.astype(np.int32), origin=np.array([OX, OZ]))
