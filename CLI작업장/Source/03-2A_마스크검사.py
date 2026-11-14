"""03-2A 1단계 검사(읽기만): 판독 검증 + W 마스크·owner 마스크가 W07 좌표와 맞는지.
- 판독 검증: 03:00 지도 판독(9차 반영 전)과 9차 변경 리전 밖에서 지반 Y가 같은지
- owner 마스크: 지역별 bbox·면적, 섬은 owner 안 실제 육지 비율(2단계 섬 이동 반영 여부)
- W 마스크: W별 면적·bbox, 지역 본체와 겹침, 바다/육지 비율, 미지정 육지(본체·W 모두 아닌 육지)
출력: QA/03-2A_마스크검사.json
"""
from pathlib import Path
import json, numpy as np
from scipy import ndimage as ndi
WS = Path(__file__).resolve().parents[1]; ROOT = WS.parent
ED = WS/'Editing'; QA = WS/'QA'
d = np.load(ED/'03-2A_판독.npz'); g = d['g']; fl = d['fl']; gid = d['gid']
names = json.loads((ED/'03-2A_블록이름.json').read_text(encoding='utf8'))
old = np.load(ED/'지도_ground.npy')
chg = [l.strip() for l in (WS/'산출물/03-1B_변경리전.txt').read_text(encoding='utf8').split() if l.strip()]
regmask = np.zeros((6000, 6000), bool)
for nm in chg:
    _, rx, rz, _ = nm.split('.'); rx, rz = int(rx), int(rz)
    regmask[rz*512:rz*512+512, rx*512:rx*512+512] = True
out = {}
out['판독검증'] = dict(변경리전밖_지반다른열=int(((g != old) & ~regmask).sum()), 변경리전안_지반다른열=int(((g != old) & regmask).sum()))
own = np.load(ROOT/'통합월드_W07/Editing/01_owner_W05.npz')['mask']
wz = np.load(ROOT/'통합월드_W07/Editing/01_W구역_W05.npz')['mask']
water = (fl > g)          # 지반 위 유체
sea = water & (fl == 62)  # 해수면(물 블록 Y62) 연결 여부는 아래에서
lab, n = ndi.label(water & (fl == 62))
sizes = ndi.sum(np.ones_like(lab), lab, index=np.arange(1, n+1))
big = np.argmax(sizes)+1
sea = lab == big
out['바다'] = dict(바다열=int(sea.sum()), 기타물열=int((water & ~sea).sum()))
land = ~water
o = {}
for i in range(1, 13):
    m = own == i
    if not m.any(): continue
    zz, xx = np.nonzero(m)
    o[i] = dict(bbox=[int(xx.min()), int(zz.min()), int(xx.max()), int(zz.max())], 면적=int(m.sum()), 육지=int((m & land).sum()), 바다=int((m & sea).sum()), 지반p50=int(np.median(g[m & land])) if (m & land).any() else None)
out['owner'] = o
wr = {}
for i in range(1, 12):
    m = wz == i
    zz, xx = np.nonzero(m)
    wr[i] = dict(bbox=[int(xx.min()), int(zz.min()), int(xx.max()), int(zz.max())], 면적=int(m.sum()), 육지=int((m & land).sum()), 바다=int((m & sea).sum()), 기타물=int((m & water & ~sea).sum()), owner와겹침=int((m & (own > 0)).sum()))
out['W'] = wr
unassigned = land & (own == 0) & (wz == 0)
lab2, n2 = ndi.label(unassigned)
sz2 = ndi.sum(np.ones_like(lab2), lab2, index=np.arange(1, n2+1)) if n2 else np.array([])
cents = ndi.center_of_mass(unassigned, lab2, index=np.arange(1, n2+1)) if n2 else []
order = np.argsort(-sz2)[:15]
out['미지정육지'] = dict(열=int(unassigned.sum()), 덩어리=int(n2), 큰덩어리=[dict(면적=int(sz2[k]), 중심=[int(cents[k][1]), int(cents[k][0])]) for k in order])
# 섬: owner 안 육지가 실제 섬 육지와 맞는지 — 섬 owner(면적 작은 4개) 밖에 있는 '바다 위 육지 덩어리'
seaside_land = land & ~(own > 0)
lab3, n3 = ndi.label(land)
sz3 = ndi.sum(np.ones_like(lab3), lab3, index=np.arange(1, n3+1))
isl = []
for k in np.argsort(-sz3)[:12]:
    m = lab3 == k+1
    if sz3[k] < 20000: break
    zz, xx = np.nonzero(m)
    ow, cnt = np.unique(own[m], return_counts=True)
    isl.append(dict(면적=int(sz3[k]), bbox=[int(xx.min()), int(zz.min()), int(xx.max()), int(zz.max())], owner구성={int(a): int(b) for a, b in zip(ow, cnt)}, W구성={int(a): int(b) for a, b in zip(*np.unique(wz[m], return_counts=True))}))
out['육지덩어리'] = isl
(QA/'03-2A_마스크검사.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
np.save(ED/'03-2A_바다.npy', sea)
print(json.dumps(out, ensure_ascii=False, indent=1)[:6000])
