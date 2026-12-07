"""15-1 독립 재검토 지적 → 고칠 칸 목록(읽기만). 출력 Editing/15-1/고침_재검토.json
1 D1 강바닥 바둑판(모래·자갈이 x*31+z*17 로 번갈아 깔림) → 4–8칸 덩어리 잡음으로 다시 칠함(서쪽 자갈, 동쪽 모래 쪽으로 기울임), 가장자리 4칸은 바깥 바닥 재질과 섞음
2 D1 둑 띠(잔디 → 한 재질로 칠한 칸) → 잡음 덩어리로 잔디·원래 칠·거친 흙·자갈 섞음
3 R4 끝 14-2 길과 사이 잔디 2칸 → 흙길, 위 풀·낙엽 걷기
4 뼈 밑 남은 틈(재검토 m_뼈틈.json) → 밑이 단단하면 아래부터 메움"""
import sys, json, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L, scan151
cells = {}; note = collections.Counter()
def tabs():
    T = scan151.tables(); return T, io.REG.names, io.REG.keys
def emit(V, N, X0, Z0, why):
    _, nm, keys = tabs()
    for (a, b, c) in np.argwhere(N != V):
        k = (int(X0+c), int(a-64), int(Z0+b)); cells[k] = dict(x=k[0], y=k[1], z=k[2], 전=keys[V[a, b, c]], 후=keys[N[a, b, c]], 왜=why); note[why] += 1
def noise(shape, sig, seed):
    a = nd.gaussian_filter(np.random.default_rng(seed).standard_normal(shape).astype(np.float32), sig); return a/(a.std()+1e-6)
D1 = json.load(open(WS/'Editing/15-1/고침_D1.json', encoding='utf8'))['칸']
# ---------------------------------------------------------------- 1 강바닥
x0, z0, x1, z1 = 3925, 2735, 4130, 2785
V, (X0, Z0) = L.read_box(x0, z0, x1, z1); N = V.copy(); T, nm, keys = tabs()
SAND, GRAV = io.REG.get('minecraft:sand'), io.REG.get('minecraft:gravel'); T, nm, keys = tabs()
bed = [c for c in D1 if 2740 <= c['z'] <= 2780 and c['y'] <= 63 and c['후'].split('[')[0] in ('minecraft:sand', 'minecraft:gravel')]
R = np.zeros(V.shape[1:], bool); RY = np.zeros(V.shape[1:], int)
for c in bed: R[c['z']-Z0, c['x']-X0] = True; RY[c['z']-Z0, c['x']-X0] = c['y']+64
# 바깥 바닥 윗블록(물 밑 첫 단단한 칸)
wat = np.array([n in ('water', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant') for n in nm])
OUT = np.full(V.shape[1:], -1); OY = np.zeros(V.shape[1:], int)
for z in range(V.shape[1]):
    for x in range(V.shape[2]):
        if R[z, x]: continue
        col = V[:, z, x]
        seen = False
        for y in range(70+64, 30+64, -1):
            if wat[col[y]]: seen = True; continue
            if seen:
                if not T['air'][col[y]]: OUT[z, x] = col[y]; OY[z, x] = y
                break
d, (iz, ix) = nd.distance_transform_edt(~(OUT >= 0) | R & False, return_indices=True) if False else nd.distance_transform_edt(OUT < 0, return_indices=True)
n1 = noise(R.shape, 2.2, 2201); n2 = noise(R.shape, 1.0, 2202)
xs = (np.arange(R.shape[1])[None, :]+X0 - 3940)/(4115-3940)          # 0 서 → 1 동
lean = (xs - 0.5)*1.2
rr = np.random.default_rng(2203).random(R.shape)
for z, x in zip(*np.nonzero(R)):
    y = RY[z, x]
    if nm[N[y, z, x]] not in ('sand', 'gravel'): continue
    m = SAND if (n1[z, x]*0.85 + n2[z, x]*0.25 + lean[0, x]) > 0 else GRAV
    if d[z, x] <= 4.5 and OUT[iz[z, x], ix[z, x]] >= 0 and rr[z, x] < (5 - d[z, x])/5 + 0.15*n1[z, x]:
        m = OUT[iz[z, x], ix[z, x]]
        if nm[m] in ('grass_block', 'dirt', 'coarse_dirt', 'rooted_dirt', 'mud'): m = GRAV
        elif nm[m] not in ('sand', 'gravel', 'clay', 'red_sand'): m = N[y, z, x] if nm[N[y, z, x]] in ('sand', 'gravel') else GRAV
    N[y, z, x] = m
emit(V, N, X0, Z0, '1 D1 강바닥 덩어리로 다시 칠')
# ---------------------------------------------------------------- 2 둑 띠
bank = [c for c in D1 if c['y'] >= 64 and c['전'].split('[')[0] == 'minecraft:grass_block' and c['후'].split('[')[0] in ('minecraft:coarse_dirt', 'minecraft:gravel', 'minecraft:dirt', 'minecraft:stone', 'minecraft:sand', 'minecraft:andesite', 'minecraft:cobblestone', 'minecraft:mud', 'minecraft:packed_mud', 'minecraft:rooted_dirt')]
V, (X0, Z0) = L.read_box(3925, 2745, 4115, 2765); N = V.copy()
GR = io.REG.get('minecraft:grass_block', snowy='false'); CD = io.REG.get('minecraft:coarse_dirt'); GV = io.REG.get('minecraft:gravel'); RD = io.REG.get('minecraft:rooted_dirt'); T, nm, keys = tabs()
b1 = noise(V.shape[1:], 1.8, 2211); b2 = noise(V.shape[1:], 1.4, 2212)
for c in bank:
    a, b, cc = c['y']+64, c['z']-Z0, c['x']-X0
    if keys[V[a, b, cc]] != c['후'] or not (T['air'][V[a+1, b, cc]] or T['plant'][V[a+1, b, cc]]): note['2 건너뜀'] += 1; continue
    v = b1[b, cc]
    if v > 0.45: m = GR
    elif v < -0.9: m = GV if b2[b, cc] > 0 else RD
    elif b2[b, cc] > 0.6: m = CD
    else: m = V[a, b, cc]
    N[a, b, cc] = m
emit(V, N, X0, Z0, '2 D1 둑 띠 섞기')
# ---------------------------------------------------------------- 3 R4 끝
V, (X0, Z0) = L.read_box(2086, 1398, 2090, 1403); N = V.copy(); T, nm, keys = tabs()
DP = io.REG.get('minecraft:dirt_path'); T, nm, keys = tabs()
for z in (1400, 1401):
    a = 90+64; b, c = z-Z0, 2088-X0
    if nm[V[a, b, c]] == 'grass_block':
        N[a, b, c] = DP
        for k in (1, 2):
            if T['plant'][V[a+k, b, c]]: N[a+k, b, c] = io.AIR
emit(V, N, X0, Z0, '3 R4 끝 14-2 길 이음')
# ---------------------------------------------------------------- 4 뼈 밑 틈
G = json.load(open(WS/'Editing/15-1/재검토/m_뼈틈.json', encoding='utf8'))
V, (X0, Z0) = L.read_box(2660, 1850, 2840, 2320); N = V.copy(); T, nm, keys = tabs()
FILL = [io.REG.get('minecraft:coarse_dirt'), io.REG.get('minecraft:rooted_dirt'), io.REG.get('minecraft:moss_block'), io.REG.get('minecraft:coarse_dirt')]; T, nm, keys = tabs()
air = T['air'] | T['plant']
for (x, y, z, *_) in sorted(G, key=lambda t: t[1]):
    a, b, c = y+64, z-Z0, x-X0
    if not air[N[a, b, c]]: continue
    if air[N[a-1, b, c]]: note['4 밑이 비어 건너뜀'] += 1; continue
    if nm[N[a-1, b, c]] == 'grass_block': N[a-1, b, c] = io.REG.get('minecraft:dirt'); T, nm, keys = tabs(); air = T['air'] | T['plant']
    N[a, b, c] = FILL[(x*7+z*13+y) % 4]
emit(V, N, X0, Z0, '4 뼈 밑 남은 틈 메움')
json.dump({'칸': list(cells.values())}, open(WS/'Editing/15-1/고침_재검토.json', 'w', encoding='utf8'), ensure_ascii=False)
print(len(cells), dict(note))
c = collections.Counter(v['후'].split('[')[0] for v in cells.values() if v['왜'].startswith('1')); print(c.most_common(6))
