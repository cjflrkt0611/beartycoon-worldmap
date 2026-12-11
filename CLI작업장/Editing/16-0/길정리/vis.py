"""16-0 길정리 그림 도구(읽기만): 블록 색, 위에서 본 그림, 눈높이 그림(높이 지도 광선)."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 20); FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 15); FT = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 12)
C = {'grass_block': (96, 150, 62), 'dirt_path': (182, 146, 82), 'dirt': (134, 96, 67), 'coarse_dirt': (119, 85, 59), 'rooted_dirt': (144, 104, 76),
     'podzol': (92, 64, 30), 'mud': (60, 57, 61), 'packed_mud': (142, 106, 79), 'clay': (160, 166, 179), 'sand': (219, 207, 163), 'red_sand': (190, 102, 33),
     'sandstone': (216, 203, 155), 'smooth_sandstone': (223, 214, 170), 'red_sandstone': (186, 99, 29), 'gravel': (131, 127, 126), 'stone': (125, 125, 125),
     'andesite': (136, 136, 137), 'diorite': (188, 188, 189), 'granite': (149, 103, 85), 'tuff': (108, 109, 102), 'calcite': (223, 224, 220),
     'deepslate': (80, 80, 82), 'cobblestone': (127, 127, 127), 'mossy_cobblestone': (110, 118, 94), 'snow_block': (249, 254, 254), 'snow': (249, 254, 254),
     'powder_snow': (248, 253, 253), 'ice': (145, 183, 253), 'packed_ice': (141, 180, 250), 'blue_ice': (116, 167, 253), 'moss_block': (89, 109, 45),
     'pale_moss_block': (106, 112, 104), 'basalt': (80, 81, 86), 'smooth_basalt': (72, 72, 78), 'blackstone': (42, 36, 41), 'magma_block': (142, 63, 31),
     'terracotta': (152, 94, 67), 'mud_brick_slab': (137, 103, 79), 'mud_bricks': (137, 103, 79), 'water': (63, 118, 228), 'lava': (207, 92, 20),
     'mycelium': (111, 99, 105), 'farmland': (143, 102, 70), 'wheat': (166, 151, 73), 'bedrock': (85, 85, 85), 'obsidian': (15, 10, 24),
     'smooth_sandstone_slab': (223, 214, 170), 'sandstone_slab': (216, 203, 155), 'cobblestone_slab': (127, 127, 127), 'mossy_cobblestone_slab': (110, 118, 94),
     'end_stone_bricks': (219, 223, 158), 'end_stone_brick_slab': (219, 223, 158), 'cut_sandstone': (217, 206, 159), 'cut_sandstone_slab': (217, 206, 159),
     'stone_slab': (160, 160, 160), 'andesite_slab': (136, 136, 137), 'sulfur': (200, 190, 60), 'potent_sulfur': (210, 200, 50)}
TERRA = {'white': (209, 178, 161), 'orange': (161, 83, 37), 'yellow': (186, 133, 35), 'red': (143, 61, 46), 'brown': (77, 51, 35), 'light_gray': (135, 106, 97),
         'gray': (57, 42, 35), 'black': (37, 22, 16), 'pink': (161, 78, 78), 'lime': (103, 117, 52), 'cyan': (86, 91, 91), 'purple': (118, 70, 86),
         'blue': (74, 59, 91), 'green': (76, 83, 42), 'magenta': (149, 88, 108), 'light_blue': (113, 108, 137)}
def color(n):
    n = str(n)
    if n in C: return C[n]
    if n.endswith('_terracotta') and not n.endswith('glazed_terracotta'): return TERRA.get(n[:-11], (152, 94, 67))
    if 'planks' in n or n.endswith(('_fence', '_slab', '_stairs')) and ('oak' in n or 'spruce' in n or 'birch' in n): return (150, 115, 70)
    if 'brick' in n or 'polished' in n or 'smooth' in n: return (150, 140, 135)
    if n.endswith(('_leaves',)): return (50, 100, 40)
    if n.endswith(('_log', '_wood')): return (100, 75, 45)
    if n == 'air' or n == '': return (0, 0, 0)
    return (120, 110, 120)
def table(names): return np.array([color(n) for n in names] + [(0, 0, 0)], np.float32)
def shade(G):
    Gf = G.astype(np.float32); gz, gx = np.gradient(Gf)
    return np.clip(1 + (-gx * 0.6 + gz * 0.0 - gz * 0.35) * 0.12, 0.5, 1.35)
def top_img(G, GBc, W=None, TR=None, k=1):
    """G 높이(z,x), GBc 색(z,x,3). W 물 꼭대기(-999 없음), TR 나무 표시"""
    img = GBc * shade(G)[..., None]
    if TR is not None: img = np.where(TR[..., None], img * 0.55 + np.array([30, 80, 30]) * 0.45, img)
    if W is not None:
        wt = W > G; img = np.where(wt[..., None], np.array([63, 118, 228], np.float32) * np.clip(1 - (W - G) * 0.03, 0.6, 1)[..., None], img)
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    if k != 1: im = im.resize((int(im.width * k), int(im.height * k)), Image.NEAREST)
    return im
def eye(H, Cl, X0, Z0, ex, ez, eh, yaw, W=860, Hs=420, fov=75, far=420, pitch=0.0):
    """높이 지도 광선 눈높이 그림. H(z,x) 높이, Cl(z,x,3) 0–255 색. yaw: 0=동(+x), 90=남(+z)."""
    SZ, SX = H.shape
    sky = np.array([200, 222, 245], np.float32); img = np.ones((Hs, W, 3), np.float32) * sky; ybuf = np.full(W, Hs)
    rel = np.radians(np.linspace(-fov / 2, fov / 2, W)); ang = np.radians(yaw) + rel; hz = Hs * (0.55 + pitch); f = (W / 2) / np.tan(np.radians(fov / 2))
    ey = H[int(ez - Z0), int(ex - X0)] + eh
    for dist in np.arange(1.5, far, 0.5 if far < 200 else 1.0):
        xs = ex + np.cos(ang) * dist; zs = ez + np.sin(ang) * dist
        xi = np.clip(np.floor(xs - X0).astype(int), 0, SX - 1); zi = np.clip(np.floor(zs - Z0).astype(int), 0, SZ - 1)
        inb = (xs >= X0) & (xs < X0 + SX) & (zs >= Z0) & (zs < Z0 + SZ)
        h = H[zi, xi] + 1.0; sy = (hz - (h - ey) * f / (dist * np.cos(rel))).astype(int)
        fog = min(dist / far, 1) * 0.45
        idx = np.nonzero(inb & (sy < ybuf))[0]
        for i in idx:
            top = max(sy[i], 0); img[top:ybuf[i], i] = Cl[zi[i], xi[i]] * (1 - fog) + sky * fog; ybuf[i] = top
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
