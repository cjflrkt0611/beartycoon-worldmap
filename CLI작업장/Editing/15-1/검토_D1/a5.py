import json, collections
from pathlib import Path
import numpy as np
OUT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-1\검토_D1')
d = np.load(OUT/'cache.npz'); V, B, X0, Z0 = d['V'], d['B'], int(d['X0']), int(d['Z0'])
NM = json.load(open(OUT/'names.json', encoding='utf8')); N = [n.split('[')[0] for n in NM]
D = json.load(open(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\QA\15-0\D1다리_설계.json', encoding='utf8'))['블록']
DC = {tuple(map(int, k.split(','))) for k in D}
HT, HB = np.load(OUT/'HT.npy'), np.load(OUT/'HB.npy')
a2 = json.load(open(OUT/'a2.json', encoding='utf8'))
R = {}
def g(A, x, y, z): return A[y + 64, z - Z0, x - X0]
def n_(x, y, z, A=None): return N[g(V if A is None else A, x, y, z)]
def h(x, z, A=HT): return int(A[z - Z0, x - X0])
print('동끝', json.dumps(a2['끝']['동'], ensure_ascii=False))
# 난간틈: 걷는 칸 z2745/2755(교각 난간 줄) 제외, 낙차별
gaps = [g_ for g_ in a2['난간틈'] if True]
print('난간틈 예시 수(저장된 40개만)')
# 다시 셈: 걷는 칸 2748–2752(교각 2746–2754) 바깥 이웃 중 장벽 0.6 이하
PIERS = [(3997, 4001), (4035, 4039)]
def ctop(x, y, z):
    s = NM[g(V, x, y, z)]; n = s.split('[')[0]
    if n in ('air', 'cave_air', 'water', 'lantern', 'short_grass', 'tall_grass', 'fern', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant', 'short_dry_grass', 'tall_dry_grass', 'dead_bush'): return None
    if n.endswith('_slab'): return 0.5 if 'type=bottom' in s else 1.0
    if n.endswith(('_wall', '_fence')): return 1.5
    return 1.0
def surf(x, z, top):
    for y in range(top, 30, -1):
        t = ctop(x, y, z)
        if t is not None: return y + t
walk = {}
for x in range(3933, 4113):
    op = any(a <= x <= b for a, b in PIERS)
    for z in range(2746 if op else 2748, (2754 if op else 2752) + 1):
        if op and x in (a for p in PIERS for a in p) and z in (2746, 2754): continue
        walk[(x, z)] = surf(x, z, 90)
gl = []
for (x, z), s in walk.items():
    for dx, dz in ((0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1), (1, 0), (-1, 0)):
        q = (x + dx, z + dz)
        if q in walk: continue
        if dx and dz and ((x + dx, z) in walk or (x, z + dz) in walk): continue
        if q[0] < 3933 or q[0] > 4112: continue          # 끝은 길로 이어짐(따로)
        bar = surf(q[0], q[1], int(s) + 1)
        if bar - s <= 0.6:
            beyond = surf(q[0] + dx, q[1] + dz, int(bar))  # 장벽 너머 바깥 면
            gl.append((x, z, q[0], q[1], s, bar, round(s - (beyond if beyond else 0), 1), dx != 0 and dz != 0))
R['난간넘어감_칸'] = len(gl)
cx = collections.Counter(); xs = sorted({t[0] for t in gl})
R['난간넘어감_x구간'] = []
run = None
for x in xs:
    if run and x == run[1] + 1: run[1] = x
    else:
        if run: R['난간넘어감_x구간'].append(run)
        run = [x, x]
R['난간넘어감_x구간'].append(run)
R['난간넘어감_대각만'] = [t for t in gl if t[7]][:20]
R['난간넘어감_낙차최대'] = max(t[6] for t in gl)
R['예'] = gl[:6]
# 옛 북쪽 다리 자리 높이 (z2533–2547) 몇 x
for x in (4004, 4005, 4006, 4007, 4030, 4060, 4100, 4134, 4135, 4136, 4137):
    print('북', x, [h(x, z) for z in range(2533, 2548)], '전', [h(x, z, HB) for z in range(2533, 2548)],
          [n_(x, h(x, z), z)[:6] for z in range(2535, 2546)])
# 줄무늬: x마다 z2759–2775 윗면 재질 같은 줄 길이
def tm(x, z):
    for y in range(64 + 100, 0, -1):
        n = N[V[y, z - Z0, x - X0]]
        if n not in ('air', 'cave_air', 'water', 'short_grass', 'tall_grass', 'fern', 'seagrass', 'tall_seagrass', 'dead_bush', 'short_dry_grass', 'tall_dry_grass', 'spruce_leaves', 'spruce_log', 'lily_pad'): return n
runs = collections.Counter(); longx = []
for x in range(3870, 4136):
    seq = [tm(x, z) for z in range(2753, 2780)]
    best = cur = 1
    for a, b in zip(seq, seq[1:]):
        cur = cur + 1 if a == b else 1; best = max(best, cur)
    runs[best] += 1
    if best >= 14 and seq[6] not in ('water',): longx.append((x, seq[6], best))
R['x별_같은재질_z줄길이'] = dict(sorted(runs.items()))
R['14칸이상줄_재질'] = dict(collections.Counter(t[1] for t in longx))
# 백업에서 같은 검사(z2770–2796 자연 땅, 비교용)
def tmB(x, z):
    for y in range(64 + 100, 0, -1):
        n = N[B[y, z - Z0, x - X0]]
        if n not in ('air', 'cave_air', 'water', 'short_grass', 'tall_grass', 'fern', 'seagrass', 'tall_seagrass', 'dead_bush', 'short_dry_grass', 'tall_dry_grass', 'spruce_leaves', 'spruce_log', 'lily_pad'): return n
rb = collections.Counter()
for x in range(3870, 4136):
    seq = [tmB(x, z) for z in range(2770, 2797)]
    best = cur = 1
    for a, b in zip(seq, seq[1:]):
        cur = cur + 1 if a == b else 1; best = max(best, cur)
    rb['14↑' if best >= 14 else '<14'] += 1
R['비교_자연땅_z2770_2796_14칸줄'] = dict(rb)
# 높이: x마다 z2753–2768 높이가 일차식인지(곧은 경사판)
lin = 0; tot = 0
for x in range(3870, 4136):
    hs = [h(x, z) for z in range(2753, 2769)]
    if all(n_(x, hh, z) == 'water' for hh, z in zip(hs, range(2753, 2769))): continue
    tot += 1
    hn = np.array(hs, float); t = np.arange(16); p = np.polyfit(t, hn, 1); res = np.abs(hn - np.polyval(p, t)).max()
    if res <= 0.6: lin += 1
R['z2753_2768_곧은경사열'] = f'{lin}/{tot}'
# z2754–2758 둑 잔디·흙 띠: 새로 생긴 윗면 잔디/흙
band = collections.Counter(); bex = collections.defaultdict(list)
for x in range(3870, 4136):
    for z in range(2754, 2759):
        if any((x, y, z) in DC for y in range(55, 90)): continue
        n = tm(x, z); nb = tmB(x, z)
        if n in ('grass_block', 'dirt') and n != nb:
            side = '서둑' if x < 3968 else ('동둑' if x > 4068 else '강')
            band[(side, n)] += 1; bex[(side, n)].append((x, h(x, z), z))
R['z2754_2758_새잔디흙'] = {f'{k[0]}_{k[1]}': v for k, v in band.items()}
for k, v in bex.items():
    a = np.array(v); R[f'범위_{k[0]}_{k[1]}'] = [int(a[:, 0].min()), int(a[:, 0].max()), int(a[:, 2].min()), int(a[:, 2].max())]
# 동둑 잔디가 둘레(사막) 속에 섬처럼: z2754–2758 동둑 잔디 칸의 원래 둘레 재질
ring = collections.Counter()
for x, y, z in bex.get(('동둑', 'grass_block'), []):
    for zz in (2752, 2753, 2770, 2772): ring[tm(x, zz)] += 1
R['동둑잔디_남북끝재질'] = dict(ring)
# 아치 발치·다리 밑: 설계 최저칸 밑 블록 분류
foot = collections.Counter(); wfoot = []
cols = collections.defaultdict(list)
for (x, y, z) in DC: cols[(x, z)].append(y)
for (x, z), ys in cols.items():
    lo = min(ys); b = n_(x, lo - 1, z); foot[b] += 1
    if b == 'water': wfoot.append((x, lo - 1, z))
R['설계최저칸밑'] = dict(foot.most_common(12)); R['물위에얹힘'] = len(wfoot); R['물위에얹힘예'] = sorted(wfoot)[:30]
# 아치 밑 이끼조약돌 반블록
for z in (2752, 2753, 2754):
    print('3969', z, [(y, n_(3969, y, z), n_(3969, y, z, B)) for y in range(58, 66)])
json.dump(R, open(OUT/'a5.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
for k, v in R.items(): print(k, ':', json.dumps(v, ensure_ascii=False, default=str)[:1000])
