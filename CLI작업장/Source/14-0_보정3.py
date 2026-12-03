"""14-0 수정 독립 검토(review/claude/14-0_수정_검토.md) 보정 5건:
 1 20번 우물 밑 방 공중 원천 물 → 동굴 공기(물기둥 3228,3231 한 줄만 떨어지는 물)
 2 연못 구멍 둘레: 원천 물 옆 빈칸 → 돌(구멍 x3336–3341, z3179–3184, y158–168)
 3 막은 입구 ③(x3276–3282, z3197–3213) 평평한 단 → 둘레 높이를 거리로 섞은 비탈
 4 길드 밑 방 → 동쪽 굴(x3263–3293)을 다시 채우고 굽은 굴(z ±4, 폭 6–10, 천장 변화)로 다시 팜, 방 테두리 불룩 3·움푹(바위 돌출) 2, 새 굴에 랜턴·초
 5 고원 한 칸 구덩이: 풀·꽃·덤불을 모두 빈칸으로 보고 다시 메움(꽃은 메운 칸 위로)
실행: python -I CLI작업장/Source/14-0_보정3.py [plan|write]"""
import sys, json, subprocess, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'
if MODE == 'write' and 'javaw.exe' in subprocess.run(['tasklist'], capture_output=True, text=True, errors='replace').stdout.lower(): sys.exit('게임이 켜져 있음')
S = lambda n, **p: io.REG.get(n, **p)
st = collections.Counter()
PLANT_N = {'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'dandelion', 'poppy', 'allium', 'azure_bluet', 'oxeye_daisy', 'cornflower',
           'lily_of_the_valley', 'wildflowers', 'leaf_litter', 'pink_petals', 'sunflower', 'lilac', 'rose_bush', 'peony', 'sweet_berry_bush', 'firefly_bush',
           'short_dry_grass', 'tall_dry_grass', 'torchflower', 'pitcher_plant', 'moss_carpet', 'snow', 'dead_bush', 'cactus_flower', 'open_eyeblossom', 'closed_eyeblossom'}
def plantish(n): return n in PLANT_N or n.endswith(('tulip', '_sapling', '_carpet'))
class lut:
    def __init__(self, f): self.f = f; self.a = np.zeros(0, bool)
    def __getitem__(self, v):
        if len(self.a) < len(io.REG.names): self.a = np.array([bool(self.f(n)) for n in io.REG.names])
        return self.a[v]
AIRL = lut(lambda n: n in ('air', 'cave_air'))
WAT = lut(lambda n: n == 'water')
DECOR = lut(lambda n: n in ('glow_lichen', 'vine', 'hanging_roots', 'cave_vines', 'cave_vines_plant', 'pointed_dripstone', 'iron_chain') or plantish(n) or n.endswith(('lantern', 'torch', 'candle')))
NAT = lut(lambda n: n in ('stone', 'andesite', 'diorite', 'granite', 'tuff', 'deepslate', 'calcite', 'cobblestone', 'mossy_cobblestone', 'dirt', 'grass_block', 'coarse_dirt', 'gravel', 'sand', 'moss_block', 'rooted_dirt', 'dripstone_block', 'clay', 'podzol') or n.endswith('_ore'))
GROUND_SKIP = lut(lambda n: n in ('air', 'cave_air', 'water') or plantish(n) or n.endswith(('_leaves', '_fence', '_log', '_wood')))
# =============================================================== 동굴 상자(1–4)
V, (X0, Z0) = L.read_box(3180, 3150, 3359, 3279); V0 = V.copy(); SY, SZ, SX = V.shape
Y = lambda y: y + 64
yy = np.arange(SY)[:, None, None]
import gzip
_, root = io.parse(gzip.decompress((L.AW/'data/bt_place/command_storage.dat').read_bytes()))
PROT = np.zeros(V.shape, bool)
for e in root['data'][1]['contents'][1]['s'][1]['log'][1][1]:
    if 'box' not in e: continue
    b = {k: io.gint(e['box'][1], k) for k in ('x1', 'y1', 'z1', 'x2', 'y2', 'z2')}
    x1, x2 = max(b['x1'], X0), min(b['x2'], X0+SX-1); z1, z2 = max(b['z1'], Z0), min(b['z2'], Z0+SZ-1)
    if x1 <= x2 and z1 <= z2: PROT[Y(b['y1']):Y(b['y2'])+1, z1-Z0:z2-Z0+1, x1-X0:x2-X0+1] = True
STONE, AND, TUFF, CA = S('stone'), S('andesite'), S('tuff'), S('cave_air')
WFALL = S('water', level='8')
def n3(sig, seed):
    a = nd.gaussian_filter(np.random.default_rng(seed).standard_normal((SY//2+1, SZ//2+1, SX//2+1)).astype(np.float32), sig/2); a /= a.std()+1e-6
    return np.repeat(np.repeat(np.repeat(a, 2, 0), 2, 1), 2, 2)[:SY, :SZ, :SX]
NZ = n3(3.0, 11); M1 = n3(4.0, 12)
def rockmix(m):
    o = np.full(m.shape, STONE, np.int32); o[m > 0.9] = AND; o[m < -1.0] = TUFF; return o
lvl = lambda v: io.REG.props[v].get('level', '0')
# ---- 1) 20번 우물 밑 방 공중 물
for y in range(170, 178):
    for z in range(3222, 3240):
        for x in range(3220, 3238):
            v = V[Y(y), z-Z0, x-X0]
            if not WAT[v]: continue
            if (x, z) == (3228, 3231): V[Y(y), z-Z0, x-X0] = WFALL; continue
            V[Y(y), z-Z0, x-X0] = CA; st['1_공중물_걷음'] += 1
# ---- 2) 연못 구멍 둘레
for y in range(158, 169):
    for z in range(3179, 3185):
        for x in range(3336, 3342):
            v = V[Y(y), z-Z0, x-X0]
            if not (WAT[v] and lvl(v) == '0'): continue
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                w = V[Y(y), z+dz-Z0, x+dx-X0]
                if AIRL[w] or DECOR[w]: V[Y(y), z+dz-Z0, x+dx-X0] = STONE; st['2_구멍벽_막음'] += 1; st['2_막은자리'] = st['2_막은자리'] or []; st['2_막은자리'].append([x+dx, y, z+dz])
# ---- 3) 막은 입구 ③ 비탈
solidg = ~GROUND_SKIP[V] & ~DECOR[V]
TOP = SY - 1 - np.argmax(solidg[::-1], 0)
rngs = np.random.default_rng(31)
GR, DI = S('grass_block', snowy='false'), S('dirt')
for z in range(3196, 3215):
    hw, he = int(TOP[z-Z0, 3274-X0]) - 64, int(TOP[z-Z0, 3284-X0]) - 64
    for x in range(3275, 3284):
        t = (x - 3274) / 10.0
        want = int(round(hw + (he - hw) * (t ** 0.8) + rngs.uniform(-0.4, 0.4)))
        cur = int(TOP[z-Z0, x-X0]) - 64
        if want >= cur: continue
        for y in range(want + 1, cur + 2):
            if not PROT[Y(y), z-Z0, x-X0] and (NAT[V[Y(y), z-Z0, x-X0]] or DECOR[V[Y(y), z-Z0, x-X0]]): V[Y(y), z-Z0, x-X0] = io.AIR
        V[Y(want), z-Z0, x-X0] = GR
        for y in range(want - 3, want):
            if AIRL[V[Y(y), z-Z0, x-X0]] or NAT[V[Y(y), z-Z0, x-X0]]: V[Y(y), z-Z0, x-X0] = DI
        st['3_비탈_깎은열'] += 1
solidg = ~GROUND_SKIP[V] & ~DECOR[V]
TOP = SY - 1 - np.argmax(solidg[::-1], 0)
# ---- 4) 굴 다시 파기
TX0, TX1 = 3263, 3293
box = np.zeros(V.shape, bool); box[Y(155):Y(184), 3196-Z0:3232-Z0, TX0-X0:TX1-X0+1] = True
old = box & (AIRL[V] | DECOR[V]) & (yy < TOP[None] - 1)
V[old & ~PROT] = rockmix(M1[old & ~PROT]); st['4_굴_채움'] = int((old & ~PROT).sum())
NEW = np.zeros(V.shape, bool)
pts = [(3256, 170, 3216, 4.0, 7.0), (3264, 169.5, 3219, 3.2, 6.0), (3271, 168.5, 3221, 4.6, 7.5), (3278, 167, 3214, 3.0, 5.5),
       (3284, 165, 3211, 4.2, 6.5), (3290, 163.5, 3216, 3.4, 6.0), (3297, 163, 3215, 3.6, 6.0)]
p = np.array(pts, float); seg = []
for a, b in zip(p[:-1], p[1:]):
    k = int(np.linalg.norm(b[:3]-a[:3])*2)+1
    seg += [a + (b-a)*t for t in np.linspace(0, 1, k)]
for cx, fy, cz, r, h in seg:
    x1, x2, z1, z2 = int(cx-r-2), int(cx+r+2), int(cz-r-2), int(cz+r+2)
    XX, ZZ = np.meshgrid(np.arange(x1, x2+1), np.arange(z1, z2+1))
    d = np.hypot(XX-cx, ZZ-cz)/r
    for yv in range(int(round(fy)), int(round(fy+h))+2):
        tt = (yv-fy)/h
        m = d**2 + tt**2 <= 1.0 + 0.18*NZ[Y(yv), ZZ-Z0, XX-X0]
        NEW[Y(yv), ZZ[m]-Z0, XX[m]-X0] = True
# 방 테두리: 불룩 3(바깥으로 파기), 움푹 2(안쪽 바위 돌출)
HX, HY, HZ = 3240, 170, 3222
BUL = [(200, 6.0, 5.0, 9), (300, 5.0, 4.5, 8), (95, 5.5, 4.0, 7)]       # 각도(도), 반지름 xz, 높이
for ang, rr_, rz_, hh in BUL:
    a = np.radians(ang); cx, cz = HX + 22*np.cos(a), HZ + 18*np.sin(a)
    XX, ZZ = np.meshgrid(np.arange(int(cx-9), int(cx+10)), np.arange(int(cz-9), int(cz+10)))
    d = ((XX-cx)/rr_)**2 + ((ZZ-cz)/rz_)**2
    for yv in range(HY, HY+hh+1):
        tt = (yv-HY)/hh
        m = d + tt**2 <= 1.0 + 0.15*NZ[Y(yv), ZZ-Z0, XX-X0]
        NEW[Y(yv), ZZ[m]-Z0, XX[m]-X0] = True
NEW &= (yy <= TOP[None] - 4) & ~PROT
carve = NEW & (NAT[V] | AIRL[V]) & ~WAT[V]
newc = carve & ~AIRL[V]
V[carve] = CA; st['4_새로_판칸'] = int(newc.sum())
OUT = [(140, 4.0, 3.5, 7), (20, 3.5, 3.0, 6)]
for ang, rr_, rz_, hh in OUT:
    a = np.radians(ang); cx, cz = HX + 19*np.cos(a), HZ + 15.5*np.sin(a)
    XX, ZZ = np.meshgrid(np.arange(int(cx-7), int(cx+8)), np.arange(int(cz-7), int(cz+8)))
    d = ((XX-cx)/rr_)**2 + ((ZZ-cz)/rz_)**2
    for yv in range(HY, HY+hh+1):
        tt = (yv-HY)/hh
        m = (d + tt**2 <= 1.0 + 0.15*NZ[Y(yv), ZZ-Z0, XX-X0]) & (np.hypot(XX-3228, ZZ-3231) > 6)
        zz_, xx_ = ZZ[m]-Z0, XX[m]-X0
        ok = AIRL[V[Y(yv), zz_, xx_]] | DECOR[V[Y(yv), zz_, xx_]]
        ok &= ~PROT[Y(yv), zz_, xx_]
        V[Y(yv), zz_[ok], xx_[ok]] = rockmix(M1[Y(yv), zz_[ok], xx_[ok]]); st['4_바위돌출칸'] += int(ok.sum())
# 떠 버린 랜턴·사슬·초 정리(위/아래 받침 없음)
for it in range(4):
    for y, z, x in zip(*np.nonzero(DECOR[V] & (yy < TOP[None] - 2) & (np.abs(yy - Y(HY)) < 22) & ~PROT)):
        n = io.REG.names[V[y, z, x]]
        if n in ('iron_chain',) or (n == 'lantern' and io.REG.props[V[y, z, x]].get('hanging') == 'true'):
            up = V[y+1, z, x]
            if AIRL[up]: V[y, z, x] = CA; st['4_떠있는랜턴사슬_걷음'] += 1
        elif n == 'candle' or n.endswith('_candle'):
            dn = V[y-1, z, x]
            if AIRL[dn] or WAT[dn]: V[y, z, x] = CA; st['4_떠있는초_걷음'] += 1
# 새 굴 바닥 재질·랜턴·초
rng = np.random.default_rng(1408)
CAVE = AIRL[V] & NEW
sol = ~AIRL[V] & ~WAT[V] & ~DECOR[V]
flo = np.zeros(V.shape, bool); flo[:-1] = sol[:-1] & CAVE[1:]
fl_ = flo & NAT[V]
fm = np.full(int(fl_.sum()), STONE, np.int32); r_ = rng.random(len(fm)); fm[r_ > 0.85] = S('moss_block'); fm[r_ < 0.12] = AND; V[fl_] = fm
ALLCAVE = AIRL[V] & (yy < TOP[None] - 2)
lan = np.array([[x, z] for y, z, x in zip(*np.nonzero(lut(lambda n: n == 'lantern')[V]))])
ceilc = np.zeros(V.shape, bool); ceilc[:-1] = sol[1:] & CAVE[:-1]
free = ceilc.copy()
for k in range(1, 5): free &= np.roll(ALLCAVE, k, 0)
cz_, cx_ = np.nonzero(free.any(0))
for k in rng.permutation(len(cz_)):
    z, x = int(cz_[k]), int(cx_[k])
    if len(lan) and (np.hypot(lan[:, 0]-x, lan[:, 1]-z) < 10).any(): continue
    y = int(np.nonzero(free[:, z, x])[0].max()); ch = int(rng.integers(1, 3))
    for k2 in range(ch): V[y-k2, z, x] = S('iron_chain', axis='y', waterlogged='false')
    V[y-ch, z, x] = S('lantern', hanging='true', waterlogged='false')
    lan = np.vstack([lan, [[x, z]]]) if len(lan) else np.array([[x, z]]); st['4_새랜턴'] += 1
side = np.zeros(V.shape, bool)
for d_ in ((0, 1), (0, -1), (1, 0), (-1, 0)): side |= np.roll(sol, d_, (1, 2))
flc = np.zeros(V.shape, bool); flc[1:] = sol[:-1] & CAVE[1:]
cand = flc & side
cy, cz2, cx2 = np.nonzero(cand); taken = []
for k in rng.permutation(len(cy)):
    y, z, x = int(cy[k]), int(cz2[k]), int(cx2[k])
    if any((a-x)**2 + (b-z)**2 < 49 for a, b in taken) or rng.random() < 0.5: continue
    V[y, z, x] = S('candle', candles=str(int(rng.integers(1, 5))), lit='true', waterlogged='false'); taken.append((x, z)); st['4_새초'] += 1
# 검사: 공중 원천 물(옆·아래 빈칸)
W0 = WAT[V] & np.array([lvl(v) == '0' for v in range(len(io.REG.names))])[V]
op = AIRL[V] | DECOR[V]
nb = np.roll(op, 1, 0)
for ax, sh in ((1, 1), (1, -1), (2, 1), (2, -1)): nb |= np.roll(op, sh, ax)
cave_zone = (yy < TOP[None] - 2) & (yy > Y(140))
st['검사_동굴속_옆이빈_원천물'] = int((W0 & nb & cave_zone).sum())
D = V != V0; st['동굴상자_바뀐칸'] = int(D.sum()); st['동굴상자_지킴상자변경'] = int((D & PROT).sum())
# 동굴 한 덩어리·하늘 입구 세기
under = (AIRL[V] | DECOR[V]) & (yy < TOP[None] - 2)
lab, _ = nd.label(under, np.ones((3, 3, 3)))
ids = set()
for x, y, z in [(3240, 172, 3222), (3290, 165, 3216), (3338, 158, 3185)]:
    w = lab[Y(y)-3:Y(y)+4, z-Z0-3:z-Z0+4, x-X0-3:x-X0+4]; ids |= set(np.unique(w[w > 0]).tolist())
st['동굴_씨앗덩어리수'] = len(ids)
if MODE == 'write': L.write_box(V, V0, (X0, Z0), log=lambda *a: None)
# 굴 평면 그림
from PIL import Image
CV = (AIRL[V] | DECOR[V]) & (yy < TOP[None] - 2) & (yy > Y(150)) & (yy < Y(185))
im = np.full((SZ, SX, 3), 235, np.uint8)
fy_ = np.where(CV.any(0), np.argmax(CV, 0) - 64, 0)
m = CV.any(0); c = np.clip((fy_ - 155) * 9, 0, 255).astype(np.uint8)
im[m] = np.stack([c, 120 + c // 3, 255 - c], -1)[m]
Image.fromarray(im).resize((SX*4, SZ*4), Image.NEAREST).save(WS/'Preview/14-0/보정3_동굴평면.png')
del V, V0
# =============================================================== 5) 고원 한 칸 구덩이
R = np.load(WS/'Editing/14-0/길.npz'); RX0, RZ0 = [int(v) for v in R['origin']]
KEEP, BOXM, wet, farm = R['ROAD'], R['BOXM'], R['wet'], R['farm']; SZ2, SX2 = KEEP.shape
pits_left = []
for rnd in range(3):
    nfill = 0
    for tz in range(RZ0, RZ0+SZ2, 512):
        for tx in range(RX0, RX0+SX2, 512):
            x1, z1 = min(tx+511, RX0+SX2-1), min(tz+511, RZ0+SZ2-1)
            V, (X0, Z0) = L.read_box(tx, tz, x1, z1); V0 = V.copy(); N = io.REG.names
            zi, xi = Z0 - RZ0, X0 - RX0; hh, ww = min(V.shape[1], SZ2-zi), min(V.shape[2], SX2-xi)
            def gl(a): o = np.zeros(V.shape[1:], a.dtype); o[:hh, :ww] = a[zi:zi+hh, xi:xi+ww]; return o
            keep, box_, wt, fm_ = gl(KEEP), gl(BOXM), gl(wet), gl(farm)
            g = ~GROUND_SKIP[V]
            g2 = 383 - np.argmax(g[::-1], 0)
            nbh = [np.roll(np.roll(g2, -dz, 0), -dx, 1) for dz, dx in ((0, 1), (1, 0), (0, -1), (-1, 0))]
            mnn = np.minimum.reduce(nbh)
            pit = (mnn - g2 >= 1) & (mnn - g2 <= 2) & ~keep & ~wt & ~fm_ & ~nd.binary_dilation(box_, iterations=2) & (g2 >= 160 + 64)
            pit[[0, -1], :] = False; pit[:, [0, -1]] = False
            topn = np.array(N)[np.take_along_axis(V, g2[None].astype(np.int64), 0)[0]]
            pit &= np.isin(topn, ['grass_block', 'dirt', 'coarse_dirt', 'podzol', 'stone', 'andesite', 'moss_block', 'rooted_dirt', 'gravel'])
            for z, x in zip(*np.nonzero(pit)):
                col = V[:, z, x]; a, b = int(g2[z, x]), int(mnn[z, x])
                if N[col[a+1]].endswith(('_log', '_wood')) or WAT[col[a+1]]: continue
                pl = col[a+1] if plantish(N[col[a+1]]) and N[col[a+1]] not in ('tall_grass', 'large_fern', 'sunflower', 'lilac', 'rose_bush', 'peony', 'tall_dry_grass', 'pitcher_plant') else None
                col[a:b] = DI; col[b] = GR
                if col[b+1] in (io.AIR,) or plantish(N[col[b+1]]): col[b+1] = pl if pl is not None else io.AIR
                V[:, z, x] = col; nfill += 1

            if MODE == 'write' and (V != V0).any(): L.write_box(V, V0, (X0, Z0), log=lambda *a: None)
            del V, V0
    st[f'5_구덩이메움_{rnd+1}회'] = nfill
    if MODE != 'write' or nfill == 0: break
print(json.dumps(st, ensure_ascii=False, default=int))
json.dump(st, open(WS/f'QA/14-0/보정3{"" if MODE == "write" else "_시험"}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=int)
