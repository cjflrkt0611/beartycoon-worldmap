"""15-2 ② 부러진 망루 시안 1판: 왕의 언덕 꼭대기(정본 5판)에 칸 단위 설계. 세계 쓰기 0.
python -I -X utf8 m1_설계.py
결과: 설계.npz(덧씌울 칸), plan_망루_1.json(15-2_고침.py 꼴, 전=지금 정본), 수치_1.json

모양(위에서 보면 둥근 탑, 바깥 지름 16, 안 9×9 네모방):
- 밑받침(지름 18): 바닥 Y136 조약돌·이끼 조약돌, Y137 돌벽돌 계단 테(안쪽으로 오름). 탑 밑은 땅까지 채움.
- 벽 Y136–157 바깥 반지름 7.9, Y157 바깥으로 내민 받침(뒤집힌 계단), Y158부터 바깥 반지름 8.7(위가 조금 넓음).
- 무너짐: 들 가운데(동북동, 거인 뼈 쪽)를 향한 한 곳에 크게 V자로 무너짐(가장 낮은 곳 Y148). 반대편(서쪽) 벽 조각이 꼭대기 Y175.
- 층: 1층 돌 바닥(서 Y137), 2층 Y146, 3층 Y155, 4층 Y164(서쪽 반만 남음), 5층 들보 조각 Y172.
- 오름: 1→2층 서쪽 벽 따라 곧은 계단 9단, 2→3층 남쪽 벽 따라 9단, 3→4층 서쪽 벽 사다리. 층마다 랜턴 1개.
- 무너진 쪽 비탈에 잔해 더미와 흩어진 돌, 떨어진 벽 덩어리 1개.
"""
import sys, json, math, collections
from pathlib import Path
import numpy as np
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
sys.path.insert(0, str(WS/'Editing/15-2/검토2/5판'))
import h_read as H
OUT = Path(__file__).parent
VER = sys.argv[1] if len(sys.argv) > 1 else '2'
CX, CZ = 1962, 2172                 # 탑 가운데
PHB_DEG = float(sys.argv[2]) if len(sys.argv) > 2 else -70.0     # 4판: 북북동(동쪽·남동쪽 들에서 비스듬히 끊긴 윤곽이 보이게)
PHB = math.radians(PHB_DEG)         # 무너진 쪽 방향(기본 동북동 -17°: +x, 조금 -z)
TIP = 175
X0, Z0, X1, Z1, Y0, Y1 = 1912, 2122, 2012, 2222, 105, 180
A = H.read_crop(X0, Z0, X1, Z1, Y0, Y1)
KEYS = list(H.keys()); K = [k.split('[')[0].replace('minecraft:', '') for k in KEYS]
PL = {'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'leaf_litter', 'firefly_bush', 'dandelion', 'poppy', 'cornflower', 'wildflowers', 'oxeye_daisy',
      'azure_bluet', 'allium', 'lily_of_the_valley', 'sunflower', 'short_dry_grass', 'tall_dry_grass', 'sweet_berry_bush', 'dead_bush', 'pink_petals', 'moss_carpet', 'air', 'cave_air', 'snow'}
soft = np.array([k in PL or 'tulip' in k for k in K]); plant = np.array([(k in PL or 'tulip' in k) and not k.endswith('air') for k in K])
treeb = np.array([('leaves' in k or k.endswith('_log') or k.endswith('_wood') or 'fence' in k) for k in K])
gnd = ~soft[A] & ~treeb[A]
G = np.where(gnd.any(0), gnd.shape[0]-1-np.argmax(gnd[::-1], 0), -1)+Y0     # [z,x] 땅 윗면 Y
def g(x, z): return int(G[z-Z0, x-X0])
def cur(x, y, z): return KEYS[A[y-Y0, z-Z0, x-X0]]

# ---------- 부드러운 잡음(덩어리 재질용, 칸마다 섞지 않음) ----------
def h3(i, j, k, s):
    v = (i*73856093) ^ (j*19349663) ^ (k*83492791) ^ (s*2654435761)
    v = (v ^ (v >> 13))*1274126177 & 0xffffffff
    return ((v ^ (v >> 16)) & 0xffff)/65535.0
def vnoise(x, y, z, cell, s):
    fx, fy, fz = x/cell, y/cell, z/cell; ix, iy, iz = math.floor(fx), math.floor(fy), math.floor(fz)
    tx, ty, tz = fx-ix, fy-iy, fz-iz; tx, ty, tz = [t*t*(3-2*t) for t in (tx, ty, tz)]
    acc = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (tx if dx else 1-tx)*(ty if dy else 1-ty)*(tz if dz else 1-tz)
                acc += w*h3(ix+dx, iy+dy, iz+dz, s)
    return acc
def wallmat(x, y, z):
    n = 0.62*vnoise(x, y, z, 4.0, 1)+0.38*vnoise(x, y, z, 2.0, 2)
    moss = (0.16 if y < 146 else 0.05 if y < 156 else 0)+(0.06 if z < CZ else 0)
    m = vnoise(x, y, z, 3.0, 3)
    if m < 0.18+moss: return 'mossy_stone_bricks'
    if n > 0.70: return 'cracked_stone_bricks'
    if y < 150 and vnoise(x, y, z, 5.0, 14) < 0.24: return 'cobblestone'              # 조약돌도 큰 덩어리로만
    if y > 148 and vnoise(x, y, z, 6.0, 13) > 0.70: return 'tuff_bricks'           # 응회암은 큰 덩어리로만
    return 'stone_bricks'
def rubmat(x, y, z):
    n = vnoise(x, y, z, 2.5, 5)
    return ['mossy_cobblestone', 'cobblestone', 'cracked_stone_bricks', 'stone_bricks', 'mossy_stone_bricks', 'andesite'][min(5, int(n*6))]
def stair(mat, facing, half='bottom'):
    base = {'stone_bricks': 'stone_brick', 'mossy_stone_bricks': 'mossy_stone_brick', 'cobblestone': 'cobblestone', 'mossy_cobblestone': 'mossy_cobblestone', 'tuff_bricks': 'tuff_brick'}.get(mat, 'stone_brick')
    return f'minecraft:{base}_stairs[facing={facing},half={half},shape=straight,waterlogged=false]'
def slab(mat, typ='bottom'):
    base = {'stone_bricks': 'stone_brick', 'mossy_stone_bricks': 'mossy_stone_brick', 'cobblestone': 'cobblestone', 'mossy_cobblestone': 'mossy_cobblestone', 'spruce_planks': 'spruce', 'dark_oak_planks': 'dark_oak', 'tuff_bricks': 'tuff_brick'}.get(mat, 'stone_brick')
    return f'minecraft:{base}_slab[type={typ},waterlogged=false]'
def B(n): return n if n.startswith('minecraft:') else f'minecraft:{n}'
def inward(dx, dz):
    if abs(dx) >= abs(dz): return 'west' if dx > 0 else 'east'
    return 'north' if dz > 0 else 'south'
def outward(dx, dz): return {'west': 'east', 'east': 'west', 'north': 'south', 'south': 'north'}[inward(dx, dz)]

def dev(dx, dz):
    a = math.atan2(dz, dx)-PHB; a = (a+math.pi) % (2*math.pi)-math.pi; return abs(math.degrees(a))
def interior(dx, dz): return abs(dx) <= 5 and abs(dz) <= 5 and not (abs(dx) == 5 and abs(dz) == 5)
def r_of(dx, dz): return math.hypot(dx, dz)
def crown(dx, dz):
    """벽 기둥 꼭대기 Y(이 Y까지 벽)."""
    d = dev(dx, dz); th = math.degrees(math.atan2(dz, dx)); b = int((th+180)//9)    # 9° 묶음 이빨(칸마다 들쭉날쭉 아님)
    jag = int(h3(b, 0, 0, 11)*4)                                                   # 0..3
    if d < 58:
        t = (d/58)**1.35; return int(round(147+t*(164-147)))-(jag % 2)
    s = min(1.0, (d-58)/102); s = s*s*(3-2*s)
    top = 164+6*s-jag
    if d > 158: top = max(top, TIP-max(0, 171-d)*0.55-(0 if d > 171 else jag % 2))       # 서남서 벽 조각(가장 높은 곳, 폭 3칸 안팎)
    return int(round(min(TIP, top)))

P = {}                                   # (x,y,z) -> 상태
def put(x, y, z, s): P[(x, y, z)] = B(s)
FL = {1: 136, 2: 145, 3: 154, 4: 163}    # 층 바닥 블록 Y(서는 높이 +1)
R_IN, R_LO, R_HI, R_PL = 7.9, 7.9, 8.7, 9.2

# ---------- 밑받침·벽·채움 ----------
for dx in range(-10, 11):
    for dz in range(-10, 11):
        x, z = CX+dx, CZ+dz; r = r_of(dx, dz); gy = g(x, z)
        if r > R_PL: continue
        ins = interior(dx, dz)
        for y in range(min(gy, 134)-1, 136):                 # 땅까지 채움(탑 밑 속 채우기)
            if y > gy or not gnd[y-Y0, z-Z0, x-X0]:
                put(x, y, z, 'cobblestone' if vnoise(x, y, z, 3, 7) < 0.6 else 'stone')
        if r > R_LO:                                          # 밑받침 테
            put(x, 136, z, 'mossy_cobblestone' if vnoise(x, 136, z, 3, 8) < 0.45 else 'cobblestone')
            if not (abs(dx) <= 1 and dz > 0):                 # 문 앞은 문턱
                put(x, 137, z, stair('stone_bricks' if vnoise(x, 137, z, 3, 9) < 0.6 else 'mossy_stone_bricks', inward(dx, dz)))
            continue
        if ins:
            put(x, 136, z, 'stone_bricks' if vnoise(x, 136, z, 2.5, 10) < 0.55 else ('cobblestone' if vnoise(x, 136, z, 2.5, 12) < 0.5 else 'mossy_stone_bricks'))
            continue
        top = crown(dx, dz)
        for y in range(136, top+1): put(x, y, z, wallmat(x, y, z))
# 위쪽 넓어진 벽(Y158–) + 내민 받침(Y157)
for dx in range(-9, 10):
    for dz in range(-9, 10):
        r = r_of(dx, dz)
        if not (R_LO < r <= R_HI): continue
        x, z = CX+dx, CZ+dz; top = crown(dx, dz)
        if top < 158: continue
        put(x, 157, z, stair(wallmat(x, 157, z), inward(dx, dz), 'top'))
        for y in range(158, top+1): put(x, y, z, wallmat(x, y, z))

# ---------- 안: 공기로 비우고 층 ----------
for dx in range(-5, 6):
    for dz in range(-5, 6):
        if not interior(dx, dz): continue
        x, z = CX+dx, CZ+dz
        for y in range(137, TIP+1): put(x, y, z, 'air')
def floor_keep(n, dx, dz):
    d, r = dev(dx, dz), r_of(dx, dz)
    p = dx*math.cos(PHB)+dz*math.sin(PHB)                     # 무너진 쪽으로의 거리
    if n == 2: return not (d < 42 and r > 2.2)
    if n == 3: return not (d < 50 and r > 1.4) and p < 3.5
    if n == 4: return p < -0.6+1.2*h3(int(dx), int(dz), 0, 21)
    return True
WOOD = lambda x, z: 'dark_oak_planks' if vnoise(x, 0, z, 3, 22) > 0.64 else 'spruce_planks'
for n in (2, 3, 4):
    y = FL[n]
    for dx in range(-5, 6):
        for dz in range(-5, 6):
            if not interior(dx, dz) or not floor_keep(n, dx, dz): continue
            x, z = CX+dx, CZ+dz
            edge = any(interior(dx+a, dz+b) and not floor_keep(n, dx+a, dz+b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if (dz % 3 == 0) and not edge: put(x, y, z, 'minecraft:dark_oak_log[axis=x]')   # 장선
            else: put(x, y, z, slab(WOOD(x, z), 'top') if edge else WOOD(x, z))
# 5층 들보 조각(지붕 무너지고 남은 것)
BEAM = []
cand = sorted(((min(crown(bx, -6), crown(bx, 6)), bx) for bx in (-5, -4, -3, -2)), reverse=True)
yb, bx = cand[0]
if yb >= 166:
    yb = min(yb, 170)
    for dz in range(-5, 6): put(CX+bx, yb, CZ+dz, 'minecraft:dark_oak_log[axis=z]'); BEAM.append((CX+bx, yb, CZ+dz))
bx2 = bx+3; yb2 = min(crown(bx2, 6), 170)                      # 남쪽 벽에만 얹혀 부러진 들보
if yb2 >= 166:
    for dz in range(2, 6): put(CX+bx2, yb2, CZ+dz, 'minecraft:dark_oak_log[axis=z]'); BEAM.append((CX+bx2, yb2, CZ+dz))
print('들보', len(BEAM), cand[:2], yb2)

# ---------- 오름: 계단 2줄 + 사다리 ----------
STAIRS = []
for i in range(9):                     # 1→2층: 서쪽 벽(x=-5) z -4→+4, 남쪽으로 오름
    x, z, y = CX-5, CZ-4+i, 137+i; STAIRS.append((x, y, z, 'south'))
for i in range(9):                     # 2→3층: 남쪽 벽(z=5) x -4→+4, 동쪽으로 오름
    x, z, y = CX-4+i, CZ+5, 146+i; STAIRS.append((x, y, z, 'east'))
for (x, y, z, f) in STAIRS:
    put(x, y, z, stair('stone_bricks', f))
    base = 137 if y < 146 else 146
    for yy in range(base, y): put(x, yy, z, 'stone_bricks' if vnoise(x, yy, z, 3, 31) < 0.7 else 'cracked_stone_bricks')
    for yy in range(y+1, y+4):                                # 머리 위 3칸 비움(층 바닥 구멍)
        if (x, yy, z) in P and yy in FL.values(): P[(x, yy, z)] = 'minecraft:air'
LAD = [(CX-5, y, CZ) for y in range(155, 164)]
for (x, y, z) in LAD:
    put(x, y, z, 'minecraft:ladder[facing=east,waterlogged=false]')
put(CX-5, 164, CZ, 'air'); put(CX-5, 165, CZ, 'air')

# ---------- 문(남쪽) · 활 쏘는 틈 ----------
for dz in (6, 7):
    for dx in (-1, 0, 1):
        for y in (137, 138): put(CX+dx, y, CZ+dz, 'air')
    put(CX, 139, CZ+dz, 'air')
    put(CX-1, 139, CZ+dz, stair('stone_bricks', 'west', 'top')); put(CX+1, 139, CZ+dz, stair('stone_bricks', 'east', 'top'))
put(CX, 140, CZ+7, 'chiseled_stone_bricks')
SLITS = {1: ('N', 'E'), 2: ('N', 'E', 'W'), 3: ('N', 'E', 'S'), 4: ('N', 'S')}
AX = {'N': (0, -1), 'S': (0, 1), 'E': (1, 0), 'W': (-1, 0)}
slit_n = 0
for n, sides in SLITS.items():
    for s in sides:
        ux, uz = AX[s]
        for y in (FL[n]+2, FL[n]+3):
            for k in range(6, 9):
                dx, dz = ux*k, uz*k; x, z = CX+dx, CZ+dz
                if (x, y, z) in P and P[(x, y, z)] != 'minecraft:air' and 'stairs' not in P[(x, y, z)]:
                    if y + 1 <= crown(dx, dz): P[(x, y, z)] = 'minecraft:air'; slit_n += 1

# ---------- 랜턴(층마다 1) ----------
LANT = {1: (2, 3), 2: (-3, -3), 3: (-3, 3), 4: (-4, -3)}
for n in (2, 3, 4):                     # 무너진 바닥이면 남은 바닥 위 벽가 자리로 옮김
    if not floor_keep(n, *LANT[n]):
        for c in ((-4, -3), (-4, 3), (-3, 4), (-4, 2), (-3, -4), (3, 4), (-2, 4)):
            if floor_keep(n, *c) and not (c[0] == -5) and not (n == 2 and c[1] == 4): LANT[n] = c; break
for n, (dx, dz) in LANT.items():
    put(CX+dx, FL[n]+1, CZ+dz, 'minecraft:lantern[hanging=false,waterlogged=false]')

# ---------- 안 잔해(1층 동쪽, 위층에서 떨어진 것) ----------
for dx in range(-5, 6):
    for dz in range(-5, 6):
        if not interior(dx, dz): continue
        p = dx*math.cos(PHB)+dz*math.sin(PHB)
        if p < 2.6 or (dx, dz) == LANT[1]: continue
        h = int(round(1.9*min(1, (p-2.6)/2.4)*(0.5+0.6*vnoise(dx, 0, dz, 2, 41))))
        x, z = CX+dx, CZ+dz
        for k in range(h):
            y = 137+k
            if k == h-1 and vnoise(x, y, z, 2, 42) > 0.6: put(x, y, z, slab(rubmat(x, y, z)))
            elif vnoise(x, y, z, 2, 43) > 0.82: put(x, y, z, 'minecraft:spruce_planks')
            else: put(x, y, z, rubmat(x, y, z))

# ---------- 밑동 둘레 비탈(땅이 낮은 쪽, 드러난 밑동을 덮음) ----------
skirt_n = 0
for dx in range(-34, 35):
    for dz in range(-34, 35):
        r = r_of(dx, dz)
        if not (R_PL < r <= 34): continue                      # 상한 없이 땅과 만날 때까지(땅+0까지 내려감)
        x, z = CX+dx, CZ+dz; gy = g(x, z)
        T = int(math.floor(135.6-(r-R_PL)*(0.78+0.2*vnoise(x, 0, z, 9, 61))))      # 칸마다 1칸 이하로 내려감
        if T <= gy: continue
        for y in range(gy+1, T+1):
            if y == T: put(x, y, z, 'grass_block[snowy=false]' if vnoise(x, y, z, 3, 62) > 0.28 else 'mossy_cobblestone')
            else: put(x, y, z, 'stone' if vnoise(x, y, z, 3, 64) > 0.3 else 'andesite')
            skirt_n += 1
        if cur(x, gy, z).startswith('minecraft:grass_block') and (x, gy, z) not in P: P[(x, gy, z)] = 'minecraft:dirt'

# ---------- 바깥 잔해: 무너진 쪽 비탈 ----------
rub_n = 0
for dx in range(-48, 49):
    for dz in range(-48, 49):
        r = r_of(dx, dz)
        if r <= R_PL: continue
        d = dev(dx, dz); x, z = CX+dx, CZ+dz
        if not (X0 < x < X1 and Z0 < z < Z1): continue
        gy = max([g(x, z)]+[y for (xx, y, zz) in [(x, yy, z) for yy in range(g(x, z)+1, g(x, z)+12)] if (xx, y, zz) in P and not P[(xx, y, zz)].endswith('air')])
        L = 11*(1-d/52)+4*vnoise(x, 0, z, 6, 51)
        h = 0
        if d < 52 and r < R_PL+L:
            h = int(round(3.4*(1-(r-R_PL)/L)*(1-d/70)+1.2*(vnoise(x, 0, z, 3, 52)-0.5)))
        if h <= 0:
            continue
        for k in range(1, h+1):
            y = gy+k
            if k == h and vnoise(x, y, z, 2, 53) > 0.55:
                put(x, y, z, stair(rubmat(x, y, z), outward(dx, dz)) if vnoise(x, y, z, 2, 54) > 0.5 else slab(rubmat(x, y, z)))
            else: put(x, y, z, rubmat(x, y, z))
            rub_n += 1
# 흩어진 돌(비탈 아래쪽, 덩어리 1–4칸) + 떨어진 벽 덩어리 1
import random
rng = random.Random(1520)
stones = 0
for t in range(400):
    if stones >= 26: break
    ang = PHB+math.radians(rng.uniform(-62, 62)); rr = rng.uniform(19, 44)
    dx, dz = int(round(rr*math.cos(ang))), int(round(rr*math.sin(ang))); x, z = CX+dx, CZ+dz
    if not (X0+2 < x < X1-2 and Z0+2 < z < Z1-2) or any((x+a, y, z+b) in P for a in (-2, 0, 2) for b in (-2, 0, 2) for y in range(100, 180)): continue
    n = rng.choice((1, 1, 2, 2, 3, 4))
    cells = [(0, 0), (1, 0), (0, 1), (1, 1)][:n]
    for (a, b) in cells:
        gy = g(x+a, z+b); put(x+a, gy+1, z+b, rubmat(x+a, gy+1, z+b))
        if n >= 3 and (a, b) == (0, 0): put(x, gy+2, z, slab(rubmat(x, gy+2, z)))
    stones += 1
# 떨어진 벽 덩어리: 무너진 쪽 23칸, 접선 방향 6칸 × 3칸, 높이 2(비탈 따라 눕힘, 1칸 묻힘)
fx, fz = CX+round(23*math.cos(PHB)), CZ+round(23*math.sin(PHB))
chunk = 0
for a in range(-3, 3):
    for b in range(-1, 2):
        x, z = fx+round(a*-math.sin(PHB)+b*math.cos(PHB)), fz+round(a*math.cos(PHB)+b*math.sin(PHB))
        gy = g(x, z)
        put(x, gy, z, wallmat(x, gy, z)); put(x, gy+1, z, wallmat(x, gy+1, z)); chunk += 2
        if b == 0 and a in (-1, 1): put(x, gy+2, z, stair('stone_bricks', outward(x-CX, z-CZ)))

# ---------- 겉벽 낱칸 정리(B23): 같은 재질 이웃이 없는 벽 칸은 이웃에 가장 많은 재질로 ----------
WALLS = {'minecraft:stone_bricks', 'minecraft:mossy_stone_bricks', 'minecraft:cracked_stone_bricks', 'minecraft:cobblestone', 'minecraft:tuff_bricks'}
lone_fix = 0
for it in range(2):
    ch = {}
    for (x, y, z), st in P.items():
        if st not in WALLS or r_of(x-CX, z-CZ) > R_HI or y < 136: continue
        nb = [P.get((x+a, y+c, z+b)) for a, b, c in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
        nb = [n for n in nb if n in WALLS]
        if nb and st not in nb: ch[(x, y, z)] = collections.Counter(nb).most_common(1)[0][0]
    for k, v in ch.items(): P[k] = v
    lone_fix += len(ch)

# ---------- 덧씌울 칸 둘레 풀 걷기 ----------
cols = {(x, z) for (x, y, z) in P}
for (x, z) in cols:
    for y in range(g(x, z)+1, min(Y1, g(x, z)+5)):
        if (x, y, z) not in P and plant[A[y-Y0, z-Z0, x-X0]]: P[(x, y, z)] = 'minecraft:air'
    # 덮인 잔디 → 흙(위에 블록이 놓인 땅)
    gy = g(x, z)
    if (x, gy+1, z) in P and P[(x, gy+1, z)] != 'minecraft:air' and cur(x, gy, z).startswith('minecraft:grass_block') and (x, gy, z) not in P:
        P[(x, gy, z)] = 'minecraft:dirt'

# ---------- 목록·수치 ----------
cells = []; same = 0
for (x, y, z), s in sorted(P.items()):
    c = cur(x, y, z)
    cb = c.split('[')[0]; sb = s.split('[')[0]
    if c == s or (sb == cb and sb.endswith('air')): same += 1; continue
    if sb.endswith('air') and cb.endswith('air'): same += 1; continue
    cells.append({'x': x, 'y': y, 'z': z, '전': c, '후': s, '왜': f'망루 시안 {VER}판'})
json.dump({'칸': cells}, open(OUT/f'plan_망루_{VER}.json', 'w', encoding='utf8'), ensure_ascii=False)
sb = collections.Counter(s.split('[')[0].replace('minecraft:', '') for s in P.values() if not s.endswith('air'))
# 남은 비율: 벽 부피 / 온전한 벽(Y175까지) 부피
wall_now = sum(1 for (x, y, z), s in P.items() if y >= 136 and not s.endswith('air') and r_of(x-CX, z-CZ) <= R_HI and not interior(x-CX, z-CZ))
wall_full = 0
for dx in range(-9, 10):
    for dz in range(-9, 10):
        r = r_of(dx, dz)
        if interior(dx, dz) or r > R_HI: continue
        if r <= R_LO: wall_full += TIP-136+1
        else: wall_full += TIP-157+1
M = dict(가운데=[CX, CZ], 무너진쪽_도=PHB_DEG, 꼭대기Y=max(y for (x, y, z), s in P.items() if not s.endswith('air')),
         땅_탑자리=[int(G[CZ-Z0-9:CZ-Z0+10, CX-X0-9:CX-X0+10].min()), int(G[CZ-Z0-9:CZ-Z0+10, CX-X0-9:CX-X0+10].max())],
         놓는블록=sum(sb.values()), 바뀌는칸=len(cells), 이미같음=same, 블록=dict(sb.most_common()), 벽_남은비율=round(wall_now/wall_full, 3),
         바깥잔해칸=rub_n, 밑동비탈칸=skirt_n, 겉벽낱칸정리=lone_fix, 흩어진돌=stones, 벽덩어리칸=chunk, 틈칸=slit_n, 상자=[X0, Z0, X1, Z1])
json.dump(M, open(OUT/f'수치_{VER}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
pk = np.array([[x, y, z] for (x, y, z) in P], np.int32); ps = np.array([P[tuple(k)] for k in pk.tolist()])
np.savez_compressed(OUT/f'설계_{VER}.npz', pos=pk, st=ps, origin=np.array([X0, Y0, Z0]))
if len(sys.argv) <= 2: np.savez_compressed(OUT/'설계.npz', pos=pk, st=ps, origin=np.array([X0, Y0, Z0]))
print(json.dumps(M, ensure_ascii=False))
