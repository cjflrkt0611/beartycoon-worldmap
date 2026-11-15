"""05-0B2 조사(읽기만): 전 판독 = 05-0B1 적용후 판독(B2 리전) 같은지, B2 창의 지역·바이옴·바닥 재질 구성, 화산 재질, 용암·구조물·길 위치.
출력: QA/05-0B2_조사.json. 실행: python -I Source/05-0B2_조사.py"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy import ndimage as ndi
from b50_공통 import *
A, na, ba = load_read('05-0B2_전'); P, np_, bp = load_read('05-0B1_적용후')
out = {}
sl = (slice(0, 2048), slice(0, 2048))
NA = np.array(na, dtype=object); NP = np.array(np_, dtype=object)
out['전=B1후(B2창)'] = {k: int((NA[A[k][sl]] != NP[P[k][sl]]).sum()) if k in ('gid', 'cov', 'tid') else int((A[k][sl] != P[k][sl]).sum()) for k in ('g', 'gid', 'cov', 'fl', 'tid')}
RM = region_map()[0]
W = (slice(0, 2560), slice(0, 2048))
rm = RM[W]; g = A['g'][W]; fl = A['fl'][W]; land = (g > -64) & (fl <= g)
gid = NA[A['gid'][W]]; cov = NA[A['cov'][W]]; bio = np.array(ba, dtype=object)[A['bio'][W]]
def comp(arr, m, k=14):
    v, c = np.unique(arr[m], return_counts=True); s = c.sum()
    return {a: round(100*b/s, 2) for a, b in sorted(zip(v, c), key=lambda q: -q[1])[:k]}
out['지역칸(육지)'] = {RNAME.get(int(k), str(k)): int(((rm == k) & land).sum()) for k in np.unique(rm[land])}
out['지역별'] = {}
for k in np.unique(rm[land]):
    m = (rm == k) & land
    if m.sum() < 5000: continue
    zz, xx = np.nonzero(m)
    out['지역별'][RNAME.get(int(k), str(k))] = dict(칸=int(m.sum()), 상자=[int(xx.min()), int(zz.min()), int(xx.max()), int(zz.max())], 바닥=comp(gid, m), 덮개=comp(cov, m, 10), 바이옴=comp(bio, m, 10),
                                                 높이분위=[int(q) for q in np.quantile(g[m], [0, .1, .5, .9, 1])])
lava = np.isin(NA[A['flv'][W]] if A['flv'].dtype != np.int16 else np.zeros(1), ['lava']) if False else None
out['flv값'] = [int(v) for v in np.unique(A['flv'][W])[:20]]
out['바이옴목록'] = list(ba)
# 화산 지역 상세
m1 = (rm == 1) & land
out['화산_높이최고'] = dict(y=int(g[m1].max()), x=int(np.argwhere(np.where(m1, g, -999) == g[m1].max())[0][1]), z=int(np.argwhere(np.where(m1, g, -999) == g[m1].max())[0][0]))
# 물(fl>g) 중 용암 판정: 판독기 flv?
(QA/'05-0B2_조사.json').write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding='utf8')
print(json.dumps(out, ensure_ascii=False, default=str)[:6000])
