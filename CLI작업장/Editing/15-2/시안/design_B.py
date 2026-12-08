"""15-2 시안 B: D1 다리 머리 밑 받침 347칸 묻기(읽기만, 세계에 쓰지 않음).
받침 = 처마 줄(z2746 북, z2754 남) 밑, 설계 밖, 다리 전 백업과 다른 stone·stone_bricks (x3944–3967 서, 4069–4097 동).
1) 처마 줄 바깥(북 z≤2745, 남 z≥2755) 땅을 받침 앞에서 비스듬히 높여 묻는다: 처마 줄 칸의 흙 높이 Mf = 처마 밑-2,
   바깥으로 1칸마다 0.75–1.1(잡음)씩 낮아짐. 강(물)에서 거리에 따라 낮춤(물가에서 수면+1, 1칸마다 +0.9)이라 강 쪽 끝은 덜 묻힘.
2) 처마 줄 칸: Mf 까지 흙(둑 재질), 그 위가 처마 밑 2칸 안이면 비움(처마가 내밀어 보이게), 더 높으면 받침을 남기고
3) 남는 드러난 받침은 민돌 → 조약돌·이끼 조약돌·돌벽돌 섞음(덩어리 잡음, 아래쪽·물가일수록 이끼).
다리 갑판·난간·아치(설계 칸)·물 칸·길 칸은 바꾸지 않는다.
python -I -X utf8 design_B.py"""
import sys, json, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b94_lib as L, b31_io as io
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); OUT = WS/'Editing/15-2/시안'
D = json.load(open(WS/'QA/15-0/D1다리_설계.json', encoding='utf8'))['블록']
DC = {tuple(map(int, k.split(','))) for k in D}
DCOL = {(x, z) for x, y, z in DC}
x0, z0, x1, z1 = 3920, 2724, 4127, 2779
V, (X0, Z0) = L.read_box(x0, z0, x1, z1); V0 = V.copy()
B, _ = L.read_box(x0, z0, x1, z1, base=WS/'백업/15-0/D1다리_전/region')
N = io.REG.names
SZ, SX = V.shape[1], V.shape[2]
C = np.load(WS/'Editing/15-0/길/길칸.npz'); OX, OZ = [int(v) for v in C['origin']]
ROADL = C['ROAD'][Z0-OZ:Z0-OZ+SZ, X0-OX:X0-OX+SX]
TJ = json.load(open(WS/'Editing/15-2/고침_흙길.json', encoding='utf8'))['칸']
for c in TJ:
    i, j = c['z']-Z0, c['x']-X0
    if 0 <= i < SZ and 0 <= j < SX: ROADL[i, j] = True
OPEN = set('air cave_air short_grass tall_grass fern large_fern bush snow leaf_litter wildflowers dandelion poppy dead_bush short_dry_grass tall_dry_grass'.split())
def tabs():
    N = io.REG.names
    return (np.array([n in OPEN for n in N]), np.array([n in ('water', 'lava', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant', 'bubble_column') for n in N]))
op, fl = tabs()
# ---- 받침 찾기
SUP = np.zeros(V.shape, bool)
for zf in (2746, 2754):
    for x in range(3940, 4100):
        for y in range(55, 85):
            if (x, y, zf) in DC: continue
            v = V[y+64, zf-Z0, x-X0]
            if N[v] in ('stone', 'stone_bricks') and v != B[y+64, zf-Z0, x-X0]: SUP[y+64, zf-Z0, x-X0] = True
print('받침', int(SUP.sum()), collections.Counter(N[v] for v in V[SUP]))
# 처마 밑 높이(처마 줄 칸의 가장 낮은 설계 칸)
lowest = collections.defaultdict(lambda: 999)
for (x, y, z) in DC: lowest[(x, z)] = min(lowest[(x, z)], y)
# ---- 땅 높이·물 거리
solid = ~op[V] & ~fl[V]
g = 383-np.argmax(solid[::-1], 0); g[~solid.any(0)] = 0
topw = fl[np.take_along_axis(V, (383-np.argmax((~op[V])[::-1], 0))[None], 0)[0]]       # 맨 위가 물인 열
dw = nd.distance_transform_edt(~topw)
WL = 62
rng = np.random.default_rng(15211)
def field(sig, seed):
    r = np.random.default_rng(seed).standard_normal((SZ, SX)).astype(np.float32); f = nd.gaussian_filter(r, sig); return f/f.std()
NS = field(2.5, 15212)
NW = field(3.5, 15215)                         # 거리 흔들기(곧은 등고선 깨기)
NT = field(4.0, 15216)
# 면 칸(받침 있는 처마 줄 칸)마다 목표 흙 높이
faces = []
for zf, out in ((2746, -1), (2754, +1)):
    for x in range(3940, 4100):
        ys = np.nonzero(SUP[:, zf-Z0, x-X0])[0]
        if ys.size == 0: continue
        el = lowest[(x, zf)]
        Mf = el-2
        faces.append((x, zf, out, Mf, int(ys.min())-64, int(ys.max())-64))
# 바깥 땅 목표: 면에서 멀어질수록 낮아짐(거리마다 0.75–1.1), 물에서 가까우면 낮춤
TGT = np.full((SZ, SX), -999.0, np.float32)
zz, xx = np.mgrid[0:SZ, 0:SX]
for (x, zf, out, Mf, ylo, yhi) in faces:
    i, j = zf-Z0, x-X0
    d = np.hypot(zz-i, xx-j)
    side = (zz-i)*out >= 0                       # 면 바깥쪽(처마 줄 칸 포함)
    s = np.clip(0.95+0.35*NS, 0.55, 1.5)
    t = np.where(side, Mf-s*(d+1.6*NW), -999)
    TGT = np.maximum(TGT, t)
TGT = np.minimum(TGT, WL+1+np.clip(0.9+0.3*NT, 0.5, 1.3)*(dw-1)+0.8*NW)         # 물가 쪽 낮춤(물 옆 칸 = 수면+1), 잡음
dith = np.clip(0.4*field(1.2, 15213), -0.45, 0.45)
Ti = np.floor(TGT+0.5+dith).astype(np.int32)
# 바꿀 열: 땅(맨 위가 물 아님), 설계 칸 아닌 열(처마 줄 받침 열은 예외), 길·흙길 칸 아님, 지금보다 높아질 때
GE = g.copy()                                  # 처마 줄 받침 열은 받침 밑 땅을 기준으로
for zf in (2746, 2754):
    for j in range(SX):
        ys = np.nonzero(SUP[:, zf-Z0, j])[0]
        if ys.size: GE[zf-Z0, j] = ys.min()-1
EAVEC = SUP.any(0)                             # 처마 줄 받침 열(다리가 덮은 옛 길 칸이어도 받침 열이면 다룸)
can = ~topw & (~ROADL | EAVEC) & (Ti > GE-64)
print('바깥 열 중 길·흙길이라 뺀 열', int((~topw & ROADL & ~EAVEC & (Ti > GE-64)).sum()))
for (x, z) in DCOL:
    i, j = z-Z0, x-X0
    if 0 <= i < SZ and 0 <= j < SX and z not in (2746, 2754): can[i, j] = False
# 처마 줄 칸: 설계 칸 밑 받침 열만
for (x, z) in DCOL:
    if z in (2746, 2754):
        i, j = z-Z0, x-X0
        if not SUP[:, i, j].any(): can[i, j] = False
# 물 옆 칸은 높이지 않음(수면 칸 둘레 1칸)
can &= dw > 1.0
FILLER = {'grass_block': 'dirt', 'podzol': 'dirt', 'coarse_dirt': 'dirt', 'dirt_path': 'dirt', 'rooted_dirt': 'dirt', 'snow_block': 'dirt', 'mud': 'dirt'}
def top_material(i, j):
    """그 열 맨 위 자연 재질, 받침·설계면 둘레(반경 3) 자연 윗블록 중 가장 많은 것"""
    cand = []
    for r in range(1, 5):
        for a in range(max(0, i-r), min(SZ, i+r+1)):
            for b in range(max(0, j-r), min(SX, j+r+1)):
                if (b+X0, a+Z0) in DCOL or topw[a, b] or ROADL[a, b]: continue
                n = N[V[g[a, b], a, b]]
                if n in ('grass_block', 'dirt', 'gravel', 'sand', 'coarse_dirt', 'stone', 'andesite', 'red_sand', 'podzol') or n.endswith('terracotta'): cand.append(int(V[g[a, b], a, b]))
        if len(cand) >= 6: break
    return collections.Counter(cand).most_common(1)[0][0] if cand else io.REG.get('dirt')
st = collections.Counter()
for i, j in zip(*np.nonzero(can)):
    x, z = j+X0, i+Z0
    gy = int(g[i, j]); ny = int(Ti[i, j])+64
    if z in (2746, 2754):                           # 처마 줄 받침 열
        el = lowest[(x, z)]+64
        ny = min(ny, el-2)
        top = top_material(i, j); tn = N[top]
        fill = io.REG.get(FILLER.get(tn, tn)) if FILLER.get(tn, tn) != tn else top
        sup_ys = np.nonzero(SUP[:, i, j])[0]
        lo = int(sup_ys.min()) if sup_ys.size else gy+1
        base = min(gy, lo-1)
        if ny <= base: continue
        V[base+1:ny, i, j] = fill; V[ny, i, j] = top; st['처마줄흙'] += ny-base
        if el-1-ny <= 2:
            for y in range(ny+1, el):
                if SUP[y, i, j]: V[y, i, j] = io.AIR; st['처마밑비움'] += 1
        continue
    top0 = int(V[gy, i, j]); tn = N[top0]
    if not (tn in ('grass_block', 'dirt', 'gravel', 'sand', 'coarse_dirt', 'stone', 'andesite', 'red_sand', 'podzol', 'sandstone', 'dirt_path') or tn.endswith('terracotta')):
        st['재질밖건넘'] += 1; continue
    if any(not op[V[y, i, j]] for y in range(gy+1, ny+3)): st['위막힘건넘'] += 1; continue
    top = top0 if tn not in ('dirt_path', 'coarse_dirt', 'sandstone') else top_material(i, j)
    tn = N[top]
    fill = io.REG.get(FILLER.get(tn, tn)) if FILLER.get(tn, tn) != tn else top
    plants = [int(V[gy+1, i, j])] if op[V[gy+1, i, j]] and N[V[gy+1, i, j]] not in ('air', 'cave_air') else []
    V[gy+1:ny, i, j] = fill; V[ny, i, j] = top
    if N[top0] == 'grass_block': V[gy, i, j] = io.REG.get('dirt')
    for k, p in enumerate(plants): V[ny+1+k, i, j] = p
    st['바깥흙열'] += 1; st['바깥흙칸'] += ny-gy
op, fl = tabs()
# ---- 남은 드러난 받침 섞기
air = op[V] | fl[V]
expo = np.zeros(V.shape, bool)
for sh, ax in ((1, 1), (-1, 1), (1, 2), (-1, 2), (-1, 0)):
    expo |= np.roll(air, sh, ax)
rem = SUP & (V == V0)
ex = rem & expo
NM3 = nd.gaussian_filter(np.random.default_rng(15214).standard_normal(V.shape).astype(np.float32), (1.0, 0.8, 1.2)); NM3 /= NM3[SUP].std()
MAT = {k: io.REG.get(k) for k in ('cobblestone', 'mossy_cobblestone', 'stone_bricks', 'mossy_stone_bricks', 'cracked_stone_bricks')}
for y, i, j in zip(*np.nonzero(ex)):
    hgt = y-64-WL                                  # 수면 위 높이
    moss = 0.55-0.08*hgt + 0.5*NM3[y, i, j]
    r = NM3[y, i, j]
    if N[V0[y, i, j]] == 'stone_bricks':
        m = 'mossy_stone_bricks' if moss > 0.6 else ('cracked_stone_bricks' if r < -1.0 else 'stone_bricks')
    else:
        m = 'mossy_cobblestone' if moss > 0.35 else ('stone_bricks' if r > 0.55 else 'cobblestone')
    V[y, i, j] = MAT[m]; st['섞음_'+m] += 1
st['안보여그대로'] = int((rem & ~expo).sum())
# ---- 목록·검사
Dm = V != V0
PLAN = []
for y, i, j in zip(*np.nonzero(Dm)):
    x, z = int(j+X0), int(i+Z0)
    a, b = N[V0[y, i, j]], N[V[y, i, j]]
    why = '받침 섞음' if SUP[y, i, j] and b != 'air' and not b in ('dirt', 'gravel', 'sand', 'grass_block') and not b.endswith('terracotta') else ('처마 밑 비움' if b == 'air' else '받침 앞 흙 묻기')
    PLAN.append(dict(x=x, y=int(y-64), z=z, 전=io.REG.keys[int(V0[y, i, j])], 후=io.REG.keys[int(V[y, i, j])], 왜=why))
# 지킴 검사
dset = sum(1 for c in PLAN if (c['x'], c['y'], c['z']) in DC)
water = sum(1 for c in PLAN if c['전'].split('[')[0].endswith(('water', 'seagrass', 'kelp', 'kelp_plant')))
roadc = sum(1 for c in PLAN if ROADL[c['z']-Z0, c['x']-X0] and not EAVEC[c['z']-Z0, c['x']-X0])
op, fl = tabs()
air2 = op[V] | fl[V]
grav = np.array([n in ('sand', 'gravel', 'red_sand') for n in io.REG.names])
hang = grav[V] & np.roll(air2, 1, 0) & ~(grav[V0] & np.roll(op[V0] | fl[V0], 1, 0))
wat = np.array([n == 'water' for n in io.REG.names])
leak = np.zeros(V.shape, bool)
for sh, ax in ((1, 1), (-1, 1), (1, 2), (-1, 2), (1, 0)):
    leak |= wat[V] & np.roll(op[V], sh, ax) & ~(wat[V0] & np.roll(op[V0], sh, ax))
leak[:, [0, -1], :] = False; leak[:, :, [0, -1]] = False
S = ~op[V] & ~fl[V]
lab, nl = nd.label(S[100:170], np.ones((3, 3, 3)))
grd = np.zeros(nl+1, bool)
for fc in (lab[0], lab[:, 0, :], lab[:, -1, :], lab[:, :, 0], lab[:, :, -1]): grd[np.unique(fc)] = True
fl_new = [int(k) for k in np.unique(lab[(lab > 0) & ~grd[lab] & Dm[100:170]])]
surf = sum(1 for c in PLAN if c['전'].split('[')[0] == 'minecraft:water' or c['후'].split('[')[0] == 'minecraft:water')
left_exposed = int((SUP & expo & ((V == V0) | np.isin(V, list(MAT.values())))).sum())
R = dict(받침=int(SUP.sum()), 통계=dict(st), 바뀐칸=len(PLAN), 설계칸변경=dset, 물칸변경=water, 수면칸변경=surf, 길칸변경=roadc,
         새걸린모래=int(hang.sum()), 새물샘=int(leak.sum()), 새뜬덩어리=len(fl_new),
         받침묻힘_또는_비움=int((SUP & ~(np.isin(V, [io.REG.get('stone'), io.REG.get('stone_bricks')] + list(MAT.values())))).sum()),
         받침남음_보임=left_exposed, 민돌남음_보임=int((SUP & expo & (V == io.REG.get('stone'))).sum()))
print(json.dumps(R, ensure_ascii=False, indent=1))
json.dump(dict(칸=PLAN), open(OUT/'plan_D1받침.json', 'w', encoding='utf8'), ensure_ascii=False)
json.dump(R, open(OUT/'design_B_수치.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
np.savez_compressed(OUT/'design_B.npz', V0=V0, V=V, X0=X0, Z0=Z0, keys=np.array(io.REG.keys), SUP=SUP)
