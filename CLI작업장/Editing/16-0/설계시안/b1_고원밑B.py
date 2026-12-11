"""16-0 고원 밑 B '버려진 산울타리 미로 정원' 칸 설계(읽기만, 세계 쓰기 0).
정본을 직접 읽어 칸마다 전 블록을 적고 → 고원밑B_칸.json(apply_고원밑B.py 가 씀), 수치 고원밑B_수치.json, 그림 Preview/16-0/고원밑B_*.png
- 산울타리: 참나무 잎(일부 짙은 참나무 잎) persistent=true, 두께 2, 높이 3(닳은 곳 2, 무너진 틈 0). 자작 없음.
- 격자 미로(깊이 우선 + 고리 몇 개)를 23° 돌리고 큰 물결(±13칸)로 휨, 바깥 울타리는 둥근 덩이 밖을 빼 들쭉날쭉(들머리 여럿).
- 가운데 무너진 정자(이끼 석재 바닥·기둥 6·반쯤 남은 지붕)·마른 분수, 막다른 길 작은 보상 상자 8, 정자 큰 보상 1(보물 목록은 mcfunction).
- 검사: 들머리 → 정자 길 있음(걷기: 이웃 칸 높이 차 1 이하, 높이 2·3 울타리는 못 넘음), 곧은 32칸 벽, 설치 상자·흙길·인공 블록 0."""
import sys, json, math, collections, gzip
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\설계시안')
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import c0_공통 as C
import v0_눈높이 as Vr
import b31_io as io, b94_lib as L
import subprocess
if b'javaw.exe' in subprocess.run(['tasklist', '/FI', 'IMAGENAME eq javaw.exe', '/NH'], capture_output=True).stdout.lower(): sys.exit('게임이 켜져 있어 읽지 않음')
FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 17); FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 13)
VV, (BX0, BZ0) = L.read_box(4590, 2130, 4900, 2400)
K = C.luts()
NM = np.array(io.REG.names)
SZ, SX = VV.shape[1], VV.shape[2]
G = K['G'][VV]
hgi = 383-np.argmax(G[::-1], axis=0); HG = hgi-64                      # 땅 맨 위 Y
TOP = np.take_along_axis(VV, hgi[None], 0)[0]
NATL = K['NATL'][TOP]
ART = ~NATL & ~K['PATH'][TOP]
for dy in (1, 2, 3, 4):
    a_ = np.take_along_axis(VV, np.clip(hgi+dy, 0, 383)[None], 0)[0]
    ART |= ~(K['A'][a_] | K['SOFT'][a_] | K['LF'][a_] | K['LOG'][a_] | K['WATB'][a_])
WET = np.zeros_like(ART)
for dy in (1,):
    a_ = np.take_along_axis(VV, np.clip(hgi+dy, 0, 383)[None], 0)[0]; WET |= K['WATB'][a_] | K['WL'][a_]
PATHc = K['PATH'][TOP]
def W2(x, z): return int(z-BZ0), int(x-BX0)
# ---------------- 설치 상자(설치 기록 읽기만)
_, root = io.parse(gzip.decompress((L.AW/'data/bt_place/command_storage.dat').read_bytes()))
BOXES = []
for e in root['data'][1]['contents'][1]['s'][1]['log'][1][1]:
    bx = e['box'][1]; b = [io.gint(bx, k) for k in ('x1', 'z1', 'x2', 'z2', 'y1', 'y2')]
    BOXES.append((e['label'][1], min(b[0], b[2]), min(b[1], b[3]), max(b[0], b[2]), max(b[1], b[3])))
BOXM = np.zeros((SZ, SX), bool)
for lab, x0, z0, x1, z1 in BOXES:
    i0, j0 = W2(x0-6, z0-6); i1, j1 = W2(x1+7, z1+7)
    if i1 > 0 and j1 > 0 and i0 < SZ and j0 < SX: BOXM[max(0, i0):i1, max(0, j0):j1] = True
# ---------------- 미로(q3 안 B와 같은 씨앗·모양, 벽 두께 2)
rng = np.random.default_rng(47)
def field(shape, s, seed):
    v = nd.gaussian_filter(np.random.default_rng(seed).standard_normal(shape), s); return v/(v.std()+1e-9)
def noise1(n, s, seed):
    v = nd.gaussian_filter1d(np.random.default_rng(seed).standard_normal(n), s, mode='wrap'); return v/(v.std()+1e-9)
cx0, cz0, cs, nx, nz = 4672, 2192, 8, 19, 16
def rooms_of(w):
    return ((w[1]-1, w[2]), (w[1], w[2])) if w[0] == 'h' else ((w[1], w[2]-1), (w[1], w[2]))
bn = noise1(36, 1.6, 8)
def inside(u, v):
    du, dv = (u-Wm)/Wm, (v-Hm)/Hm; a_ = (math.degrees(math.atan2(dv, du)) % 360)/10
    return math.hypot(du, dv) <= 0.95+0.20*bn[int(a_) % 36]
Wm, Hm = nx*cs/2, nz*cs/2
INR = np.array([[inside((j+0.5)*cs, (i+0.5)*cs) for j in range(nx)] for i in range(nz)])
lb_, _ = nd.label(INR); INR = lb_ == lb_[nz//2, nx//2]
def isin(r): return 0 <= r[0] < nz and 0 <= r[1] < nx and INR[r]
walls = set()
for i in range(nz+1):
    for j in range(nx): walls.add(('h', i, j))
for i in range(nz):
    for j in range(nx+1): walls.add(('v', i, j))
walls = {w for w in walls if any(isin(r) for r in rooms_of(w))}          # 안쪽 방에 닿는 벽만
seen = ~INR.copy(); st = [(nz//2, nx//2)]; seen[st[0]] = True
while st:
    i, j = st[-1]; nb = [(a, b) for a, b in ((i-1, j), (i+1, j), (i, j-1), (i, j+1)) if 0 <= a < nz and 0 <= b < nx and not seen[a, b]]
    if not nb: st.pop(); continue
    a, b = nb[rng.integers(len(nb))]; seen[a, b] = True; st.append((a, b))
    if a != i: walls.discard(('h', max(a, i), j))
    else: walls.discard(('v', i, max(b, j)))
inner = sorted(w for w in walls if all(isin(r) for r in rooms_of(w)))
outer = sorted(w for w in walls if not all(isin(r) for r in rooms_of(w)))
for k in rng.choice(len(inner), int(len(inner)*0.09), replace=False): walls.discard(inner[k])   # 고리 몇 개
WX = field((nz*cs+40, nx*cs+40), 30, 5)*11.0; WZ = field((nz*cs+40, nx*cs+40), 30, 6)*11.0
ca, sa = math.cos(math.radians(23)), math.sin(math.radians(23))
def warp(u, v):
    iu, iv = int(min(max(v, 0), WX.shape[0]-1)), int(min(max(u, 0), WX.shape[1]-1))
    du, dv = u-Wm, v-Hm
    return cx0+Wm+du*ca-dv*sa+WX[iu, iv], cz0+Hm+du*sa+dv*ca+WZ[iu, iv]
def wmid(w):
    if w[0] == 'h': return warp((w[2]+0.5)*cs, w[1]*cs)
    return warp(w[2]*cs, (w[1]+0.5)*cs)
# 들머리 넷: 바깥 벽 가운데 세계 북·서·남·동으로 가장 나간 것(들머리 둘레 방이 막히지 않게 바깥 벽만 뺌)
GATES = []
for name, fn in (('북', lambda x, z: -z), ('서', lambda x, z: -x), ('남', lambda x, z: z), ('동', lambda x, z: x)):
    g = max(outer, key=lambda w: fn(*wmid(w))+rng.normal(0, 4)); walls.discard(g); GATES.append((name, g, [round(v) for v in wmid(g)]))
pcx, pcz = warp(nx*cs/2, nz*cs/2); pcx, pcz = int(round(pcx)), int(round(pcz))
HC = field((SZ, SX), 5, 9)                     # 울타리 높이 무늬(닳음·무너짐)
WALL = np.zeros((SZ, SX), np.int8)             # 0 없음, 높이 2·3
polys = []; WCELLS = {}
for w in sorted(walls):
    if w[0] == 'h': a0, a1 = (w[2]*cs, w[1]*cs), ((w[2]+1)*cs, w[1]*cs)
    else: a0, a1 = (w[2]*cs, w[1]*cs), (w[2]*cs, (w[1]+1)*cs)
    pts = []
    for t in np.linspace(0, 1, cs*4):
        x, z = warp(a0[0]+(a1[0]-a0[0])*t, a0[1]+(a1[1]-a0[1])*t); pts.append((x, z))
        if math.hypot(x-pcx, z-pcz) < 11.5: continue
        fx, fz = int(math.floor(x)), int(math.floor(z))
        for ox, oz in ((0, 0), (1, 0), (0, 1), (1, 1)):
            i, j = W2(fx+ox, fz+oz); WCELLS.setdefault(w, []).append((i, j, t))
            hv = HC[i, j]; h = 0 if hv < -1.5 else (2 if hv < -0.75 else 3)
            WALL[i, j] = max(WALL[i, j], h) if WALL[i, j] else (h if h else -1)
    polys.append((w, pts))
GAP = WALL == -1; WALL[GAP] = 0
# 놓을 수 없는 칸(물·인공·흙길·설치 상자·땅 위가 비지 않음)
BAN = WET | ART | PATHc | BOXM | nd.binary_dilation(ART | PATHc, iterations=2)
banned_wall = int(((WALL > 0) & BAN).sum()); WALL[BAN] = 0
mazeblob = nd.binary_closing(nd.binary_dilation(WALL > 0, iterations=4), iterations=8); mazeblob = nd.binary_fill_holes(mazeblob)
# 미로 안 땅의 2칸 이상 턱을 흙 한 칸씩 돋워 1칸 계단으로(낮은 쪽만 올림, 깎지 않음)
HG0 = HG.copy(); HGn = HG.copy().astype(np.int32); MM = nd.binary_dilation(mazeblob, iterations=3) & ~WET & ~BAN
for it in range(40):
    up = np.zeros_like(MM)
    for ax, sh in ((0, 1), (0, -1), (1, 1), (1, -1)):
        nb = np.roll(HGn, sh, ax); up |= MM & (nb-HGn >= 2)
    if not up.any(): break
    HGn[up] += 1
RAISE = HGn-HG0; HG = HGn
# ---------------- 정자·마른 분수
PAV = {}                                         # (x,y,z) -> 상태
pi, pj = W2(pcx, pcz); fy = int(np.median(HG[pi-6:pi+7, pj-6:pj+7]))
prng = np.random.default_rng(5)
floor_mats = ['minecraft:mossy_stone_bricks']*5+['minecraft:stone_bricks']*3+['minecraft:cracked_stone_bricks']*2+['minecraft:mossy_cobblestone']
for x in range(pcx-6, pcx+7):
    for z in range(pcz-6, pcz+7):
        r = math.hypot(x-pcx, z-pcz)
        if r > 6.6+0.8*math.sin(3*math.atan2(z-pcz, x-pcx)+1.3): continue
        i, j = W2(x, z); PAV[(x, int(HG[i, j]), z)] = floor_mats[prng.integers(len(floor_mats))]
pillars = [(-5, -4, 6), (-1, -6, 6), (4, -5, 3), (5, 1, 6), (2, 5, 2), (-4, 4, 6)]   # 무너진 것 둘(높이 3·2)
for ox, oz, h in pillars:
    x, z = pcx+ox, pcz+oz; i, j = W2(x, z); g0 = int(HG[i, j])
    for y in range(g0+1, g0+1+h): PAV[(x, y, z)] = 'minecraft:mossy_stone_bricks' if (y+ox) % 3 else 'minecraft:cracked_stone_bricks'
roofy = fy+7
for x in range(pcx-6, pcx+7):
    for z in range(pcz-6, pcz+7):
        if math.hypot(x-pcx, z-pcz) > 6.2: continue
        if (x-pcx)+0.6*(z-pcz) > 1.5+prng.normal(0, 1.2): continue          # 동남쪽 반은 무너져 없음
        PAV[(x, roofy, z)] = prng.choice(['minecraft:mossy_stone_brick_slab[type=bottom,waterlogged=false]', 'minecraft:stone_brick_slab[type=bottom,waterlogged=false]'], p=[0.7, 0.3])
for ox, oz, h in pillars:
    if h == 6:
        for y in range(fy+7, roofy): PAV[(pcx+ox, y, pcz+oz)] = 'minecraft:mossy_stone_bricks'
# 마른 분수: 가운데 3×3 바닥 한 칸 낮춤 대신 둘레 테(돌벽돌 반블록) + 가운데 기둥
for ox in range(-2, 3):
    for oz in range(-2, 3):
        x, z = pcx+ox, pcz+oz; i, j = W2(x, z); g0 = int(HG[i, j])
        if max(abs(ox), abs(oz)) == 2 and (ox, oz) not in ((2, 1),): PAV[(x, g0+1, z)] = 'minecraft:mossy_stone_brick_wall[east=none,north=none,south=none,up=true,waterlogged=false,west=none]' if (ox+oz) % 2 else 'minecraft:stone_brick_slab[type=bottom,waterlogged=false]'
        if (ox, oz) == (0, 0):
            PAV[(x, g0+1, z)] = 'minecraft:chiseled_stone_bricks'; PAV[(x, g0+2, z)] = 'minecraft:mossy_stone_brick_wall[east=none,north=none,south=none,up=true,waterlogged=false,west=none]'
# 큰 보상: 정자 북서 무너진 기둥 그늘
bx_, bz_ = pcx-3, pcz-3; i, j = W2(bx_, bz_); PAV[(bx_, int(HG[i, j])+1, bz_)] = 'minecraft:chest[facing=south,type=single,waterlogged=false]'
REWARD = [dict(종류='큰 보상(정자)', x=bx_, y=int(HG[i, j])+1, z=bz_, 보물='minecraft:chests/simple_dungeon')]
# ---------------- 걷기 검사: 바깥 → 정자
HED = np.zeros((SZ, SX), np.int16)   # 울타리 높이(칸)
HED[WALL > 0] = WALL[WALL > 0]
for (x, y, z), s in PAV.items():
    i, j = W2(x, z)
    if HG[i, j] < y <= HG[i, j]+2 and not any(t in s for t in ('slab', 'carpet', 'stairs')): HED[i, j] = max(HED[i, j], 2)   # 머리 위 지붕·반블록은 막지 않음
walk = (HED < 2) & ~WET
EFF = HG+np.where(HED == 1, 1, 0)
def bfs(src):
    D = np.full((SZ, SX), -1, np.int32); q = collections.deque()
    for i, j in zip(*np.nonzero(src & walk)): D[i, j] = 0; q.append((i, j))
    while q:
        i, j = q.popleft()
        for a, b in ((i+1, j), (i-1, j), (i, j+1), (i, j-1)):
            if 0 <= a < SZ and 0 <= b < SX and D[a, b] < 0 and walk[a, b] and abs(int(EFF[a, b])-int(EFF[i, j])) <= 1:
                D[a, b] = D[i, j]+1; q.append((a, b))
    return D
outside = ~nd.binary_dilation(mazeblob, iterations=6)
Dout = bfs(outside)
opened = []
for it in range(30):                                   # 물결에 눌려 울타리가 맞붙어 갇힌 주머니 → 가장 얇은 울타리에 틈 하나
    ur = walk & mazeblob & (Dout < 0); lbu, nu = nd.label(ur)
    if not nu: break
    k = int(np.argmax(nd.sum(ur, lbu, range(1, nu+1))))+1; pk = lbu == k
    cand = (WALL > 0) & nd.binary_dilation(pk, iterations=3) & nd.binary_dilation(walk & (Dout >= 0), iterations=3)
    if not cand.any(): break
    ci, cj = np.nonzero(cand); cy, cx = nd.center_of_mass(pk); o = int(np.argmin(np.hypot(ci-cy, cj-cx)))
    i0, j0 = ci[o], cj[o]; WALL[max(0, i0-2):i0+3, max(0, j0-2):j0+3] = 0; opened.append([int(j0+BX0), int(i0+BZ0)])
    HED[:] = 0; HED[WALL > 0] = WALL[WALL > 0]
    for (x, y, z), s_ in PAV.items():
        i, j = W2(x, z)
        if HG[i, j] < y <= HG[i, j]+2 and not any(t in s_ for t in ('slab', 'carpet', 'stairs')): HED[i, j] = max(HED[i, j], 2)
    walk = (HED < 2) & ~WET; EFF = HG+np.where(HED == 1, 1, 0); Dout = bfs(outside)
plaza = np.zeros((SZ, SX), bool); plaza[pi-3:pi+4, pj-3:pj+4] = True
reach = Dout[plaza & (Dout >= 0)]
path_len = int(reach.min()) if reach.size else -1
# 막다른 길: 미로 칸 그래프(벽 빠진 것 = 이어짐)에서 이웃 하나뿐인 칸 → 바깥에서 먼 것 8곳에 작은 보상
deg = np.zeros((nz, nx), int)
for i in range(nz):
    for j in range(nx):
        for w in (('h', i, j), ('h', i+1, j), ('v', i, j), ('v', i, j+1)):
            if w not in walls: deg[i, j] += 1
dead = []; dead_lost = 0
for i in range(nz):
    for j in range(nx):
        if deg[i, j] != 1 or not INR[i, j]: continue
        x, z = warp((j+0.5)*cs, (i+0.5)*cs); best = None
        for r_ in range(0, 4):                                   # 방 가운데가 벽에 걸리면 가까운 빈 칸
            for ox in range(-r_, r_+1):
                for oz in range(-r_, r_+1):
                    a, b = W2(int(x)+ox, int(z)+oz)
                    if best is None and 0 <= a < SZ and 0 <= b < SX and Dout[a, b] > 0 and HED[a, b] == 0 and HED[a, b+1] == 0 and not WET[a, b]:
                        best = (int(Dout[a, b]), int(x)+ox, int(z)+oz)
            if best: break
        if best and math.hypot(best[1]-pcx, best[2]-pcz) > 9: dead.append(best)
        else: dead_lost += 1
dead.sort(reverse=True); picked = []
for dd, x, z in dead:                                           # 바깥에서 먼 막다른 길부터, 28칸 띄워 상자 8
    if all(math.hypot(x-a, z-b) > 28 for _, a, b in picked): picked.append((dd, x, z))
    if len(picked) >= 8: break
SMALL = [('쉼터(이끼 돌 의자·등불)', [((0, 0), 'minecraft:mossy_stone_brick_stairs[facing=north,half=bottom,shape=straight,waterlogged=false]'), ((1, 0), 'minecraft:lantern[hanging=false,waterlogged=false]')]),
         ('달콤한 열매 덤불', [((0, 0), 'minecraft:sweet_berry_bush[age=3]'), ((1, 0), 'minecraft:moss_carpet')]),
         ('꽃 화분·이끼', [((0, 0), 'minecraft:potted_cornflower'), ((1, 0), 'minecraft:moss_carpet'), ((0, 1), 'minecraft:moss_carpet')]),
         ('장식 항아리', [((0, 0), 'minecraft:decorated_pot[cracked=false,facing=north,waterlogged=false]'), ((1, 0), 'minecraft:moss_carpet')])]
for dd, x, z in picked:
    i, j = W2(x, z); y = int(HG[i, j])+1
    PAV[(x, y, z)] = 'minecraft:chest[facing=north,type=single,waterlogged=false]'; PAV[(x+1, y, z)] = 'minecraft:moss_carpet'
    REWARD.append(dict(종류='작은 보상 상자(막다른 길)', x=x, y=y, z=z, 보물='minecraft:chests/village/village_plains_house', 바깥에서걸음=dd))
k_ = 0
for dd, x, z in dead:
    if (dd, x, z) in picked: continue
    nm_, parts = SMALL[k_ % len(SMALL)]; k_ += 1
    for (ox, oz), stt in parts:
        a, b = W2(x+ox, z+oz)
        if HED[a, b] == 0 and not WET[a, b]: PAV[(x+ox, int(HG[a, b])+1, z+oz)] = stt
    REWARD.append(dict(종류='작은 찾을 거리(막다른 길)', 이름=nm_, x=x, y=int(HG[W2(x, z)])+1, z=z, 바깥에서걸음=dd))
# ---------------- 칸 목록(전 → 후)
cells = []; DONE = set(); why = collections.Counter(); skip = collections.Counter()
def key(i): return io.REG.keys[i]
def add(x, y, z, after, w):
    i, j = W2(x, z); cur = int(VV[y+64, i, j]); ck = key(cur)
    if ck == after or (x, y, z) in DONE: return
    DONE.add((x, y, z)); cells.append(dict(x=int(x), y=int(y), z=int(z), 전=ck, 후=after, 왜=w)); why[w] += 1
leafA = 'minecraft:oak_leaves[distance=7,persistent=true,waterlogged=false]'; leafB = 'minecraft:dark_oak_leaves[distance=7,persistent=true,waterlogged=false]'
for i, j in zip(*np.nonzero(RAISE > 0)):
    x, z = j+BX0, i+BZ0; g0 = int(HG0[i, j]); g1 = int(HGn[i, j])
    if any(not (K['A'][int(VV[y+64, i, j])] or K['SOFT'][int(VV[y+64, i, j])]) for y in range(g0+1, g1+1)): skip['돋울 자리 위가 비지 않음'] += 1; continue
    if key(int(VV[g0+64, i, j])).startswith('minecraft:grass_block'): add(x, g0, z, 'minecraft:dirt', '턱 돋우기')
    for y in range(g0+1, g1+1): add(x, y, z, 'minecraft:grass_block[snowy=false]' if y == g1 else 'minecraft:dirt', '턱 돋우기')
for i, j in zip(*np.nonzero(WALL > 0)):
    x, z = j+BX0, i+BZ0; g0 = int(HG[i, j]); h = int(WALL[i, j])
    ok = True
    for y in range(g0+1, g0+h+1):
        c = int(VV[y+64, i, j])
        if not (K['A'][c] or K['SOFT'][c]): ok = False
    if not ok: skip['울타리 자리 위가 비지 않음'] += 1; continue
    for y in range(g0+1, g0+h+1):
        add(x, y, z, leafB if (x*3+z*7+y) % 9 == 0 else leafA, '산울타리')
    c = int(VV[g0+h+1+64, i, j])
    if K['SOFT'][c] and io.REG.props[c].get('half') == 'upper': add(x, g0+h+1, z, 'minecraft:air', '울타리 위 풀 윗동 걷기')
for (x, y, z), s in PAV.items():
    i, j = W2(x, z); g0 = int(HG[i, j])
    if y > g0:
        c = int(VV[y+64, i, j])
        if not (K['A'][c] or K['SOFT'][c]): skip['정자 자리 위가 비지 않음'] += 1; continue
    add(x, y, z, s, '정자·분수·보상' if 'chest' not in s else '보상 상자')
    if y == g0+1:
        c = int(VV[y+1+64, i, j])
        if K['SOFT'][c] and io.REG.props[c].get('half') == 'upper': add(x, y+1, z, 'minecraft:air', '울타리 위 풀 윗동 걷기')
# 정자 둘레 길 위 풀은 그대로(걷기 막지 않음)
seenk = set(); dup = 0
for c in cells:
    k = (c['x'], c['y'], c['z'])
    if k in seenk: dup += 1
    seenk.add(k)
assert dup == 0, dup
# ---------------- 곧은 벽 검사(이어진 같은 줄 벽을 휜 뒤 32칸 창이 ±1 안에 드는지)
runs = collections.defaultdict(list)
for (w, pts) in polys: runs[(w[0], w[1] if w[0] == 'h' else w[2])].append((w[2] if w[0] == 'h' else w[1], pts))
straight = 0; total = 0
for kk, lst in runs.items():
    lst.sort(); seq = []; last = None
    for idx, pts in lst + [(10**9, None)]:
        if last is not None and idx != last+1 or pts is None:
            if len(seq) >= 32:
                P = np.array(seq);
                for s0 in range(0, len(P)-31, 4):
                    a, b = P[s0], P[s0+31]; v = b-a; Ln = np.hypot(*v)+1e-9; total += 1
                    if Ln > 20 and (np.abs((P[s0:s0+32, 0]-a[0])*v[1]-(P[s0:s0+32, 1]-a[1])*v[0])/Ln).max() <= 1.0: straight += 1
            seq = []
        if pts is not None: seq += pts
        last = idx
st = dict(울타리열=int((WALL > 0).sum()), 높이3열=int((WALL == 3).sum()), 높이2열=int((WALL == 2).sum()), 무너진틈열=int(GAP.sum()),
          금지칸에걸려뺀울타리=banned_wall, 바꿀칸=len(cells), 까닭=dict(why), 건너뜀=dict(skip),
          정자=[pcx, fy, pcz], 들머리에서정자까지걸음=path_len, 정자까지곧은거리=int(min(math.hypot(pcx-(j+BX0), pcz-(i+BZ0)) for i, j in zip(*np.nonzero(outside & walk))) if True else 0),
          미로방=nx*nz, 막다른방=int((deg == 1).sum()), 작은보상=len(picked), 작은찾을거리=k_, 빈막다른길=dead_lost, 곧은32칸창=straight, 잰창=total,
          설치상자겹침=int((BOXM & (WALL > 0)).sum()), 흙길겹침=int((PATHc & (WALL > 0)).sum()),
          리전=sorted({f"r.{c['x'] >> 9}.{c['z'] >> 9}.mca" for c in cells}))
# 들머리 수: 바깥과 이어진 울타리 틈(미로 덩이 가장자리에서 바깥 걷기 칸이 미로 안으로 들어가는 곳 무리)
Dp = bfs(plaza)
gate_steps = {}
for name, g, (gx, gz) in GATES:
    vx, vz = gx-pcx, gz-pcz; n_ = math.hypot(vx, vz); best = None
    for r_ in range(3, 12):
        x, z = int(round(gx+vx/n_*r_)), int(round(gz+vz/n_*r_)); i, j = W2(x, z)
        if walk[i, j] and Dp[i, j] >= 0: best = int(Dp[i, j]); break
    gate_steps[name] = dict(자리=[gx, gz], 정자까지걸음=best)
hd = HED >= 2
pinch = walk & mazeblob & ((np.roll(hd, 1, 1) & np.roll(hd, -1, 1)) | (np.roll(hd, 1, 0) & np.roll(hd, -1, 0)))
ur = walk & mazeblob & (Dout < 0); lbu, nu = nd.label(ur); szs = nd.sum(ur, lbu, range(1, nu+1)) if nu else []
st['못가는칸'] = int(ur.sum()); st['못가는덩이_큰것'] = sorted([(int(szs[k]), [int(v) for v in np.array(nd.center_of_mass(ur, lbu, k+1))[::-1]+[BX0, BZ0]]) for k in range(nu)], reverse=True)[:8]
room_ok = 0
for i in range(nz):
    for j in range(nx):
        if INR[i, j]:
            x, z = warp((j+0.5)*cs, (i+0.5)*cs); a, b = W2(int(x), int(z))
            room_ok += bool(Dout[max(0,a-2):a+3, max(0,b-2):b+3].max() >= 0)
st['닿는방'] = room_ok; st['갇힌주머니에낸틈'] = opened; st['돋운열'] = int((RAISE > 0).sum()); st['돋운칸'] = int(RAISE.sum()); st['가장높이돋움'] = int(RAISE.max())
lbw, _ = nd.label(walk); okl = set(np.unique(lbw[outside & walk])); st['높이무시_못가는칸'] = int((walk & mazeblob & ~np.isin(lbw, list(okl))).sum())
ii, jj = np.nonzero(ur); 
if len(ii): st['못가는칸_가운데'] = [int(jj.mean()+BX0), int(ii.mean()+BZ0)]
st['못가는칸_높이차2이상이웃'] = int(sum(1 for i, j in zip(ii, jj) if any(abs(int(EFF[i, j])-int(EFF[a, b])) >= 2 and walk[a, b] for a, b in ((i+1, j), (i-1, j), (i, j+1), (i, j-1)))))
st['한칸통로칸'] = int(pinch.sum()); st['미로안걷는칸'] = int((walk & mazeblob).sum())
st['들머리'] = gate_steps
# 무너져 뚫린 바깥 벽(벽 한 줄을 따라 어느 자리든 두께 전체가 0이면 뚫림)
brk = 0
for w in outer:
    if w not in walls or w not in WCELLS: continue
    byt = collections.defaultdict(list)
    for i, j, t in WCELLS[w]: byt[round(t, 3)].append(WALL[i, j] > 0)
    if any(not any(v) for v in byt.values()): brk += 1
st['무너져뚫린바깥벽'] = brk; st['바깥벽'] = len([w for w in outer if w in walls])
st['안쪽방'] = int(INR.sum()); st['막다른방'] = int(((deg == 1) & INR).sum())
print(json.dumps(st, ensure_ascii=False, indent=1))
json.dump(dict(칸=cells), open(C.HERE/'고원밑B_칸.json', 'w', encoding='utf8'), ensure_ascii=False)
json.dump(dict(수치=st, 보상=REWARD), open(C.HERE/'고원밑B_수치.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
with open(C.HERE/'고원밑B_보상.mcfunction', 'w', encoding='utf8') as f:
    f.write('# 16-0 고원 밑 B 미로 정원: apply_고원밑B.py 쓰기 뒤 한 번 돌려 상자·항아리 블록 엔티티를 만들고 보물 목록을 붙임(같은 블록 위 setblock 은 실패하므로 공기로 한 번 비운 뒤 놓음, 미실행)\n')
    be = {k: v for k, v in PAV.items() if 'chest' in v or 'decorated_pot' in v}
    for r in [r for r in REWARD if '보물' in r]:
        stt = be.pop((r['x'], r['y'], r['z'])); f.write(f"setblock {r['x']} {r['y']} {r['z']} air replace\n"); f.write(f"setblock {r['x']} {r['y']} {r['z']} {stt.replace('minecraft:', '')}{{LootTable:\"{r['보물']}\"}} replace\n")
    for (x, y, z), stt in be.items(): f.write(f"setblock {x} {y} {z} air replace\n"); f.write(f"setblock {x} {y} {z} {stt.replace('minecraft:', '')} replace\n")
# ---------------- 그림
VOX = {}
COL = {'oak_leaves': (58, 104, 40), 'dark_oak_leaves': (42, 78, 30), 'chest': (160, 110, 40), 'moss_carpet': (90, 120, 50)}
for c in cells:
    n = c['후'].split('[')[0].replace('minecraft:', '')
    if n == 'air' or n == 'dirt': continue
    if n == 'grass_block': VOX[(c['x'], c['y'], c['z'])] = (96, 150, 60); continue
    col = COL.get(n, (140, 145, 130) if 'mossy' not in n else (110, 125, 100))
    VOX[(c['x'], c['y'], c['z'])] = col
d = np.load(C.HERE/'판독_바람.npz'); X0, Z0 = [int(v) for v in d['box'][:2]]
HG2 = d['hg'].astype(np.int32); VY2 = d['vy'].astype(np.int32); RGB2 = d['rgb']; WY2 = d['wy'].astype(np.int32)
HR = np.where(WY2 > HG2, HG2, np.maximum(HG2, VY2)); WT = np.where(WY2 > HG2, WY2, -999)
a0, b0, a1, b1 = 4620, 2160, 4880, 2350; k = 3
def topimg(with_v):
    base = C.shade_rgb(RGB2, VY2)[b0-Z0:b1-Z0, a0-X0:a1-X0].astype(np.float32)
    if with_v:
        tc = {}
        for (x, y, z), col in VOX.items():
            if a0 <= x < a1 and b0 <= z < b1 and ((x, z) not in tc or y > tc[(x, z)][0]): tc[(x, z)] = (y, col)
        for (x, z), (y, col) in tc.items():
            base[z-b0, x-a0] = np.array(col)*(0.8+0.03*(y-int(HG2[z-Z0, x-X0])))
    return Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).resize(((a1-a0)*k, (b1-b0)*k), Image.NEAREST)
im0, im1 = topimg(False), topimg(True)
pad = 36; can = Image.new('RGB', (im0.size[0]*2+pad*2, im0.size[1]+pad+70), 'white'); can.paste(im0, (pad, pad)); can.paste(im1, (pad*2+im0.size[0], pad))
dr = ImageDraw.Draw(can)
for off, t in ((pad, '지금(정본 판독)'), (pad*2+im0.size[0], '시안: 산울타리 미로 정원(진초록 = 짙은 참나무 잎, 빨강 = 보상 상자, 주황 = 작은 찾을 거리, 흰 점 = 가장 짧은 길)')):
    dr.text((off, 6), t, fill='black', font=FB)
    for x in range((a0//50+1)*50, a1, 50): dr.text((off+(x-a0)*k-14, pad-16), str(x), fill='black', font=FS)
for z in range((b0//50+1)*50, b1, 50): dr.text((0, pad+(z-b0)*k-8), str(z), fill='black', font=FS)
for r in REWARD:
    p = (pad*2+im0.size[0]+(r['x']-a0)*k, pad+(r['z']-b0)*k); big = '보물' in r; rr = 6 if big else 4
    dr.ellipse([p[0]-rr, p[1]-rr, p[0]+rr, p[1]+rr], fill=(230, 30, 30) if big else (255, 170, 0), outline='white')
# 들머리 → 정자 최단 길(흰 점선)
tgt = min(((Dout[i, j], i, j) for i, j in zip(*np.nonzero(plaza & (Dout >= 0)))), default=None)
if tgt:
    _, i, j = tgt; route = [(i, j)]
    while Dout[i, j] > 0:
        for a, b in ((i+1, j), (i-1, j), (i, j+1), (i, j-1)):
            if 0 <= a < SZ and 0 <= b < SX and Dout[a, b] == Dout[i, j]-1 and abs(int(EFF[a, b])-int(EFF[i, j])) <= 1: i, j = a, b; break
        route.append((i, j))
    for n_, (i, j) in enumerate(route[::3]):
        x, z = j+BX0, i+BZ0; p = (pad*2+im0.size[0]+(x-a0+0.5)*k, pad+(z-b0+0.5)*k); dr.ellipse([p[0]-2, p[1]-2, p[0]+2, p[1]+2], fill='white')
dr.text((pad, im0.size[1]+pad+8), f"울타리 {st['울타리열']:,}열(높이 3 {st['높이3열']:,}·2 {st['높이2열']:,}), 무너진 틈 {st['무너진틈열']}열, 들머리 {len(GATES)}+무너진 바깥 벽 {brk}, 바깥 → 정자 가장 짧은 걸음 {path_len}칸(흰 점), 막다른 방 {st['막다른방']} 중 보상 {len(picked)}", fill='black', font=FS)
dr.text((pad, im0.size[1]+pad+30), f"바꿀 칸 {len(cells):,}, 곧은 32칸 벽 창 {straight}/{total}, 설치 상자·흙길 겹침 {st['설치상자겹침']}·{st['흙길겹침']}", fill='black', font=FS)
can.save(C.PV/'고원밑B_위.png'); print('위 그림', can.size)
# 눈높이: 서 고원 남동 끝에서 내려다봄 / 미로 안
views = [((4565, 222, 2100), 36, -17, '서 고원 남동 끝 벼랑 위에서 내려다봄(약 250칸 떨어짐)'),
         ((4907, 210, 2214), 165, -24, '동쪽 고원 남서 벼랑 위에서 내려다봄(약 140칸)'),
         None]
if tgt:
    rv = route[::-1]; ED = nd.distance_transform_edt(HED < 2)
    n0 = max(range(max(0, len(rv)-34), max(1, len(rv)-16)), key=lambda n: ED[rv[n]]); i, j = rv[n0]
    i2, j2 = rv[min(len(rv)-1, n0+7)]; yaw = math.degrees(math.atan2(i2-i, j2-j))      # 길 나아가는 쪽
    views[2] = ((j+BX0, int(HG[i, j])+1, i+BZ0), yaw, -5, f'미로 안, 정자까지 {len(rv)-n0}걸음 남은 길 한가운데에서 길 나아가는 쪽(울타리 높이 3)')
views = [v for v in views if v]
rows = []
for cam, yaw, pit, ttl in views:
    cx, cy, cz = cam; camp = (cx+0.5, cy+1.62, cz+0.5)
    VXc = {q: c for q, c in VOX.items() if not (abs(q[0]+0.5-camp[0]) < 1 and abs(q[2]+0.5-camp[2]) < 1)}
    e0 = Vr.render(HR, RGB2, WT, (X0, Z0), camp, yaw, pit, None, size=(760, 440), R=360, fog=600)
    e1 = Vr.render(HR, RGB2, WT, (X0, Z0), camp, yaw, pit, VXc, size=(760, 440), R=360, fog=600)
    row = Image.new('RGB', (1540, 470), 'white'); row.paste(e0, (0, 28)); row.paste(e1, (780, 28)); dr = ImageDraw.Draw(row)
    f3 = ((yaw-90+180) % 360)-180
    dr.text((4, 6), f'지금 — {ttl}', fill='black', font=FS); dr.text((784, 6), f'시안 — /tp @s {cx} {cy} {cz}  F3 yaw {f3:.0f}° pitch {-pit:.0f}°', fill=(150, 0, 0), font=FS)
    rows.append(row)
can = Image.new('RGB', (1540, 470*len(rows)), 'white')
for i, r_ in enumerate(rows): can.paste(r_, (0, 470*i))
can.save(C.PV/'고원밑B_눈높이.png'); print('눈높이 그림', [v[0] for v in views])
