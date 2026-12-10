"""16-0 나무섬흙 6: 포니섬 어색한 흙 고치기 칸 설계(세계 쓰기 0).
판독: 고원 윗면 잔디 밑이 어디나 흙 3칸 → 그 밑 테라코타 지층. 협곡 가장자리·해안 절벽마다 흙 3칸 띠가 옆으로 드러남(갈색 네모 띠).
고침(★): 드러난 흙 옆면 칸을 같은 열 바로 밑 지층 테라코타 색으로 바꿔 붉은 벽이 잔디 바로 밑까지 이어지게(다른 안: 돌).
         윗면 맨 흙(dirt)은 잔디로, 북동 바위 평원 밖 외딴 거친 흙 윗면은 잔디로, 평원 안 600칸에 가까운 큰 거친 흙 판은 자갈·안산암 무리로 쪼갬.
바꾸는 칸은 흙(dirt·coarse_dirt·rooted_dirt)뿐. 설치 건물 상자 둘레 3칸·길·계단은 건드리지 않음.
python -I -X utf8 g2_포니흙설계.py [테라코타|돌] → 포니흙_칸.json(또는 포니흙_칸_돌.json), g2_수치.json, g2_전후겉.npz"""
import sys, json, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source')); HERE = Path(__file__).parent; sys.path.insert(0, str(HERE))
import b94_lib as L, b31_io as io, vox
MODE = sys.argv[1] if len(sys.argv) > 1 else '테라코타'
rng = np.random.default_rng(1606)
V, (X0, Z0) = L.read_box(2780, 4780, 3420, 5360)
NY, SZ, SX = V.shape; names = io.REG.names
d = np.load(HERE/'g1_포니.npz'); ISL = d['ISL']; H = d['H'].astype(int)
DIRT = L.lut(lambda i, n: n in ('dirt', 'coarse_dirt', 'rooted_dirt'))
TR = L.lut(lambda i, n: n in ('air', 'cave_air', 'short_grass', 'tall_grass', 'short_dry_grass', 'tall_dry_grass', 'fern', 'large_fern', 'vine', 'dead_bush', 'bush', 'water', 'seagrass', 'tall_seagrass')
           or n.endswith('_leaves') or n.endswith('_sapling') or n in ('dandelion', 'poppy', 'firefly_bush', 'wildflowers', 'leaf_litter'))
AIRL = L.lut(lambda i, n: n in ('air', 'cave_air', 'short_grass', 'tall_grass', 'short_dry_grass', 'tall_dry_grass', 'fern', 'large_fern', 'dandelion', 'poppy', 'wildflowers', 'leaf_litter', 'bush', 'firefly_bush'))
TERRA = L.lut(lambda i, n: n.endswith('terracotta') and 'glazed' not in n)
STONEL = L.lut(lambda i, n: n in ('stone', 'andesite', 'tuff', 'deepslate', 'basalt', 'blackstone', 'cobblestone'))
D = DIRT[V]; T = TR[V]
# 섬(맨 큰 땅) 열만, 설치 건물 둘레 제외
zz, xx = np.indices((SZ, SX)); WX, WZ = xx+X0, zz+Z0
OK2 = ISL.copy()
bx = json.load(open(WS/'Editing/15-2/나무2/설치상자_지금.json', encoding='utf8'))
nb = 0
for e in bx:
    a, b, c, d_, _, _ = e['box']
    m = (WX >= a-3) & (WX <= c+3) & (WZ >= b-3) & (WZ <= d_+3)
    if (m & ISL).any(): nb += 1
    OK2 &= ~m
ART = L.lut(lambda i, n: ('stairs' in n or 'slab' in n or 'planks' in n or 'copper' in n or 'brick' in n or 'tiles' in n or 'polished' in n or n in ('dirt_path', 'farmland', 'hay_block')))
OK2 &= ~nd.binary_dilation(ART[V].any(0), iterations=3)
print('설치 건물 상자(섬 위)', nb, '손대는 열', int(OK2.sum()), '/ 섬 열', int(ISL.sum()))
# 드러난 흙 옆면
side = np.zeros_like(D)
side[:, 1:, :] |= T[:, :-1, :]; side[:, :-1, :] |= T[:, 1:, :]; side[:, :, 1:] |= T[:, :, :-1]; side[:, :, :-1] |= T[:, :, 1:]
side &= D & OK2[None]
yidx = np.arange(NY)[:, None, None]
Htop = H+64
top_cell = (yidx == Htop[None])
under_air = np.zeros_like(D); under_air[1:] = T[:-1]
NEW = {}
G = io.REG.get('minecraft:grass_block', snowy='false')
GRAV = io.REG.get('minecraft:gravel'); AND = io.REG.get('minecraft:andesite'); ST = io.REG.get('minecraft:stone')
# 1) 옆면(윗면 아래) 흙 → 밑 지층
ys, zs_, xs_ = np.nonzero(side & ~top_cell)
src = collections.Counter(); nofind = 0
for y, z, x in zip(ys, zs_, xs_):
    rep = None
    if MODE == '테라코타':
        for k in range(1, 12):
            if y-k < 0: break
            b = V[y-k, z, x]
            if TERRA[b]: rep = b; break
            if STONEL[b]: rep = b; break
            if not DIRT[b]: break
        if rep is None:          # 옆 열에서 같은 높이 테라코타
            for dz, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)):
                zz2, xx2 = z+dz, x+dx
                if 0 <= zz2 < SZ and 0 <= xx2 < SX:
                    for k in range(0, 6):
                        b = V[y-k, zz2, xx2]
                        if TERRA[b] or STONEL[b]: rep = b; break
                if rep is not None: break
        if rep is None: rep = io.REG.get('minecraft:terracotta'); nofind += 1
    else:
        rep = [ST, AND, ST, io.REG.get('minecraft:tuff')][int(rng.integers(0, 4))]
    NEW[(y, z, x)] = rep; src[names[rep]] += 1
SIDEK = set(NEW.keys())
print('옆면 흙 칸', len(ys), '바꿀 재질', src.most_common(8), '못 찾아 기본', nofind)
# 2) 윗면 흙
NE = (WX >= 3195) & (WX <= 3335) & (WZ >= 4860) & (WZ <= 5035)       # 북동 바위 평원(의도된 황량한 평원)
topb = V[Htop, zz, xx]
top_dirt = DIRT[topb] & OK2
air_above = AIRL[V[np.clip(Htop+1, 0, NY-1), zz, xx]]
ng = 0; nbreak = 0
for z, x in zip(*np.nonzero(top_dirt)):
    nmn = names[topb[z, x]]
    if NE[z, x] and nmn == 'coarse_dirt': continue
    if not air_above[z, x]: continue
    NEW[(Htop[z, x], z, x)] = G; ng += 1
# 3) 평원 안 거친 흙 판(10칸↑ 덩어리) → 돌·안산암·자갈·응회암 무리로, 거친 흙은 작은 점(8칸 이하)만 남김
names_arr = np.array(names)
cd = (names_arr[topb] == 'coarse_dirt') & NE & OK2
lab, n = nd.label(cd); sz = nd.sum(cd, lab, range(1, n+1))
big = np.isin(lab, np.nonzero(sz >= 10)[0]+1)
noise = nd.gaussian_filter(rng.normal(0, 1, cd.shape), 1.3)
q = noise[big]; cut = np.percentile(q, [12, 40, 60, 84, 92]) if big.any() else [0]*5
TUF = io.REG.get('minecraft:tuff'); COB = io.REG.get('minecraft:cobblestone')
keep_cd = big & (noise < cut[0])
lab3, n3 = nd.label(keep_cd); sz3 = nd.sum(keep_cd, lab3, range(1, n3+1))
keep_cd &= np.isin(lab3, np.nonzero(sz3 <= 8)[0]+1)
under_ok = ~TR[V[np.clip(Htop-1, 0, NY-1), zz, xx]]
TALL = {'tall_grass', 'large_fern', 'tall_dry_grass'}
AIRID = io.REG.get('minecraft:air')
nplant = 0
for z, x in zip(*np.nonzero(big & ~keep_cd)):
    v = noise[z, x]
    m = ST if v < cut[1] else AND if v < cut[2] else (GRAV if under_ok[z, x] else AND) if v < cut[3] else TUF if v < cut[4] else COB
    y = Htop[z, x]; NEW[(y, z, x)] = m; nbreak += 1
    ab = names[V[y+1, z, x]]
    if ab != 'air' and AIRL[V[y+1, z, x]]:          # 돌 위 풀·꽃은 걷음(키 큰 풀은 위 칸까지)
        NEW[(y+1, z, x)] = AIRID; nplant += 1
        if ab in TALL: NEW[(y+2, z, x)] = AIRID; nplant += 1
print('평원 거친 흙 10칸↑ 덩어리 칸', int(big.sum()), '남긴 작은 점', int(keep_cd.sum()), '위 풀 걷음', nplant)
print('윗면 흙→잔디', ng, '거친 흙 판 쪼갬', nbreak)
cells = []
for (y, z, x), b in sorted(NEW.items()):
    if V[y, z, x] == b: continue
    cells.append(dict(x=int(x+X0), y=int(y-64), z=int(z+Z0), 전=io.REG.keys[V[y, z, x]], 후=io.REG.keys[b], 부분='옆면' if (y, z, x) in SIDEK else '윗면'))
cnt = collections.Counter(names[io.REG.idx[c['후']]] for c in cells)
was = collections.Counter(names[io.REG.idx[c['전']]] for c in cells)
print('바꿀 칸', len(cells), dict(cnt), '전', dict(was), '부분', dict(collections.Counter(c['부분'] for c in cells)))
fn = '포니흙_칸.json' if MODE == '테라코타' else '포니흙_칸_돌.json'
json.dump(dict(설명=f'포니섬 흙 고치기({MODE}): 드러난 흙 옆면 → 밑 지층, 윗면 맨 흙 → 잔디, 큰 거친 흙 판 쪼개기', 칸=cells), open(HERE/fn, 'w', encoding='utf8'), ensure_ascii=False, indent=0)
# 검사: 남은 드러난 흙 옆면 2칸↑ 열
V2 = V.copy()
for c in cells: V2[c['y']+64, c['z']-Z0, c['x']-X0] = io.REG.idx[c['후']]
D2 = DIRT[V2]; T2 = TR[V2]
s2 = np.zeros_like(D2); s2[:, 1:, :] |= T2[:, :-1, :]; s2[:, :-1, :] |= T2[:, 1:, :]; s2[:, :, 1:] |= T2[:, :, :-1]; s2[:, :, :-1] |= T2[:, :, 1:]
s2 &= D2 & ISL[None]
st = dict(모드=MODE, 바꿀칸=len(cells), 후블록=dict(cnt), 전블록=dict(was), 옆면흙_전=int((side | (D & ISL[None] & (np.zeros_like(D) | False))).sum()),
          섬_드러난흙옆면_전=int((D & ISL[None] & (np.roll(T, 1, 1) | np.roll(T, -1, 1) | np.roll(T, 1, 2) | np.roll(T, -1, 2))).sum()), 섬_드러난흙옆면_후=int(s2.sum()),
          옆면2칸이상열_후=int(((s2.sum(0)) >= 2).sum()), 윗면흙잔디=ng, 거친흙판쪼갬=nbreak, 리전=sorted({f'r.{c["x"] >> 9}.{c["z"] >> 9}.mca' for c in cells}))
json.dump(st, open(HERE/('g2_수치.json' if MODE == '테라코타' else 'g2_수치_돌.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1); print(st)
if MODE == '테라코타':
    keys = np.array(io.REG.keys)
    P0 = vox.surface(V, (X0, Z0), y_lo=40); P1 = vox.surface(V2, (X0, Z0), y_lo=40)
    np.savez_compressed(HERE/'g2_전후겉.npz', x0=P0[0], y0=P0[1], z0=P0[2], k0=keys[P0[3]], t0=P0[4], x1=P1[0], y1=P1[1], z1=P1[2], k1=keys[P1[3]], t1=P1[4], origin=np.array([X0, Z0]))
    print('저장')
