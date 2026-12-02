"""14-0 1단계 조사(읽기만): 로비 마을 창의 땅 높이·건물 상자·입구·물·나무·사용자 WorldEdit 흔적, t367(0.7배) 네 방향별 건물 겹침.
출력: Editing/14-0/조사.npz, QA/14-0/조사.json, Preview/14-0/조사_*.png
실행: python -I CLI작업장/Source/14-0_조사.py"""
import sys, json, gzip, math, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
X0w, Z0w, X1w, Z1w = 2816, 2944, 3391, 3455            # 로비 마을 창
V, (X0, Z0) = L.read_box(X0w, Z0w, X1w, Z1w); SY, SZ, SX = V.shape
N = io.REG.names; P = io.REG.props
lut = lambda f: np.array([bool(f(n)) for n in N])
OPEN = lut(lambda n: n in ('air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'snow', 'leaf_litter', 'wildflowers', 'firefly_bush', 'dandelion', 'poppy',
                           'cornflower', 'oxeye_daisy', 'azure_bluet', 'pink_petals', 'short_dry_grass', 'tall_dry_grass', 'sweet_berry_bush', 'dead_bush', 'moss_carpet', 'vine', 'glow_lichen')
           or n.endswith(('tulip', '_sapling')))
TREE = lut(lambda n: n.endswith(('_leaves',)) or (n.endswith(('_log', '_wood')) and not n.startswith('stripped')))
WATER = lut(lambda n: n == 'water' or n == 'lava')
solid = ~OPEN[V] & ~TREE[V] & ~WATER[V]
G = (SY - 1 - np.argmax(solid[::-1], 0)) - 64                          # 땅(나무·풀 뺀) 꼭대기 y
wet = (WATER[V] & (np.arange(SY)[:, None, None] > (G + 64)[None])).any(0)
treecol = TREE[V].any(0)
trunk = (lut(lambda n: n.endswith(('_log', '_wood')) and not n.startswith('stripped'))[V] & (np.arange(SY)[:, None, None] <= (G + 64 + 3)[None])).any(0)
# 설치 기록
_, root = io.parse(gzip.decompress((L.AW/'data/bt_place/command_storage.dat').read_bytes()))
B = []
for i, e in enumerate(root['data'][1]['contents'][1]['s'][1]['log'][1][1]):
    if 'box' not in e: continue
    b = {k: io.gint(e['box'][1], k) for k in ('x1', 'y1', 'z1', 'x2', 'y2', 'z2')}
    a = (io.gint(e, 'x'), io.gint(e, 'y'), io.gint(e, 'z'))
    if b['x2'] < X0 or b['x1'] >= X0+SX or b['z2'] < Z0 or b['z1'] >= Z0+SZ: continue
    B.append(dict(i=i, label=e['label'][1], anchor=a, box=b))
BOX = np.zeros((SZ, SX), np.int32)
for k, b in enumerate(B):
    bb = b['box']; BOX[max(bb['z1'], Z0)-Z0:min(bb['z2'], Z0+SZ-1)-Z0+1, max(bb['x1'], X0)-X0:min(bb['x2'], X0+SX-1)-X0+1] = k + 1
# 입구: 상자 안 문(아래 칸) 중 문 앞뒤 칸이 상자 밖으로 이어지는 쪽, 없으면 기준점(정면 가장자리 가운데)
DIRS = {'north': (0, -1), 'south': (0, 1), 'west': (-1, 0), 'east': (1, 0)}
doors = collections.defaultdict(list)
isdoor = lut(lambda n: n.endswith('_door'))
ys, zs, xs = np.nonzero(isdoor[V])
for y, z, x in zip(ys, zs, xs):
    p = P[V[y, z, x]]
    if p.get('half') != 'lower': continue
    k = BOX[z, x]
    if not k: continue
    f = p.get('facing', 'north'); dx, dz = DIRS[f]
    for sgn in (1, -1):
        ok = True
        for s in range(1, 8):
            zz, xx = z + dz*s*sgn, x + dx*s*sgn
            if not (0 <= zz < SZ and 0 <= xx < SX): ok = False; break
            if BOX[zz, xx] != k: break
        else: ok = False
        if ok and s <= 7:
            doors[k].append((int(x+X0), int(y-64), int(z+Z0), int(dx*sgn), int(dz*sgn), s)); break
ENT = []
for k, b in enumerate(B, 1):
    ds = sorted(doors.get(k, []), key=lambda d: d[5])
    if ds:
        # 문이 여럿이면 바깥까지 가장 가까운 것 1~2개
        for d in ds[:2]:
            ex, ez = d[0] + d[3]*(d[5]+1), d[2] + d[4]*(d[5]+1)
            ENT.append(dict(b=b['label'], i=b['i'], x=ex, z=ez, door=d[:3], kind='문'))
    else:
        ax, ay, az = b['anchor']
        # 기준점은 정면 가장자리 → 상자 밖 쪽으로 2칸
        best = None
        for (dx, dz) in DIRS.values():
            ex, ez = ax + dx*2, az + dz*2
            if 0 <= ez-Z0 < SZ and 0 <= ex-X0 < SX and BOX[ez-Z0, ex-X0] != k: best = (ex, ez); break
        if best: ENT.append(dict(b=b['label'], i=b['i'], x=best[0], z=best[1], door=None, kind='정면'))
# WorldEdit 흔적: 설치 전 작업장 세계와 땅 높이 차이
W_, _ = L.read_box(X0w, Z0w, X1w, Z1w, base=WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region')
NW = io.REG.names
OPENw = np.array([n in ('air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'snow', 'leaf_litter', 'wildflowers', 'dandelion', 'poppy') or n.endswith(('_leaves', '_log', 'tulip')) or n == 'water' for n in NW])
sw = ~OPENw[W_]; Gw = (SY - 1 - np.argmax(sw[::-1], 0)) - 64
dG = G - Gw
topb = np.take_along_axis(V, (G + 64)[None].astype(np.int64), 0)[0]
topn = np.array(N)[topb]
bare = np.isin(topn, ['stone', 'andesite', 'dirt', 'cobblestone', 'gravel', 'coarse_dirt', 'diorite', 'granite', 'tuff', 'deepslate'])
WE = (np.abs(dG) >= 1) & (BOX == 0)
st = dict(창=[X0, Z0, SX, SZ], 건물=len(B), 입구=len(ENT), 높이바뀐열=int(WE.sum()), 그중_드러난돌흙=int((WE & bare).sum()), 드러난돌흙_전체=int((bare & (BOX == 0)).sum()))
# 반복 계단 띠: 높이 등고선 따라 1칸 턱이 6칸 안에 3번 이상 같은 간격
gy, gx = np.gradient(nd.gaussian_filter(G.astype(np.float32), 0.7))
step = (np.abs(np.diff(G, axis=0, prepend=G[:1])) == 1) | (np.abs(np.diff(G, axis=1, prepend=G[:, :1])) == 1)
stepdens = nd.uniform_filter(step.astype(np.float32), 9)
REP = (stepdens > 0.28) & (np.hypot(gx, gy) < 0.9) & (BOX == 0) & WE
st['반복계단띠_열'] = int(REP.sum())
# t367 0.7배 네 방향 겹침(밑동 3070,3219)
T = np.load(WS/'Editing/14-0/t367_07.npz')
CX, CZ = 3070, 3219
g0 = int(G[CZ-Z0, CX-X0])
st['중앙_땅y'] = g0
fit = []
for r in range(4):
    dx, dz = T['dx'].astype(int), T['dz'].astype(int)
    rx, rz = [(dx, dz), (-dz, dx), (-dx, -dz), (dz, -dx)][r]
    xs_, zs_, ys_ = rx + CX - X0, rz + CZ - Z0, T['dy'].astype(int) + g0 + 1
    ok = (xs_ >= 0) & (xs_ < SX) & (zs_ >= 0) & (zs_ < SZ)
    kk = BOX[zs_[ok], xs_[ok]]
    hit = kk > 0
    # 건물 높이(상자 y2) 위로 지나가는 칸은 겹침 아님
    y2 = np.array([B[k-1]['box']['y2'] if k else -999 for k in kk])
    real = hit & (ys_[ok] <= y2 + 1)
    byb = collections.Counter(B[k-1]['label'] for k in kk[real])
    fit.append(dict(돌림=r*90, 겹침칸=int(real.sum()), 건물별=dict(byb)))
st['t367_방향별겹침'] = fit
best = min(range(4), key=lambda r: fit[r]['겹침칸']); st['t367_권장돌림'] = best*90
# 스폰과 밑동
sx_, sz_ = 3076, 3214
dx, dz = T['dx'].astype(int), T['dz'].astype(int); rx, rz = [(dx, dz), (-dz, dx), (-dx, -dz), (dz, -dx)][best]
base = (T['dy'] <= 2) & (np.array([str(k) for k in T['keys']])[T['p']] != '')
foot = set(zip((rx + CX)[T['dy'] <= 2].tolist(), (rz + CZ)[T['dy'] <= 2].tolist()))
st['스폰칸이_뿌리안'] = (sx_, sz_) in foot
fx = [a for a, b in foot]; fz = [b for a, b in foot]
st['뿌리_범위'] = [min(fx), max(fx), min(fz), max(fz)]
np.savez_compressed(WS/'Editing/14-0/조사.npz', G=G, BOX=BOX, wet=wet, treecol=treecol, trunk=trunk, WE=WE, bare=bare, REP=REP, origin=np.array([X0, Z0]))
json.dump(dict(통계=st, 건물=B, 입구=ENT), open(WS/'QA/14-0/조사.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=int)
print(json.dumps(st, ensure_ascii=False, default=int)[:3000])
# 그림: 높이 음영 + 건물 + 입구 + WE 흔적
sh = np.clip(1 + (-gx - gy) * 0.25, 0.4, 1.5)
base_ = np.clip((G - 150) * 4, 0, 255)
img = np.stack([base_*0.55, base_*0.75, base_*0.5], -1) * sh[..., None]
img[treecol] = img[treecol] * 0.6 + np.array([20, 70, 20]) * 0.4
img[WE] = img[WE] * 0.5 + np.array([230, 120, 40]) * 0.5
img[REP] = (230, 40, 40)
img[BOX > 0] = (90, 90, 110)
img[wet] = (60, 110, 220)
im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).resize((SX*2, SZ*2), Image.NEAREST); d = ImageDraw.Draw(im)
try: ft = ImageFont.truetype('malgun.ttf', 13)
except Exception: ft = None
for e in ENT: d.ellipse([(e['x']-X0)*2-4, (e['z']-Z0)*2-4, (e['x']-X0)*2+4, (e['z']-Z0)*2+4], fill=(255, 230, 0))
for b in B: d.text(((b['box']['x1']-X0)*2+2, (b['box']['z1']-Z0)*2+2), b['label'], fill=(255, 255, 255), font=ft)
d.ellipse([(CX-X0)*2-6, (CZ-Z0)*2-6, (CX-X0)*2+6, (CZ-Z0)*2+6], outline=(255, 0, 255), width=3)
im.save(WS/'Preview/14-0/조사_로비.png')
