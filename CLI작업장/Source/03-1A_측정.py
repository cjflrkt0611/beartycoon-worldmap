"""03-1A 측정: 판독 결과(Editing/03-1A_*.npy)로 해안선·랜드마크 범위를 구한다. 월드는 열지 않는다.
출력: Editing/03-1A_현황.npz (ground, top, fluid, cls, lava, sea, land, coastZ, 마스크들), 표준출력 수치
"""
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi  # 있으면 사용

WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'
g = np.load(ED/'03-1A_ground.npy').astype(np.int32)
top = np.load(ED/'03-1A_top.npy').astype(np.int32)
fl = np.load(ED/'03-1A_fluid.npy').astype(np.int32)
cls = np.load(ED/'03-1A_cls.npy'); lava = np.load(ED/'03-1A_lava.npy')
H, W = g.shape
wet = fl > g
print('유체 표면 Y 빈도(물):', np.unique(fl[wet & ~lava], return_counts=True))
# 바다 = Z=0 가장자리와 연결된 물 칸
lab, n = ndi.label(wet & ~lava)
edge_ids = set(np.unique(lab[0, :])) - {0}
sea = np.isin(lab, list(edge_ids))
land = ~sea
print('바다 표면 Y:', np.unique(fl[sea], return_counts=True))
# 해안선: X마다 북쪽에서 처음 육지가 되는 Z (바다 연결 성분 기준, Z 0-2047)
coastZ = np.full(W, -1)
for x in range(W):
    col = land[:, x]
    idx = np.nonzero(col)[0]
    coastZ[x] = idx[0] if len(idx) else H
# 육지 쪽 연속 육지 시작점(만 안에서 섬 제외): 바다가 마지막으로 나타나는 Z+1
lastsea = np.array([ (np.nonzero(sea[:, x])[0].max()+1 if sea[:, x].any() else 0) for x in range(W)])
print('\n== 해안선 (X: 첫 육지Z / 마지막 바다Z+1, 해안 50블록 안쪽 지반Y, 200 안쪽 Y) ==')
for x in range(0, W, 100):
    z = lastsea[x]
    y50 = g[min(z+50, H-1), x]; y200 = g[min(z+200, H-1), x]
    print(f'X{x:5d}  첫육지 {coastZ[x]:5d}  해안 {z:5d}  Y@+50 {y50:4d}  Y@+200 {y200:4d}')
np.save(ED/'03-1A_coast.npy', lastsea)
np.savez_compressed(ED/'03-1A_현황_tmp.npz', sea=sea, coast=lastsea)

def box(m, name):
    zz, xx = np.nonzero(m)
    if not len(zz): print(name, '없음'); return
    i = np.argmax(g[m])
    print(f'{name}: X{xx.min()}–{xx.max()} Z{zz.min()}–{zz.max()}  칸{len(zz)}  최고Y {g[zz[i],xx[i]]} @({xx[i]},{zz[i]})')

print('\n== 랜드마크 ==')
# 화산: (1053,1204) 포함 Y>=100 성분
for thr in (90, 100, 120):
    lab, _ = ndi.label(g >= thr); c = lab[1204, 1053]
    box(lab == c, f'화산 원뿔 Y>={thr}')
box(lava & wet, '용암 유체 전체')
lv = lava & wet; lab, n = ndi.label(ndi.binary_dilation(lv, iterations=8))
for i in range(1, n+1):
    zz, xx = np.nonzero((lab == i) & lv)
    print(f'  용암군 {i}: X{xx.min()}–{xx.max()} Z{zz.min()}–{zz.max()} 칸{len(zz)}')
# 황혼 운석호: 내륙 물
lab, n = ndi.label(wet & ~lava & ~sea)
sizes = ndi.sum(np.ones_like(g), lab, range(1, n+1))
for i in np.argsort(-sizes)[:12]:
    zz, xx = np.nonzero(lab == i+1)
    print(f'  내륙물 {i+1}: X{xx.min()}–{xx.max()} Z{zz.min()}–{zz.max()} 칸{int(sizes[i])} 수면Y {np.median(fl[zz,xx]):.0f}')
# 황혼 링 (Y>=110, X2000-3600)
m = np.zeros_like(land); m[:, 2000:3600] = True
box(m & (g >= 110), '황혼 외륜 Y>=110')
box(m & (g >= 90), '황혼 외륜 Y>=90')
# 툰드라 고지 Y>=100, X3400-5000
m = np.zeros_like(land); m[:, 3400:5000] = True
box(m & (g >= 100) & (np.arange(H)[:, None] < 1330), '툰드라 Y>=100 (Z<1330)')
box(m & (g >= 200) & (np.arange(H)[:, None] < 1330), '툰드라 Y>=200 (Z<1330)')
# 인공 블록(cls 8)과 얼음(cls 2)
box(cls == 8, '인공 재질 전체')
lab, n = ndi.label(ndi.binary_dilation(cls == 8, iterations=6))
sizes = ndi.sum(cls == 8, lab, range(1, n+1))
for i in np.argsort(-sizes)[:25]:
    zz, xx = np.nonzero((lab == i+1) & (cls == 8))
    print(f'  인공군: X{xx.min()}–{xx.max()} Z{zz.min()}–{zz.max()} 칸{len(zz)} Y{g[zz,xx].min()}–{g[zz,xx].max()}')
ice = (cls == 2) & ~wet
lab, n = ndi.label(ndi.binary_dilation(ice, iterations=3))
sizes = ndi.sum(ice, lab, range(1, n+1))
print('얼음 지반 군(상위):')
for i in np.argsort(-sizes)[:15]:
    zz, xx = np.nonzero((lab == i+1) & ice)
    print(f'  얼음군: X{xx.min()}–{xx.max()} Z{zz.min()}–{zz.max()} 칸{len(zz)} Y{g[zz,xx].min()}–{g[zz,xx].max()}')
# 구조물·나무 높이차
tall = (top - g) >= 8
print('top-ground>=8 칸', int(tall.sum()))
# 바람 고원 (Z>1300, X4500-5600, Y>=180)
m = np.zeros_like(land); m[1300:, 4500:5700] = True
lab, n = ndi.label(m & (g >= 180))
sizes = ndi.sum(np.ones_like(g), lab, range(1, n+1))
for i in np.argsort(-sizes)[:6]:
    mm = lab == i+1; zz, xx = np.nonzero(mm); hv = g[mm]
    print(f'  고원: X{xx.min()}–{xx.max()} Z{zz.min()}–{zz.max()} 칸{len(zz)} 중앙Y {np.median(hv):.0f} p95 {np.percentile(hv,95):.0f} 최고 {hv.max()} 중심({xx.mean():.0f},{zz.mean():.0f})')
# 3차 산맥: X4600-4900 열의 Z별 능선
print('\n== 3차 산맥 단면 (Z별 X4550-4900 최고) ==')
for z in range(250, 1400, 50):
    row = g[z, 4500:4950]; i = row.argmax()
    print(f'Z{z}: 최고 Y{row.max()} @X{4500+i}')
print('\n== 툰드라 북벽 (X별 Z200-700 최고) ==')
for x in range(3400, 5000, 100):
    col = g[150:800, x]; i = col.argmax()
    print(f'X{x}: 최고 Y{col.max()} @Z{150+i}')
print('\n== 북부 저지대 높이 (해안~화산/황혼/툰드라) 샘플 ==')
for x in range(200, 6000, 200):
    zc = lastsea[x]; prof = [g[min(zc+d, H-1), x] for d in (0, 100, 200, 300, 400, 600, 800, 1000)]
    print(f'X{x}: 해안Z{zc} 내륙 0/100/200/300/400/600/800/1000 → {prof}')
