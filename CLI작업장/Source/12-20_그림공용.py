# -*- coding: utf-8 -*-
"""12-20 그림 공용(읽기만): 판독 부피 불러오기, 블록 색, 눈높이 광선 렌더(블록빛·하늘빛 음영, 물 반투명), 옆 단면(투시) 그림, 시안 편집(메모리에서만).
세계 파일에는 쓰지 않는다."""
import sys, json, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import importlib.util
sp = importlib.util.spec_from_file_location('w', str(Path(__file__).resolve().parent/'12-20_걷기.py')); W = importlib.util.module_from_spec(sp); sp.loader.exec_module(W)
ED = W.ED; OUT = ED.parent.parent/'Preview'/'12-20'; OUT.mkdir(parents=True, exist_ok=True)
def FN(s, bold=False): return ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf' if bold else 'C:/Windows/Fonts/malgun.ttf', s)

COL = {'stone': (122, 122, 122), 'andesite': (136, 136, 137), 'tuff': (108, 109, 102), 'diorite': (180, 180, 180), 'granite': (149, 103, 85), 'deepslate': (80, 80, 82),
       'calcite': (215, 216, 212), 'cobblestone': (115, 115, 115), 'mossy_cobblestone': (100, 118, 88), 'moss_block': (88, 112, 44), 'moss_carpet': (95, 120, 48),
       'dirt': (134, 96, 67), 'coarse_dirt': (119, 85, 59), 'grass_block': (105, 150, 66), 'gravel': (128, 124, 122), 'clay': (158, 164, 176), 'dripstone_block': (134, 107, 92),
       'pointed_dripstone': (150, 120, 100), 'water': (45, 85, 200), 'bubble_column': (90, 170, 235), 'ladder': (190, 140, 70), 'vine': (55, 120, 40), 'cave_vines': (60, 110, 40),
       'cave_vines_plant': (60, 110, 40), 'glow_lichen': (120, 160, 130), 'sea_lantern': (200, 230, 225), 'shroomlight': (240, 150, 70), 'glowstone': (240, 210, 140),
       'soul_sand': (85, 65, 50), 'amethyst_block': (140, 100, 190), 'amethyst_cluster': (170, 130, 220), 'budding_amethyst': (130, 90, 180), 'obsidian': (25, 20, 35),
       'blackstone': (45, 40, 45), 'basalt': (80, 80, 86), 'smooth_basalt': (70, 70, 76), 'crying_obsidian': (60, 30, 90), 'magma_block': (140, 60, 30), 'iron_door': (200, 200, 200),
       'oak_leaves': (55, 100, 40), 'spruce_leaves': (45, 80, 45), 'oak_log': (110, 85, 50), 'spruce_log': (70, 50, 30), 'short_grass': (95, 145, 60), 'tall_grass': (95, 145, 60)}
def color_of(b):
    c = COL.get(b)
    if c: return c
    for k, v in (('stairs', None), ('slab', None)):
        if b.endswith('_'+k):
            return color_of(b[:-len(k)-1].replace('_brick', '').replace('cobblestone', 'cobblestone') if b[:-len(k)-1] in COL else 'stone')
    if 'leaves' in b: return (55, 100, 40)
    if 'log' in b or 'wood' in b or 'planks' in b: return (140, 105, 60)
    if 'moss' in b: return (90, 115, 45)
    if 'amethyst' in b: return (160, 120, 210)
    if 'copper' in b: return (180, 110, 80)
    return (150, 140, 150)

def load(name):
    Z = np.load(ED/f'판독_{name}.npz'); L = np.load(ED/f'{name}_빛.npz')
    return dict(V=Z['V'].copy(), keys=[str(k) for k in Z['keys']], box=[int(v) for v in Z['box']], BL=L['BL'], SK=L['SK'])

def tabs(keys):
    T = W.tables(keys); b = T['b']
    occ = ~T['nocol'] | np.array([x in ('ladder', 'vine', 'cave_vines', 'cave_vines_plant') for x in b])
    wat = np.array([x in ('water', 'bubble_column') for x in b])
    thin = np.array([x in ('ladder', 'vine', 'cave_vines', 'cave_vines_plant', 'glow_lichen', 'short_grass', 'tall_grass') for x in b])
    col = np.array([color_of(x) for x in b], np.float32)
    slab = T['slab']
    return occ, wat, thin, col, slab

def render(D, cam, yaw, pitch, W_=900, H_=500, fov=78, maxd=260, marks=()):
    V, keys, box, BL, SK = D['V'], D['keys'], D['box'], D['BL'], D['SK']
    x0, z0, x1, z1, y0, y1 = box; NY, NZ, NX = V.shape
    occ_t, wat_t, thin_t, col_t, slab_t = tabs(keys)
    OCC = occ_t[V]; WAT = wat_t[V]; THN = thin_t[V]; SLB = slab_t[V]
    LIT = np.maximum(BL.astype(np.float32), SK.astype(np.float32)*0.95)
    yr, pr = math.radians(yaw), math.radians(pitch)
    fwd = np.array([-math.sin(yr)*math.cos(pr), math.sin(pr), math.cos(yr)*math.cos(pr)])
    right = np.array([-math.cos(yr), 0, -math.sin(yr)]); up = np.cross(right, fwd)
    f = (W_/2)/math.tan(math.radians(fov/2))
    u = (np.arange(W_)-W_/2+.5)/f; v = -(np.arange(H_)-H_/2+.5)/f
    Dd = fwd[None, None]+u[None, :, None]*right[None, None]+v[:, None, None]*up[None, None]
    Dd /= np.linalg.norm(Dd, axis=2, keepdims=True); Dd = Dd.reshape(-1, 3).astype(np.float32)
    n = len(Dd); col = np.zeros((n, 3), np.float32); done = np.zeros(n, bool); wacc = np.zeros(n, np.float32)
    lastlit = np.full(n, 8.0, np.float32); last = np.full((n, 3), -9999, np.int32)
    cam = np.array([cam[0]-x0, cam[1]-y0, cam[2]-z0], np.float32); t = 0.15
    while t < maxd and not done.all():
        idx = np.nonzero(~done)[0]; P = cam[None]+Dd[idx]*t
        ix = np.floor(P[:, 0]).astype(np.int32); iy = np.floor(P[:, 1]).astype(np.int32); iz = np.floor(P[:, 2]).astype(np.int32)
        inb = (ix >= 0) & (ix < NX) & (iz >= 0) & (iz < NZ) & (iy >= 0) & (iy < NY)
        outb = ~inb
        if outb.any():
            ii = idx[outb]; sky = np.array([150, 185, 230], np.float32)
            col[ii] = col[ii]*0+sky*(1-np.minimum(wacc[ii], 0.8)[:, None])+np.array([45, 85, 200])*np.minimum(wacc[ii], 0.8)[:, None]; done[ii] = True
        if inb.any():
            ii = idx[inb]; a, b, c = iy[inb], iz[inb], ix[inb]
            vv = V[a, b, c]; o = OCC[a, b, c]; w = WAT[a, b, c]
            newcell = (last[ii, 0] != c) | (last[ii, 1] != a) | (last[ii, 2] != b)
            wacc[ii] += np.where(w & newcell, 0.22, 0)
            air = ~o & ~w
            lastlit[ii] = np.where(air | w, LIT[a, b, c], lastlit[ii])
            fy = P[inb, 1]-iy[inb]
            hit = o & ~(THN[a, b, c] & (t < 1.2)) & ~(SLB[a, b, c] & (fy >= 0.5))
            if hit.any():
                jj = ii[hit]; cc = col_t[vv[hit]]
                lc = last[jj]
                dy = (lc[:, 1] != a[hit]) & (lc[:, 0] == c[hit]) & (lc[:, 2] == b[hit])
                dx = lc[:, 0] != c[hit]
                face = np.where(dy, np.where(Dd[jj, 1] < 0, 1.0, 0.6), np.where(dx, 0.82, 0.7)).astype(np.float32)
                lt = 0.22+0.78*(np.clip(lastlit[jj], 0, 15)/15)**0.8
                fog = np.minimum(1.0, t/maxd)**1.5*0.6
                base = cc*face[:, None]*lt[:, None]
                wa = np.minimum(wacc[jj], 0.85)[:, None]
                base = base*(1-wa)+np.array([45, 85, 200], np.float32)*wa*lt[:, None]
                col[jj] = base*(1-fog)+np.array([20, 22, 28], np.float32)*fog; done[jj] = True
            last[ii] = np.c_[c, a, b]
        t += 0.05 if t < 5 else (0.12 if t < 25 else (0.25 if t < 80 else 0.5))
    img = col.reshape(H_, W_, 3)
    im = Image.fromarray(np.uint8(np.clip(img, 0, 255)))
    return im

def look(cam, tgt):
    dx, dy, dz = tgt[0]-cam[0], tgt[1]-cam[1], tgt[2]-cam[2]
    yaw = math.degrees(math.atan2(-dx, dz)); pitch = math.degrees(math.atan2(dy, math.hypot(dx, dz)))
    return yaw, pitch

def label(im, text, size=16, pad=5):
    w, h = im.size; out = Image.new('RGB', (w, h+size+2*pad), 'white'); out.paste(im, (0, size+2*pad))
    ImageDraw.Draw(out).text((pad, pad-1), text, fill=(0, 0, 0), font=FN(size)); return out
def hstack(ims, gap=8):
    w = sum(i.width for i in ims)+gap*(len(ims)-1); h = max(i.height for i in ims); out = Image.new('RGB', (w, h), 'white'); x = 0
    for i in ims: out.paste(i, (x, 0)); x += i.width+gap
    return out
def vstack(ims, gap=8):
    w = max(i.width for i in ims); h = sum(i.height for i in ims)+gap*(len(ims)-1); out = Image.new('RGB', (w, h), 'white'); y = 0
    for i in ims: out.paste(i, (0, y)); y += i.height+gap
    return out

# ---------------- 시안 편집(메모리) ----------------
def key_id(D, k):
    if k not in D['keys']: D['keys'].append(k)
    return D['keys'].index(k)

def fbm2(x, z, seed, sc):
    rng = np.random.default_rng(seed); g = rng.random((64, 64)).astype(np.float32)
    def s(xx, zz, f):
        X = xx/f; Z = zz/f; i0 = np.floor(X).astype(int); j0 = np.floor(Z).astype(int); fx = X-i0; fz = Z-j0
        fx = fx*fx*(3-2*fx); fz = fz*fz*(3-2*fz)
        a = g[i0 % 64, j0 % 64]; b = g[(i0+1) % 64, j0 % 64]; c = g[i0 % 64, (j0+1) % 64]; d = g[(i0+1) % 64, (j0+1) % 64]
        return (a*(1-fx)+b*fx)*(1-fz)+(c*(1-fx)+d*fx)*fz
    return 0.6*s(x, z, sc)+0.4*s(x+31.7, z-17.3, sc/2.3)
