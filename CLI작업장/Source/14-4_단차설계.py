"""14-4 바람 고원 하단 잔물결 다듬기 설계(12/06 사용자 "고원 하단부분의 지면이 매우 불규칙적으로 파도치고 있는데, 자연스럽게 단차조정", 구역 = 그림의 빨간 선 안 "네, 그 구역").
구역: 여섯 고원 덩이(윗면 Y200↑) 가장자리에서 90칸 안의 낮은 땅(Y200 아래), 물 뺌.
목표 높이 = 둘레 낮은 땅의 가우스 평균(σ=SIG, 고원 윗면 빼고 계산) → 지름 10–20칸 잔물결만 펴지고 큰 언덕·골은 남음.
잠금(바뀜 0, 둘레 RAMP칸에 걸쳐 서서히): 인공 블록 열+3, 땅 밑 1–8칸 빈 열+2, 물+4, 14-2 길+3, 고원 절벽(고원 덩이 6칸 안), 폭포 동굴 입구 2곳, 바람 기둥 신전 상자.
결과 Editing/14-4/설계.npz (D 높이 변화, DT 나무 변화=가까운 줄기의 D), 그림 Preview/14-4/설계_전후.png. 실행: python -I -X utf8 Source/14-4_단차설계.py [sig=6] [ramp=16]"""
import sys, json, numpy as np
from pathlib import Path
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
WS = Path(__file__).resolve().parents[1]
ARG = dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a)
SIG = float(ARG.get('sig', 6)); RAMP = float(ARG.get('ramp', 16)); ZRAMP = float(ARG.get('zramp', 36))
d = np.load(WS/'Editing/14-4/높이.npz', allow_pickle=True)
H = d['H'].astype(np.float32); X0 = int(d['X0']); Z0 = int(d['Z0']); names = d['names']; T = d['T']
valid = H > -999
water = np.array([str(n).startswith('water') for n in names])[T] & valid
top = nd.binary_opening(H >= 200, iterations=3)
lab, n = nd.label(top); sz = nd.sum(top, lab, range(1, n + 1)); big = np.isin(lab, 1 + np.where(sz > 20000)[0])
dist = nd.distance_transform_edt(~big)
zone = (~big) & (dist <= 90) & (H < 200) & valid & ~water
lock = nd.binary_dilation(d['ART'], iterations=3) | nd.binary_dilation(d['CAV'], iterations=2) | nd.binary_dilation(water, iterations=4) | (dist < 6)
r = np.load(WS/'Editing/14-2/길칸.npz'); ox, oz = (int(v) for v in r['origin'])
R = np.zeros_like(lock); ys, xs = np.nonzero(r['ROAD'])
gx, gz = xs + ox - X0, ys + oz - Z0; k = (gx >= 0) & (gx < H.shape[1]) & (gz >= 0) & (gz < H.shape[0]); R[gz[k], gx[k]] = True
lock |= nd.binary_dilation(R, iterations=3)
def box(x0, x1, z0, z1):
    m = np.zeros_like(lock); m[max(0, z0 - Z0):max(0, z1 - Z0 + 1), max(0, x0 - X0):max(0, x1 - X0 + 1)] = True; return m
for b in ((4290, 4330, 1955, 1990), (5320, 5360, 2240, 2270), (4833, 5286, 1641, 1938)):
    lock |= box(*b)
free = zone & ~lock
wl = np.clip(nd.distance_transform_edt(~lock) / RAMP, 0, 1)                    # 잠금 둘레 RAMP칸
rng = np.random.default_rng(1440); nz = nd.gaussian_filter(rng.standard_normal(H.shape), 18); nz /= nz.std()
wz = np.clip((nd.distance_transform_edt(zone) + 10 * nz) / ZRAMP, 0, 1)       # 구역 바깥 경계는 ZRAMP칸, 잡음으로 원호 깸(14-4 검토)
w = np.minimum(wl, wz) * free; w = w * w * (3 - 2 * w)
m = (valid & (H < 200) & (dist >= 8)).astype(np.float32)                 # 고원 절벽 칸은 평균에서 뺌(절벽 밑이 끌려 올라가지 않게)
Hs = nd.gaussian_filter(np.where(m > 0, H, 0), SIG) / np.maximum(nd.gaussian_filter(m, SIG), 1e-3)
Hn = np.round(H + w * (Hs - H)); D = np.where(free, Hn - H, 0).astype(np.int16)
# 나무: 가까운 줄기 열의 D로 통째로
tr = d['TRUNK']; idx = nd.distance_transform_edt(~tr, return_distances=False, return_indices=True)
DT = D[idx[0], idx[1]]
H1 = H + D
def steps(A, M):
    a = np.abs(np.diff(A, axis=1)); b = np.abs(np.diff(A, axis=0))
    s = np.zeros(A.shape); s[:, 1:] += (a >= 1) & (a <= 4); s[1:, :] += (b >= 1) & (b <= 4); return s[M].mean()
Hs0 = nd.gaussian_filter(H, 6); Hs1 = nd.gaussian_filter(H1, 6)
st = dict(구역열=int(zone.sum()), 잠금열=int((zone & lock).sum()), 바뀐열=int((D != 0).sum()), 올림=int((D > 0).sum()), 내림=int((D < 0).sum()),
          변화분포=[int(v) for v in np.percentile(D[D != 0], [1, 5, 50, 95, 99])] if (D != 0).any() else [], 최대변화=int(np.abs(D).max()),
          잔물결_전=round(float(np.abs(H - Hs0)[free].mean()), 2), 잔물결_후=round(float(np.abs(H1 - Hs1)[free].mean()), 2),
          턱밀도_전=round(float(steps(H, free)), 3), 턱밀도_후=round(float(steps(H1, free)), 3),
          새5칸이상턱=int(((np.abs(np.diff(H1, axis=1)) >= 5) & ~(np.abs(np.diff(H, axis=1)) >= 5) & free[:, 1:]).sum() + ((np.abs(np.diff(H1, axis=0)) >= 5) & ~(np.abs(np.diff(H, axis=0)) >= 5) & free[1:, :]).sum()),
          줄기열=int(tr[free].sum()))
print(json.dumps(st, ensure_ascii=False))
np.savez_compressed(WS/'Editing/14-4/설계.npz', D=D, DT=DT, zone=zone, lock=lock, X0=X0, Z0=Z0)
json.dump(st, open(WS/'QA/14-4/설계.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
def shade(A):
    A = np.where(valid, A, 70); gy, gx = np.gradient(A); sh = np.clip(0.6 + 0.35 * (-gx - gy) / np.sqrt(1 + gx ** 2 + gy ** 2), 0, 1)
    hn = np.clip((A - 60) / 200, 0, 1); return (np.stack([90 + 150 * hn, 120 + 110 * hn, 80 + 80 * hn], -1) * sh[..., None]).clip(0, 255).astype(np.uint8)
f = ImageFont.truetype('malgun.ttf', 22)
crops = [((4650, 1900, 5050, 2150), '남쪽 덩이 사이'), ((4300, 1550, 4700, 1800), '서쪽 덩이 사이'), ((5150, 1450, 5550, 1700), '북동')]
rows = []
for (x0, z0, x1, z1), t in crops:
    a = Image.fromarray(shade(H)[z0 - Z0:z1 - Z0, x0 - X0:x1 - X0]).resize(((x1 - x0) * 2, (z1 - z0) * 2), Image.NEAREST)
    b = Image.fromarray(shade(H1)[z0 - Z0:z1 - Z0, x0 - X0:x1 - X0]).resize(((x1 - x0) * 2, (z1 - z0) * 2), Image.NEAREST)
    rows.append((a, b, f'{t} x{x0}–{x1} z{z0}–{z1}'))
can = Image.new('RGB', (rows[0][0].width * 2 + 20, sum(r[0].height + 40 for r in rows) + 40), 'white'); dr = ImageDraw.Draw(can)
dr.text((8, 6), f'14-4 고원 하단 다듬기 설계(높이 지도 음영) — 왼쪽 전, 오른쪽 후. σ={SIG:g}, 잠금 둘레 {RAMP:g}칸 서서히', fill='black', font=f)
y = 40
for a, b, t in rows:
    dr.text((8, y), t, fill='black', font=f); can.paste(a, (0, y + 30)); can.paste(b, (a.width + 20, y + 30)); y += a.height + 40
(WS/'Preview/14-4').mkdir(parents=True, exist_ok=True); can.save(WS/'Preview/14-4/설계_전후.png')
full = Image.new('RGB', (H.shape[1] * 2 + 20, H.shape[0]), 'white'); full.paste(Image.fromarray(shade(H)), (0, 0)); full.paste(Image.fromarray(shade(H1)), (H.shape[1] + 20, 0))
full.save(WS/'Preview/14-4/설계_전후_전체.png')
