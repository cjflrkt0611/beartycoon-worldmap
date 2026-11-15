"""05-0 그림 공용: 위에서 본 지면 그림(재질색 + 음영 + 수관 반투명 + 지표 식물 점 + 바이옴 풀색 섞기)."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi
MATC = {'grass_block': (104, 150, 70), 'dirt': (134, 96, 67), 'coarse_dirt': (119, 85, 59), 'rooted_dirt': (144, 104, 76), 'podzol': (106, 76, 40),
        'mud': (60, 57, 60), 'moss_block': (89, 109, 45), 'pale_moss_block': (150, 160, 150), 'clay': (160, 166, 179), 'gravel': (131, 127, 126),
        'stone': (125, 125, 125), 'andesite': (136, 136, 137), 'cobblestone': (118, 118, 118), 'mossy_cobblestone': (100, 118, 95), 'tuff': (108, 109, 102),
        'calcite': (223, 224, 220), 'diorite': (188, 188, 188), 'granite': (149, 103, 85), 'snow_block': (249, 254, 254), 'powder_snow': (248, 253, 253),
        'ice': (145, 183, 253), 'packed_ice': (141, 180, 250), 'blue_ice': (116, 167, 253), 'sand': (219, 207, 163), 'red_sand': (190, 102, 33),
        'sandstone': (216, 203, 155), 'terracotta': (152, 94, 67), 'basalt': (80, 81, 86), 'smooth_basalt': (72, 72, 78), 'blackstone': (42, 36, 41),
        'magma_block': (142, 63, 31), 'dirt_path': (148, 122, 65), 'water': (50, 90, 170)}
TERRA = (160, 90, 60)
PLANTC = {'short_grass': (70, 140, 40), 'tall_grass': (60, 130, 35), 'fern': (50, 110, 50), 'large_fern': (45, 100, 45), 'bush': (40, 95, 30),
          'firefly_bush': (60, 90, 40), 'sweet_berry_bush': (120, 40, 50), 'short_dry_grass': (190, 170, 90), 'tall_dry_grass': (200, 175, 95),
          'dead_bush': (150, 110, 60), 'wildflowers': (240, 220, 60), 'pink_petals': (240, 150, 200), 'leaf_litter': (170, 110, 50), 'moss_carpet': (90, 120, 40),
          'snow': (250, 250, 255), 'cactus': (40, 120, 50)}
FLOWERC = {'poppy': (220, 30, 30), 'dandelion': (250, 230, 40), 'golden_dandelion': (250, 200, 30), 'azure_bluet': (230, 230, 250), 'oxeye_daisy': (250, 250, 230),
           'cornflower': (70, 100, 230), 'allium': (190, 110, 230), 'blue_orchid': (40, 170, 230), 'lily_of_the_valley': (255, 255, 255), 'red_tulip': (230, 40, 40),
           'orange_tulip': (240, 130, 30), 'white_tulip': (240, 240, 240), 'pink_tulip': (240, 160, 200), 'lilac': (200, 150, 220), 'peony': (230, 170, 220),
           'rose_bush': (200, 30, 40), 'sunflower': (250, 210, 30)}
def grass_tint(bname):
    from b50_공통 import BINFO
    b = BINFO.get(bname, {})
    c = b.get('풀색')
    if c: return tuple(int(c[i:i+2], 16) for i in (1, 3, 5))
    t = min(max(b.get('기온', 0.8), 0), 1); d = min(max(b.get('습도', 0.4) or 0.4, 0), 1)*t
    # 바닐라 풀색표 근사(기온·습도 보간)
    return (int(191-80*d-30*(1-t)), int(183-20*d+0*(1-t)), int(85-30*d+60*(1-t)))
def render(g, gid, cov, top, tid, fl, bio, names, bnames, scale=2, canopy=0.35, plants=True, biome_tint=True):
    h, w = g.shape
    NN = np.array(names, dtype=object)
    lut = np.zeros((len(names), 3), np.float32)
    for i, n in enumerate(names):
        c = MATC.get(n)
        if c is None:
            c = TERRA if 'terracotta' in n else (110, 110, 110) if any(k in n for k in ('stone', 'brick', 'slab', 'stairs', 'planks')) else (120, 120, 100)
        lut[i] = c
    rgb = lut[gid].copy()
    if biome_tint:
        tl = np.array([grass_tint(b) for b in bnames], np.float32)
        isg = NN[gid] == 'grass_block'
        rgb[isg] = rgb[isg]*0.35 + tl[bio[isg]]*0.65
    snowc = NN[cov] == 'snow'; rgb[snowc] = (240, 244, 250)
    wet = fl > g; rgb[wet] = (50, 90, 170)
    gf = g.astype(np.float32); gz, gx = np.gradient(gf)
    sh = np.clip(1.0 - 0.06*gx - 0.08*gz, 0.6, 1.3)
    rgb *= sh[..., None]
    if plants:
        cn = NN[cov]
        for n, c in list(PLANTC.items())+list(FLOWERC.items()):
            if n == 'snow': continue
            m = cn == n
            if m.any(): rgb[m] = np.array(c, np.float32)*0.9 + rgb[m]*0.1
    leafm = np.array(['leaves' in n for n in names])[tid] & (top > g+1)
    if canopy > 0:
        lc = np.zeros((len(names), 3), np.float32)
        for i, n in enumerate(names):
            lc[i] = (40, 70, 40) if 'spruce' in n else (90, 60, 30) if 'dark_oak' in n else (60, 100, 40)
        rgb[leafm] = rgb[leafm]*(1-canopy) + lc[tid[leafm]]*canopy
    im = Image.fromarray(np.uint8(np.clip(rgb, 0, 255)))
    if scale != 1: im = im.resize((w*scale, h*scale), Image.Resampling.NEAREST)
    return im
def font(sz=16):
    for f in ('C:/Windows/Fonts/malgun.ttf', 'C:/Windows/Fonts/gulim.ttc'):
        try: return ImageFont.truetype(f, sz)
        except Exception: pass
    return ImageFont.load_default()
def label(im, text, xy=(6, 4), sz=18, fill=(255, 255, 255)):
    d = ImageDraw.Draw(im); f = font(sz)
    x, y = xy
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1): d.text((x+dx, y+dy), text, font=f, fill=(0, 0, 0))
    d.text(xy, text, font=f, fill=fill)
    return im
