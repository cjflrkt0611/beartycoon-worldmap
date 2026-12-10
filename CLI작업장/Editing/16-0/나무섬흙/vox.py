"""16-0 나무섬흙 공용: 블록 상자를 점으로 뿌려 그리는 간단한 눈높이 그림(원근, 깊이 버퍼). 밤 모드는 발광석에서 택시 거리로 빛 15→0.
surface(V, origin) → 겉 블록 점(x,y,z,번호), render(...) → PIL 그림"""
import numpy as np
from PIL import Image
import b31_io as io
from scipy.spatial import cKDTree

BASE = {
    'grass_block': (0.36, 0.60, 0.25), 'dirt': (0.52, 0.37, 0.25), 'coarse_dirt': (0.47, 0.34, 0.24), 'rooted_dirt': (0.55, 0.40, 0.30), 'podzol': (0.40, 0.28, 0.14),
    'dirt_path': (0.58, 0.48, 0.28), 'stone': (0.50, 0.50, 0.50), 'andesite': (0.55, 0.55, 0.55), 'cobblestone': (0.45, 0.45, 0.45), 'mossy_cobblestone': (0.40, 0.48, 0.36),
    'gravel': (0.58, 0.55, 0.53), 'sand': (0.86, 0.81, 0.60), 'water': (0.20, 0.38, 0.78), 'tuff': (0.42, 0.42, 0.38), 'deepslate': (0.30, 0.30, 0.32),
    'terracotta': (0.60, 0.37, 0.27), 'red_terracotta': (0.56, 0.24, 0.18), 'orange_terracotta': (0.62, 0.33, 0.15), 'brown_terracotta': (0.30, 0.20, 0.14), 'white_terracotta': (0.82, 0.70, 0.63), 'light_gray_terracotta': (0.53, 0.42, 0.38), 'yellow_terracotta': (0.73, 0.52, 0.21),
    'red_sand': (0.74, 0.40, 0.14), 'moss_block': (0.35, 0.47, 0.20), 'snow': (0.95, 0.96, 0.98), 'snow_block': (0.95, 0.96, 0.98),
    'dark_oak_wood': (0.25, 0.19, 0.12), 'dark_oak_log': (0.25, 0.19, 0.12), 'oak_wood': (0.43, 0.34, 0.20), 'oak_log': (0.43, 0.34, 0.20),
    'cherry_log': (0.24, 0.13, 0.15), 'cherry_wood': (0.24, 0.13, 0.15), 'cherry_leaves': (0.93, 0.66, 0.78), 'pink_petals': (0.95, 0.70, 0.80),
    'dark_oak_leaves': (0.18, 0.36, 0.12), 'oak_leaves': (0.28, 0.50, 0.18), 'spruce_leaves': (0.20, 0.33, 0.22), 'azalea_leaves': (0.33, 0.50, 0.20),
    'glowstone': (1.0, 0.86, 0.45), 'short_grass': (0.40, 0.65, 0.28), 'tall_grass': (0.40, 0.65, 0.28), 'fern': (0.35, 0.58, 0.25),
    'calcite': (0.90, 0.90, 0.88), 'diorite': (0.80, 0.80, 0.80), 'granite': (0.62, 0.45, 0.38), 'basalt': (0.30, 0.30, 0.32), 'blackstone': (0.20, 0.18, 0.20),
    'smooth_basalt': (0.28, 0.28, 0.30), 'clay': (0.62, 0.64, 0.70), 'mud': (0.24, 0.22, 0.22), 'packed_mud': (0.55, 0.42, 0.30),
}
GLASS = {'cyan': (0.15, 0.75, 0.80), 'lime': (0.55, 0.90, 0.25), 'light_blue': (0.45, 0.70, 0.95), 'green': (0.30, 0.65, 0.20), 'magenta': (0.85, 0.35, 0.85),
         'yellow': (0.95, 0.90, 0.30), 'pink': (0.95, 0.60, 0.75), 'purple': (0.55, 0.30, 0.80), 'blue': (0.25, 0.35, 0.85), 'red': (0.80, 0.25, 0.25),
         'light_gray': (0.70, 0.70, 0.70), 'black': (0.10, 0.10, 0.12), 'white': (0.95, 0.95, 0.95), 'orange': (0.95, 0.55, 0.20)}
TRANSP = ('air', 'cave_air', 'void_air', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'vine', 'pink_petals', 'leaf_litter', 'wildflowers', 'bush', 'firefly_bush')

def color_of(n):
    if n in BASE: return BASE[n]
    if n.endswith('stained_glass'): return GLASS.get(n[:-14], (0.7, 0.7, 0.9))
    if n.endswith('_leaves'): return (0.28, 0.50, 0.18)
    if n.endswith('_log') or n.endswith('_wood'): return (0.40, 0.30, 0.20)
    if 'terracotta' in n: return (0.58, 0.38, 0.30)
    if 'planks' in n or 'stairs' in n or 'slab' in n or 'fence' in n: return (0.50, 0.38, 0.24)
    if 'brick' in n or 'stone' in n: return (0.52, 0.52, 0.52)
    return (0.6, 0.6, 0.6)

def tables():
    n = len(io.REG.names)
    col = np.array([color_of(io.REG.names[i]) for i in range(n)], float)
    tr = np.array([io.REG.names[i] in TRANSP for i in range(n)])
    return col, tr

def surface(V, origin, y_lo=-64, y_hi=319):
    """겉 블록(옆 6칸 중 하나라도 투명) 점 목록. 반환 (xs, ys, zs, ids, top) — top: 위가 투명"""
    col, tr = tables()
    T = tr[V]; S = ~T
    nb = np.zeros_like(S)
    nb[1:] |= T[:-1]; nb[:-1] |= T[1:]
    nb[:, 1:] |= T[:, :-1]; nb[:, :-1] |= T[:, 1:]
    nb[:, :, 1:] |= T[:, :, :-1]; nb[:, :, :-1] |= T[:, :, 1:]
    m = S & nb
    m[:max(y_lo+64, 0)] = False; m[min(y_hi+65, 384):] = False
    yy, zz, xx = np.nonzero(m)
    top = np.zeros(len(yy), bool); ok = yy+1 < V.shape[0]; top[ok] = T[yy[ok]+1, zz[ok], xx[ok]]
    return xx+origin[0], yy-64, zz+origin[1], V[yy, zz, xx], top

def render(P, cam, yaw, pitch=0.0, fov=70, W=900, H=560, night=False, glow=None, sky=None, far=900, emissive=None):
    """P = surface(...) 결과. cam=(x,y,z), yaw: 0=동(+x), 90=남(+z). pitch: 위로 +도. glow: 발광석 좌표 (N,3)"""
    xs, ys, zs, ids, top = P
    col, tr = tables()
    C = col[ids].copy()
    # 면 음영: 위가 열린 칸 밝게
    C *= np.where(top, 1.0, 0.78)[:, None]
    names = io.REG.names
    isglow = np.array([names[i] == 'glowstone' for i in range(len(names))])[ids]
    isglass = np.array([names[i].endswith('stained_glass') for i in range(len(names))])[ids]
    if night:
        lv = np.zeros(len(xs))
        if glow is not None and len(glow):
            kd = cKDTree(np.asarray(glow, float)); d, _ = kd.query(np.c_[xs, ys, zs], k=1, p=1, distance_upper_bound=16)
            lv = np.clip(15-d, 0, 15); lv[~np.isfinite(d)] = 0
        b = 0.10+0.90*(lv/15)**1.6
        C = C*b[:, None]+np.array([0.10, 0.07, 0.0])*(lv/15)[:, None]
        C[isglow] = (1.0, 0.92, 0.55)
        C[isglass] = np.clip(col[ids][isglass]*1.25+0.10, 0, 1)
        skyc = np.array(sky or (0.04, 0.05, 0.10))
    else:
        skyc = np.array(sky or (0.72, 0.84, 0.96))
    cx, cy, cz = cam; a = np.radians(yaw); p = np.radians(pitch)
    dx, dy, dz = xs+0.5-cx, ys+0.5-cy, zs+0.5-cz
    fwd_h = dx*np.cos(a)+dz*np.sin(a); right = -dx*np.sin(a)+dz*np.cos(a)
    depth = fwd_h*np.cos(p)+dy*np.sin(p); up = -fwd_h*np.sin(p)+dy*np.cos(p)
    f = (W/2)/np.tan(np.radians(fov/2))
    ok = (depth > 0.8) & (depth < far)
    u = W/2+f*right[ok]/depth[ok]; v = H/2-f*up[ok]/depth[ok]; dd = depth[ok]; cc = C[ok]
    s = np.clip(np.ceil(f/dd*1.05), 1, 40).astype(int)
    if not night:
        fog = np.clip(dd/far, 0, 1)[:, None]*0.55; cc = cc*(1-fog)+skyc*fog
    else:
        fog = np.clip(dd/far, 0, 1)[:, None]*0.35; cc = cc*(1-fog)+skyc*fog
    zb = np.full(W*H, np.inf); idx_best = np.full(W*H, -1)
    u0 = (u-s/2).astype(int); v0 = (v-s/2).astype(int)
    order = np.argsort(-dd)
    for sv in np.unique(s):
        sel = np.nonzero(s == sv)[0]
        for du in range(sv):
            for dv in range(sv):
                uu = u0[sel]+du; vv = v0[sel]+dv
                inb = (uu >= 0) & (uu < W) & (vv >= 0) & (vv < H)
                pix = vv[inb]*W+uu[inb]; dsel = dd[sel][inb]
                np.minimum.at(zb, pix, dsel)
    # 두 번째: 깊이가 같은 점의 색
    img = np.tile(skyc, (W*H, 1))
    for sv in np.unique(s):
        sel = np.nonzero(s == sv)[0]
        for du in range(sv):
            for dv in range(sv):
                uu = u0[sel]+du; vv = v0[sel]+dv
                inb = (uu >= 0) & (uu < W) & (vv >= 0) & (vv < H)
                pix = vv[inb]*W+uu[inb]; dsel = dd[sel][inb]
                hit = dsel <= zb[pix]
                img[pix[hit]] = cc[sel][inb][hit]
    return Image.fromarray((np.clip(img.reshape(H, W, 3), 0, 1)*255).astype(np.uint8))

def topview(V, origin, scale=1):
    """위에서 본 그림(맨 위 비투명 블록 색 + 높이 음영)"""
    col, tr = tables()
    S = ~tr[V]
    ht = V.shape[0]-1-np.argmax(S[::-1], axis=0)
    zz, xx = np.indices(ht.shape)
    ids = V[ht, zz, xx]
    C = col[ids]
    gz, gx = np.gradient(ht.astype(float))
    lam = np.clip(1.0+(-gx*0.5-gz*0.5)*0.12, 0.55, 1.3)
    C = np.clip(C*lam[..., None], 0, 1)
    im = Image.fromarray((C*255).astype(np.uint8))
    if scale != 1: im = im.resize((int(im.width*scale), int(im.height*scale)), Image.NEAREST)
    return im, ht-64
