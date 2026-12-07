"""45° 그림(정본 읽기만). python 그림.py <자리> [cut] [r=반경] [mark=x,y,z;...]
cut: 중심 남쪽 절반(z>중심)과 위쪽을 잘라 속을 보임."""
import sys, json, os, zipfile, io as pyio
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
OUT = WS/'Preview/15-1'; OUT.mkdir(parents=True, exist_ok=True)
JAR = zipfile.ZipFile(os.path.expandvars(r'%APPDATA%\.minecraft\versions\26.2\26.2.jar')); TEX = {}
for n in JAR.namelist():
    if n.startswith('assets/minecraft/textures/block/') and n.endswith('.png'):
        im = np.asarray(Image.open(pyio.BytesIO(JAR.read(n))).convert('RGBA'), np.float32)[:16]; a = im[..., 3:] / 255
        if a.sum() >= 1: TEX[n.split('/')[-1][:-4]] = (im[..., :3] * a).sum((0, 1)) / a.sum()
TINT = {'grass_block': (95, 159, 53), 'short_grass': (110, 175, 60), 'tall_grass': (110, 175, 60), 'fern': (80, 140, 50), 'vine': (72, 140, 40), 'water': (50, 90, 200),
        'lava': (220, 100, 20), 'lily_pad': (40, 130, 40), 'dirt_path': (150, 122, 65), 'bush': (80, 140, 50)}
SUF = ('_stairs', '_slab', '_wall', '_fence_gate', '_fence', '_pressure_plate', '_button', '_trapdoor', '_door', '_sign', '_carpet')
def color(n):
    if n in TINT: return TINT[n]
    if n.endswith('_leaves'): return (55, 110, 35) if n not in ('cherry_leaves', 'azalea_leaves', 'flowering_azalea_leaves', 'pale_oak_leaves') else TEX.get(n, (180, 120, 140))
    b = n.replace('waxed_', ''); c = [b, b + '_top', b + '_side', b.replace('_wood', '_log'), b + '_block', b + '_planks']
    for s in SUF:
        if b.endswith(s): k = b[:-len(s)]; c += [k, k + 's', k + '_planks', k.replace('brick', 'bricks'), k.replace('tile', 'tiles'), k + '_block']
    for k in c:
        if k in TEX: return TEX[k]
    h = [k for k in TEX if k.startswith(b)]
    return TEX[h[0]] if h else (200, 0, 200)
R = {r['자리']: r for r in json.load(open(WS/'QA/15-0/가운데들설치.json', encoding='utf8'))['자리']}
tag = sys.argv[1]; opts = sys.argv[2:]
cut = 'cut' in opts; rad = 40; marks = []; yaw = 0
for o in opts:
    if o.startswith('r='): rad = int(o[2:])
    if o.startswith('mark='): marks = [tuple(map(int, p.split(','))) for p in o[5:].split(';')]
    if o.startswith('yaw='): yaw = int(o[4:])
rec = R[tag]; cx, cz, fy = rec['x'], rec['z'], rec['발Y']
V, (X0, Z0) = L.read_box(cx - rad, cz - rad, cx + rad, cz + rad)
V = V[:, cz - rad - Z0: cz + rad + 1 - Z0, cx - rad - X0: cx + rad + 1 - X0]
for _ in range(yaw % 4): V = np.rot90(V, 1, (1, 2))
N = [k.split('[')[0].split(':')[-1] for k in io.REG.keys]
col = np.array([color(n) for n in N], np.float32)
air = np.array([n in ('air', 'cave_air', 'void_air') for n in N])
deep = int([o[5:] for o in opts if o.startswith('deep=')][0]) if any(o.startswith('deep=') for o in opts) else 12
ylo = max(0, fy + 64 - deep); yhi = min(383, fy + 64 + 60)
S = V[ylo:yhi]; solid = ~air[S]
if cut:
    hz = S.shape[1] // 2 + 1
    solid[:, hz:, :] = False                                   # 남쪽 절반 자름
NY, NZ, NX = solid.shape
up = np.zeros_like(solid); up[:-1] = solid[1:]
sx = np.zeros_like(solid); sx[:, :, :-1] = solid[:, :, 1:]    # +x 이웃
sz = np.zeros_like(solid); sz[:, :-1, :] = solid[:, 1:, :]    # +z 이웃
vis = solid & ~(up & sx & sz)
y, z, x = np.nonzero(vis)
P = 5
u = (x - z) * P; v = (x + z) * P // 2 - y * P
u -= u.min(); v -= v.min()
W, H = int(u.max()) + 2 * P + 1, int(v.max()) + 3 * P + 1
img = np.full((H, W, 3), 235, np.uint8)
order = np.argsort(x + z + y * 0.001 + y, kind='stable')
c = col[S[y, z, x]]
yy, zz, xx = y[order], z[order], x[order]; uu, vv = u[order], v[order]; cc = c[order]
lit = np.where(~up[yy, zz, xx], 1.12, 0.95)[:, None]
for du in range(0, 2 * P):
    for dv in range(0, 2 * P):
        if dv < P:
            if abs(du - P + 0.5) > (dv + 0.5) * 2 and dv < P // 2: continue
            sh = lit
        else:
            sh = (0.70 if du < P else 0.85)
        img[vv + dv, uu + du] = np.clip(cc * sh, 0, 255).astype(np.uint8)# 위면이 덮인 칸은 위 블록이 다시 그려 덮음(깊이 정렬)
im = Image.fromarray(img); d = ImageDraw.Draw(im)
for (mx, my, mz) in marks:
    lx, lz = mx - (cx - rad), mz - (cz - rad); ly = my + 64 - ylo
    for _ in range(yaw % 4): lx, lz = lz, 2 * rad - lx
    pu = (lx - lz) * P - ((x - z) * P).min() + P; pv = (lx + lz) * P // 2 - ly * P - ((x + z) * P // 2 - y * P).min()
    d.ellipse([pu - 9, pv - 9, pu + 9, pv + 9], outline=(255, 0, 0), width=3)
d.text((5, 5), f"{tag} ({cx},{fy},{cz}) {'cut' if cut else '45도'} yaw{yaw}", fill=(0, 0, 0))
fn = OUT/f"검토_가운데들_{tag}{'_단면' if cut else ''}{'_y' + str(yaw) if yaw else ''}.png"; im.save(fn); print(fn, im.size)


