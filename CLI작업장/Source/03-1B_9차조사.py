"""03-1B 9차 조사(읽기만): 8차 높이장 경사 분포·급사면 무리, 근접 그림의 어두운 줄, 거친 흙 노면, 3차 산맥길 폭.
실행: python -I Source/03-1B_9차조사.py"""
from pathlib import Path
import json
import numpy as np
from scipy import ndimage as ndi
from PIL import Image
WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'; PV = WS/'Preview'
z = np.load(ED/'03-1A_현황.npz'); g0 = z['ground'].astype(np.int32); sea = z['sea']
h8 = np.load(ED/'03-1A_설계높이_8차.npy').astype(np.int32)
pm = np.load(ED/'03-1A_보존마스크3.npz'); pres = pm['preserve']; names = list(pm['names']); M = [pm[f'm{i}'] for i in range(len(names))]
A8 = np.load(ED/'03-1A_설계8_보조.npz'); RA = A8['range_zone']; NE = A8['ne_shoulder']
A7 = np.load(ED/'03-1A_설계7_보조.npz')
S = np.load(ED/'03-1B_저장후지도.npz'); KEYS = json.loads((ED/'03-1B_블록번호.json').read_text(encoding='utf8'))
NM = np.array([k.split('[')[0].split(':')[-1] for k in KEYS])
H, W = g0.shape; ZZ, XX = np.mgrid[0:H, 0:W]
OUT = {'names': names}
def slope8(h):
    hf = ndi.uniform_filter(h.astype(float), 3)
    gx = (np.roll(hf, -4, 1)-np.roll(hf, 4, 1))/8; gz = (np.roll(hf, -4, 0)-np.roll(hf, 4, 0))/8
    return np.hypot(gx, gz)
s8 = slope8(h8)
presx = pres & ~M[8] & ~M[10]
nearfix = ndi.binary_dilation(presx | sea, iterations=5)
CLIFF = (A7['face_c'] | A7['face_s']); CLIFFZ = ndi.binary_dilation(CLIFF, iterations=3) | A7['talus']
for tag, m in (('산계', RA & ~nearfix), ('NE', NE & ~nearfix)):
    v = s8[m]
    OUT[tag] = dict(칸=int(m.sum()), gt_1_1p2=int((v > 1/1.2).sum()), gt_1_2=int((v > .5).sum()), r2_4=int(((v > .25) & (v <= .5)).sum()), lt4=int((v <= .25).sum()))
st = (s8 > 1/1.2) & RA & ~nearfix
lab, n = ndi.label(ndi.binary_dilation(st, iterations=3))
cl = sorted([[int(XX[lab == k].mean()), int(ZZ[lab == k].mean()), int((st & (lab == k)).sum())] for k in range(1, n+1)], key=lambda t: -t[2])
OUT['급사면무리'] = cl[:25]
# 지역별 1:2보다 가파른 칸(동/서/남/북)
st2 = (s8 > .5) & RA & ~nearfix
for nm, mm in (('서(X<4790)', XX < 4790), ('동', XX >= 4790), ('북Z<700', ZZ < 700), ('중700-1050', (ZZ >= 700) & (ZZ < 1050)), ('남>=1050', ZZ >= 1050)):
    OUT[f'1:2초과_{nm}'] = int((st2 & mm).sum())
# 산계 경계 상자 밖의 이웃 높이
OUT['범위'] = dict(X=[int(XX[RA].min()), int(XX[RA].max())], Z=[int(ZZ[RA].min()), int(ZZ[RA].max())])
# 거친 흙 겉면(저장 월드) 위치: 동선·협곡
TID = S['TIDA']; GA = S['GA']
cd = NM[TID] == 'coarse_dirt'
can = A7['canyon']
OUT['거친흙_겉면칸'] = dict(전체핵심=int((cd & (XX >= 4400) & (ZZ < 2048)).sum()), P1협곡=int((cd & can).sum()))
D = json.loads((ED/'03-1A_동선_8차.json').read_text(encoding='utf8'))
R = np.zeros_like(sea)
for r in D['동선']:
    for x, zc, _ in r['좌표']: R[zc, x] = True
OUT['거친흙_동선칸'] = int((cd & R).sum()); OUT['거친흙_동선3칸안'] = int((cd & ndi.binary_dilation(R, iterations=3)).sum())
# 3차 산맥길 폭(흙길 칸): 길 칸 거리 변환 최대
RD = np.load(ED/'03-1B_8차산맥길.npz'); rb = RD['box']; RK = json.loads((ED/'03-1B_8차산맥길_블록번호.json').read_text(encoding='utf8'))
rnm = np.array([k.split('[')[0].split(':')[-1] for k in RK])
gp = rnm[RD['gid']] == 'dirt_path'
dt = ndi.distance_transform_edt(gp)
OUT['산맥길_흙길칸'] = int(gp.sum()); OUT['산맥길_폭추정(중심선 거리×2)'] = np.percentile(dt[dt > 0], [50, 90, 99]).tolist()
u, c = np.unique(rnm[RD['gid']][ndi.binary_dilation(gp, iterations=2) & ~gp], return_counts=True)
OUT['산맥길_가장자리2칸_재질'] = {str(a): int(b) for a, b in sorted(zip(u, c), key=lambda t: -t[1])[:10]}
u, c = np.unique(rnm[RD['tid']][gp], return_counts=True)
OUT['산맥길_맨위블록'] = {str(a): int(b) for a, b in sorted(zip(u, c), key=lambda t: -t[1])[:10]}
# 어두운 줄: 근접 범위(Z700-1050, X4600-4900)에서 1–3칸 폭 홈(닫힘-원래 ≥2) 칸과 그 겉면 재질
B = (slice(700, 1050), slice(4600, 4900))
gs = GA[B].astype(int)
grv = (ndi.grey_closing(gs, size=(3, 3))-gs >= 1)
u, c = np.unique(NM[TID[B]][grv], return_counts=True)
OUT['근접_홈칸'] = int(grv.sum()); OUT['근접_홈재질'] = {str(a): int(b) for a, b in sorted(zip(u, c), key=lambda t: -t[1])[:8]}
u, c = np.unique(NM[TID[B]], return_counts=True)
OUT['근접_겉면'] = {str(a): int(b) for a, b in sorted(zip(u, c), key=lambda t: -t[1])[:12]}
# 직선 띠 찾기: 설계 경계(ZONE 가장자리)에서 단차 ≥2
e = RA ^ ndi.binary_erosion(RA)
dh = np.zeros_like(h8)
for sh in ((1, 0), (-1, 0), (0, 1), (0, -1)): dh = np.maximum(dh, np.abs(h8-np.roll(h8, sh, (0, 1))))
OUT['근접_단차2이상칸'] = int((dh[B] >= 2).sum())
img = np.zeros(gs.shape+(3,), np.uint8)
img[..., 0] = np.clip((gs-60)*1.2, 0, 255); img[..., 1] = img[..., 0]; img[..., 2] = img[..., 0]
img[grv] = [255, 0, 0]; img[(dh[B] >= 2)] = [0, 160, 255]
img[NM[TID[B]] == 'dirt_path'] = [200, 150, 60]
for nmk, col in (('stone', (90, 90, 90)), ('cobblestone', (60, 60, 60)), ('gravel', (120, 100, 80))): pass
Image.fromarray(img).resize((900, 1050), Image.Resampling.NEAREST).save(WS/'QA/03-1B_9차조사_근접홈.png')
# 어두운 칸(돌·조약돌·자갈) 직선 성분
dark = np.isin(NM[TID[B]], ['cobblestone', 'gravel', 'stone', 'andesite', 'tuff', 'mossy_cobblestone'])
lab2, n2 = ndi.label(dark)
big = []
for k in range(1, n2+1):
    zz_, xx_ = np.nonzero(lab2 == k)
    if len(zz_) < 30: continue
    ext = max(np.ptp(zz_), np.ptp(xx_)); big.append([int(xx_.mean())+4600, int(zz_.mean())+700, len(zz_), int(ext), round(len(zz_)/max(ext, 1), 1)])
OUT['근접_어두운재질_길쭉한성분(x,z,칸,길이,칸/길이)'] = sorted([b for b in big if b[4] < 4 and b[3] > 40], key=lambda t: -t[3])[:10]
print(json.dumps(OUT, ensure_ascii=False, default=int, indent=0))
