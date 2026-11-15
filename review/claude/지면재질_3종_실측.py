"""안산암·포드졸(회백토)·거친 흙 지면 분포 실측 (05-0A2 적용후 전체 판독)"""
import os, sys, json, numpy as np
from scipy import ndimage as ndi
from PIL import Image
B = os.path.join(os.path.expanduser('~'), 'Desktop', '베어타이쿤 월드맵'); E = os.path.join(B, 'CLI작업장', 'Editing')
D = os.path.dirname(os.path.abspath(__file__))
d = np.load(os.path.join(E, '05-0A2_적용후판독.npz'))
names = json.load(open(os.path.join(E, '05-0A2_적용후블록이름.json'), encoding='utf-8'))
g = d['g'].astype(np.float32); gid = d['gid']; flv = d['flv']; cov = d['cov']
R = np.load(os.path.join(E, '05-0A_실측.npz'))['R']
idx = {n: i for i, n in enumerate(names)}
land = ~flv & (g > 0)
sl = np.hypot(*np.gradient(ndi.gaussian_filter(g, 1.5)))
RN = {}
try:
    sys.path.insert(0, os.path.join(B, 'CLI작업장', 'Source'))
    import b50_공통 as c
    RN = getattr(c, 'REGION_NAMES', {}) or {}
except Exception as e:
    print('지역 이름 못 읽음', e)
tot = land.sum(); print('육지 열', int(tot))
grass = gid == idx.get('grass_block', -1)
print('잔디', round(100 * (grass & land).sum() / tot, 1), '%')
out = {}
for m in ('andesite', 'podzol', 'coarse_dirt', 'stone', 'gravel', 'dirt', 'rooted_dirt', 'moss_block'):
    if m not in idx: continue
    k = (gid == idx[m]) & land
    n = int(k.sum())
    flat = int((k & (sl < 0.3)).sum()); steep = int((k & (sl >= 0.7)).sum())
    lab, nl = ndi.label(k); sz = np.bincount(lab.ravel())[1:]
    big = int((sz >= 600).sum()); bigcells = int(sz[sz >= 600].sum())
    # 평지 덩어리: 덩어리 평균 경사 < 0.3 이고 600칸 이상
    if nl:
        msl = ndi.mean(sl, lab, np.arange(1, nl + 1))
        flatbig = int(((sz >= 600) & (msl < 0.3)).sum()); flatbigcells = int(sz[(sz >= 600) & (msl < 0.3)].sum())
    else:
        flatbig = flatbigcells = 0
    byr = {}
    for r in np.unique(R[k]):
        byr[int(r)] = int((k & (R == r)).sum())
    top = sorted(byr.items(), key=lambda t: -t[1])[:5]
    out[m] = dict(n=n, pct=round(100 * n / tot, 2), flat_pct=round(100 * flat / max(n, 1), 1), steep_pct=round(100 * steep / max(n, 1), 1),
                  blobs=int(nl), big600=big, big600_cells=bigcells, flat_big=flatbig, flat_big_cells=flatbigcells, regions=top)
    print(m, out[m])
json.dump(out, open(os.path.join(D, 'mat3.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
# 지도: 3종 색칠 (1px = 4블록)
col = np.full(g.shape + (3,), 0, np.uint8)
col[land] = (95, 150, 70); col[~land] = (40, 70, 140)
col[(gid == idx['andesite']) & land] = (235, 235, 235)
col[(gid == idx['podzol']) & land] = (150, 60, 200)
col[(gid == idx['coarse_dirt']) & land] = (240, 140, 20)
Image.fromarray(col[::3, ::3]).save(os.path.join(D, 'mat3_map.png'))
print('regions sample', np.unique(R)[:20])
