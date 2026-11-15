"""05-0B2 조사 2(읽기만): 북쪽 눈산(X350–1700 Z200–700) 재질·덮개·눈·03-1 변경(chg9)·바이옴, 화산 고리 띠 재질, 대칭 도장 후보 재질 구성.
출력: QA/05-0B2_조사2.json"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy import ndimage as ndi
from b50_공통 import *
A, na, ba = load_read('05-0B2_전')
NA = np.array(na, dtype=object); BA = np.array(ba, dtype=object)
D = np.load(ED/'03-2A_진단.npz'); chg9 = D['chg9']; core = D['core31']
aux = np.load(ED/'03-1A_설계9_보조.npz'); pres = np.load(ED/'03-1A_보존마스크3.npz')
RM = region_map()[0]
out = {}
def comp(arr, m, k=12):
    v, c = np.unique(arr[m], return_counts=True); s = max(c.sum(), 1)
    return {a: round(100*b/s, 2) for a, b in sorted(zip(v, c), key=lambda q: -q[1])[:k]}
g = A['g'].astype(np.int32); land = (g > -64) & (A['fl'] <= g)
s = (slice(200, 700), slice(350, 1700))
m = land[s] & (RM[s] == 1)
out['북쪽눈산'] = dict(칸=int(m.sum()), 바닥=comp(NA[A['gid'][s]], m), 덮개=comp(NA[A['cov'][s]], m), 바이옴=comp(BA[A['bio'][s]], m), chg9비율=round(float(chg9[s][m].mean()), 3),
                    core비율=round(float(core[s][m].mean()), 3), 높이=[int(q) for q in np.quantile(g[s][m], [0, .1, .5, .9, 1])])
out['aux키'] = {k: int(aux[k][:2048, :2048].sum()) for k in aux.files if aux[k].dtype == bool}
out['pres키'] = {k: int(pres[k][:2048, :2048].sum()) for k in pres.files if pres[k].dtype == bool}
# 눈 덩어리 크기
snow = (NA[A['cov']] == 'snow') | (NA[A['gid']] == 'snow_block') | (NA[A['gid']] == 'powder_snow')
W = (slice(0, 2560), slice(0, 2048)); sn = snow[W] & land[W]
lab, n = ndi.label(sn, structure=np.ones((3, 3))); sz = np.bincount(lab.ravel())[1:]
out['눈'] = dict(칸=int(sn.sum()), 덩어리=int(n), 큰것=sorted(sz.tolist(), reverse=True)[:10], 칸_784미만덩어리=int(sz[sz < 784].sum()))
# 지역별 눈
out['눈_지역'] = {RNAME.get(int(k), str(k)): int((sn & (RM[W] == k)).sum()) for k in np.unique(RM[W][sn])}
out['눈아래바닥'] = comp(NA[A['gid'][W]], sn)
# 고리 띠: 화산 지역 경계 밖 0–200칸
d1 = ndi.distance_transform_edt(RM[W] != 1)
for lo, hi in ((0, 8), (8, 30), (30, 80), (80, 200)):
    mm = land[W] & (d1 > lo) & (d1 <= hi)
    out[f'화산밖거리{lo}-{hi}'] = comp(NA[A['gid'][W]], mm, 8)
d2 = ndi.distance_transform_edt(RM[W] == 1)
for lo, hi in ((0, 8), (8, 30), (30, 80)):
    mm = land[W] & (d2 > lo) & (d2 <= hi)
    out[f'화산안거리{lo}-{hi}'] = comp(NA[A['gid'][W]], mm, 8)
(QA/'05-0B2_조사2.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
print(json.dumps(out, ensure_ascii=False)[:5000])
