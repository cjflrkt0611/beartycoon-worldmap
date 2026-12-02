"""13-2 평야 성터(13차, S4 허물어진 본성 0.5배)를 정본 땅에 '지형 따라 앉히기'로 얹는다(12/02 사용자: 먼저 보여 주고 허락 뒤 배치).

- 설계: review/claude/07-2_마을건축/ruins13.py (y=-1 = 땅 윗면, 원점 = 성터 가운데).
- 자리: 성터 가운데 = 세계 (3245, *, 2355), 돌리지 않음. 창 x 3104–3391, z 2240–2463 (리전 r.6.4 하나).
- 땅 높이 G: 칸마다 공기·풀·꽃·낙엽이 아닌 가장 높은 블록. 본성 받침 상자(설계 meta.keep_box)만 평평하게(상자 안 땅 높이 중앙값),
  상자 밖 10칸은 받침 높이와 원래 높이를 거리로 섞음(흙 채우기·깎기, 윗면 잔디).
- 설계 블록 (x,y,z) → 세계 (3245+x, Gt+1+y, 2355+z). y<0(길 면·해자 물·바닥)은 땅을 바꿈. 놓는 칸의 풀·꽃은 걷음.
- 해자 물: 물 칸 옆(같은 높이)이 공기이면 그 칸에 진흙 둑을 세워 물이 흘러 넘치지 않게 함.
- 잔디 위 풀·꽃: 놓은 돌 바로 위 칸에 남은 풀은 걷음.
실행: python -I -X utf8 13-2_성터앉히기.py preview   → 작업본 CLI작업장/월드/정본작업본_13-2/region/r.6.4.mca + Preview/13-2/
      python -I -X utf8 13-2_성터앉히기.py write     → 정본에 씀(사용자 허락·세계잠금·게임 닫힘·백업 뒤에만)
"""
import sys, os, shutil, json, time, hashlib, struct
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[1]; ROOT = WS.parent
sys.path.insert(0, str(WS/'Source'))
sys.path[:0] = [str(ROOT/'review/claude/07-2_마을건축'), str(ROOT/'review/claude/07-1_경유구조물')]
import b31_io as io
import ruins13

MODE = sys.argv[1] if len(sys.argv) > 1 else 'preview'
AR = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치\dimensions\minecraft\overworld\region'))
WORK = WS/'월드/정본작업본_13-2/region'; WORK.mkdir(parents=True, exist_ok=True)
PV = WS/'Preview/13-2'; PV.mkdir(parents=True, exist_ok=True)
QA = WS/'QA/13-2'; QA.mkdir(parents=True, exist_ok=True)
BK = WS/'백업/13-2/정본_성터전'
CX, CZ = 3245, 2355
X0, Z0, SX, SZ = 3104, 2240, 288, 224
REGF = 'r.6.4.mca'
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)

src = AR/REGF
base = BK/REGF if (BK/REGF).exists() else src            # 13차 배치 뒤에는 배치 전 백업에서 다시 만든다
raw = base.read_bytes()
src_hash = hashlib.sha256(raw).hexdigest()
cur_hash = hashlib.sha256(src.read_bytes()).hexdigest()
V = np.full((384, SZ, SX), io.AIR, np.int32)
for cz in range(SZ//16):
    for cx in range(SX//16):
        X, Z = X0+cx*16, Z0+cz*16
        p = io.payload(raw, (Z % 512//16)*32+X % 512//16)
        if p: V[:, cz*16:cz*16+16, cx*16:cx*16+16] = io.chunk_volume(io.parse(p)[1])
V0 = V.copy()
log('정본 읽음', src_hash[:12])
N = io.REG.names
OPEN = {'air', 'cave_air', 'void_air', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'firefly_bush', 'leaf_litter', 'wildflowers',
        'azure_bluet', 'poppy', 'dandelion', 'oxeye_daisy', 'cornflower', 'allium', 'pink_petals', 'snow', 'short_dry_grass', 'tall_dry_grass'}
def lut(f): return np.array([f(n) for n in N] + [False]*4096, bool)
openm = lut(lambda n: n in OPEN)
solid = ~openm[V]
G = 383 - np.argmax(solid[::-1], axis=0) - 64          # 땅 윗면 세계 y (z, x)
log('땅 높이', int(G.min()), int(G.max()), '중앙', int(np.median(G)))

b = ruins13.ruins_s4_half()
B = b.b
kx0, kz0, kx1, kz1 = b.meta['keep_box']
# ---- 목표 땅 높이 Gt: 본성 받침 평평 + 둘레 10칸 섞기
Gt = G.astype(np.float64).copy()
xs = np.arange(SX) + X0 - CX; zs = np.arange(SZ) + Z0 - CZ
XX, ZZ = np.meshgrid(xs, zs)
inbox = (XX >= kx0) & (XX <= kx1) & (ZZ >= kz0) & (ZZ <= kz1)
P = int(np.median(G[inbox]))
dx = np.maximum(np.maximum(kx0 - XX, XX - kx1), 0); dz = np.maximum(np.maximum(kz0 - ZZ, ZZ - kz1), 0)
d = np.hypot(dx, dz)
w = np.clip(1 - d/10.0, 0, 1); w = w*w*(3 - 2*w)
Gt = np.rint(G*(1 - w) + P*w).astype(np.int32)
log('본성 받침 높이', P, '받침 상자 원래 높이', int(G[inbox].min()), '–', int(G[inbox].max()))
R = io.REG.get
AIR = io.AIR; DIRT = R('dirt'); GRASS = R('grass_block', snowy='false'); MUD = R('mud'); STONE = R('stone')
# ---- 땅 고치기(받침)
for (z, x) in zip(*np.nonzero(Gt != G)):
    g, t = int(G[z, x]), int(Gt[z, x])
    if t > g:
        for y in range(g + 1, t + 1): V[y + 64, z, x] = DIRT
    else:
        for y in range(t + 1, g + 1): V[y + 64, z, x] = AIR
        # 깎은 칸 위 풀·꽃도 걷기
    for y in range(t + 1, t + 4):
        if openm[V[y + 64, z, x]]: V[y + 64, z, x] = AIR
    V[t + 64, z, x] = GRASS
    for y in range(t - 3, t):
        if N[V[y + 64, z, x]] in ('air',): V[y + 64, z, x] = DIRT
# ---- 설계 얹기(해자는 따로)
def sid(s):
    nm, _, pr = s.partition('[')
    props = dict(kv.split('=') for kv in pr.rstrip(']').split(',')) if pr else {}
    return R(nm, **props)
WATER = R('water', level='0')
moat = {}
for (x, y, z), s in B.items():
    if s.startswith('water'):
        moat[(x, z)] = max(moat.get((x, z), 0), -y)
cache = {}
placed = 0
cols = set()
for (x, y, z), s in sorted(B.items(), key=lambda kv: kv[0][1]):
    if (x, z) in moat and y < 0 and not s.startswith('stone_bricks'):
        continue
    wx, wz = CX + x - X0, CZ + z - Z0
    if not (0 <= wx < SX and 0 <= wz < SZ): continue
    i = cache.get(s) or cache.setdefault(s, sid(s))
    wy = int(Gt[wz, wx]) + 1 + y
    V[wy + 64, wz, wx] = i; placed += 1; cols.add((wz, wx))
# 해자: 물 높이 L = 둘레 3x3 땅 최저, 이웃 해자 칸과 차이 1 이하(낮추기), 계단 진 곳은 높은 쪽에 돌 보(堰)
Lm = {}
for (x, z) in moat:
    wx, wz = CX + x - X0, CZ + z - Z0
    Lm[(x, z)] = int(Gt[max(wz-1, 0):wz+2, max(wx-1, 0):wx+2].min())
for _ in range(60):
    ch = 0
    for (x, z), L in Lm.items():
        m = min([Lm[q] for q in ((x+1, z), (x-1, z), (x, z+1), (x, z-1)) if q in Lm] + [L + 1]) + 1
        if L > m: Lm[(x, z)] = m; ch += 1
    if not ch: break
# 해자 전부 물(계단 높이) — 계단 진 곳은 위 물이 아래로 넘쳐 흐르게(흐르는 물 + 물 틱), 넘칠 둑은 흙으로 높임
for (x, z), L in Lm.items():
    wx, wz = CX + x - X0, CZ + z - Z0
    g = int(Gt[wz, wx]); dep = moat[(x, z)]
    for y in range(L + 1, g + 1): V[y + 64, wz, wx] = AIR
    for y in range(L + 1, L + 4):
        if openm[V[y + 64, wz, wx]]: V[y + 64, wz, wx] = AIR
    for y in range(L - dep + 1, L + 1): V[y + 64, wz, wx] = WATER
    V[L - dep + 64, wz, wx] = MUD
    cols.add((wz, wx))
MOATW = {(CZ + z - Z0, CX + x - X0) for (x, z) in Lm}
# 해자 가 언덕: 물 칸에서 이웃 땅이 물보다 2칸 넘게 높으면 비탈(1칸씩 깎기)
log('놓은 블록', placed, '해자 칸', len(Lm), '물 높이', min(Lm.values()), '–', max(Lm.values()))
# 설계 길 칸: 위 풀 걷기 / 돌 기둥 위 풀 걷기
for (wz, wx) in cols:
    top = 383 - np.argmax((~openm[V[:, wz, wx]])[::-1])
    for y in range(top + 1, top + 3):
        if openm[V[y, wz, wx]] and N[V[y, wz, wx]] != 'air' and N[V[y, wz, wx]] != 'moss_carpet': V[y, wz, wx] = AIR
# 흐름 흉내: 물 옆 빈칸으로 퍼짐(7칸), 아래가 비면 떨어짐. 해자 밖으로 나가면 그 칸 둑을 흙으로 높이고 다시
def simulate():
    isw = V == WATER
    fl = {}
    from collections import deque
    dq = deque()
    ys, zs_, xs_ = np.nonzero(isw)
    for y, z, x in zip(ys, zs_, xs_):
        for dz_, dx_ in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (y, z + dz_, x + dx_)
            if 0 <= q[1] < SZ and 0 <= q[2] < SX and openm[V[q]] and q not in fl:
                fl[q] = 1; dq.append(q)
    while dq:
        q = dq.popleft(); k = fl[q]; y, z, x = q
        b_ = (y - 1, z, x)
        if openm[V[b_]]:
            if fl.get(b_, 99) > 8 or fl.get(b_) is None: fl[b_] = 8; dq.append(b_)
            continue
        kk = 1 if k == 8 else k + 1
        if kk > 7: continue
        for dz_, dx_ in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n_ = (y, z + dz_, x + dx_)
            if 0 <= n_[1] < SZ and 0 <= n_[2] < SX and openm[V[n_]] and (n_ not in fl or (fl[n_] != 8 and fl[n_] > kk)):
                fl[n_] = kk; dq.append(n_)
    return fl
raised = 0
for it in range(30):
    fl = simulate()
    out = {(z, x): y for (y, z, x) in fl if (z, x) not in MOATW}
    if not out: break
    for (z, x), y in out.items():
        g = 383 - int(np.argmax((~openm[V[:, z, x]])[::-1]))
        for yy in range(g + 1, y + 1): V[yy, z, x] = DIRT
        if openm[V[y + 1, z, x]]: V[y + 1, z, x] = AIR
        V[y, z, x] = GRASS; raised += 1
    log('둑 높임', it, len(out))
FLOW = {}
for (y, z, x), k in fl.items():
    V[y, z, x] = R('water', level=str(k)); FLOW[(y, z, x)] = k
log('흐르는 물 칸', len(FLOW), '둑 높인 칸', raised)
D = V != V0
log('바뀐 칸', int(D.sum()))
# ---- 검사 기록
qa = {'원본해시': src_hash, '받침높이': P, '바뀐칸': int(D.sum()), '놓은블록': placed,
      '땅높이_최소최대': [int(G.min()), int(G.max())], '바뀐칸_최고y': int(np.nonzero(D.any((1, 2)))[0].max() - 64),
      '창': [X0, Z0, X0 + SX - 1, Z0 + SZ - 1]}
# 물이 공기 옆에 남았는지
qa['물_샐곳'] = len([1 for (y, z, x) in simulate() if (z, x) not in MOATW])
qa['흐르는물'] = len(FLOW)
json.dump(qa, open(QA/f'{MODE}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
log(qa)
np.save(PV/'V_after_top.npy', np.stack([G, Gt]))
# ---- 그림(위에서 + 남동 등각, 땅 윗면 3칸 + 놓은 블록)
sys.path.insert(0, str(ROOT/'review/claude/07-1_경유구조물'))
from schemlib import render
import schemlib
schemlib.COL.update({'grass_block': (104, 150, 64), 'dirt': (120, 86, 58), 'mud': (60, 52, 50), 'stone': (125, 125, 125), 'leaf_litter': (150, 110, 60), 'wildflowers': (230, 210, 90), 'bush': (70, 120, 50), 'fern': (80, 130, 60), 'large_fern': (80, 130, 60), 'water': (50, 90, 200), 'gravel': (130, 124, 120), 'coarse_dirt': (110, 80, 56), 'azure_bluet': (210, 220, 236), 'short_grass': (90, 140, 60), 'moss_carpet': (90, 120, 50), 'mossy_cobblestone': (100, 116, 90)})
blocks = {}
air_ = lut(lambda n: n in ('air', 'cave_air', 'void_air'))
na = ~air_[V]
top = 383 - np.argmax(na[::-1], axis=0)
lo = Gt.min() - 2
for z in range(4, SZ - 4):
    for x in range(4, SX - 4):
        t = int(top[z, x])
        g = int(Gt[z, x]) + 64
        for y in range(min(g - 2, t), t + 1):
            k = V[y, z, x]
            if air_[k]: continue
            key = io.REG.keys[k].replace('minecraft:', '').split('[')[0]
            blocks[(x + X0 - CX, y - 64 - lo, z + Z0 - CZ)] = key
K = {k: v for k, v in blocks.items() if 0 <= k[0] <= 90 and -60 <= k[2] <= 20}
render(K, str(PV/f'성터13_{MODE}_본성.png'), '본성 둘레', a=7)
render(blocks, str(PV/f'성터13_{MODE}.png'), f'평야 성터 13차 0.5배 — 정본 땅 위({MODE}), 가운데 = 세계 3245,{P},2355', a=3)
log('그림', PV/f'성터13_{MODE}.png')
# ---- 쓰기
regs = [REGF]
if MODE == 'preview':
    dst = WORK/REGF
    shutil.copy2(src, dst); raw_t = dst.read_bytes()      # 지금 정본 위에 덮어 비교
    target = dst
elif MODE == 'write':
    BK.mkdir(parents=True, exist_ok=True)
    if not (BK/REGF).exists(): shutil.copy2(src, BK/REGF)
    assert hashlib.sha256((BK/REGF).read_bytes()).hexdigest() == src_hash
    BK2 = WS/'백업/13-2/정본_해자고침전'; BK2.mkdir(parents=True, exist_ok=True)
    if not (BK2/REGF).exists(): shutil.copy2(src, BK2/REGF)
    assert hashlib.sha256((BK2/REGF).read_bytes()).hexdigest() == cur_hash
    raw_t = raw; target = src
else:
    sys.exit('preview|write')
patches = {}
for cz in range(SZ//16):
    for cx in range(SX//16):
        X, Z = X0+cx*16, Z0+cz*16
        sl = (slice(None), slice(cz*16, cz*16+16), slice(cx*16, cx*16+16))
        i = (Z % 512//16)*32 + X % 512//16
        name, root = io.parse(io.payload(raw_t, i)); v = io.chunk_volume(root)
        new = V[sl].astype(np.int32)
        d_ = new != v
        if not d_.any(): continue
        for tag in ('fluid_ticks', 'block_ticks'):
            if tag in root:
                et, arr = root[tag][1]; root[tag] = (9, (et, [e for e in arr if not d_[io.gint(e, 'y')+64, io.gint(e, 'z') % 16, io.gint(e, 'x') % 16]]))
        if 'block_entities' in root:
            et, arr = root['block_entities'][1]; root['block_entities'] = (9, (et, [e for e in arr if not d_[io.gint(e, 'y')+64, io.gint(e, 'z') % 16, io.gint(e, 'x') % 16]]))
        io.store_volume(root, new, v)
        tk = [(y, z, x) for (y, z, x) in FLOW if cz*16 <= z < cz*16+16 and cx*16 <= x < cx*16+16]
        if tk:
            I4 = lambda n: (3, struct.pack('>i', int(n)))
            ent = [{'i': (8, 'minecraft:water'), 'x': I4(x + X0), 'y': I4(y - 64), 'z': I4(z + Z0), 't': I4(5), 'p': I4(0)} for (y, z, x) in tk]
            et, arr = root['fluid_ticks'][1] if 'fluid_ticks' in root else (10, [])
            root['fluid_ticks'] = (9, (10, list(arr) + [{k: v_ for k, v_ in e.items()} for e in ent]))
        nn = ~air_[new]; t_ = 384-np.argmax(nn[::-1], axis=0); t_[~nn.any(0)] = 0
        hms = root['Heightmaps'][1]; hms['WORLD_SURFACE'] = (12, io.pack_heightmap(t_))
        for kk in ('MOTION_BLOCKING', 'MOTION_BLOCKING_NO_LEAVES', 'OCEAN_FLOOR'): hms.pop(kk, None)
        for s in root['sections'][1][1]:
            for kk in ('BlockLight', 'SkyLight'): s.pop(kk, None)
        root['isLightOn'] = (1, b'\x00')
        patches[i] = io.serialize(name, root)
io.write_region(target, raw_t, patches)
log('씀', target, '청크', len(patches))
# 다시 읽어 확인
raw2 = target.read_bytes(); bad = 0
for cz in range(SZ//16):
    for cx in range(SX//16):
        X, Z = X0+cx*16, Z0+cz*16
        p = io.payload(raw2, (Z % 512//16)*32+X % 512//16)
        if (io.chunk_volume(io.parse(p)[1]) != V[:, cz*16:cz*16+16, cx*16:cx*16+16]).any(): bad += 1
log('다시 읽기 불일치 청크', bad)
if MODE == 'preview':
    assert hashlib.sha256(src.read_bytes()).hexdigest() == cur_hash, '정본이 바뀜!'
    log('정본 해시 그대로')
