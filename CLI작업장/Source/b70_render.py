"""07-0A 그림 공용: 블록 색, 위에서 본 그림, 옆모습, 3D 광선 투사(눈높이)."""
import numpy as np
from PIL import Image, ImageDraw
from b70_save import short
from b50_그림 import MATC, label, font

DYE = {'white': (234, 236, 237), 'light_gray': (142, 142, 135), 'gray': (62, 66, 70), 'black': (20, 21, 26), 'brown': (114, 72, 40),
       'red': (160, 39, 34), 'orange': (240, 118, 19), 'yellow': (248, 197, 39), 'lime': (112, 185, 25), 'green': (84, 109, 27),
       'cyan': (21, 137, 145), 'light_blue': (58, 175, 217), 'blue': (53, 57, 157), 'purple': (121, 42, 172), 'magenta': (189, 68, 179), 'pink': (237, 141, 172)}
WOOD = {'oak': (162, 130, 78), 'spruce': (114, 84, 48), 'birch': (196, 179, 123), 'jungle': (160, 115, 80), 'acacia': (168, 90, 50),
        'dark_oak': (66, 43, 20), 'mangrove': (117, 54, 48), 'cherry': (226, 178, 172), 'pale_oak': (230, 220, 215), 'bamboo': (194, 173, 80),
        'crimson': (101, 48, 70), 'warped': (43, 104, 99)}
BARK = {'oak': (109, 85, 50), 'spruce': (58, 37, 16), 'birch': (216, 215, 210), 'dark_oak': (60, 46, 26), 'jungle': (85, 67, 25),
        'acacia': (103, 96, 86), 'mangrove': (84, 66, 41), 'cherry': (54, 33, 44), 'pale_oak': (90, 80, 80)}
EXTRA = {'stone_bricks': (122, 121, 122), 'stone_brick': (122, 121, 122), 'mossy_stone_bricks': (115, 121, 105), 'mossy_stone_brick': (115, 121, 105),
         'cracked_stone_bricks': (118, 117, 118), 'chiseled_stone_bricks': (120, 119, 120), 'deepslate_bricks': (70, 70, 71), 'deepslate_brick': (70, 70, 71),
         'deepslate_tiles': (54, 54, 55), 'deepslate_tile': (54, 54, 55), 'polished_deepslate': (72, 72, 73), 'cobbled_deepslate': (77, 77, 80),
         'deepslate': (80, 80, 82), 'polished_andesite': (132, 135, 134), 'smooth_stone': (159, 159, 159), 'packed_mud': (142, 107, 80),
         'mud_bricks': (137, 104, 79), 'bone_block': (229, 225, 207), 'coal_block': (16, 15, 15), 'bookshelf': (117, 94, 59), 'chiseled_bookshelf': (120, 95, 60),
         'iron_bars': (140, 140, 140), 'iron_chain': (60, 65, 75), 'chain': (60, 65, 75), 'lantern': (250, 200, 110), 'torch': (255, 210, 120),
         'glowstone': (250, 210, 140), 'sea_lantern': (210, 230, 220), 'tinted_glass': (44, 38, 46), 'glass': (200, 220, 230), 'glass_pane': (200, 220, 230),
         'sculk_sensor': (20, 80, 100), 'sculk_catalyst': (40, 60, 60), 'sculk_shrieker': (200, 200, 170), 'sculk': (12, 30, 36), 'chest': (160, 110, 40),
         'spawner': (30, 50, 70), 'quartz': (235, 230, 222), 'smooth_quartz': (235, 230, 222), 'bricks': (150, 97, 83), 'prismarine': (99, 156, 151),
         'purpur': (169, 125, 169), 'end_stone_bricks': (218, 224, 162), 'nether_bricks': (44, 21, 26), 'blackstone': (42, 36, 41),
         'polished_blackstone': (53, 48, 56), 'polished_blackstone_bricks': (48, 42, 49), 'tuff_bricks': (98, 103, 95), 'polished_tuff': (97, 104, 99),
         'copper': (192, 107, 79), 'waxed_weathered_copper': (108, 153, 110), 'weathered_copper': (108, 153, 110), 'oxidized_copper': (82, 162, 132),
         'hay_block': (166, 136, 38), 'moss_carpet': (90, 120, 40), 'water': (50, 90, 170), 'lava': (230, 90, 20), 'oak_leaves': (60, 110, 40),
         'spruce_leaves': (45, 80, 55), 'birch_leaves': (95, 135, 60), 'dark_oak_leaves': (50, 85, 30), 'jungle_leaves': (50, 120, 30),
         'azalea_leaves': (90, 120, 45), 'cherry_leaves': (230, 170, 200), 'pale_oak_leaves': (160, 170, 160), 'mangrove_leaves': (70, 110, 40),
         'dispenser': (110, 110, 110), 'grindstone': (140, 140, 140), 'campfire': (200, 120, 40), 'dirt_path': (148, 122, 65), 'farmland': (110, 70, 40),
         'cobweb': (220, 220, 220), 'ladder': (150, 120, 70), 'beehive': (180, 140, 80), 'bee_nest': (200, 160, 60), 'barrel': (130, 95, 55),
         'calcite': (223, 224, 220), 'amethyst_block': (133, 97, 191), 'sandstone': (216, 203, 155), 'smooth_sandstone': (220, 208, 160),
         'snow': (250, 250, 255), 'snow_block': (249, 254, 254), 'gold_block': (246, 208, 61), 'iron_block': (220, 220, 220), 'lightning_rod': (192, 107, 79)}
SUFFIX = ('_stairs', '_slab', '_wall', '_fence_gate', '_fence', '_trapdoor', '_door', '_pressure_plate', '_button', '_sign', '_wall_sign', '_hanging_sign', '_wall_hanging_sign')

def color(key):
    n = short(key)
    for c in (n,):
        if c in EXTRA: return EXTRA[c]
        if c in MATC: return MATC[c]
    b = n
    for s in SUFFIX:
        if b.endswith(s): b = b[:-len(s)]; break
    if b in EXTRA: return EXTRA[b]
    if b in MATC: return MATC[b]
    for dye, c in sorted(DYE.items(), key=lambda t: -len(t[0])):
        if b.startswith(dye+'_'):
            r = b[len(dye)+1:]
            if r in ('concrete', 'wool', 'carpet', 'terracotta', 'concrete_powder', 'bed', 'banner', 'candle', 'shulker_box'): return c if r != 'terracotta' else tuple(int(v*0.75) for v in c)
            if 'glazed_terracotta' in r: return c
            if 'stained_glass' in r: return tuple(int(v*0.8+40) for v in c)
    if b.endswith('stained_glass') or b.endswith('stained_glass_pane'): return (120, 120, 130)
    for w, c in sorted(WOOD.items(), key=lambda t: -len(t[0])):
        if w in b:
            if b.endswith('_log') or b.endswith('_wood'):
                return c if b.startswith('stripped') else BARK.get(w, c)
            if b.endswith('_leaves'): return (60, 110, 40)
            return c
    if 'deepslate' in b: return (75, 75, 78)
    if 'andesite' in b: return (136, 136, 137)
    if 'cobblestone' in b: return (118, 118, 118) if 'mossy' not in b else (100, 118, 95)
    if 'stone' in b or 'brick' in b: return (122, 121, 122)
    if 'copper' in b: return (150, 120, 90)
    if 'leaves' in b: return (60, 110, 40)
    if 'glass' in b: return (200, 220, 230)
    return (150, 140, 130)

def lut(keys):
    return np.array([color(k) for k in keys], np.float32)

def is_thin(keys):
    """옆모습에서 반쯤 비치게 그릴 얇은 블록(유리판·창살·울타리·사슬·횃불·꽃 등)"""
    out = []
    for k in keys:
        n = short(k)
        out.append(any(t in n for t in ('pane', 'bars', 'chain', 'torch', 'fence', 'button', 'carpet', 'rail', 'ladder', 'vine', 'grass', 'flower', 'sapling')))
    return np.array(out)

def top_view(vol, keys, scale=2, solid_mask=None, mark=None):
    """vol[y,z,x] → 위에서 본 그림. 높이 음영."""
    L = lut(keys); air = np.array([short(k).endswith('air') for k in keys])
    occ = ~air[vol]
    if solid_mask is not None: occ &= solid_mask
    Y = vol.shape[0]
    anyo = occ.any(0)
    topy = np.where(anyo, Y-1-np.argmax(occ[::-1], 0), -1)
    zz, xx = np.indices(topy.shape)
    ids = vol[np.clip(topy, 0, Y-1), zz, xx]
    rgb = L[ids]
    h = topy.astype(np.float32); gz, gx = np.gradient(h)
    sh = np.clip(0.85+0.004*(h-Y/2)-0.04*gx-0.05*gz, 0.5, 1.35)
    rgb = rgb*sh[..., None]; rgb[~anyo] = (25, 25, 30)
    im = Image.fromarray(np.uint8(np.clip(rgb, 0, 255)))
    if scale != 1: im = im.resize((im.width*scale, im.height*scale), Image.Resampling.NEAREST)
    return im, topy

def side_view(vol, keys, face, scale=2, solid_mask=None):
    """face: 'N'(북쪽에서 남쪽을 봄: 깊이 +z), 'S', 'E', 'W'. 화면 위=높은 Y."""
    L = lut(keys); air = np.array([short(k).endswith('air') for k in keys])
    occ = ~air[vol]
    if solid_mask is not None: occ &= solid_mask
    v = vol; o = occ
    if face == 'N': pass                      # 깊이 z+, 화면 가로 = x 반대(북에서 남을 보면 동쪽이 왼쪽)
    elif face == 'S': v = v[:, ::-1, :]; o = o[:, ::-1, :]
    elif face == 'W': v = v.transpose(0, 2, 1); o = o.transpose(0, 2, 1)
    elif face == 'E': v = v.transpose(0, 2, 1)[:, ::-1, :]; o = o.transpose(0, 2, 1)[:, ::-1, :]
    D = o.shape[1]
    hit = o.any(1); dep = np.argmax(o, 1)
    yy, xx = np.indices(hit.shape)
    ids = v[yy, np.clip(dep, 0, D-1), xx]
    rgb = L[ids]*np.clip(1.15-0.6*dep/D, 0.45, 1.15)[..., None]
    rgb[~hit] = (170, 200, 230)
    rgb = rgb[::-1]
    if face in ('N', 'E'): rgb = rgb[:, ::-1]   # 보는 사람 기준 왼쪽·오른쪽
    im = Image.fromarray(np.uint8(np.clip(rgb, 0, 255)))
    if scale != 1: im = im.resize((im.width*scale, im.height*scale), Image.Resampling.NEAREST)
    return im

def raycast(vol, keys, cam, yaw_deg, pitch_deg=0.0, W=960, H=540, fov=70, maxd=700, step=0.35, origin=(0, 0, 0), sky=True):
    """3D 광선 투사. cam=(x,y,z) 월드 좌표, origin=(X0,Y0,Z0) vol 원점. yaw 마인크래프트식(0=남(+z), 90=서(-x))."""
    L = lut(keys); air = np.array([short(k).endswith('air') for k in keys]); thin = is_thin(keys)
    X0, Y0, Z0 = origin; Yn, Zn, Xn = vol.shape
    yaw = np.radians(yaw_deg); pit = np.radians(pitch_deg)
    fwd = np.array([-np.sin(yaw)*np.cos(pit), -np.sin(pit), np.cos(yaw)*np.cos(pit)])
    right = np.array([-np.cos(yaw), 0, -np.sin(yaw)]); up = np.cross(right, fwd)
    f = (W/2)/np.tan(np.radians(fov/2))
    u = (np.arange(W)-W/2+0.5)/f; v = -(np.arange(H)-H/2+0.5)/f
    dirs = fwd[None, None, :]+u[None, :, None]*right[None, None, :]+v[:, None, None]*up[None, None, :]
    dirs /= np.linalg.norm(dirs, axis=2, keepdims=True); dirs = dirs.reshape(-1, 3)
    n = dirs.shape[0]; col = np.zeros((n, 3), np.float32); done = np.zeros(n, bool); dist = np.full(n, np.inf, np.float32)
    p0 = np.array(cam, np.float64)-np.array([X0, Y0, Z0], np.float64)
    t = 0.5; prev = None
    while t < maxd and not done.all():
        idx = np.nonzero(~done)[0]
        pts = p0[None, :]+dirs[idx]*t
        xi = np.floor(pts[:, 0]).astype(np.int64); yi = np.floor(pts[:, 1]).astype(np.int64); zi = np.floor(pts[:, 2]).astype(np.int64)
        ok = (xi >= 0) & (xi < Xn) & (yi >= 0) & (yi < Yn) & (zi >= 0) & (zi < Zn)
        b = np.zeros(len(idx), np.int64); b[ok] = vol[yi[ok], zi[ok], xi[ok]]
        hitm = ok & ~air[b]
        # 얇은 블록은 2칸 중 1칸만 막는다(비쳐 보이게)
        hitm &= ~(thin[b] & (((xi+zi+yi) % 2) == 0))
        if hitm.any():
            hi = idx[hitm]; bb = b[hitm]
            fr = pts[hitm]-np.floor(pts[hitm]); d0 = np.minimum(fr, 1-fr)
            ax = np.argmin(d0, 1)        # 맞은 면 축
            shade = np.where(ax == 1, 1.05, np.where(ax == 0, 0.82, 0.68))
            c = L[bb]*shade[:, None]
            fog = np.clip(t/maxd, 0, 1)**1.2
            col[hi] = c*(1-fog[..., None] if np.ndim(fog) else 1-fog)+np.array([200, 214, 230])*fog
            dist[hi] = t; done[hi] = True
        t += step if t < 60 else (step*2 if t < 200 else step*4)
    img = col.reshape(H, W, 3)
    if sky:
        sk = np.linspace(0, 1, H)[:, None, None]
        skc = np.array([120, 170, 230])*(1-sk)+np.array([210, 225, 240])*sk
        m = ~done.reshape(H, W)
        img[m] = np.broadcast_to(skc, (H, W, 3))[m]
    return Image.fromarray(np.uint8(np.clip(img, 0, 255))), dist.reshape(H, W)
