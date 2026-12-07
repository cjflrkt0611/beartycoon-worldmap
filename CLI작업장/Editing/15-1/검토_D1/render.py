"""검토 그림: 45°(남동·남서), 남쪽 옆모습, 위에서 본 전/후. 세계 읽기만(캐시)."""
import sys, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\review\claude\07-1_경유구조물')
import schemlib as S
OUT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-1\검토_D1')
PV = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Preview\15-1'); PV.mkdir(parents=True, exist_ok=True)
d = np.load(OUT/'cache.npz'); V, B, X0, Z0 = d['V'], d['B'], int(d['X0']), int(d['Z0'])
NM = json.load(open(OUT/'names.json', encoding='utf8')); N = [n.split('[')[0] for n in NM]
MY = {'grass_block': (96, 150, 64), 'dirt': (134, 96, 67), 'coarse_dirt': (119, 85, 59), 'rooted_dirt': (144, 104, 76), 'dirt_path': (148, 122, 66), 'gravel': (136, 130, 128),
      'sand': (219, 207, 163), 'terracotta': (152, 94, 67), 'stone': (125, 125, 125), 'sandstone': (216, 203, 155), 'water': (60, 100, 210), 'stone_bricks': (122, 121, 122),
      'mossy_stone_bricks': (100, 118, 90), 'cracked_stone_bricks': (110, 108, 108), 'cobblestone': (110, 110, 110), 'mossy_cobblestone': (95, 115, 85), 'chiseled_stone_bricks': (140, 140, 140),
      'lantern': (255, 200, 80), 'short_grass': (110, 170, 70), 'tall_grass': (110, 170, 70), 'spruce_leaves': (50, 80, 50), 'oak_leaves': (60, 110, 40), 'dark_oak_leaves': (50, 90, 30),
      'clay': (160, 166, 179), 'red_sand': (190, 102, 33), 'snow': (240, 240, 240), 'andesite': (136, 136, 136), 'calcite': (220, 220, 215)}
def col(n):
    if n in MY: return MY[n]
    c = S.color(n); return c if c != (200, 0, 200) else (170, 60, 170)
SKIP = {'air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant', 'dead_bush', 'short_dry_grass', 'tall_dry_grass'}
skip = np.array([n in SKIP for n in N]); wat = np.array([n == 'water' for n in N])
def shp(i):
    s = NM[i]; n = N[i]
    if n.endswith('_slab'): return (0, .5) if 'type=bottom' in s else ((.5, 1) if 'type=top' in s else (0, 1))
    if n == 'lantern': return (0, .6)
    return (0, 1)
def iso(A, x0, x1, z0, z1, y0, y1, path, a=6, flip=False, title=''):
    sub = A[y0 + 64:y1 + 64, z0 - Z0:z1 - Z0, x0 - X0:x1 - X0]
    if flip: sub = sub[:, :, ::-1]
    ny, nz, nx = sub.shape
    sk = skip[sub]; wt = wat[sub]; solid = ~sk & ~wt
    w = int((nx + nz + 4) * a); h = int(((nx + nz) / 2 + ny + 6) * a)
    im = Image.new('RGB', (w, h), (225, 232, 238)); dr = ImageDraw.Draw(im)
    ox, oy = (nz + 2) * a, (ny + 3) * a
    P = lambda x, y, z: (ox + (x - z) * a, oy + (x + z) * a / 2 - y * a)
    # 보이는 칸: 위·남(+z)·동(+x) 중 하나가 비었거나 물
    open_ = sk | wt
    vis = np.zeros_like(solid)
    vis[:-1] |= open_[1:]; vis[-1] = True
    vis[:, :-1] |= open_[:, 1:]; vis[:, -1] = True
    vis[:, :, :-1] |= open_[:, :, 1:]; vis[:, :, -1] = True
    vis &= solid
    # 물 윗면(위가 물 아님)
    wtop = wt.copy(); wtop[:-1] &= ~wt[1:]
    items = [(x + z, y, x, 0) for y, z, x in zip(*np.nonzero(vis))] + [(x + z, y, x, 1) for y, z, x in zip(*np.nonzero(wtop))]
    items.sort()
    for s_, y, x, isw in items:
        z = s_ - x; i = sub[y, z, x]
        if isw:
            c = (70, 120, 215); top = [P(x, y + .9, z), P(x + 1, y + .9, z), P(x + 1, y + .9, z + 1), P(x, y + .9, z + 1)]
            dr.polygon(top, fill=c); continue
        n = N[i]; c = col(n); lo, hi = shp(i)
        ins = .3 if n.endswith(('_wall', '_fence')) or n == 'lantern' else 0
        xa, xb, za, zb = x + ins, x + 1 - ins, z + ins, z + 1 - ins
        yl, yh = y + lo, y + hi
        sh = lambda f: tuple(min(255, int(v * f)) for v in c); ol = sh(.6)
        dr.polygon([P(xa, yl, zb), P(xb, yl, zb), P(xb, yh, zb), P(xa, yh, zb)], fill=sh(.72), outline=ol if a >= 5 else None)
        dr.polygon([P(xb, yl, za), P(xb, yh, za), P(xb, yh, zb), P(xb, yl, zb)], fill=sh(.86), outline=ol if a >= 5 else None)
        dr.polygon([P(xa, yh, za), P(xb, yh, za), P(xb, yh, zb), P(xa, yh, zb)], fill=sh(1.05), outline=ol if a >= 5 else None)
    dr.text((8, 8), title, fill=(0, 0, 0))
    im.save(path); print(path, im.size)
def side(A, x0, x1, za, zb, y0, y1, path, a=6, title=''):
    """남쪽에서 북쪽을 봄: z를 zb→za로 훑어 처음 만나는 칸(물은 반투명)."""
    W = x1 - x0; H = y1 - y0
    im = Image.new('RGB', (W * a, H * a), (205, 225, 240)); px = im.load()
    for x in range(x0, x1):
        for y in range(y0, y1):
            c = None; wcount = 0
            for z in range(zb, za - 1, -1):
                i = A[y + 64, z - Z0, x - X0]
                if wat[i]: wcount += 1; continue
                if skip[i]: continue
                c = col(N[i]); dist = zb - z; f = max(.45, 1 - dist * .012); c = tuple(int(v * f) for v in c); break
            if c is None: c = (205, 225, 240)
            if wcount: c = tuple(int(v * .5 + w * .5) for v, w in zip(c, (60, 100, 210)))
            for u in range(a):
                for v in range(a): px[(x - x0) * a + u, (y1 - 1 - y) * a + v] = c
    dr = ImageDraw.Draw(im)
    for y in range(y0, y1, 5): dr.text((2, (y1 - 1 - y) * a), str(y), fill=(0, 0, 0))
    for x in range(x0, x1, 20): dr.text(((x - x0) * a, 2), str(x), fill=(0, 0, 0))
    dr.text((8, 14), title, fill=(0, 0, 0)); im.save(path); print(path, im.size)
def top(A, x0, x1, z0, z1, path, a=3, title=''):
    sub = A[:, z0 - Z0:z1 - Z0, x0 - X0:x1 - X0]
    ny, nz, nx = sub.shape
    m = ~skip[sub]; yt = ny - 1 - np.argmax(m[::-1], axis=0)
    im = Image.new('RGB', (nx * a, nz * a)); px = im.load()
    hs = yt.astype(float)
    for z in range(nz):
        for x in range(nx):
            y = yt[z, x]; i = sub[y, z, x]
            if wat[i]:
                yy = y
                while wat[sub[yy, z, x]] and yy > 0: yy -= 1
                dep = y - yy; c = (int(60 - dep * 3), int(110 - dep * 4), int(220 - dep * 6))
            else:
                c = col(N[i]); sl = (hs[z, x] - hs[max(0, z - 1), x]) * 0.08 + (hs[z, x] - hs[z, max(0, x - 1)]) * 0.05
                c = tuple(max(0, min(255, int(v * (0.9 + sl)))) for v in c)
            for u in range(a):
                for v in range(a): px[x * a + u, z * a + v] = c
    dr = ImageDraw.Draw(im)
    for x in range(x0 - x0 % 20 + 20, x1, 20): dr.line([((x - x0) * a, 0), ((x - x0) * a, 6)], fill=(0, 0, 0)); dr.text(((x - x0) * a + 2, 0), str(x), fill=(0, 0, 0))
    for z in range(z0 - z0 % 10 + 10, z1, 10): dr.line([(0, (z - z0) * a), (6, (z - z0) * a)], fill=(0, 0, 0)); dr.text((8, (z - z0) * a - 5), str(z), fill=(0, 0, 0))
    dr.text((8, nz * a - 14), title, fill=(255, 255, 255)); im.save(path); print(path, im.size)
which = (sys.argv[1] if len(sys.argv) > 1 else 'all') if __name__ == '__main__' else 'none'
if which in ('all', 'iso'):
    iso(V, 3918, 4128, 2728, 2776, 52, 86, PV/'검토_D1_45도_남동.png', a=5, title='D1 지금: 남동에서 45도')
    iso(V, 3918, 4128, 2728, 2776, 52, 86, PV/'검토_D1_45도_남서.png', a=5, flip=True, title='D1 지금: 남서에서 45도(동서 뒤집힘)')
    iso(V, 3985, 4015, 2738, 2762, 55, 80, PV/'검토_D1_45도_교각확대.png', a=16, title='서쪽 교각 확대(남동)')
    iso(V, 3930, 3960, 2740, 2760, 70, 82, PV/'검토_D1_45도_서쪽머리확대.png', a=16, title='서쪽 머리 확대(남동)')
if which in ('all', 'side'):
    side(V, 3915, 4130, 2740, 2760, 52, 86, PV/'검토_D1_옆모습_남쪽.png', a=6, title='남쪽에서 본 옆모습(z2740~2760 칸만)')
    side(V, 3915, 4130, 2740, 2790, 52, 86, PV/'검토_D1_옆모습_남쪽_둑포함.png', a=6, title='남쪽에서 본 옆모습(앞 둑 z~2790 포함)')
if which in ('all', 'top'):
    top(V, 3860, 4200, 2700, 2799, PV/'검토_D1_위_지금.png', a=4, title='위 지금')
    top(B, 3860, 4200, 2700, 2799, PV/'검토_D1_위_전.png', a=4, title='위 전(백업)')
    top(V, 3990, 4150, 2525, 2556, PV/'검토_D1_위_북쪽옛다리자리.png', a=5, title='옛 북쪽 다리 자리 지금')
