"""1:1.2 초과 칸(8블록 기준선, 마스크·경사로 5칸 밖)을 5차·6차로 지역별 비교. 읽기 전용.
실행: python -I Source/03-1B_6차급경사.py"""
from pathlib import Path
import json
import numpy as np
from scipy import ndimage as ndi
WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'
z = np.load(ED/'03-1A_현황.npz'); g0 = z['ground'].astype(int); sea = z['sea']
pm = np.load(ED/'03-1A_보존마스크3.npz'); pres = pm['preserve']; names = list(pm['names'])
RANGE_M = pm[f"m{names.index('3차 산맥 능선띠 ±60')}"]
H, W = g0.shape; ZZ, XX = np.mgrid[0:H, 0:W]
drange = ndi.distance_transform_edt(~RANGE_M)
def slope8(h):
    hf = ndi.uniform_filter(h.astype(float), 3)
    gx = (np.roll(hf, -4, 1)-np.roll(hf, 4, 1))/8; gz = (np.roll(hf, -4, 0)-np.roll(hf, 4, 0))/8
    return np.hypot(gx, gz)
out = {}
for nm, f, aux in (('5차', '03-1A_설계높이.npy', '03-1A_설계5_보조.npz'), ('6차', '03-1A_설계높이_6차.npy', '03-1A_설계6_보조.npz')):
    h = np.load(ED/f).astype(int); RAMP = np.load(ED/aux)['ramp']
    nearfix = ndi.binary_dilation(pres | sea | RAMP, iterations=5)
    bad = (h != g0) & ~nearfix & (slope8(h) > 1/1.2)
    zones = {'3차 산맥 동사면(띠에서 120 안, X≥4700)': (drange <= 120) & (XX >= 4700),
             '핵심 기타(X≥4600)': (drange > 120) & (XX >= 4600),
             '황혼북 깎기 동쪽 경계(X3300–3460)': (XX >= 3300) & (XX < 3460),
             '황혼북 기타(X2000–3300)': (XX >= 2000) & (XX < 3300),
             '화산북(X<2000)': XX < 2000}
    r = {k: int((bad & m).sum()) for k, m in zones.items()}
    s0 = slope8(g0) > 1/1.2; dh = h-g0
    rz = zones['3차 산맥 동사면(띠에서 120 안, X≥4700)']
    r['산맥쪽_현황도급함'] = int((bad & rz & s0).sum()); r['산맥쪽_올림3이하'] = int((bad & rz & (dh <= 3)).sum())
    r['산맥쪽_띠거리분포'] = np.histogram(drange[bad & rz], bins=[0, 10, 20, 40, 60, 90, 120])[0].tolist()
    for (px, pz) in ((4900, 784), (4842, 673), (4862, 1190), (4801, 1470)):
        m = (np.hypot(XX-px, ZZ-pz) < 40)
        r[f'({px},{pz}) 반경40'] = int((bad & m).sum())
    lab, n = ndi.label(ndi.binary_dilation(bad, iterations=3))
    sz = ndi.sum(bad, lab, range(1, n+1)); top = np.argsort(-sz)[:8]+1
    r['큰 무리(X,Z,칸)'] = [[int(XX[lab == i].mean()), int(ZZ[lab == i].mean()), int(sz[i-1])] for i in top]
    out[nm] = r
print(json.dumps(out, ensure_ascii=False, indent=1))
(ED/'03-1B_6차_급경사비교.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
