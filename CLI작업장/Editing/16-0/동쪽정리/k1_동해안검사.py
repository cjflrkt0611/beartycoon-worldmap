"""동해안 자기 검사(읽기만): 동해안_전후지도.npz(정본+칸으로 만든 전후 높이) + 설계_동해안.npz + 판독 바이옴.
한 칸 구덩이·혹(바뀐 땅), 이웃 높이 차 3 이상, 해안선 곧은 토막, 만 물 칸 바이옴, 낮춘 칸 옛 재질(벼랑 돌), 곶·만 사이 간격, 바위 사이 간격, 최고 높이."""
import json, collections, math
import numpy as np
from scipy import ndimage as nd
from pathlib import Path
HERE = Path(__file__).parent
E = np.load(HERE/'동해안_전후지도.npz'); EX, EZ = [int(v) for v in E['origin']]
D = np.load(HERE/'설계_동해안.npz'); DX, DZ = [int(v) for v in D['origin']]
P = np.load(HERE/'판독_동해안.npz'); J = json.load(open(HERE/'판독_동해안_이름.json', encoding='utf8'))
S = json.load(open(HERE/'동해안_수치.json', encoding='utf8'))
cells = json.load(open(HERE/'동해안_칸.json', encoding='utf8'))['칸']
out = collections.OrderedDict()
H0, H1, W1 = E['H0'], E['H1'], E['W1']
NZ, NX = H0.shape
chg = np.zeros((NZ, NX), bool)
for c in cells:
    z, x = c['z']-EZ, c['x']-EX
    if 0 <= z < NZ and 0 <= x < NX: chg[z, x] = True
land1 = W1 < H1
top1 = np.where(land1, H1, -999)
near = nd.binary_dilation(chg, iterations=1) & land1
pit = bump = big = 0; pits = []
RK = {(a, b) for a, b, *_ in S['바위']}
for z, x in np.argwhere(near):
    if not (0 < z < NZ-1 and 0 < x < NX-1): continue
    n4 = [(z+1, x), (z-1, x), (z, x+1), (z, x-1)]
    if not all(land1[a, b] for a, b in n4): continue
    hs = [H1[a, b] for a, b in n4]
    if all(h > H1[z, x] for h in hs): pit += 1; pits.append((int(x+EX), int(H1[z, x]), int(z+EZ)))
    if all(h < H1[z, x] for h in hs) and (int(x+EX), int(z+EZ)) not in RK: bump += 1
    if max(abs(h-H1[z, x]) for h in hs) >= 3: big += 1
out['한칸구덩이(바뀐 땅)'] = pit; out['한칸혹(바뀐 땅, 일부러 둔 바위 뺌)'] = bump; out['이웃높이차3이상(바뀐 땅)'] = big; out['구덩이자리'] = pits[:10]
# 같은 기준으로 '전'도(비교용)
land0 = E['W0'] < H0; b0 = 0
for z, x in np.argwhere(nd.binary_dilation(chg, iterations=1) & land0):
    if not (0 < z < NZ-1 and 0 < x < NX-1): continue
    hs = [H0[z+1, x], H0[z-1, x], H0[z, x+1], H0[z, x-1]]
    if max(abs(h-H0[z, x]) for h in hs) >= 3: b0 += 1
out['이웃높이차3이상(같은 자리 전)'] = b0
# 해안선 곧은 토막: 땅-물 경계 칸을 줄(z)마다·열(x)마다 같은 x(z)로 이어진 길이
w1 = D['water1']; l1 = ~w1
edge = l1 & nd.binary_dilation(w1, structure=np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]]))
def longest(ed, axis):
    best = 0
    arr = ed if axis == 0 else ed.T
    for col in arr.T:
        r = 0
        for v in col:
            r = r+1 if v else 0; best = max(best, r)
    return best
zone = np.zeros_like(edge); zone[(1300-DZ):(2650-DZ), (5640-DX):(5990-DX)] = True
ed_new = edge & zone & (D['BAY'] | D['CAPE'] | nd.binary_dilation(D['BAY'] | D['CAPE'], iterations=2))
out['새 해안선 곧은 토막 최장(남북 줄)'] = longest(ed_new, 0); out['새 해안선 곧은 토막 최장(동서 줄)'] = longest(ed_new, 1)
w0 = D['water0']; edge0 = ~w0 & nd.binary_dilation(w0, structure=np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]])) & zone
out['해안선 길이 칸(전)'] = int(edge0.sum()); out['해안선 길이 칸(후)'] = int((edge & zone).sum())
# 해안선 x 굴곡: z 마다 가장 서쪽 바다 x 의 표준편차(1300-2650)
def coast_profile(w):
    xs = []
    for z in range(1300, 2650):
        r = np.nonzero(w[z-DZ])[0]; xs.append(r.min()+DX if len(r) else np.nan)
    return np.array(xs, float)
p0, p1 = coast_profile(w0), coast_profile(w1)
out['해안선 서쪽끝 x 범위 전'] = [int(np.nanmin(p0)), int(np.nanmax(p0))]; out['해안선 서쪽끝 x 범위 후'] = [int(np.nanmin(p1)), int(np.nanmax(p1))]
# 만 물 바이옴(얼음 생기는 바이옴)
BI = P['BI']; PX, PZ = [int(v) for v in P['origin']]; bio = J['bio']
bc = collections.Counter()
for z, x in np.argwhere(D['BAY']):
    wx, wz = x+DX, z+DZ; b = BI[(wz-PZ)//4, (wx-PX)//4]; bc[bio[b] if b >= 0 else '?'] += 1
out['만 물 칸 바이옴'] = dict(bc)
cold = sum(v for k, v in bc.items() if any(t in k for t in ('snowy', 'frozen', 'ice', 'cold')))
out['만 물 칸 중 눈·얼음 바이옴'] = cold
# 낮춘 칸 옛 윗면 재질(벼랑 돌 닿는지)
NMJ = np.array([k.split('[')[0].replace('minecraft:', '') for k in J['names']])
lowc = D['lowz'] & (D['H1'] < D['H0'])
ot = NMJ[P['TB'][(DZ-PZ):(DZ-PZ)+lowc.shape[0], (DX-PX):(DX-PX)+lowc.shape[1]]]
out['낮춘 칸 옛 윗면'] = dict(collections.Counter(ot[lowc].tolist()).most_common(8))
out['바뀐 칸 가장 서쪽 x'] = int(min(c['x'] for c in cells)); out['바뀐 칸 최고 Y'] = int(max(c['y'] for c in cells if c['후'] != 'minecraft:air' and 'water' not in c['후']))
out['낮춘 깊이 최대'] = int((D['H0']-D['H1'])[lowc].max()); out['만 바닥 최저 Y'] = int(D['FLOOR'][D['BAY'] | D['SEAD']].min())
# 지형 사이 간격(중심 z) · 바위 간격
cz = sorted(v['중심z'] for v in S['지형'].values()); gaps = [b-a for a, b in zip(cz, cz[1:])]
out['만·곶 중심 z'] = cz; out['간격'] = gaps
def nn(pts):
    if len(pts) < 2: return []
    return [round(min(math.hypot(p[0]-q[0], p[1]-q[1]) for q in pts if q is not p), 1) for p in pts]
rk = {}
for x, z, k, m in S['바위']: rk.setdefault((x//4, z//4), (x, z))
out['곶 위 바위 무리 수'] = len(S['바위']); out['바다 바위 칸'] = len(S['바다바위'])
st = collections.Counter(c['후'].split('[')[0].replace('minecraft:', '') for c in cells)
out['칸 수'] = len(cells); out['후 블록'] = dict(st.most_common(12))
out['자작'] = sum(1 for c in cells if 'birch' in c['후'])
json.dump(out, open(HERE/'동해안_자기검사.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1))
