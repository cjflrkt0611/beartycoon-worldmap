"""06-10 질감 이음매 조사(읽기만): 지면 거칠기(높이 − σ4 평활의 절댓값, σ8 평균) 지도 → 곧은 질감 경계.
X(또는 Z) 축 줄 x에서 왼쪽(x−28..x−6)과 오른쪽(x+6..x+28) 거칠기 비가 2.2배↑(작은 쪽 0.15↑)이고 같은 방향으로 96칸↑ 이어지는 줄.
출력: QA/06-10_질감조사_<tag>.json, Editing/06-10_거칠기_<tag>.npy(4칸 축소), Preview/06-10_조사_거칠기_<tag>.png"""
import sys, json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'; QA = WS/'QA'; PV = WS/'Preview'
tag = '후' if '후' in sys.argv else '전'
A = np.load(ED/f'06-10_{tag}판독.npz')
g = A['g'].astype(np.float32); fl = A['fl'].astype(np.int32)
water = (fl > A['g']) & ~A['flv']; land = ~water & (A['g'] > -64)
gf = np.where(land, g, nd.gaussian_filter(g, 4))
R = nd.gaussian_filter(np.abs(gf-nd.gaussian_filter(gf, 4)), 8)
R[~land] = np.nan
# 4칸 축소
s = 4
Rs = np.nanmean(R[:R.shape[0]//s*s, :R.shape[1]//s*s].reshape(R.shape[0]//s, s, R.shape[1]//s, s), axis=(1, 3))
np.save(ED/f'06-10_거칠기_{tag}.npy', Rs.astype(np.float32))
H, W = Rs.shape
OUT = []
def scan(axis):
    a = Rs if axis == 1 else Rs.T
    n0, n1 = a.shape
    lo = np.full(a.shape, np.nan); hi = np.full(a.shape, np.nan)
    L = np.nanmean(np.stack([np.roll(a, k, axis=1) for k in range(2, 8)]), 0)      # 왼쪽 8–28칸
    Rr = np.nanmean(np.stack([np.roll(a, -k, axis=1) for k in range(2, 8)]), 0)    # 오른쪽
    mn = np.fmin(L, Rr); mx = np.fmax(L, Rr)
    cand = (mx >= 2.2*mn) & (mx >= 0.15) & np.isfinite(mn)
    cand[:, :8] = False; cand[:, -8:] = False
    sgn = np.where(Rr > L, 1, -1)
    for sg in (1, -1):
        m = cand & (sgn == sg)
        # 같은 x 줄에서 세로로 이어진 구간(틈 2칸 허용) + 옆 1칸 흔들림 허용
        mm = nd.binary_closing(m, structure=np.ones((3, 1), bool)) | m
        mm = nd.maximum_filter(mm, size=(1, 3))
        lab, n = nd.label(mm, structure=np.array([[0, 1, 0], [0, 1, 0], [0, 1, 0]]))
        for k, sl in enumerate(nd.find_objects(lab)):
            if sl is None: continue
            zs, xs = sl
            length = (zs.stop-zs.start)*s
            if length < 96: continue
            sub = (lab[sl] == k+1) & m[sl]
            if sub.sum() < 0.5*(zs.stop-zs.start): continue
            xc = int(np.median(np.nonzero(sub)[1]))+xs.start
            ratio = float(np.nanmedian((mx/np.where(mn > 0, mn, np.nan))[sl][sub]))
            e = dict(축='X' if axis == 1 else 'Z', 선=int(xc*s), 시작=int(zs.start*s), 끝=int(zs.stop*s), 길이=int(length), 거칠기비=round(ratio, 2), 거친쪽='+' if sg > 0 else '-')
            OUT.append(e)
scan(1); scan(0)
# 같은 줄 근처(±16칸) 겹치는 것 합치기
OUT.sort(key=lambda e: (e['축'], e['선'], e['시작']))
M = []
for e in OUT:
    if M and M[-1]['축'] == e['축'] and abs(M[-1]['선']-e['선']) <= 16 and e['시작'] <= M[-1]['끝']+32 and M[-1]['거친쪽'] == e['거친쪽']:
        M[-1]['끝'] = max(M[-1]['끝'], e['끝']); M[-1]['길이'] = M[-1]['끝']-M[-1]['시작']; M[-1]['거칠기비'] = max(M[-1]['거칠기비'], e['거칠기비'])
    else: M.append(dict(e))
M.sort(key=lambda e: -e['길이']*e['거칠기비'])
(QA/f'06-10_질감조사_{tag}.json').write_text(json.dumps(dict(줄수=len(M), 총길이=sum(e['길이'] for e in M), 줄=M), ensure_ascii=False, indent=1), encoding='utf8')
print('질감 이음매', len(M), '총길이', sum(e['길이'] for e in M))
for e in M[:25]: print(e)
from PIL import Image
v = np.nan_to_num(Rs, nan=0); img = np.clip(v/1.2, 0, 1)
rgb = (np.dstack([img, img, img])*255).astype(np.uint8)
for e in M:
    if e['축'] == 'X': rgb[e['시작']//s:e['끝']//s, max(0, e['선']//s-1):e['선']//s+2] = [255, 30, 30]
    else: rgb[max(0, e['선']//s-1):e['선']//s+2, e['시작']//s:e['끝']//s] = [255, 30, 30]
Image.fromarray(rgb).save(PV/f'06-10_조사_거칠기_{tag}.png')
