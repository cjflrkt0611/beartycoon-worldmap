"""15-1 엘프 통나무 다리 시안: 정본 읽기(쓰기 없음) + 위에서 본 그림·45° 그림.
세계 블록 V[y+64, z-Z0, x-X0] 위에 시안 칸(over: {(x,y,z): 상태})을 얹어 그린다."""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b94_lib as L, b31_io as io  # noqa: E402

R = io.REG
F = ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', 15)
FB = ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf', 19)
FS = ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', 12)
SOFT = {'air', 'cave_air', 'void_air', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'dandelion', 'poppy', 'vine', 'glow_lichen',
        'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant', 'bush', 'firefly_bush', 'leaf_litter', 'short_dry_grass', 'tall_dry_grass',
        'wildflowers', 'pink_petals', 'brown_mushroom', 'red_mushroom', 'azure_bluet', 'oxeye_daisy', 'cornflower',
        'lily_of_the_valley', 'allium', 'blue_orchid', 'sugar_cane', 'sweet_berry_bush', 'dead_bush', 'cave_vines', 'cave_vines_plant'}
AIRS = {'air', 'cave_air', 'void_air'}

COL = {'grass_block': (96, 140, 62), 'dirt': (120, 86, 58), 'coarse_dirt': (112, 82, 58), 'rooted_dirt': (124, 92, 66),
       'dirt_path': (168, 140, 86), 'water': (52, 96, 196), 'stone': (125, 125, 125), 'andesite': (136, 136, 138),
       'tuff': (108, 109, 102), 'gravel': (132, 126, 120), 'clay': (150, 156, 170), 'sand': (214, 202, 150),
       'cobblestone': (118, 118, 118), 'mossy_cobblestone': (98, 118, 88), 'moss_block': (90, 120, 50), 'moss_carpet': (98, 130, 56),
       'stone_bricks': (132, 130, 128), 'mossy_stone_bricks': (104, 122, 96), 'cracked_stone_bricks': (120, 116, 112),
       'chiseled_stone_bricks': (145, 142, 138), 'smooth_stone': (160, 160, 160), 'mud': (90, 76, 66),
       'dark_oak_log': (60, 44, 26), 'stripped_dark_oak_log': (96, 70, 44), 'dark_oak_planks': (74, 50, 26),
       'dark_oak_stairs': (74, 50, 26), 'dark_oak_slab': (74, 50, 26), 'dark_oak_fence': (70, 48, 26),
       'spruce_log': (82, 58, 34), 'stripped_spruce_log': (122, 92, 54), 'spruce_planks': (114, 84, 48), 'spruce_slab': (114, 84, 48),
       'spruce_stairs': (114, 84, 48), 'spruce_fence': (104, 76, 44), 'lantern': (250, 196, 90), 'iron_chain': (60, 64, 72),
       'mossy_cobblestone_slab': (98, 118, 88), 'mossy_cobblestone_stairs': (98, 118, 88), 'podzol': (110, 80, 40)}


def color(nm):
    if nm in COL: return COL[nm]
    if 'leaves' in nm: return (52, 96, 48)
    if 'log' in nm or 'wood' in nm: return (80, 60, 36)
    if 'stone' in nm or 'cobble' in nm: return (124, 122, 120)
    if 'terracotta' in nm: return (150, 100, 76)
    if 'grass' in nm or 'moss' in nm: return (96, 140, 62)
    return (170, 150, 120)


def shape(key):
    nm = key.split('[')[0].replace('minecraft:', '')
    if nm.endswith('_slab'):
        return (0, .5) if 'type=bottom' in key else (.5, 1) if 'type=top' in key else (0, 1)
    if nm == 'moss_carpet': return (0, .1)
    if nm == 'lantern': return (.1, .6)
    if nm == 'dirt_path': return (0, .94)
    return (0, 1)


THIN = ('_fence', 'lantern', 'chain')


class Site:
    def __init__(self, x0, z0, x1, z1):
        self.V, (self.X0, self.Z0) = L.read_box(x0, z0, x1, z1)
        self.box = (x0, z0, x1, z1)
        self.over = {}

    def key(self, x, y, z):
        if (x, y, z) in self.over: return self.over[(x, y, z)]
        return R.keys[self.V[y+64, z-self.Z0, x-self.X0]]

    def world_key(self, x, y, z):
        return R.keys[self.V[y+64, z-self.Z0, x-self.X0]]

    def nm(self, x, y, z):
        return self.key(x, y, z).split('[')[0].replace('minecraft:', '')

    def top(self, x, z, ymax=200):
        for y in range(ymax, -60, -1):
            n = self.nm(x, y, z)
            if n not in SOFT and 'leaves' not in n: return y, n
        return None, None

    def set(self, x, y, z, st):
        if not st.startswith('minecraft:'): st = 'minecraft:'+st
        self.over[(x, y, z)] = st

    def plan(self):
        out = []
        for (x, y, z), st in sorted(self.over.items(), key=lambda t: (t[0][1], t[0][2], t[0][0])):
            pre = self.world_key(x, y, z)
            if pre != st: out.append(dict(x=x, y=y, z=z, 전=pre, 후=st))
        return out


def topview(S, rect, sc=14, road=None):
    x0, z0, x1, z1 = rect
    W, H = (x1-x0+1)*sc, (z1-z0+1)*sc
    im = Image.new('RGB', (W, H)); d = ImageDraw.Draw(im)
    tops = {}
    for z in range(z0, z1+1):
        for x in range(x0, x1+1):
            # 위에서 처음 보이는 블록(시안 칸 포함)
            y, n = None, None
            for yy in range(130, 40, -1):
                k = S.key(x, yy, z); nn = k.split('[')[0].replace('minecraft:', '')
                if nn in AIRS or (nn in SOFT and nn not in ('moss_carpet',)): continue
                y, n = yy, nn; break
            tops[(x, z)] = (y, n)
    ys = [v[0] for v in tops.values() if v[0] is not None]; ymid = np.median(ys)
    for (x, z), (y, n) in tops.items():
        c = np.array(color(n), float)
        if n != 'water': c = c*np.clip(1+(y-ymid)*0.05, .6, 1.4)
        if road is not None and road(x, z) and n != 'water': c = c*.75+np.array((230, 200, 90))*.25
        X, Z = (x-x0)*sc, (z-z0)*sc
        d.rectangle([X, Z, X+sc-1, Z+sc-1], fill=tuple(int(v) for v in np.clip(c, 0, 255)))
        if n and ('fence' in n): d.rectangle([X+sc//3, Z+sc//3, X+sc*2//3, Z+sc*2//3], fill=(60, 40, 20))
        if n == 'lantern': d.ellipse([X+3, Z+3, X+sc-4, Z+sc-4], fill=(255, 210, 90), outline=(60, 40, 20))
    newc = {(x, z) for (x, y, z) in S.over}
    for (x, z) in newc:
        if x0 <= x <= x1 and z0 <= z <= z1:
            X, Z = (x-x0)*sc, (z-z0)*sc
            d.rectangle([X, Z, X+sc-1, Z+sc-1], outline=(255, 235, 60))
    for x in range(x0, x1+1):
        if x % 5 == 0:
            d.line([((x-x0)*sc, 0), ((x-x0)*sc, 6)], fill='white')
            if x % 10 == 0: d.text(((x-x0)*sc+2, 0), str(x), fill='white', font=FS, stroke_width=2, stroke_fill='black')
    for z in range(z0, z1+1):
        if z % 5 == 0:
            d.line([(0, (z-z0)*sc), (6, (z-z0)*sc)], fill='white')
            if z % 10 == 0: d.text((2, (z-z0)*sc+1), str(z), fill='white', font=FS, stroke_width=2, stroke_fill='black')
    d.text((W-60, H-22), '↑북', fill='white', font=F, stroke_width=2, stroke_fill='black')
    return im


VIEWS = {  # 화면 +u, +v 방향(세계 dx,dz) = 보는 쪽에 드러나는 두 면
    'se': ((1, 0), (0, 1)), 'sw': ((0, 1), (-1, 0)), 'nw': ((-1, 0), (0, -1)), 'ne': ((0, -1), (1, 0))}
VNAME = {'se': '남동', 'sw': '남서', 'nw': '북서', 'ne': '북동'}


def iso(S, rect, ylo, yhi, a=16, view='se'):
    """45° 그림. view = 'se'·'sw'·'nw'·'ne'(그 쪽에서 본다)."""
    x0, z0, x1, z1 = rect
    (ux, uz), (vx, vz) = VIEWS[view]
    newset = set(S.over)
    def inside(xx, zz): return x0 <= xx <= x1 and z0 <= zz <= z1
    def open_(xx, yy, zz):
        if not inside(xx, zz) or yy > yhi: return True
        nn = S.nm(xx, yy, zz)
        return nn in AIRS or nn in SOFT or nn == 'water' or 'leaves' in nn or any(t in nn for t in THIN) or '_slab' in nn or '_stairs' in nn
    cells = []
    for z in range(z0, z1+1):
        for x in range(x0, x1+1):
            for y in range(ylo, yhi+1):
                k = S.key(x, y, z); n = k.split('[')[0].replace('minecraft:', '')
                if n in AIRS or (n in SOFT and n != 'moss_carpet') or 'leaves' in n: continue
                if n == 'water':
                    if not open_(x, y+1, z) or S.nm(x, y+1, z) == 'water': continue
                elif not (open_(x, y+1, z) or open_(x+ux, y, z+uz) or open_(x+vx, y, z+vz)):
                    continue
                u = (x-x0)*ux+(z-z0)*uz; v = (x-x0)*vx+(z-z0)*vz
                cells.append((u, v, x, y, z, k, n))
    us = [c[0] for c in cells]; vs = [c[1] for c in cells]
    umin, vmin = min(us), min(vs); W0, D0 = max(us)-umin+1, max(vs)-vmin+1
    w = int((W0+D0+2)*a); h = int(((W0+D0)/2+(yhi-ylo)+4)*a)
    im = Image.new('RGB', (w, h), (226, 232, 236)); d = ImageDraw.Draw(im)
    ox, oy = (D0+1)*a, (yhi-ylo+2)*a
    P = lambda u, y, v: (ox+(u-v)*a, oy+(u+v)*a/2-(y-ylo)*a)
    for u, v, x, y, z, k, n in sorted(cells, key=lambda c: (c[0]+c[1], c[3], c[0])):
        u -= umin; v -= vmin
        c = color(n); lo, hi = shape(k)
        ins = .35 if any(t in n for t in THIN) else 0
        if n == 'lantern': ins = .25
        u0, u1, v0, v1 = u+ins, u+1-ins, v+ins, v+1-ins
        yl, yh = y+lo, y+hi
        if n == 'water': yl, yh = y+.85, y+.85
        top = [P(u0, yh, v0), P(u1, yh, v0), P(u1, yh, v1), P(u0, yh, v1)]
        e = [P(u1, yl, v0), P(u1, yh, v0), P(u1, yh, v1), P(u1, yl, v1)]
        s = [P(u0, yl, v1), P(u1, yl, v1), P(u1, yh, v1), P(u0, yh, v1)]
        sh = lambda f: tuple(int(min(255, t*f)) for t in c)
        isnew = (x, y, z) in newset
        ol = (255, 225, 70) if isnew else sh(.6)
        if n != 'water':
            d.polygon(s, fill=sh(.7), outline=ol)
            d.polygon(e, fill=sh(.85), outline=ol)
        d.polygon(top, fill=sh(1.05), outline=ol if n != 'water' else sh(.9))
    return im


def sheet(S, rect, ylo, yhi, title, lines, path, road=None, view='se', sc=14, a=16, irect=None):
    T = topview(S, rect, sc, road)
    views = view if isinstance(view, (list, tuple)) else [view]
    Is = [iso(S, irect or rect, ylo, yhi, a, v) for v in views]
    hd = 34+22*len(lines)
    W = T.width+sum(I.width+10 for I in Is)+20; H = max([T.height]+[I.height for I in Is])+26+hd
    im = Image.new('RGB', (W, H), (245, 245, 245)); d = ImageDraw.Draw(im)
    d.text((10, 6), title, fill=(20, 20, 20), font=FB)
    for i, l in enumerate(lines): d.text((10, 34+22*i), l, fill=(40, 40, 40), font=F)
    d.text((10, hd), '위에서 본 그림(노란 테 = 시안 칸, 누런 칸 = 새 길)', fill=(60, 60, 60), font=FS)
    im.paste(T, (10, hd+18))
    xo = T.width+20
    for v, I in zip(views, Is):
        d.text((xo, hd), f'45° 그림({VNAME[v]}쪽에서 봄, 노란 테 = 시안 칸)', fill=(60, 60, 60), font=FS)
        im.paste(I, (xo, hd+18)); xo += I.width+10
    im.save(path)
    return path
