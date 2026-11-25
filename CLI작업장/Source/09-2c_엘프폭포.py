"""09-2c 엘프 협곡 폭포 두 개(사용자가 동쪽 벽을 뚫어 만든 골짜기·물길·자연 다리, 11/22).
 1. 높은 폭포: 자연 다리(아치) 서쪽 가장자리를 4칸 파서 홈을 내고, 아치 윗면에 샘 웅덩이 + 물길, 홈에서 골짜기 물길(Y73)로 떨어지는 물기둥.
    떨어지는 자리 아래 물 바닥을 반지름 5로 Y62까지 파서 웅덩이
 2. 낮은 폭포: 아치 밑 물 턱(X 1316–1322, 물 Y73→Y66 비탈)을 X1318에서 곧게 떨어지는 턱으로. 턱 아래 X1318–1326을 Y58까지 파서 웅덩이
떨어지는 물은 water[level=8], 칸마다 fluid_ticks를 넣어 게임이 다시 흐름을 맞추게 함. 재질은 둘레 돌 그대로(새 재질 없음).
실행: python -I Source/09-2c_엘프폭포.py [plan|write]   (write는 게임이 꺼져 있을 때만)
그림 Preview/09-2c/, 기록 QA/09-2c/"""
import sys, os, json, collections, subprocess, shutil
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io
AR = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치\dimensions\minecraft\overworld\region'))
QA = WS/'QA/09-2c'; QA.mkdir(parents=True, exist_ok=True); PV = WS/'Preview/09-2c'; PV.mkdir(parents=True, exist_ok=True)
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'
if MODE == 'write' and 'javaw.exe' in subprocess.run(['tasklist'], capture_output=True, text=True, errors='replace').stdout.lower():
    sys.exit('게임(javaw)이 켜져 있어 쓰지 않음')
X0, Z0, SX, SZ = 1168, 2720, 304, 224
def load():
    V = np.full((384, SZ, SX), io.AIR, np.int32); cache = {}
    for cz in range(SZ//16):
        for cx in range(SX//16):
            X, Z = X0+cx*16, Z0+cz*16; f = AR/f'r.{X//512}.{Z//512}.mca'
            if f not in cache: cache[f] = f.read_bytes()
            V[:, cz*16:cz*16+16, cx*16:cx*16+16] = io.chunk_volume(io.parse(io.payload(cache[f], (Z % 512//16)*32+X % 512//16))[1])
    return V
V = load(); V0 = V.copy()
N = io.REG.names
lut = lambda c: np.array([c(n) for n in N], bool)
isair = lut(lambda n: n in ('air', 'cave_air'))
iswater = lut(lambda n: n == 'water')
issolid = lut(lambda n: not (n in ('air', 'cave_air', 'water', 'vine', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'leaf_litter', 'bush', 'moss_carpet') or n.endswith('_leaves')))
SRC = io.REG.get('water', level='0'); FALL = io.REG.get('water', level='8'); AIR = io.AIR; STONE = io.REG.get('stone')
Y = lambda y: y + 64
def at(x, y, z): return V[Y(y), z-Z0, x-X0]
def put(x, y, z, b): V[Y(y), z-Z0, x-X0] = b
TICK = set(); st = collections.Counter()
# ---------------------------------------------------------------- 1. 높은 폭포
# 아치 서쪽 가장자리 찾기: z마다 Y120–150에 고체, Y100은 빈 칸인 첫 x
lip = {}
for z in range(2806, 2828):
    for x in range(1235, 1290):
        col = issolid[V[:, z-Z0, x-X0]]
        if col[Y(120):Y(151)].any() and not col[Y(100)]:
            lip[z] = (x, int(383 - np.argmax(col[::-1])) - 64); break
NZ = [2812, 2813, 2814, 2815]
assert all(z in lip for z in NZ), lip
lx = max(lip[z][0] for z in NZ); ltop = min(lip[z][1] for z in NZ)
yf = ltop - 2                       # 홈 바닥(이 칸은 돌), 물은 yf+1
st['높은폭포_가장자리x'] = lx; st['높은폭포_윗면Y'] = ltop
# 물길: 가장자리에서 동쪽으로 14칸, 끝에 샘 웅덩이 7×7(2칸 깊이)
CH = [(x, z) for x in range(lx-3, lx+14) for z in NZ]
pool_c = (lx+17, 2813)
POOL = [(x, z) for x in range(pool_c[0]-3, pool_c[0]+4) for z in range(pool_c[1]-3, pool_c[1]+4) if (x-pool_c[0])**2 + (z-pool_c[1])**2 <= 12]
for (x, z) in CH + POOL:
    deep = 2 if (x, z) in POOL else 1
    # 물 칸 위는 비움, 물 칸, 그 아래는 고체 바닥(빈 칸이면 돌로 메움)
    for y in range(yf+1, yf+12):
        if issolid[at(x, y, z)] or iswater[at(x, y, z)]: put(x, y, z, AIR); st['높은폭포_판칸'] += 1
    for k in range(deep):
        put(x, yf+1-k, z, SRC); TICK.add((x, yf+1-k, z))
    if not issolid[at(x, yf-deep+1, z)] and not iswater[at(x, yf-deep+1, z)]:
        pass
    b = yf - deep + 1 - 1
    if not issolid[at(x, b, z)]: put(x, b, z, STONE); st['높은폭포_바닥메움'] += 1
    # 옆 둑: 물길 양옆이 비어 있으면(아치가 얇은 곳) 돌로 1칸 둑
for (x, z) in CH + POOL:
    for dz, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        q = (x+dx, z+dz)
        if q in CH or q in POOL or q[0] < lx: continue
        for y in (yf, yf+1):
            if not issolid[at(q[0], y, q[1])] and not iswater[at(q[0], y, q[1])]: put(q[0], y, q[1], STONE); st['높은폭포_둑'] += 1
# 홈 앞(가장자리 바깥) 물기둥: x = lx-4 .. 가장자리 앞 1칸에서 떨어짐. 물길이 lx-3까지 왔으므로 lx-4 열이 떨어지는 열
fx = lx - 4
for z in NZ:
    # 물길 끝 앞 칸 아래 고체(아치 밑면 등)가 있으면 비움
    y = yf + 1
    while y > 73:
        c = at(fx, y, z)
        if iswater[c] and y <= 73: break
        if issolid[c]: st['높은폭포_기둥길_판칸'] += 1
        put(fx, y, z, FALL); TICK.add((fx, y, z)); st['높은폭포_떨어지는물'] += 1
        y -= 1
    # 물길 끝(lx-3..)은 가장자리 밖이라 아래가 비어 있을 수 있음 → 물길 바닥이 비면 돌
st['높은폭포_낙차'] = yf + 1 - 73
# 떨어지는 자리 웅덩이: 반지름 5, 물 바닥을 Y62까지
pc = (fx, 2813)
for x in range(fx-6, fx+7):
    for z in range(2807, 2820):
        r2 = (x-pc[0])**2 + (z-pc[1])**2
        if r2 > 30: continue
        if not iswater[at(x, 73, z)] and not iswater[at(x, 72, z)]: continue
        bottom = 62 + (2 if r2 > 16 else 0)
        for y in range(bottom, 73):
            if not iswater[at(x, y, z)]: put(x, y, z, SRC); st['높은폭포_웅덩이판칸'] += 1
        if not issolid[at(x, bottom-1, z)]: put(x, bottom-1, z, STONE)
# ---------------------------------------------------------------- 2. 낮은 폭포
CHZ = [z for z in range(2790, 2850) if any(iswater[at(x, y, z)] for x in (1312, 1314) for y in (72, 73))]
st['낮은폭포_물폭'] = len(CHZ)
for z in CHZ:
    # 서쪽 구간 x 1300–1317: Y73까지 물(흐르는 물 → 고인 물), 바닥 고체
    for x in range(1300, 1318):
        for y in range(66, 74):
            c = at(x, y, z)
            if iswater[c] and c != SRC: put(x, y, z, SRC); st['낮은폭포_고인물로'] += 1
    # 턱 x=1317: Y72 이하 물이면 돌(곧은 턱)
    for y in range(60, 73):
        if iswater[at(1317, y, z)]: put(1317, y, z, STONE); st['낮은폭포_턱돌'] += 1
    if not issolid[at(1317, 73, z)]: put(1317, 73, z, SRC); TICK.add((1317, 73, z))
    # 동쪽 x 1318–1332: Y67–73의 물은 비우고, X1318은 떨어지는 물, 바닥 웅덩이
    for x in range(1318, 1333):
        for y in range(67, 74):
            c = at(x, y, z)
            if iswater[c]: put(x, y, z, AIR); st['낮은폭포_비탈물지움'] += 1
        if not any(iswater[at(x, y, z)] for y in range(58, 67)) and not any(iswater[V0[Y(y), z-Z0, x-X0]] for y in range(58, 74)): continue
        bottom = 58 if x <= 1326 else 61
        for y in range(bottom, 67):
            if at(x, y, z) != SRC: put(x, y, z, SRC); st['낮은폭포_웅덩이칸'] += 1
        if not issolid[at(x, bottom-1, z)]: put(x, bottom-1, z, STONE)
    for y in range(67, 74):
        put(1318, y, z, FALL); TICK.add((1318, y, z))
    st['낮은폭포_낙차'] = 7
D = V != V0
st['바뀐칸'] = int(D.sum())
st['물이된칸'] = int((D & iswater[V] & ~iswater[V0]).sum()); st['물이빠진칸'] = int((D & ~iswater[V] & iswater[V0]).sum())
print(dict(st))
# ---------------------------------------------------------------- 그림(09-2_그림.py 눈높이)
import importlib.util
spec = importlib.util.spec_from_file_location('g', WS/'Source/09-2_그림.py'); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
g.OUT = PV
CAMS = [('높은폭포_분지쪽에서', (1205, 82, 2813, 270, -18)), ('높은폭포_가까이', (1222, 78, 2800, 300, -25)), ('낮은폭포_아치밑', (1300, 76, 2820, 270, 2)), ('위에서_아치', (1215, 175, 2813, 270, 45))]
for nm, (x, y, z, yw, pt) in CAMS:
    a = g.eye_img(V0, X0, -64, Z0, (x, y, z), yw, pt, far=160); b = g.eye_img(V, X0, -64, Z0, (x, y, z), yw, pt, far=160)
    g.pair(a, b, f'엘프 폭포 {nm} ({x},{y},{z})', f'{nm}.png')
json.dump(dict(통계=dict(st), 홈z=NZ, 가장자리=lip), open(QA/f'통계{"" if MODE == "write" else "_시험"}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
if MODE != 'write': print('시험 끝(쓰지 않음)'); sys.exit()
# ---------------------------------------------------------------- 쓰기
BK = WS/'백업/09-2/폭포_전'; BK.mkdir(parents=True, exist_ok=True)
regs = sorted({(x//512, z//512) for x in range(X0, X0+SX, 16) for z in range(Z0, Z0+SZ, 16)})
for rx, rz in regs:
    f = AR/f'r.{rx}.{rz}.mca'
    if not (BK/f.name).exists(): shutil.copy2(f, BK/f.name)
for rx, rz in regs:
    f = AR/f'r.{rx}.{rz}.mca'; raw = f.read_bytes(); patches = {}
    for i in range(1024):
        cz, cx = divmod(i, 32); X, Z = rx*512+cx*16, rz*512+cz*16
        if not (X0 <= X < X0+SX and Z0 <= Z < Z0+SZ): continue
        sl = (slice(None), slice(Z-Z0, Z-Z0+16), slice(X-X0, X-X0+16)); d = D[sl]
        if not d.any(): continue
        name, root = io.parse(io.payload(raw, i)); v = io.chunk_volume(root); assert (v == V0[sl]).all()
        for tag in ('fluid_ticks', 'block_ticks'):
            if tag in root:
                et, arr = root[tag][1]; root[tag] = (9, (et, [e for e in arr if not d[io.gint(e, 'y')+64, io.gint(e, 'z') % 16, io.gint(e, 'x') % 16]]))
        P3 = lambda v_: (3, int(v_).to_bytes(4, 'big', signed=True))
        add = [{'i': (8, 'minecraft:water'), 'p': P3(0), 't': P3(2), 'x': P3(x), 'y': P3(y), 'z': P3(z)} for (x, y, z) in TICK if X <= x < X+16 and Z <= z < Z+16]
        et, arr = root.get('fluid_ticks', (9, (10, [])))[1]; root['fluid_ticks'] = (9, (10, arr + add)) if (arr or add) else (9, (et, arr))
        io.store_volume(root, V[sl].astype(np.int32), v)
        new = V[sl].astype(np.int32); na = ~isair[new]; t_ = 384-np.argmax(na[::-1], axis=0); t_[~na.any(0)] = 0
        hms = root['Heightmaps'][1]; hms['WORLD_SURFACE'] = (12, io.pack_heightmap(t_))
        for kk in ('MOTION_BLOCKING', 'MOTION_BLOCKING_NO_LEAVES', 'OCEAN_FLOOR'): hms.pop(kk, None)
        for s in root['sections'][1][1]:
            for kk in ('BlockLight', 'SkyLight'): s.pop(kk, None)
        root['isLightOn'] = (1, b'\x00')
        patches[i] = io.serialize(name, root)
    if patches: io.write_region(f, raw, patches); print('씀', f.name, len(patches))
print('끝')
