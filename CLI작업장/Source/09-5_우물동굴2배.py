"""09-5 2번(11/25 사용자 "우물 동굴을 지금보다 2배 정도 규모로, 안에 이끼동굴 던전 입구를 만들 것, 지금은 협소해 인위적으로 판 입구 같음").
대상: 20번 우물(3228,205,3231) 밑 동굴 A + 09-4에서 판 굴·방 3 + C (18번 우물 밑까지). B(분수 남동)는 그대로.
키우기: 지금 동굴 빈칸마다 안쪽 거리 R(벽까지)을 재고, 반지름 2R 공으로 넓힌다(= 폭·높이 2배). 바닥은 지금 높이 그대로(아래로는 안 넓힘),
  천장은 지표에서 4칸 아래까지만, 설치 건물 상자·물·인공 블록은 안 팜. 넓힌 뒤 벽을 부드럽게(가우스) 하고 벽·바닥 재질을 09-4처럼 다듬음.
던전 입구 홀: ② 능선 밑 큰 방(3398,154,3166)을 바닥 평평한 큰 홀(약 64×48, 높이 22)로 → 북쪽 벽 앞 평평한 마당(던전 입구 놓을 자리)을 비워 두고,
  둘레를 이끼 동굴 느낌으로: 바닥 이끼 블록·이끼 깔개, 진달래 덤불, 천장 매달린 뿌리·발광 열매 덩굴, 발광 이끼. 입구 문은 사용자가 만듦.
물: 못·우물 물은 그대로, 새로 판 칸이 물 옆이면(같은 높이) 돌 둑으로 막음.
실행: python -I Source/09-5_우물동굴2배.py [plan|write]  → Preview/09-5/동굴_*.png, QA/09-5/동굴_통계.json"""
import sys, json, time, gzip, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'
QA = WS/'QA/09-5'; QA.mkdir(parents=True, exist_ok=True); PV = WS/'Preview/09-5'; PV.mkdir(parents=True, exist_ok=True)
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
BX0, BZ0, BX1, BZ1 = 3088, 3024, 3599, 3359
V, (X0, Z0) = L.read_box(BX0, BZ0, BX1, BZ1); V0 = V.copy(); SY, SZ, SX = V.shape
YL, YH = 100, 230                                   # 다루는 높이(세계 y)
N = io.REG.names; P = io.REG.props
S = lambda n, **p: io.REG.get(n, **p)
class lut:
    def __init__(self, f): self.f = f; self.a = np.zeros(0, bool)
    def __getitem__(self, v):
        if len(self.a) < len(N): self.a = np.array([bool(self.f(n)) for n in N])
        return self.a[v]
AIRL = lut(lambda n: n in ('air', 'cave_air'))
WATER = lut(lambda n: n == 'water')
SOFT = lut(lambda n: n in ('sand', 'red_sand', 'gravel', 'dirt', 'grass_block', 'coarse_dirt', 'podzol', 'rooted_dirt', 'mud', 'clay', 'moss_block', 'dirt_path', 'snow_block', 'sandstone'))
GRAV = lut(lambda n: n in ('sand', 'red_sand', 'gravel', 'suspicious_sand', 'suspicious_gravel') or n.endswith('concrete_powder'))
PLANT = lut(lambda n: n in ('short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'firefly_bush', 'vine', 'snow', 'leaf_litter', 'wildflowers', 'dandelion', 'poppy', 'cornflower',
                            'oxeye_daisy', 'azure_bluet', 'pink_petals', 'sweet_berry_bush', 'dead_bush', 'short_dry_grass', 'tall_dry_grass', 'moss_carpet', 'glow_lichen', 'pointed_dripstone') or n.endswith(('_leaves', 'tulip')))
NATSOLID = lut(lambda n: n in ('stone', 'andesite', 'diorite', 'granite', 'tuff', 'deepslate', 'calcite', 'cobblestone', 'mossy_cobblestone', 'dripstone_block', 'smooth_basalt') or n.endswith('_ore') or SOFT.f(n))
Y = lambda y: y + 64
yy = np.arange(SY)[:, None, None]
# ---------------------------------------------------------------- 설치 건물 상자(지킴)
name, root = io.parse(gzip.decompress((L.AW/'data/bt_place/command_storage.dat').read_bytes()))
PROT = np.zeros(V.shape, bool)
for e in root['data'][1]['contents'][1]['s'][1]['log'][1][1]:
    b = {k: io.gint(e['box'][1], k) for k in ('x1', 'y1', 'z1', 'x2', 'y2', 'z2')}
    x1, x2 = max(b['x1'], X0), min(b['x2'], X0+SX-1); z1, z2 = max(b['z1'], Z0), min(b['z2'], Z0+SZ-1)
    if x1 <= x2 and z1 <= z2: PROT[Y(b['y1']):Y(b['y2'])+1, z1-Z0:z2-Z0+1, x1-X0:x2-X0+1] = True
log('읽음', V.shape, '지킴', int(PROT.sum()))
# ---------------------------------------------------------------- 지표·동굴 칸
solid = ~AIRL[V] & ~PLANT[V] & ~WATER[V]
TOP = SY - 1 - np.argmax(solid[::-1], 0)
under = (AIRL[V] | PLANT[V]) & (yy < TOP[None] - 1) & (yy >= Y(YL)) & (yy <= Y(YH))
lab, n = nd.label(under, np.ones((3, 3, 3)))
SEEDS = [(3228, 175, 3231), (3337, 158, 3191), (3398, 157, 3166), (3531, 155, 3087), (3252, 174, 3285), (3300, 164, 3214)]
ids = set()
for (x, y_, z) in SEEDS:
    w = lab[Y(y_)-3:Y(y_)+4, z-Z0-3:z-Z0+4, x-X0-3:x-X0+4]
    ids |= set(np.unique(w[w > 0]).tolist())
M = np.isin(lab, list(ids))
log('동굴 칸', int(M.sum()), '덩어리', ids)
# ---------------------------------------------------------------- 2배로 넓히기 (공 반지름 2R)
R = nd.distance_transform_edt(M)
GROW = 2.4                                          # 바닥 고정·지표 덮개 때문에 줄어드는 만큼 2보다 조금 크게
NEW = M.copy()
for r in range(1, int(R.max()) + 1):
    Sr = M & (R >= r)
    if not Sr.any(): break
    NEW |= nd.distance_transform_edt(~Sr) <= GROW * r
# 바닥: 지금 바닥(열의 가장 낮은 동굴 칸) 아래로는 안 내려감. 동굴 없던 열은 가장 가까운 동굴 열의 바닥
has = M.any(0)
F = np.where(has, np.argmax(M, 0), 10**6)
_, (iz, ix) = nd.distance_transform_edt(~has, return_indices=True)
F2 = F[iz, ix]
NEW &= yy >= F2[None]
NEW &= (yy <= TOP[None] - 4) & ~PROT
NEW = (nd.gaussian_filter(NEW.astype(np.float32), 1.2) > 0.45) | M
NEW &= (yy >= F2[None]) & (yy <= TOP[None] - 4) & ~PROT | M
log('넓힌 뒤 칸', int(NEW.sum()), f'({NEW.sum()/max(M.sum(),1):.2f}배)')
# ---------------------------------------------------------------- 던전 입구 홀(② 큰 방)
HX, HY, HZ = 3398, 154, 3166
X, Zg = np.meshgrid(np.arange(SX)+X0, np.arange(SZ)+Z0)
rng = np.random.default_rng(925)
nn2 = nd.gaussian_filter(rng.standard_normal((SZ, SX)), 6); nn2 /= nn2.std()
ca, sa = np.cos(-0.3), np.sin(-0.3)
u, v = (X-HX)*ca + (Zg-HZ)*sa, -(X-HX)*sa + (Zg-HZ)*ca
dh = (u/32)**2 + (v/24)**2
HALL = np.zeros(V.shape, bool)
HH = 22
for y_ in range(HY, HY+HH+2):
    t = (y_-HY)/HH
    HALL[Y(y_)] = dh * (1 + 0.12*nn2) + t**2 <= 1.0
HALL &= (yy <= TOP[None] - 4) & ~PROT
NEW |= HALL
HALLFLOOR = HALL[Y(HY)]
log('홀 칸', int(HALL.sum()))
# ---------------------------------------------------------------- 파기
carve = NEW & ~M & NATSOLID[V] & ~PROT
V[carve] = S('cave_air')
st = collections.Counter(); st['동굴칸_전'] = int(M.sum()); st['동굴칸_후'] = int((NEW & (AIRL[V] | PLANT[V])).sum()); st['새로판칸'] = int(carve.sum())
# 물 옆 새 빈칸(같은 높이 옆) → 돌 둑
W_ = WATER[V]
side = np.zeros(V.shape, bool)
for d in ((0, 1), (0, -1), (1, 0), (-1, 0)):
    side |= np.roll(W_, d, (1, 2))
leak = side & carve & ~W_
lv0 = np.array([P[i].get('level', '0') == '0' for i in range(len(N))])
V[leak] = S('stone'); st['물옆_둑'] = int(leak.sum())
# ---------------------------------------------------------------- 벽·바닥 다듬기(09-4와 같은 방식)
STONE, AND, TUFF, DIO = S('stone'), S('andesite'), S('tuff'), S('diorite')
GRAVEL, CDIRT, MOSS = S('gravel'), S('coarse_dirt'), S('moss_block')
def n3(sig, seed):
    a = nd.gaussian_filter(np.random.default_rng(seed).standard_normal((SY//2+1, SZ//2+1, SX//2+1)).astype(np.float32), sig/2); a /= a.std()+1e-6
    return np.repeat(np.repeat(np.repeat(a, 2, 0), 2, 1), 2, 2)[:SY, :SZ, :SX]
M1, M2 = n3(4.0, 1), n3(2.0, 2)
def rockmix(m):
    out = np.full(m.shape, STONE, np.int32); out[m > 0.9] = AND; out[m < -1.0] = TUFF; out[(m > 0.35) & (m < 0.5)] = DIO; return out
CAVE = NEW & AIRL[V]
shell = nd.binary_dilation(CAVE, nd.generate_binary_structure(3, 1)) & ~AIRL[V] & ~WATER[V] & ~PROT & ~PLANT[V]
above = np.zeros(V.shape, bool); above[:-1] = CAVE[1:]
below = np.zeros(V.shape, bool); below[1:] = CAVE[:-1]
floor = shell & above & ~below; wall = shell & ~floor
w_ = wall & (SOFT[V] | GRAV[V]) & (yy <= TOP[None] - 2); V[w_] = rockmix(M1[w_]); st['벽_돌로'] = int(w_.sum())
f_ = floor & (SOFT[V] | NATSOLID[V]) & (yy <= TOP[None] - 2)
fm = np.full(int(f_.sum()), STONE, np.int32); m2 = M2[f_]; m1 = M1[f_]
fm[m2 > 0.8] = GRAVEL; fm[m2 < -0.9] = CDIRT; fm[(m1 > 0.6) & (m2 < 0)] = MOSS; fm[m1 < -0.8] = AND
V[f_] = fm; st['바닥_다듬음'] = int(f_.sum())
for dy in (1, 2):
    g = np.zeros(V.shape, bool); g[dy:] = GRAV[V][dy:] & AIRL[V][:-dy]; g &= ~PROT
    V[g] = rockmix(M1[g]); st['떨어지는블록_굳힘'] += int(g.sum())
# ---------------------------------------------------------------- 이끼 동굴 꾸미기(홀과 둘레 12칸)
near = nd.binary_dilation(HALL.any(0), iterations=12)
YARD = (np.abs(v + 16) < 7) & (np.abs(u) < 12)       # 북쪽 벽 앞 마당(평평하게 비워 둠)
fl = floor & near[None] & (yy >= Y(HY-2)) & (yy <= Y(HY+3))
mm = M2[fl]
V[fl] = np.where(mm > -0.6, MOSS, np.where(mm > -1.2, S('rooted_dirt'), STONE)); st['홀바닥_이끼'] = int(fl.sum())
top_air = np.zeros(V.shape, bool); top_air[1:] = fl[:-1]
top_air &= AIRL[V]
r_ = np.random.default_rng(7)
ka = top_air & ~YARD[None] & (r_.random(V.shape) < 0.35); V[ka] = S('moss_carpet'); st['이끼깔개'] = int(ka.sum())
az = top_air & ~YARD[None] & ~ka & (r_.random(V.shape) < 0.025)
V[az] = np.where(r_.random(int(az.sum())) < 0.4, S('flowering_azalea'), S('azalea')); st['진달래'] = int(az.sum())
# 천장: 매달린 뿌리, 발광 열매 덩굴
ceil = shell & below & near[None] & (yy >= Y(HY+6))
ceilv = np.zeros(V.shape, bool); ceilv[:-1] = ceil[1:]
ceilv &= AIRL[V]
hr = ceilv & (r_.random(V.shape) < 0.05); V[hr] = S('hanging_roots', waterlogged='false'); st['매달린뿌리'] = int(hr.sum())
vy, vz, vx = np.nonzero(ceilv & ~hr & (r_.random(V.shape) < 0.03))
nv = 0
for y_, z_, x_ in zip(vy.tolist(), vz.tolist(), vx.tolist()):
    ln = int(r_.integers(2, 7)); ok = True
    for k in range(ln):
        if not AIRL[V[y_-k, z_, x_]] or y_-k <= Y(HY+3): ok = False; break
    if not ok: continue
    for k in range(ln):
        last = k == ln-1; berries = 'true' if r_.random() < 0.4 else 'false'
        V[y_-k, z_, x_] = S('cave_vines', age='0', berries=berries) if last else S('cave_vines_plant', berries=berries)
    nv += 1
st['발광열매덩굴'] = nv
# 발광 이끼(동굴 전체, 홀은 더 많이)
ALL = AIRL[V] & NEW
sol = ~AIRL[V] & ~WATER[V] & ~PLANT[V]
faces = {'down': (-1, 0, 0), 'up': (1, 0, 0), 'north': (0, -1, 0), 'south': (0, 1, 0), 'west': (0, 0, -1), 'east': (0, 0, 1)}
def shifted(a, d):
    o = np.zeros_like(a); dy, dz, dx = d
    dst = tuple(slice(max(-k, 0), a.shape[i]-max(k, 0)) for i, k in enumerate((dy, dz, dx)))
    src = tuple(slice(max(k, 0), a.shape[i]-max(-k, 0)) for i, k in enumerate((dy, dz, dx)))
    o[dst] = a[src]; return o
adj = {f: shifted(sol, d) & ALL for f, d in faces.items()}
anyadj = np.zeros(V.shape, bool)
for f in faces: anyadj |= adj[f]
dens = np.where(near[None], 0.03, 0.008)
LN = n3(2.5, 3)
pick = anyadj & ~adj['down'] & (LN > 1.0) & (r_.random(V.shape) < dens*8) & ~PROT & (yy <= TOP[None]-2)
pick &= ~(adj['down'] & ~adj['up'])
ys, zs, xs = np.nonzero(pick)
for y_, z_, x_ in zip(ys.tolist(), zs.tolist(), xs.tolist()):
    pr = {f: ('true' if adj[f][y_, z_, x_] else 'false') for f in faces}; pr['down'] = 'false'
    if all(q == 'false' for q in pr.values()): continue
    pr['waterlogged'] = 'false'; V[y_, z_, x_] = S('glow_lichen', **pr)
st['발광이끼'] = int(len(ys))
# ---------------------------------------------------------------- 검사·그림
D = V != V0
st['바뀐칸'] = int(D.sum()); st['지킴상자_변경'] = int((D & PROT).sum())
st['물_바뀐칸'] = int((WATER[V] != WATER[V0]).sum())
st['지표_가까운파기(지표-3위)'] = int((carve & (yy > TOP[None]-4)).sum())
yd = np.nonzero(NEW.any((1, 2)))[0]; st['동굴_y범위'] = [int(yd.min())-64, int(yd.max())-64]
st["던전마당_중심"] = [HX, HY, HZ - 16]
Cn = NEW & (AIRL[V] | PLANT[V]) & ~HALL
for nm, C in (('전', M), ('후(홀 뺌)', Cn)):
    fp = C.any(0); sk = fp & (nd.distance_transform_edt(fp) >= nd.maximum_filter(nd.distance_transform_edt(fp), 3))
    st[f'굴폭_중앙값_{nm}'] = float(np.median(2*nd.distance_transform_edt(fp)[sk]))
    st[f'굴높이_중앙값_{nm}'] = float(np.median(C.sum(0)[fp]))
log(dict(st))
def topmap(C):
    h = np.where(C.any(0), SY-1-np.argmax(C[::-1], 0), 0) - 64
    img = np.zeros((SZ, SX, 3), np.uint8) + 25
    m = C.any(0); t = np.clip((h - 140) / 50, 0, 1)
    img[m] = np.stack([60+190*t[m], 90+120*(1-t[m]), 200-150*t[m]], -1).astype(np.uint8)
    return Image.fromarray(img)
a, b = topmap(M), topmap(NEW & AIRL[V])
c = Image.new('RGB', (SX*2+10, SZ+24), (250, 250, 250)); c.paste(a, (0, 24)); c.paste(b, (SX+10, 24))
d = ImageDraw.Draw(c)
try:
    from PIL import ImageFont; ft = ImageFont.truetype('malgun.ttf', 15)
except Exception: ft = None
d.text((6, 3), '우물 동굴 위에서(색 = 천장 높이, 빨강 높음). 왼쪽 지금 / 오른쪽 2배', fill=(0, 0, 0), font=ft)
c.save(PV/'동굴_위_전후.png')
json.dump(st, open(QA/f'동굴_통계{"" if MODE == "write" else "_시험"}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
np.savez_compressed(WS/'Editing/09-5/동굴_후.npz', origin=np.array([X0, Z0]), new=np.packbits(NEW))
if MODE == 'write': L.write_box(V, V0, (X0, Z0), log=log)
log('끝', MODE)
