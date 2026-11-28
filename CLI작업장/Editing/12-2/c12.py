"""12-2 시안 공용: 정본 세계 읽기(읽기만) · 색 · 음영 · 위에서 본 그림 · 눈높이 광선 행진 · 인위 모양 검사.
세계 파일은 열어 읽기만 한다. 쓰는 곳은 Editing\\12-2 와 review\\claude\\12-0_전체검토\\시안 뿐."""
import sys, struct, json, time
from pathlib import Path
import numpy as np
ROOT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵')
sys.path.insert(0, str(ROOT/'CLI작업장'/'Source'))
import os as _os
REGION = Path(_os.environ['C12_REGION']) if _os.environ.get('C12_REGION') else ROOT/'output'/'월드정본'/'BearTycoon_W07_건축배치_정본_20261127_1429'/'dimensions'/'minecraft'/'overworld'/'region'
ED = ROOT/'CLI작업장'/'Editing'/'12-2'
OUT = ROOT/'review'/'claude'/'12-0_전체검토'/'시안'
NONE = -64
PLANT = ('leaves', '_log', '_wood', 'sapling', 'flower', 'tulip', 'poppy', 'dandelion', 'orchid', 'allium',
         'bluet', 'daisy', 'cornflower', 'lily', 'rose', 'peony', 'lilac', 'sunflower', 'bush', 'vine',
         'torch', 'sign', 'fence', 'button', 'carpet', 'kelp', 'seagrass', 'coral', 'ladder', 'lantern',
         'campfire', 'rail', 'sugar_cane', 'bamboo', 'berry', 'pointed_dripstone', 'mushroom', 'banner',
         'head', 'skull', 'pane', 'bars', 'chain', 'door', 'trapdoor', 'pressure_plate', 'frogspawn',
         'propagule', 'roots', 'petals', 'dripleaf', 'spore', 'azalea', 'lichen', 'eyeblossom', 'leaf_litter',
         'cactus_flower', 'firefly', '_stem', 'hyphae')
PLANT_EXACT = {'short_grass', 'tall_grass', 'grass', 'fern', 'large_fern', 'snow', 'dead_bush', 'cobweb',
               'short_dry_grass', 'tall_dry_grass', 'bush', 'cactus', 'fire', 'soul_fire', 'light', 'wildflowers'}
FLUID = {'water', 'lava', 'bubble_column'}
def kind_of(n):
    """0 공기 1 식생·소품 2 유체 3 지반"""
    if n.endswith('air'): return 0
    if n in FLUID: return 2
    if n in PLANT_EXACT or any(k in n for k in PLANT): return 1
    return 3
def is_tree(n): return ('leaves' in n) or n.endswith('_log') or n.endswith('_wood') or n.endswith('_stem') or 'mushroom_block' in n
def is_trunk(n): return n.endswith('_log') or n.endswith('_wood') or n.endswith('_stem')
def is_art(n):
    if n in ('dirt_path', 'farmland', 'hay_block', 'campfire', 'lantern', 'ladder', 'glowstone', 'sea_lantern', 'bookshelf', 'chest', 'barrel', 'crafting_table', 'furnace', 'bell'): return True
    if n in ('smooth_basalt', 'moss_carpet', 'pale_moss_carpet'): return False
    return any(k in n for k in ('planks', 'slab', 'stairs', 'bricks', '_wall', 'polished', 'cut_', 'smooth_', 'chiseled', 'glass', 'wool', 'concrete', 'fence', 'door', 'tiles', 'pillar', 'stripped', 'copper', 'iron_', 'gold_block', 'lamp', 'banner', 'bed', 'carpet'))

def _region_cols(a):
    rx, rz, x0, z0, x1, z1 = a
    import b31_io as io
    p = REGION/f'r.{rx}.{rz}.mca'
    S = 512
    out = {k: np.full((S, S), NONE, np.int16) for k in ('ground', 'top', 'fluid')}
    ids = {k: np.full((S, S), -1, np.int32) for k in ('gname', 'above', 'topname')}
    fl = {k: np.zeros((S, S), bool) for k in ('lava', 'tree', 'trunk', 'art')}
    bio = np.full((S, S), -1, np.int32)
    if not p.exists(): return rx, rz, out, ids, fl, bio, [], []
    raw = p.read_bytes()
    kind = np.zeros(0, np.int8); tre = trk = art = lav = None
    yy = np.arange(384, dtype=np.int16)[:, None, None]
    zz, xx = np.mgrid[0:16, 0:16]
    for i in range(1024):
        cx = rx*32+(i % 32); cz = rz*32+(i//32)
        if cx*16+16 <= x0 or cx*16 >= x1 or cz*16+16 <= z0 or cz*16 >= z1: continue
        d = io.payload(raw, i)
        if d is None: continue
        _, root = io.parse(d)
        v = io.chunk_volume(root)
        n = len(io.REG.names)
        if n > len(kind):
            nm = io.REG.names
            kind = np.array([kind_of(x) for x in nm], np.int8); tre = np.array([is_tree(x) for x in nm]); trk = np.array([is_trunk(x) for x in nm])
            art = np.array([is_art(x) for x in nm]); lav = np.array([x == 'lava' for x in nm])
        k = kind[v]
        sol = k == 3
        g = np.where(sol.any(0), 383-np.argmax(sol[::-1], 0), -1).astype(np.int16)
        na = k != 0
        tp = np.where(na.any(0), 383-np.argmax(na[::-1], 0), -1).astype(np.int16)
        flu = (k == 2) & (yy > g[None])
        f = np.where(flu.any(0), 383-np.argmax(flu[::-1], 0), -1).astype(np.int16)
        gi = np.clip(g, 0, 383); gid = v[gi, zz, xx]; ab = v[np.clip(gi+1, 0, 383), zz, xx]; tpid = v[np.clip(tp, 0, 383), zz, xx]
        above = yy > g[None]
        tr = (tre[v] & above).any(0)
        tk = trk[ab] | trk[v[np.clip(gi+2, 0, 383), zz, xx]]
        lz, lx = (cz-rz*32)*16, (cx-rx*32)*16
        sl = (slice(lz, lz+16), slice(lx, lx+16))
        out['ground'][sl] = np.where(g >= 0, g-64, NONE); out['top'][sl] = np.where(tp >= 0, tp-64, NONE); out['fluid'][sl] = np.where(f >= 0, f-64, NONE)
        ids['gname'][sl] = np.where(g >= 0, gid, -1); ids['above'][sl] = ab; ids['topname'][sl] = tpid
        fl['lava'][sl] = (f >= 0) & lav[v[np.clip(f, 0, 383), zz, xx]]; fl['tree'][sl] = tr; fl['trunk'][sl] = tk; fl['art'][sl] = art[gid] | (art[v] & above).any(0)
        cb = io.chunk_biomes(root)
        sec = np.clip(gi//16, 0, 23); by = (gi % 16)//4
        bidx = by*16+(zz//4)*4+(xx//4)
        bio[sl] = cb[sec, bidx]
    return rx, rz, out, ids, fl, bio, list(io.REG.names), list(io.BIO.names)

def read_box(name, x0, z0, x1, z1, procs=8, force=False):
    """열 단위 판독. 캐시 Editing\\12-2\\판독_<name>.npz"""
    cp = ED/f'판독_{name}.npz'
    if cp.exists() and not force:
        Z = np.load(cp, allow_pickle=False)
        d = {k: Z[k] for k in Z.files}
        if tuple(d['box']) == (x0, z0, x1, z1): return d
    from multiprocessing import Pool
    H, W = z1-z0, x1-x0
    d = {k: np.full((H, W), NONE, np.int16) for k in ('ground', 'top', 'fluid')}
    d.update({k: np.full((H, W), -1, np.int32) for k in ('gname', 'above', 'topname', 'biome')})
    d.update({k: np.zeros((H, W), bool) for k in ('lava', 'tree', 'trunk', 'art')})
    names = {}; bnames = {}
    jobs = [(rx, rz, x0, z0, x1, z1) for rz in range(z0//512, (z1-1)//512+1) for rx in range(x0//512, (x1-1)//512+1)]
    with Pool(min(procs, len(jobs))) as pool:
        for rx, rz, out, ids, fl, bio, nm, bn in pool.imap_unordered(_region_cols, jobs):
            ax0, az0 = max(x0, rx*512), max(z0, rz*512); ax1, az1 = min(x1, rx*512+512), min(z1, rz*512+512)
            src = (slice(az0-rz*512, az1-rz*512), slice(ax0-rx*512, ax1-rx*512)); dst = (slice(az0-z0, az1-z0), slice(ax0-x0, ax1-x0))
            for k in out: d[k][dst] = out[k][src]
            for k in fl: d[k][dst] = fl[k][src]
            lut = np.array([names.setdefault(n, len(names)) for n in nm]+[-1], np.int32)
            for k in ids: d[k][dst] = lut[ids[k][src]]
            bl = np.array([bnames.setdefault(n.split(':')[-1], len(bnames)) for n in bn]+[-1], np.int32)
            d['biome'][dst] = bl[bio[src]]
    d['names'] = np.array(list(names)); d['biomes'] = np.array(list(bnames)); d['box'] = np.array([x0, z0, x1, z1])
    np.savez_compressed(cp, **d)
    return d

def _region_vol(a):
    rx, rz, x0, z0, x1, z1, y0, y1 = a
    import b31_io as io
    p = REGION/f'r.{rx}.{rz}.mca'; raw = p.read_bytes()
    ax0, az0 = max(x0, rx*512), max(z0, rz*512); ax1, az1 = min(x1, rx*512+512), min(z1, rz*512+512)
    V = np.zeros((y1-y0, az1-az0, ax1-ax0), np.int32)
    for i in range(1024):
        cx = rx*32+(i % 32); cz = rz*32+(i//32)
        if cx*16+16 <= ax0 or cx*16 >= ax1 or cz*16+16 <= az0 or cz*16 >= az1: continue
        d = io.payload(raw, i)
        if d is None: continue
        _, root = io.parse(d); v = io.chunk_volume(root)
        bx0, bz0 = max(ax0, cx*16), max(az0, cz*16); bx1, bz1 = min(ax1, cx*16+16), min(az1, cz*16+16)
        V[:, bz0-az0:bz1-az0, bx0-ax0:bx1-ax0] = v[y0+64:y1+64, bz0-cz*16:bz1-cz*16, bx0-cx*16:bx1-cx*16]
    return ax0, az0, V, list(io.REG.keys)

def read_volume(name, x0, z0, x1, z1, y0, y1, force=False):
    """3차원 판독 [y-y0, z-z0, x-x0] → 번호, keys(속성 포함 문자열 'minecraft:이름[속성]')"""
    cp = ED/f'판독3D_{name}.npz'
    if cp.exists() and not force:
        Z = np.load(cp)
        if tuple(Z['box']) == (x0, z0, x1, z1, y0, y1): return Z['V'], [str(s) for s in Z['keys']]
    from multiprocessing import Pool
    V = np.zeros((y1-y0, z1-z0, x1-x0), np.int32); keys = {}
    jobs = [(rx, rz, x0, z0, x1, z1, y0, y1) for rz in range(z0//512, (z1-1)//512+1) for rx in range(x0//512, (x1-1)//512+1)]
    with Pool(min(4, len(jobs))) as pool:
        for ax0, az0, v, ks in pool.imap_unordered(_region_vol, jobs):
            lut = np.array([keys.setdefault(k, len(keys)) for k in ks], np.int32)
            V[:, az0-z0:az0-z0+v.shape[1], ax0-x0:ax0-x0+v.shape[2]] = lut[v]
    kl = list(keys)
    np.savez_compressed(cp, V=V, keys=np.array(kl), box=np.array([x0, z0, x1, z1, y0, y1]))
    return V, kl

# ------------------------------------------------------------------ 색
COL = {'grass_block': (110, 160, 70), 'dirt': (134, 96, 67), 'coarse_dirt': (119, 85, 59), 'podzol': (106, 75, 40), 'rooted_dirt': (140, 100, 70), 'mud': (60, 56, 58),
 'moss_block': (90, 110, 45), 'sand': (219, 207, 160), 'red_sand': (190, 103, 33), 'gravel': (130, 126, 124), 'clay': (160, 166, 179), 'sandstone': (216, 203, 155),
 'stone': (125, 125, 125), 'andesite': (136, 136, 137), 'diorite': (188, 188, 188), 'granite': (149, 103, 85), 'tuff': (108, 109, 102),
 'deepslate': (80, 80, 82), 'calcite': (223, 224, 220), 'snow_block': (240, 245, 250), 'powder_snow': (245, 248, 252), 'ice': (145, 183, 253), 'packed_ice': (141, 180, 250),
 'blue_ice': (116, 167, 253), 'basalt': (80, 80, 86), 'smooth_basalt': (72, 72, 78), 'blackstone': (42, 36, 41), 'magma_block': (142, 63, 31), 'obsidian': (20, 18, 30),
 'terracotta': (152, 94, 67), 'pale_moss_block': (105, 112, 100), 'mycelium': (111, 99, 105), 'dirt_path': (148, 121, 65),
 'cobblestone': (120, 120, 120), 'mossy_cobblestone': (105, 120, 95), 'farmland': (110, 75, 45), 'snow': (240, 245, 250),
 'stone_stairs': (128, 128, 128), 'stone_slab': (128, 128, 128), 'cobblestone_stairs': (118, 118, 118), 'cobblestone_slab': (118, 118, 118), 'andesite_stairs': (138, 138, 139), 'andesite_slab': (138, 138, 139),
 'cobblestone_wall': (112, 112, 112), 'mossy_cobblestone_wall': (100, 114, 92), 'sulfur': (200, 190, 80), 'potent_sulfur': (215, 200, 60)}
GRASS = {'pale_garden': (119, 130, 114), 'dark_forest': (80, 122, 50), 'plains': (145, 189, 89), 'forest': (121, 192, 90), 'meadow': (131, 187, 109), 'snowy_plains': (128, 180, 151),
         'windswept_hills': (138, 182, 137), 'swamp': (106, 112, 57), 'taiga': (134, 183, 131), 'snowy_taiga': (128, 180, 151), 'frozen_peaks': (128, 180, 151), 'stony_peaks': (154, 190, 75),
         'grove': (128, 180, 151), 'snowy_slopes': (128, 180, 151), 'jagged_peaks': (128, 180, 151), 'old_growth_spruce_taiga': (134, 184, 127), 'old_growth_pine_taiga': (134, 184, 127)}
def color_of(n):
    c = COL.get(n)
    if c is None:
        if 'terracotta' in n: c = (150, 95, 70)
        elif 'planks' in n or 'log' in n or 'wood' in n: c = (150, 110, 60)
        elif 'leaves' in n: c = (52, 100, 38)
        elif 'brick' in n or 'stone' in n or 'andesite' in n: c = (130, 125, 120)
        elif n == 'water': c = (50, 90, 200)
        elif n == 'lava': c = (230, 100, 20)
        else: c = (170, 150, 170)
    return c
def surf_rgb(names, gname, above=None, biomes=None, biome=None, tintmul=0.80):
    """칸마다 지표 색(float32 H,W,3). 잔디는 바이옴 색, 위에 눈층이면 눈 색."""
    names = [str(s) for s in names]
    lut = np.array([color_of(n) for n in names]+[(0, 0, 0)], np.float32)
    g = np.where(gname < 0, len(names), gname)
    rgb = lut[g].copy()
    if biomes is not None and 'grass_block' in names:
        gi = names.index('grass_block')
        bl = np.array([GRASS.get(str(b), (118, 170, 80)) for b in biomes]+[(118, 170, 80)], np.float32)*tintmul
        m = gname == gi
        rgb[m] = bl[np.where(biome < 0, len(biomes), biome)][m]
    if above is not None and 'snow' in names:
        rgb[above == names.index('snow')] = (240, 245, 250)
    return rgb
def shade(h):
    h = h.astype(np.float32); gy, gx = np.gradient(h)
    s = (gx*0.5+gy*0.5+0.71)/np.sqrt(gx*gx+gy*gy+1)
    return np.clip(s, 0, 1)
def top_rgb(h, rgb, fluid=None, lava=None, tree=None):
    s = shade(h)[..., None]
    out = rgb*(0.45+0.8*s)
    if fluid is not None:
        w = fluid > h
        wc = np.where(lava[..., None], np.array([230, 100, 20], np.float32), np.array([50, 90, 200], np.float32)) if lava is not None else np.array([50, 90, 200], np.float32)
        out = np.where(w[..., None], wc, out)
    if tree is not None:
        out = np.where(tree[..., None], out*0.55+np.array([30, 70, 25], np.float32)*0.45, out)
    return np.clip(out, 0, 255).astype(np.uint8)

# ------------------------------------------------------------------ 글자·판
from PIL import Image, ImageDraw, ImageFont
def FN(s, bold=False): return ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf' if bold else 'C:/Windows/Fonts/malgun.ttf', s)
def label(im, text, size=18, pad=6, bg=(255, 255, 255), fg=(0, 0, 0)):
    """그림 위에 제목 띠를 붙여 새 그림으로"""
    lines = text.split(chr(10)); f = FN(size); hh = (size+6)*len(lines)+pad
    c = Image.new('RGB', (im.width, im.height+hh), bg); c.paste(im, (0, hh)); d = ImageDraw.Draw(c)
    for i, l in enumerate(lines): d.text((pad, 3+i*(size+6)), l, fill=fg, font=f)
    return c
def hstack(ims, gap=8, bg=(255, 255, 255)):
    H = max(i.height for i in ims); W = sum(i.width for i in ims)+gap*(len(ims)-1)
    c = Image.new('RGB', (W, H), bg); x = 0
    for i in ims: c.paste(i, (x, 0)); x += i.width+gap
    return c
def vstack(ims, gap=8, bg=(255, 255, 255)):
    W = max(i.width for i in ims); H = sum(i.height for i in ims)+gap*(len(ims)-1)
    c = Image.new('RGB', (W, H), bg); y = 0
    for i in ims: c.paste(i, (0, y)); y += i.height+gap
    return c
def ticks(im, x0, z0, scale, step=100):
    d = ImageDraw.Draw(im); f = FN(11); W, H = im.size
    for v in range(-(-x0//step)*step, x0+int(W/scale), step):
        X = (v-x0)*scale; d.line([(X, 0), (X, 5)], fill=(255, 255, 0)); d.text((X+2, 0), str(v), fill=(255, 255, 0), font=f, stroke_width=1, stroke_fill=(0, 0, 0))
    for v in range(-(-z0//step)*step, z0+int(H/scale), step):
        Z = (v-z0)*scale; d.line([(0, Z), (5, Z)], fill=(255, 255, 0)); d.text((2, Z+1), str(v), fill=(255, 255, 0), font=f, stroke_width=1, stroke_fill=(0, 0, 0))
    return im
def mark(im, x0, z0, scale, pts, color=(255, 30, 30)):
    """pts: [(x,z,글자,yaw 또는 None)] 시점 표시(화살표)"""
    d = ImageDraw.Draw(im)
    for x, z, t, yaw in pts:
        X, Z = (x-x0)*scale, (z-z0)*scale
        d.ellipse([X-5, Z-5, X+5, Z+5], outline=color, width=2)
        if yaw is not None:
            a = np.radians(yaw); d.line([(X, Z), (X-np.sin(a)*22, Z+np.cos(a)*22)], fill=color, width=3)
        d.text((X+7, Z-9), t, fill=color, font=FN(15, True), stroke_width=2, stroke_fill=(255, 255, 255))
    return im

# ------------------------------------------------------------------ 눈높이 광선 행진
def eye_render(h, rgb, x0, z0, cam, yaw, pitch=-6, W=720, H=400, fov=80, maxd=320, fluid=None, canopy=None, canopy_rgb=(46, 92, 36)):
    """h: 지면 블록 Y(윗면 = h+1). cam=(x,y,z) 눈 위치. yaw 0=남(+z) 90=서 180=북 270=동.
    canopy: (밑 Y, 꼭대기 Y) 배열 쌍 — 나무 수관을 뭉친 덩어리로(없으면 지면만)."""
    Hm, Wm = h.shape
    yr, pr = np.radians(yaw), np.radians(pitch)
    fwd = np.array([-np.sin(yr)*np.cos(pr), np.sin(pr), np.cos(yr)*np.cos(pr)])
    right = np.array([-np.cos(yr), 0, -np.sin(yr)]); up = np.cross(right, fwd)
    f = (W/2)/np.tan(np.radians(fov/2))
    u = (np.arange(W)-W/2+.5)/f; v = -(np.arange(H)-H/2+.5)/f
    D = fwd[None, None]+u[None, :, None]*right[None, None]+v[:, None, None]*up[None, None]
    D /= np.linalg.norm(D, axis=2, keepdims=True); D = D.reshape(-1, 3).astype(np.float32)
    n = len(D); col = np.zeros((n, 3), np.float32); done = np.zeros(n, bool)
    top = h.astype(np.float32)+1
    wet = None
    base = rgb.astype(np.float32).copy()
    if fluid is not None:
        wet = fluid > h; top = np.where(wet, fluid.astype(np.float32)+0.9, top); base[wet] = (50, 90, 200)
    sh = shade(np.where(wet, fluid, h) if wet is not None else h)
    rng = np.random.default_rng(7); jit = 1+0.05*(rng.random(h.shape).astype(np.float32)-0.5)*2
    cam = np.array(cam, np.float32); t = 0.6
    fogc = np.array([200, 214, 230], np.float32)
    while t < maxd and not done.all():
        idx = np.nonzero(~done)[0]
        P = cam[None]+D[idx]*t
        xi = np.floor(P[:, 0]).astype(np.int32)-x0; zi = np.floor(P[:, 2]).astype(np.int32)-z0
        ok = (xi >= 0) & (xi < Wm) & (zi >= 0) & (zi < Hm)
        xs, zs = xi[ok], zi[ok]; py = P[ok, 1]
        hit = np.zeros(len(idx), bool); hc = np.zeros((len(idx), 3), np.float32)
        tv = top[zs, xs]
        hg = py <= tv
        c = base[zs, xs]*(0.50+0.62*sh[zs, xs])[:, None]*jit[zs, xs][:, None]
        side = py < tv-0.35
        c = np.where(side[:, None], c*0.70, c)
        if t < 14:   # 블록 가장자리 선(가까운 곳만)
            fx = P[ok, 0]-np.floor(P[ok, 0]); fz = P[ok, 2]-np.floor(P[ok, 2])
            e = (np.minimum(np.minimum(fx, 1-fx), np.minimum(fz, 1-fz)) < 0.04) & ~side
            c = np.where(e[:, None], c*0.88, c)
        if canopy is not None:
            cb, ct = canopy
            hcn = (py <= ct[zs, xs]+1) & (py >= cb[zs, xs]) & ~hg
            cc = np.array(canopy_rgb, np.float32)[None]*(0.75+0.35*jit[zs, xs]*sh[zs, xs])[:, None]
            c = np.where(hcn[:, None], cc, c); hg = hg | hcn
        hit[ok] = hg; hc[ok] = c
        if hit.any():
            fog = min(1.0, t/maxd)**1.5*0.85
            col[idx[hit]] = hc[hit]*(1-fog)+fogc*fog; done[idx[hit]] = True
        t += 0.2 if t < 24 else (0.4 if t < 70 else (0.8 if t < 160 else 1.5))
    img = col.reshape(H, W, 3); m = ~done.reshape(H, W)
    sk = np.linspace(0, 1, H)[:, None, None]; skc = np.array([120, 170, 230])*(1-sk)+np.array([210, 225, 240])*sk
    img[m] = np.broadcast_to(skc, (H, W, 3))[m]
    return Image.fromarray(np.uint8(np.clip(img, 0, 255)))

# ------------------------------------------------------------------ 잡음
def fbm(shape, scale, seed, octaves=4):
    """부드러운 값 잡음 0..1"""
    from scipy import ndimage as nd
    rng = np.random.default_rng(seed); out = np.zeros(shape, np.float32); amp = 1; tot = 0
    for o in range(octaves):
        s = max(2.0, scale/(2**o)); gh, gw = int(shape[0]/s)+3, int(shape[1]/s)+3
        g = rng.random((gh, gw)).astype(np.float32)
        z = nd.zoom(g, (shape[0]/(gh-2)+0.01, shape[1]/(gw-2)+0.01), order=3)[:shape[0], :shape[1]]
        out += z*amp; tot += amp; amp *= 0.5
    out /= tot
    return (out-out.min())/(out.max()-out.min())

# ------------------------------------------------------------------ 인위 모양 검사
def straight_runs(mask, minlen=16):
    """mask 경계가 가로·세로로 곧게(같은 줄) minlen 이상 이어지는 구간 수와 최장 길이."""
    best = 0; cnt = 0
    for ax in (0, 1):
        m = mask if ax == 0 else mask.T
        e = m[1:, :] != m[:-1, :]
        for sgn in (True, False):
            ee = e & (m[1:, :] == sgn)
            pad = np.zeros((ee.shape[0], ee.shape[1]+2), np.int8); pad[:, 1:-1] = ee
            d = np.diff(pad, axis=1)
            rs, cs = np.nonzero(d == 1); re, ce = np.nonzero(d == -1)
            if len(cs):
                L = ce-cs; best = max(best, int(L.max())); cnt += int((L >= minlen).sum())
    return cnt, best
def speckles(mask, maxsize=3):
    """크기 maxsize 이하 덩어리 수(4방향 연결)"""
    from scipy import ndimage as nd
    lab, n = nd.label(mask)
    if n == 0: return 0
    sz = np.bincount(lab.ravel())[1:]
    return int((sz <= maxsize).sum())
def mirror_iou(mask):
    a = mask; b = mask[:, ::-1]; c = mask[::-1]
    f = lambda p, q: float((p & q).sum()/max(1, (p | q).sum()))
    return round(f(a, b), 3), round(f(a, c), 3)
def step2(h, land=None):
    """칸마다 4방향 이웃과 높이 차 2 이상이 있는가"""
    d = np.zeros(h.shape, bool)
    a = np.abs(np.diff(h.astype(np.float32), axis=0)) >= 1.5; b = np.abs(np.diff(h.astype(np.float32), axis=1)) >= 1.5
    if land is not None: a &= land[1:] & land[:-1]; b &= land[:, 1:] & land[:, :-1]
    d[1:] |= a; d[:-1] |= a; d[:, 1:] |= b; d[:, :-1] |= b
    return d

def pick_view(chg, G, ok, cx, cz, x0, z0, r=12, dist=(8, 70)):
    """(cx,cz) 둘레 r칸 안에서 가장 높은 설 자리와, 바뀐 칸이 가장 많이 보이는 방향(8방위)을 고른다."""
    zi, xi = cz-z0, cx-x0
    sub = np.where(ok[zi-r:zi+r+1, xi-r:xi+r+1], G[zi-r:zi+r+1, xi-r:xi+r+1], -999)
    a, b = np.unravel_index(np.argmax(sub), sub.shape); pz, px = zi-r+a, xi-r+b
    zz, xx = np.mgrid[0:G.shape[0], 0:G.shape[1]]
    dz, dx = zz-pz, xx-px; dd = np.hypot(dz, dx); best = (-1, 180)
    for yaw in range(0, 360, 45):
        a_ = np.radians(yaw); fx, fz = -np.sin(a_), np.cos(a_)
        cosv = (dx*fx+dz*fz)/np.maximum(dd, 1e-6)
        m = (dd >= dist[0]) & (dd <= dist[1]) & (cosv > 0.82)
        sc = float(chg[m].sum())
        if sc > best[0]: best = (sc, yaw)
    return int(px+x0), int(pz+z0), best[1]
DIRN = {0: '남', 45: '남서', 90: '서', 135: '북서', 180: '북', 225: '북동', 270: '동', 315: '남동'}
