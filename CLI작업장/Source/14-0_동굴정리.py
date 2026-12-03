"""14-0 수정 6번(12/03 사용자): 우물 동굴 정리.
 - 입구는 20번 우물·18번 우물·연못(빛 틈 위 연못에 우물처럼 구멍 → 안쪽 이끼 동굴로 폭포) 3곳만. ③ 길드 동쪽(3277,175,3207)·④ 능선 북쪽(3363,172,3137)·⑤ 빛 틈(3339,170,3190)은 막음
   (입구에서 동굴 안쪽으로 15칸까지 돌로 채우고, 지표 구멍은 둘레 땅 높이까지 흙+잔디)
 - 길드 회관 밑 사용자 WorldEdit 동굴(x 3290 서쪽) 재구성: 옛 빈칸을 모두 채우고, 20번 우물 물줄기가 떨어지는 큰 동굴 방(타원, 바닥 평평, 44×36, 천장 18)을 새로 파서
   동쪽 굴과 잇는 굽은 굴. 물줄기 밑 웅덩이. 벽은 돌·안산암·응회암, 바닥 돌·이끼.
 - 연못 폭포: 연못 남쪽 바닥(3338–3339, 3181–3182)에 2×2 구멍 → 그 밑 방①을 북쪽으로 넓힌 이끼 동굴 방으로, 구멍 안은 고인 물, 방 천장부터 바닥까지 떨어지는 물, 바닥 웅덩이.
   방 둘레는 이끼 동굴(이끼 블록·이끼 깔개·매달린 뿌리·발광 열매 덩굴).
 - 불빛: 동굴 전체 천장에 매단 랜턴(사슬 1–3칸, 굴은 약 12칸마다, 방은 더 촘촘), 벽 밑 바닥에 초 무리(1–4개, 켜짐). 사용자 옛 랜턴 4개는 새 방 랜턴으로 대신.
지키는 것: 설치 건물 상자, 우물 물, 연못 물(구멍 칸만), 지표 4칸 덮개.
실행: python -I CLI작업장/Source/14-0_동굴정리.py [plan|write]"""
import sys, json, gzip, subprocess, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'
if MODE == 'write' and 'javaw.exe' in subprocess.run(['tasklist'], capture_output=True, text=True, errors='replace').stdout.lower(): sys.exit('게임이 켜져 있음')
V, (X0, Z0) = L.read_box(3104, 3024, 3599, 3359); V0 = V.copy(); SY, SZ, SX = V.shape
N = io.REG.names; P = io.REG.props
S = lambda n, **p: io.REG.get(n, **p)
class lut:
    def __init__(self, f): self.f = f; self.a = np.zeros(0, bool)
    def __getitem__(self, v):
        if len(self.a) < len(N): self.a = np.array([bool(self.f(n)) for n in N])
        return self.a[v]
AIRL = lut(lambda n: n in ('air', 'cave_air'))
WAT = lut(lambda n: n == 'water')
DECOR = lut(lambda n: n in ('short_grass', 'tall_grass', 'fern', 'glow_lichen', 'vine', 'moss_carpet', 'hanging_roots', 'azalea', 'flowering_azalea', 'cave_vines', 'cave_vines_plant', 'pointed_dripstone', 'iron_chain') or n.endswith(('lantern', 'torch', 'candle')))
NAT = lut(lambda n: n in ('stone', 'andesite', 'diorite', 'granite', 'tuff', 'deepslate', 'calcite', 'cobblestone', 'mossy_cobblestone', 'dirt', 'grass_block', 'coarse_dirt', 'gravel', 'sand', 'moss_block', 'rooted_dirt', 'dripstone_block', 'clay', 'podzol') or n.endswith('_ore'))
Y = lambda y: y + 64
yy = np.arange(SY)[:, None, None]
# ---------------------------------------------------------------- 지킴 상자
_, root = io.parse(gzip.decompress((L.AW/'data/bt_place/command_storage.dat').read_bytes()))
PROT = np.zeros(V.shape, bool)
for e in root['data'][1]['contents'][1]['s'][1]['log'][1][1]:
    if 'box' not in e: continue
    b = {k: io.gint(e['box'][1], k) for k in ('x1', 'y1', 'z1', 'x2', 'y2', 'z2')}
    x1, x2 = max(b['x1'], X0), min(b['x2'], X0+SX-1); z1, z2 = max(b['z1'], Z0), min(b['z2'], Z0+SZ-1)
    if x1 <= x2 and z1 <= z2: PROT[Y(b['y1']):Y(b['y2'])+1, z1-Z0:z2-Z0+1, x1-X0:x2-X0+1] = True
# ---------------------------------------------------------------- 지금 동굴
solid = ~(AIRL[V] | DECOR[V] | WAT[V] | lut(lambda n: n.endswith(('_leaves', '_log', '_wood', '_fence', '_slab', '_stairs', 'tulip')) or n in ('dirt_path', 'leaf_litter', 'dandelion', 'poppy', 'bush'))[V])
TOP = SY - 1 - np.argmax(solid[::-1], 0)
under = (AIRL[V] | DECOR[V]) & (yy < TOP[None] - 2)
lab, n = nd.label(under, np.ones((3, 3, 3)))
ids = set()
for x, y, z in [(3228, 175, 3231), (3531, 156, 3087), (3398, 157, 3166), (3337, 158, 3191)]:
    w = lab[Y(y)-4:Y(y)+5, z-Z0-4:z-Z0+5, x-X0-4:x-X0+5]; ids |= set(np.unique(w[w > 0]).tolist())
C = np.isin(lab, list(ids))
st = collections.Counter(); st['동굴칸_전'] = int(C.sum())
rng = np.random.default_rng(1407)
def n3(sig, seed):
    a = nd.gaussian_filter(np.random.default_rng(seed).standard_normal((SY//2+1, SZ//2+1, SX//2+1)).astype(np.float32), sig/2); a /= a.std()+1e-6
    return np.repeat(np.repeat(np.repeat(a, 2, 0), 2, 1), 2, 2)[:SY, :SZ, :SX]
NZ = n3(3.0, 1); M1 = n3(4.0, 2); M2 = n3(2.0, 3)
STONE, AND, TUFF = S('stone'), S('andesite'), S('tuff')
def rockmix(m):
    o = np.full(m.shape, STONE, np.int32); o[m > 0.9] = AND; o[m < -1.0] = TUFF; return o
# ---------------------------------------------------------------- 1) 입구 막기 (③ ④ ⑤)
sky = (AIRL[V] | DECOR[V]) & ~under
mouth = nd.binary_dilation(C, np.ones((3, 3, 3))) & sky
CLOSE = [('③ 길드 동쪽', 3277, 3207), ('④ 능선 북쪽', 3363, 3137), ('⑤ 빛 틈', 3339, 3190)]
FILL = np.zeros(V.shape, bool)
for nm, mx, mz in CLOSE:
    box = np.zeros(V.shape, bool); box[:, max(mz-Z0-8, 0):mz-Z0+9, max(mx-X0-8, 0):mx-X0+9] = True
    seed = nd.binary_dilation(mouth & box, np.ones((3, 3, 3))) & C
    reach = seed.copy()
    for k in range(15): reach = nd.binary_dilation(reach, np.ones((3, 3, 3))) & C
    FILL |= reach
    # 지표 구멍: 입구 둘레 열의 빈칸을 둘레 땅 높이까지
    m2 = (mouth & box).any(0)
    m2 = nd.binary_dilation(m2, iterations=2)
    ring = nd.binary_dilation(m2, iterations=3) & ~m2
    want = int(np.median(TOP[ring])) if ring.any() else None
    zs, xs = np.nonzero(m2)
    for z, x in zip(zs.tolist(), xs.tolist()):
        if want is None: break
        for y in range(TOP[z, x] + 1, want + 1):
            if (AIRL[V[y, z, x]] or DECOR[V[y, z, x]]) and not PROT[y, z, x]: V[y, z, x] = S('dirt'); st['입구_흙메움'] += 1
        if want > TOP[z, x] and not PROT[want, z, x]: V[want, z, x] = S('grass_block', snowy='false')
    st[f'막음_{nm}'] = int(reach.sum())
# ---------------------------------------------------------------- 2) 길드 밑 재구성
WEST = C.copy(); WEST[:, :, 3290-X0:] = False
FILL |= WEST & ~WAT[V]
NEW = np.zeros(V.shape, bool)
HX, HY, HZ = 3240, 170, 3222
X, Zg = np.meshgrid(np.arange(SX)+X0, np.arange(SZ)+Z0)
nn2 = nd.gaussian_filter(rng.standard_normal((SZ, SX)), 5); nn2 /= nn2.std()
dh = ((X-HX)/22.0)**2 + ((Zg-HZ)/18.0)**2
for y in range(HY, HY+20):
    t = (y-HY)/18.0
    NEW[Y(y)] |= dh * (1 + 0.12*nn2) + t**2 <= 1.0 + 0.15*NZ[Y(y)]
HALLFLOOR = NEW[Y(HY)].copy()
# 동쪽 굴 잇기: x 3290–3294의 동굴 칸 가운데로
east = C[:, :, 3290-X0:3295-X0]
ys, zs, xs = np.nonzero(east)
ex, ey, ez = int(round(xs.mean())) + 3290, int(ys.min()) - 64, int(round(zs.mean())) + Z0
def tube(pts, r=3.0, h=5.0):
    p = np.array(pts, float); seg = []
    for a, b in zip(p[:-1], p[1:]):
        k = int(np.linalg.norm(b-a)*2)+1
        seg += [a + (b-a)*t for t in np.linspace(0, 1, k)]
    for q in seg:
        cx, fy, cz = q
        x1, x2, z1, z2 = int(cx-r-2), int(cx+r+2), int(cz-r-2), int(cz+r+2)
        XX, ZZ = np.meshgrid(np.arange(x1, x2+1), np.arange(z1, z2+1))
        d = np.hypot(XX-cx, ZZ-cz)/r
        for yv in range(int(round(fy)), int(round(fy+h))+2):
            tt = (yv-fy)/h
            m = d**2 + tt**2 <= 1.0 + 0.15*NZ[Y(yv), np.clip(ZZ-Z0, 0, SZ-1), np.clip(XX-X0, 0, SX-1)]
            m &= (XX >= X0) & (XX < X0+SX) & (ZZ >= Z0) & (ZZ < Z0+SZ)
            NEW[Y(yv), ZZ[m]-Z0, XX[m]-X0] = True
tube([(HX+18, HY, HZ-4), (3268, HY-1, 3214), (3282, (HY+ey)/2, ex == 0 and 3212 or (ez+3214)/2), (ex, ey, ez)], r=4.0, h=7.0)
st['동쪽잇기_끝'] = [ex, ey, ez]
NEW &= (yy <= TOP[None] - 4) & ~PROT
# ---------------------------------------------------------------- 3) 연못 폭포 방
WX, WZ = 3338, 3181
FX, FY, FZ = 3338, 157, 3185
dh2 = ((X-FX)/10.0)**2 + ((Zg-FZ)/9.0)**2
for y in range(FY, FY+12):
    t = (y-FY)/11.0
    NEW[Y(y)] |= (dh2 + t**2 <= 1.0 + 0.15*NZ[Y(y)]) & (yy[Y(y), 0, 0] <= TOP - 4)
FALLROOM = np.zeros((SZ, SX), bool); FALLROOM |= dh2 <= 1.4
# ---------------------------------------------------------------- 파고 채우기
keepw = WAT[V]
fillm = FILL & ~NEW & ~keepw & ~PROT
V[fillm] = rockmix(M1[fillm]); st['채운칸'] = int(fillm.sum())
carve = NEW & ~keepw & ~PROT & (NAT[V] | AIRL[V] | DECOR[V] | (V != V))
V[carve] = S('cave_air'); st['판칸'] = int((carve & ~C).sum())
CAVE = (C & ~fillm | carve)
# 20번 우물 물줄기: 새 방 안 칸은 떨어지는 물, 바닥 웅덩이
WSRC, WFALL = S('water', level='0'), S('water', level='8')
wx, wz = 3228, 3231
col = V[:, wz-Z0, wx-X0]
wys = [y for y in range(Y(150), Y(206)) if WAT[col[y]]]
st['20번우물_물칸'] = len(wys)
for y in range(Y(HY), Y(HY+20)):
    if CAVE[y, wz-Z0, wx-X0] and AIRL[col[y]]: col[y] = WFALL
V[:, wz-Z0, wx-X0] = col
def pool(cx, cz, fy, r):
    m = (np.hypot(X-cx, Zg-cz) <= r * (1 + 0.2*nn2)) & AIRL[V][Y(fy)] & ~AIRL[V][Y(fy-1)]
    m = nd.binary_erosion(m, iterations=1, border_value=0) | (np.hypot(X-cx, Zg-cz) <= 1.5)
    for yv in (fy-2, fy-1):
        V[Y(yv)][m] = WSRC
    V[Y(fy-3)][m & AIRL[V][Y(fy-3)]] = STONE
    ring = nd.binary_dilation(m, iterations=1) & ~m
    for yv in (fy-2, fy-1):
        r_ = ring & (AIRL[V][Y(yv)])
        V[Y(yv)][r_] = STONE
    return int(m.sum())
st['웅덩이_20번우물밑'] = pool(wx, wz, HY, 3.5)
# 연못 구멍: 연못 바닥부터 방 천장까지 고인 물, 그 아래 떨어지는 물
shaft = 0
for dx in (0, 1):
    for dz in (0, 1):
        x, z = WX + dx - X0, WZ + dz - Z0
        c = V[:, z, x]
        wy = [y for y in range(Y(150), Y(175)) if WAT[c[y]]]
        if not wy: st['연못물_없음'] += 1; continue
        y = min(wy) - 1
        while y > Y(FY) and not CAVE[y, z, x]: c[y] = WSRC; y -= 1; shaft += 1
        while y > Y(FY) and CAVE[y, z, x]: c[y] = WFALL; y -= 1
        V[:, z, x] = c
st['연못구멍_물칸'] = shaft
st['웅덩이_연못폭포밑'] = pool(WX, WZ, FY, 3.0)
# ---------------------------------------------------------------- 벽·바닥 재질
CAVE = AIRL[V] & (C | NEW)
shell = nd.binary_dilation(CAVE, nd.generate_binary_structure(3, 1)) & ~AIRL[V] & ~WAT[V] & ~PROT & ~DECOR[V]
above = np.zeros(V.shape, bool); above[:-1] = CAVE[1:]
below = np.zeros(V.shape, bool); below[1:] = CAVE[:-1]
floor = shell & above & ~below; wall = shell & ~floor
SOFT = lut(lambda n: n in ('sand', 'gravel', 'dirt', 'grass_block', 'coarse_dirt', 'podzol', 'clay', 'dirt_path'))
w_ = wall & SOFT[V] & (yy <= TOP[None] - 2) & (C | NEW | FILL).any(0)[None]
V[w_] = rockmix(M1[w_]); st['벽_돌로'] = int(w_.sum())
newzone = (NEW | fillm).any(0)
f_ = floor & newzone[None] & NAT[V]
fm = np.full(int(f_.sum()), STONE, np.int32); m2_ = M2[f_]; fm[m2_ > 0.7] = S('moss_block'); fm[m2_ < -0.9] = AND
V[f_] = fm
# 이끼 동굴(연못 폭포 방 둘레)
mossz = nd.binary_dilation(FALLROOM, iterations=6)[None]
fm2 = floor & mossz & NAT[V]; V[fm2] = np.where(M2[fm2] > -0.8, S('moss_block'), S('rooted_dirt')); st['이끼바닥'] = int(fm2.sum())
r_ = np.random.default_rng(9)
ontop = np.zeros(V.shape, bool); ontop[1:] = fm2[:-1]; ontop &= AIRL[V]
ka = ontop & (r_.random(V.shape) < 0.35); V[ka] = S('moss_carpet'); st['이끼깔개'] = int(ka.sum())
ceil = shell & below & mossz
cv = np.zeros(V.shape, bool); cv[:-1] = ceil[1:]; cv &= AIRL[V]
hr = cv & (r_.random(V.shape) < 0.08); V[hr] = S('hanging_roots', waterlogged='false'); st['매달린뿌리'] = int(hr.sum())
ys, zs, xs = np.nonzero(cv & ~hr & (r_.random(V.shape) < 0.05)); nv = 0
for y, z, x in zip(ys.tolist(), zs.tolist(), xs.tolist()):
    ln = int(r_.integers(2, 6))
    if not all(AIRL[V[y-k, z, x]] for k in range(ln + 2)): continue
    for k in range(ln):
        b_ = 'true' if r_.random() < 0.45 else 'false'
        V[y-k, z, x] = S('cave_vines', age='0', berries=b_) if k == ln-1 else S('cave_vines_plant', berries=b_)
    nv += 1
st['발광열매덩굴'] = nv
# ---------------------------------------------------------------- 불빛: 매단 랜턴, 바닥 초
CAVE = AIRL[V] & (C | NEW)
sol = ~AIRL[V] & ~WAT[V] & ~DECOR[V]
ceilc = np.zeros(V.shape, bool); ceilc[:-1] = sol[1:] & CAVE[:-1]            # 천장 바로 밑 빈칸
free3 = ceilc.copy()
for k in range(1, 5): free3 &= np.roll(CAVE, k, 0)                           # 밑으로 4칸 빔
cz_, cx_ = np.nonzero(free3.any(0))
order = rng.permutation(len(cz_)); taken = []
grid = collections.defaultdict(list)
lant = 0
for k in order:
    z, x = int(cz_[k]), int(cx_[k])
    gx, gz = x // 8, z // 8
    if any((a-x)**2 + (b-z)**2 < 10**2 for i in (-1, 0, 1) for j in (-1, 0, 1) for a, b in grid[(gx+i, gz+j)]): continue
    ys_ = np.nonzero(free3[:, z, x])[0]; y = int(ys_.max())
    ch = int(rng.integers(1, 4))
    if not all(CAVE[y-k2, z, x] for k2 in range(ch + 3)): continue
    for k2 in range(ch): V[y-k2, z, x] = S('iron_chain', axis='y', waterlogged='false')
    V[y-ch, z, x] = S('lantern', hanging='true', waterlogged='false')
    grid[(gx, gz)].append((x, z)); lant += 1
st['매단랜턴'] = lant
# 초: 벽 옆 바닥 칸(아래 단단, 옆 하나 이상 단단), 7칸 간격, 1–4개
flc = np.zeros(V.shape, bool); flc[1:] = sol[:-1] & CAVE[1:]
side = np.zeros(V.shape, bool)
for d in ((0, 1), (0, -1), (1, 0), (-1, 0)): side |= np.roll(sol, d, (1, 2))
cand = flc & side
cy, cz2, cx2 = np.nonzero(cand); order = rng.permutation(len(cy)); grid2 = collections.defaultdict(list); nc = 0
for k in order:
    y, z, x = int(cy[k]), int(cz2[k]), int(cx2[k])
    gx, gz = x // 7, z // 7
    if any((a-x)**2 + (b-z)**2 < 7**2 for i in (-1, 0, 1) for j in (-1, 0, 1) for a, b in grid2[(gx+i, gz+j)]): continue
    if rng.random() < 0.5: continue
    V[y, z, x] = S('candle', candles=str(int(rng.integers(1, 5))), lit='true', waterlogged='false')
    grid2[(gx, gz)].append((x, z)); nc += 1
st['초'] = nc
# ---------------------------------------------------------------- 검사·그림
CAVE = AIRL[V] & (C | NEW)
st['동굴칸_후'] = int(CAVE.sum())
D = V != V0
st['바뀐칸'] = int(D.sum()); st['지킴상자_변경'] = int((D & PROT).sum())
st['물_바뀐칸'] = int((WAT[V] != WAT[V0]).sum())
# 입구 다시 세기
solid2 = ~(AIRL[V] | DECOR[V] | WAT[V] | lut(lambda n: n.endswith(('_leaves', '_log', '_wood', '_fence', '_slab', '_stairs', 'tulip')) or n in ('dirt_path', 'leaf_litter', 'dandelion', 'poppy', 'bush'))[V])
TOP2 = SY - 1 - np.argmax(solid2[::-1], 0)
under2 = (AIRL[V] | DECOR[V]) & (yy < TOP2[None] - 2)
l3, n3_ = nd.label(under2, np.ones((3, 3, 3)))
ids2 = set()
for x, y, z in [(3240, 172, 3222), (3531, 156, 3087), (3398, 157, 3166)]:
    w = l3[Y(y)-4:Y(y)+5, z-Z0-4:z-Z0+5, x-X0-4:x-X0+5]; ids2 |= set(np.unique(w[w > 0]).tolist())
C2 = np.isin(l3, list(ids2))
mouth2 = (nd.binary_dilation(C2, np.ones((3, 3, 3))) & (AIRL[V] | DECOR[V]) & ~under2).any(0)
ml, mn = nd.label(nd.binary_dilation(mouth2, iterations=3))
st['남은_입구(물기둥 빼고)'] = []
for i in range(1, mn+1):
    zs, xs = np.nonzero((ml == i) & mouth2); st['남은_입구(물기둥 빼고)'].append([int(xs.mean())+X0, int(zs.mean())+Z0, int(len(zs))])
st['동굴_한덩어리'] = len(ids2)
json.dump(st, open(WS/f'QA/14-0/수정_동굴{"" if MODE == "write" else "_시험"}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=int)
print(json.dumps(st, ensure_ascii=False, default=int))
h0 = np.where(C.any(0), SY-1-np.argmax(C[::-1], 0)-64, 0); h1 = np.where(CAVE.any(0), SY-1-np.argmax(CAVE[::-1], 0)-64, 0)
def im_(h, m):
    img = np.zeros(m.shape + (3,), np.uint8) + 30; t = np.clip((h-140)/60, 0, 1)
    img[m] = np.stack([80+170*t[m], 200-100*t[m], 230-150*t[m]], -1).astype(np.uint8); return Image.fromarray(img).resize((SX*2, SZ*2), Image.NEAREST)
a, b = im_(h0, C.any(0)), im_(h1, CAVE.any(0))
cvs = Image.new('RGB', (a.width, a.height*2+10), (250, 250, 250)); cvs.paste(a, (0, 0)); cvs.paste(b, (0, a.height+10))
cvs.save(WS/'Preview/14-0/수정_동굴_전후.png')
if MODE == 'write': L.write_box(V, V0, (X0, Z0), log=lambda *a: None)
print('끝', MODE)
