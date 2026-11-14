"""04-1B 그림 도구: 실제 블록 볼륨을 광선 진행으로 그린다(플레이어 눈높이·옆·위). 색은 블록 이름 근사."""
import math
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
from b41_lib import REG, props

COL = {'stone': (125, 125, 125), 'andesite': (136, 136, 138), 'tuff': (108, 109, 102), 'cobblestone': (115, 115, 115), 'mossy_cobblestone': (95, 118, 88),
       'gravel': (130, 124, 122), 'dirt': (134, 96, 67), 'coarse_dirt': (119, 85, 59), 'grass_block': (95, 145, 60), 'podzol': (91, 63, 24),
       'moss_block': (89, 109, 45), 'moss_carpet': (89, 109, 45), 'calcite': (223, 224, 220), 'blackstone': (42, 36, 41), 'smooth_basalt': (72, 72, 78),
       'basalt': (80, 81, 86), 'soul_sand': (81, 62, 50), 'shroomlight': (240, 146, 70), 'sea_lantern': (172, 199, 190), 'amethyst_block': (133, 97, 191),
       'amethyst_cluster': (164, 126, 220), 'large_amethyst_bud': (164, 126, 220), 'spruce_planks': (114, 84, 48), 'spruce_slab': (114, 84, 48),
       'spruce_fence': (100, 74, 42), 'spruce_stairs': (114, 84, 48), 'spruce_log': (58, 37, 16), 'clay': (160, 166, 179), 'dripstone_block': (134, 107, 92),
       'pointed_dripstone': (134, 107, 92), 'cobbled_deepslate': (77, 77, 80), 'deepslate': (80, 80, 82), 'water': (50, 95, 200), 'bubble_column': (120, 170, 235),
       'glow_lichen': (112, 132, 120), 'vine': (60, 110, 30), 'ladder': (150, 115, 60), 'cave_vines': (95, 115, 40), 'cave_vines_plant': (95, 115, 40),
       'oak_leaves': (60, 110, 40), 'spruce_leaves': (50, 80, 50), 'birch_leaves': (90, 130, 60), 'oak_log': (100, 80, 50), 'birch_log': (200, 200, 190),
       'sand': (219, 207, 163), 'sandstone': (216, 203, 155), 'red_sand': (190, 102, 33), 'snow_block': (240, 245, 245), 'snow': (240, 245, 245),
       'iron_door': (200, 200, 200), 'stone_button': (125, 125, 125), 'mossy_cobblestone_slab': (95, 118, 88), 'cobblestone_slab': (115, 115, 115),
       'stone_slab': (160, 160, 160), 'andesite_slab': (136, 136, 138), 'tuff_slab': (108, 109, 102), 'dirt_path': (148, 122, 65), 'terracotta': (152, 94, 67),
       'short_grass': (95, 145, 60), 'tall_grass': (95, 145, 60), 'fern': (80, 130, 60), 'ochre_froglight': (250, 240, 170), 'crying_obsidian': (40, 10, 80),
       'magma_block': (140, 60, 20), 'obsidian': (20, 18, 30), 'glowstone': (250, 210, 140), 'packed_ice': (140, 180, 250), 'ice': (145, 183, 253),
       'stone_bricks': (122, 121, 122), 'mossy_stone_bricks': (115, 121, 105), 'cracked_stone_bricks': (118, 117, 118), 'cobblestone_wall': (115, 115, 115)}
_T = {}
def tables():
    n = len(REG.names)
    if _T.get('n') == n: return _T
    P = props()
    col = np.array([COL.get(a, (150, 120, 150) if not P['air'][i] else (0, 0, 0)) for i, a in enumerate(REG.names)], np.float32)
    kind = np.zeros(n, np.int8)   # 0 공기 1 고체 2 물 3 얇은(반투명 식물·사다리·덩굴·이끼) 4 발광
    for i, a in enumerate(REG.names):
        if P['air'][i]: kind[i] = 0
        elif a in ('water', 'bubble_column'): kind[i] = 2
        elif P['emit'][i] >= 10 and P['full'][i]: kind[i] = 4
        elif a in ('glow_lichen', 'vine', 'ladder', 'short_grass', 'tall_grass', 'fern', 'cave_vines', 'cave_vines_plant', 'moss_carpet', 'snow') or 'leaves' in a or \
                a.endswith('_fence') or a.endswith('_button') or a.endswith('_bud') or a.endswith('_cluster') or a == 'pointed_dripstone':
            kind[i] = 3
        else: kind[i] = 1
    _T.update(n=n, col=col, kind=kind)
    return _T

def render(V, origin, cam, look, W=720, H=420, fov=75, maxd=220, step=0.35, light=None, sun=True, fog=(190, 205, 225), mark=None):
    """V[y,z,x], origin=(x0,y0,z0). light: 블록 빛 볼륨(0..15) — 있으면 동굴 조명으로 씀(하늘 열린 곳은 밝게)."""
    T = tables(); col = T['col']; kind = T['kind'][V]
    x0, y0, z0 = origin
    ny, nz, nx = V.shape
    cx, cy, cz = cam
    f = np.array(look, float)-np.array(cam, float); f /= np.linalg.norm(f)
    r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r); u = np.cross(r, f)
    fl = (W/2)/math.tan(math.radians(fov/2))
    uu = (np.arange(W)-W/2)[None, :]/fl; vv = (H/2-np.arange(H))[:, None]/fl
    d = f[None, None]+uu[..., None]*r[None, None]+vv[..., None]*u[None, None]
    d /= np.linalg.norm(d, axis=2, keepdims=True)
    out = np.zeros((H, W, 3), np.float32); alive = np.ones((H, W), bool); tr = np.ones((H, W), np.float32)
    if light is not None:
        P = props()
        opq = kind == 1
        sky = np.flip(np.cumprod(np.flip(~opq, 0), 0), 0).astype(bool)
        br = np.maximum(light/15.0, sky*0.9)
        br = np.clip(0.30+0.85*br, 0, 1.15)
    prevf = np.zeros((H, W), np.int8)
    t = 0.2
    pprev = np.floor(np.array(cam)).astype(int)[None, None, :].repeat(H, 0).repeat(W, 1)
    while t < maxd and alive.any():
        p = np.array(cam)[None, None]+d*t
        pi = np.floor(p).astype(int)
        ix, iy, iz = pi[..., 0]-x0, pi[..., 1]-y0, pi[..., 2]-z0
        ins = (ix >= 0) & (ix < nx) & (iy >= 0) & (iy < ny) & (iz >= 0) & (iz < nz)
        ixc, iyc, izc = np.clip(ix, 0, nx-1), np.clip(iy, 0, ny-1), np.clip(iz, 0, nz-1)
        k = np.where(ins, kind[iyc, izc, ixc], 0)
        s = np.where(ins, V[iyc, izc, ixc], 0)
        dif = pi-pprev; face = np.argmax(np.abs(dif), axis=2)
        fsh = np.choose(face, [0.80, 1.0, 0.66]) if sun else np.choose(face, [0.85, 0.95, 0.75])
        if light is not None:
            # 면 앞(직전 칸)의 빛을 쓴다
            pp = pprev; jx, jy, jz = np.clip(pp[..., 0]-x0, 0, nx-1), np.clip(pp[..., 1]-y0, 0, ny-1), np.clip(pp[..., 2]-z0, 0, nz-1)
            b = br[jy, jz, jx]
        else:
            b = np.ones((H, W), np.float32)
        fogk = min(1.0, (t/maxd)**1.3)
        hit = alive & ((k == 1) | (k == 4))
        if hit.any():
            c = col[s]
            nzs = (((pi[..., 0]*73856093) ^ (pi[..., 1]*19349663) ^ (pi[..., 2]*83492791)) % 9)/40.0
            c = c*(0.9+nzs)[..., None]
            lit = np.where(k == 4, 1.25, b*fsh)
            c = c*lit[..., None]
            c = c*(1-fogk*0.8)+np.array(fog)*fogk*0.8*(0.35 if light is not None else 1)
            out[hit] += (tr[..., None]*c)[hit]; alive &= ~hit
        thin = alive & (k == 3)
        if thin.any():
            c = col[s]*np.clip(b, 0.3, 1.2)[..., None]
            if light is not None:
                em = props()['emit'][s] > 0
                c = np.where(em[..., None], col[s]*0.9+25, c)
            a = 0.45
            out[thin] += (tr[..., None]*c*a)[thin]; tr[thin] *= (1-a)
            alive &= ~(thin & (tr < 0.08))
        wm = alive & (k == 2)
        if wm.any():
            c = col[s]*np.clip(b, 0.35, 1.25)[..., None]
            a = 0.22
            out[wm] += (tr[..., None]*c*a)[wm]; tr[wm] *= (1-a)
            alive &= ~(wm & (tr < 0.08))
        pprev = pi
        t += step if t < 60 else step*2
    skyb = np.array([160, 195, 235], np.float32)
    if light is None:
        skyc = np.broadcast_to(skyb, out.shape)
    else:   # 동굴 그림: 위로 빠져나간 광선(구멍·균열 하늘)만 밝게, 나머지는 어둠
        up = (d[..., 1] > 0.15)[..., None]
        skyc = np.where(up, skyb*1.1, np.array([12, 13, 18], np.float32))
    out[alive] += (tr[..., None]*skyc)[alive]
    img = np.clip(out, 0, 255)
    if light is not None:
        glow = nd.gaussian_filter(np.clip(img-185, 0, None), sigma=(5, 5, 0)); img = np.clip(img+glow*0.6, 0, 255)
    return Image.fromarray(img.astype(np.uint8))

def F(sz=16):
    for p in ('C:/Windows/Fonts/malgun.ttf', 'C:/Windows/Fonts/malgunbd.ttf'):
        try: return ImageFont.truetype(p, sz)
        except Exception: pass
    return ImageFont.load_default()

def label(img, text, sub=None, size=17):
    im = img.copy(); dr = ImageDraw.Draw(im)
    w = dr.textlength(text, font=F(size))+12
    dr.rectangle([0, 0, w, size+10], fill=(0, 0, 0))
    dr.text((6, 3), text, fill=(255, 255, 255), font=F(size))
    if sub:
        w2 = dr.textlength(sub, font=F(13))+10
        dr.rectangle([0, im.height-22, w2, im.height], fill=(0, 0, 0)); dr.text((5, im.height-20), sub, fill=(230, 230, 230), font=F(13))
    return im

def grid(ims, ncol, gap=6, bg=(25, 25, 25)):
    w = max(i.width for i in ims); h = max(i.height for i in ims)
    nrow = (len(ims)+ncol-1)//ncol
    out = Image.new('RGB', (ncol*w+(ncol-1)*gap, nrow*h+(nrow-1)*gap), bg)
    for i, im in enumerate(ims): out.paste(im, ((i % ncol)*(w+gap), (i//ncol)*(h+gap)))
    return out

def topview(V, origin, scale=2, light=None):
    """위에서 본 그림(맨 위 보이는 칸 색 + 높이 음영)"""
    T = tables(); kind = T['kind'][V]; col = T['col']
    vis = kind > 0
    top = V.shape[0]-1-np.argmax(vis[::-1], axis=0)
    any_ = vis.any(0)
    zz, xx = np.indices(top.shape)
    c = col[V[top, zz, xx]]
    h = top.astype(float)
    gx = np.gradient(h, axis=1); gz = np.gradient(h, axis=0)
    sh = np.clip(1.0-0.08*gx+0.08*gz, 0.45, 1.3)
    c = c*sh[..., None]
    c[~any_] = 0
    im = Image.fromarray(np.clip(c, 0, 255).astype(np.uint8))
    return im.resize((im.width*scale, im.height*scale), Image.NEAREST)
