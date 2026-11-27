"""12-1 독립 검토 그림: 자체 광선 투사(눈높이) + 위에서 본 재질 지도. 편집자와 다른 시점."""
import sys
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\QA\12-1_독립검토')
from rv import *
from PIL import Image, ImageDraw
COL = {'grass_block': (104, 158, 68), 'podzol': (122, 86, 48), 'gravel': (140, 136, 134), 'sand': (224, 212, 160), 'water': (50, 90, 190), 'stone': (118, 118, 118), 'dirt': (150, 108, 74), 'coarse_dirt': (110, 80, 55), 'basalt': (82, 82, 92), 'blackstone': (42, 38, 46), 'smooth_basalt': (64, 64, 70), 'andesite': (150, 152, 150), 'sandstone': (210, 200, 150), 'tuff': (100, 105, 98), 'lava': (245, 120, 20), 'mud': (62, 58, 64), 'snow_block': (245, 248, 250), 'snow': (240, 244, 248), 'moss_block': (90, 120, 45), 'clay': (160, 166, 178), 'cobblestone': (128, 128, 128), 'mossy_cobblestone': (110, 125, 105), 'packed_ice': (150, 180, 240), 'ice': (160, 195, 250), 'blue_ice': (110, 160, 245), 'diorite': (200, 200, 200), 'granite': (160, 110, 95), 'fern': (70, 120, 50), 'large_fern': (70, 120, 50), 'bush': (80, 130, 50), 'short_dry_grass': (190, 170, 100), 'tall_dry_grass': (190, 170, 100), 'firefly_bush': (80, 120, 40), 'dead_bush': (130, 100, 60), 'leaf_litter': (150, 110, 60), 'moss_carpet': (90, 120, 45), 'oak_leaves': (60, 110, 40), 'spruce_leaves': (50, 90, 60), 'jungle_leaves': (50, 120, 40), 'oak_log': (100, 80, 50), 'oak_wood': (100, 80, 50), 'lily_pad': (40, 110, 40), 'fire': (255, 180, 40)}
def ctab():
    t = np.zeros((len(io.REG.names)+1, 3), np.float32)+np.array((190, 60, 190), np.float32)
    for i, n in enumerate(io.REG.names):
        if n in COL: t[i] = COL[n]
        elif PLANT(n): t[i] = (200, 90, 110) if n not in ('seagrass', 'tall_seagrass', 'sugar_cane') else (60, 130, 60)
        elif n.endswith('_ore'): t[i] = (118, 118, 118)
        elif n.endswith('_leaves'): t[i] = (60, 110, 40)
        elif n.endswith(('_log', '_wood')): t[i] = (100, 80, 50)
    return t
def eye_img(V, org, eye, look, size=(520, 300), fov=78, maxd=150, step=0.25):
    x0, y0, z0 = org; W, H = size
    CT = ctab(); airt = tab(AIRF); plant = tab(lambda n: PLANT(n) and n != 'snow'); wat = tab(lambda n: n == 'water'); lav = tab(lambda n: n in ('lava', 'fire'))
    e = np.array(eye, np.float32); f = np.array(look, np.float32)-e; f /= np.linalg.norm(f)
    r = np.cross(f, np.array([0, 1, 0], np.float32)); r /= np.linalg.norm(r); u = np.cross(r, f)
    t = np.tan(np.radians(fov/2)); px = (np.arange(W)+.5)/W*2-1; py = 1-(np.arange(H)+.5)/H*2
    D = f[None, None]+px[None, :, None]*t*r[None, None]+py[:, None, None]*t*H/W*u[None, None]; D /= np.linalg.norm(D, axis=2, keepdims=True); D = D.reshape(-1, 3)
    n = D.shape[0]; col = np.zeros((n, 3), np.float32); done = np.zeros(n, bool); tint = np.ones((n, 3), np.float32); dist = np.full(n, maxd, np.float32)
    prev = np.floor(np.broadcast_to(e, (n, 3))).astype(np.int32)
    sh = V.shape
    for s in np.arange(step, maxd, step):
        idx = np.nonzero(~done)[0]
        if not len(idx): break
        p = e[None]+D[idx]*s; c = np.floor(p).astype(np.int32)
        ix = c[:, 0]-x0; iy = c[:, 1]-y0; iz = c[:, 2]-z0
        ok = (ix >= 0) & (ix < sh[2]) & (iy >= 0) & (iy < sh[0]) & (iz >= 0) & (iz < sh[1])
        bid = np.full(len(idx), -1, np.int32); bid[ok] = V[iy[ok], iz[ok], ix[ok]]
        isair = (bid < 0) | airt[bid]
        # 풀: 아래 0.7 만, 격자 무늬로 반쯤
        pl = plant[bid] & ~isair; fy = p[:, 1]-c[:, 1]
        plhit = pl & (fy < 0.7) & (((c[:, 0]*7+c[:, 2]*13+np.floor(p[:, 0]*4).astype(int)+np.floor(p[:, 2]*4).astype(int)) % 3) == 0)
        w = wat[bid] & ~isair
        # 물: 처음 닿을 때 색을 물들이고 계속 감
        neww = w & (tint[idx, 0] == 1); ti = idx[neww]; tint[ti] = np.array((0.45, 0.6, 0.95), np.float32)
        hit = ~isair & ~w & (~pl | plhit)
        pc = prev[idx]; face = np.where(c[:, 1] != pc[:, 1], 1.0, np.where(c[:, 0] != pc[:, 0], 0.80, 0.64)).astype(np.float32)
        face = np.where(lav[bid], 1.15, face); face = np.where(plhit, 0.9, face)
        hi = idx[hit]; col[hi] = CT[bid[hit]]*face[hit, None]*tint[hi]; dist[hi] = s; done[hi] = True
        prev[idx] = c
    sky = np.array((150, 190, 235), np.float32)
    fog = np.clip((dist-maxd*0.45)/(maxd*0.55), 0, 1)[:, None]*0.75
    col = np.where(done[:, None], col*(1-fog)+sky*fog, sky*np.where(tint[:, :1] < 1, tint, 1))
    return Image.fromarray(np.clip(col, 0, 255).astype(np.uint8).reshape(H, W, 3))
def top_img(V, scale=3, crop=None):
    h, t = ground(V); CT = ctab(); wat = tab(lambda n: n == 'water' or n == 'lava'); nonair = ~tab(AIRF)[V]; ht = V.shape[0]-1-np.argmax(nonair[::-1], 0); top = np.take_along_axis(V, ht[None], 0)[0]
    t = np.where(wat[top], top, t); hh = np.where(wat[top], ht, h).astype(np.float32)
    im = CT[t]; shd = np.clip(1+0.10*(hh-np.roll(hh, 1, 0))+0.06*(hh-np.roll(hh, 1, 1)), .6, 1.35)[..., None]; im = np.clip(im*shd, 0, 255).astype(np.uint8)
    if crop: im = im[crop[0]:crop[1], crop[2]:crop[3]]
    return Image.fromarray(im).resize((im.shape[1]*scale, im.shape[0]*scale), Image.NEAREST)
def label(im, s):
    d = ImageDraw.Draw(im); d.rectangle((0, 0, 8+7*len(s), 14), fill=(0, 0, 0)); d.text((3, 1), s, fill=(255, 255, 255)); return im
VIEWS = {
 'M2': ('M2', [((3718, 3102), (3745, 3075)), ((3780, 3062), (3730, 3040)), ((3748, 3125), (3768, 3100)), ((3700, 3030), (3740, 3060))]),
 'M9': ('M9', [((3690, 412), (3738, 392)), ((3702, 396), (3740, 392)), ((3728, 382), (3756, 400)), ((3768, 428), (3738, 392))]),
 'M12': ('M12', [((2050, 4003), (2046, 3984)), ((1458, 3999), (1480, 3986)), ((1642, 3999), (1640, 3984)), ((2162, 3998), (2172, 3986))]),
 'M14N': ('M14N', [((1178, 152), (1152, 132)), ((642, 300), (624, 270)), ((862, 206), (836, 186)), ((500, 452), (504, 425))]),
 'M14W': ('M14W', [((132, 1556), (108, 1580)), ((152, 1305), (140, 1255)), ((215, 915), (192, 940))]),
 'M15': ('M15', [((1186, 1119), (1162, 1094)), ((1234, 1096), (1185, 1096)), ((1176, 1096), (1210, 1097))]),
 'M16': ('M16', [((2876, 2034), (2856, 2050)), ((2716, 2222), (2716, 2195)), ((3136, 2276), (3124, 2288))]),
 'M17': ('M17', [((3886, 2092), (3890, 2040)), ((3868, 1962), (3906, 1950)), ((3902, 1992), (3890, 1930))]),
}
TOPS = {'M2': (3660, 3805, 2995, 3155, 4), 'M9': (3695, 3775, 350, 435, 6), 'M12a': (1440, 1530, 3975, 4005, 6), 'M12b': (1620, 1670, 3975, 4005, 6), 'M12c': (2015, 2185, 3975, 4005, 5), 'M15': (1120, 1262, 1070, 1120, 5), 'M17': (3850, 3940, 1885, 2100, 4)}
if __name__ == '__main__':
    which = sys.argv[1:] or list(VIEWS)
    for k in which:
        key, views = VIEWS[k]; a, b, (x0, x1, z0, z1, y0, y1) = get(key)
        wl = tab(lambda n: AIRF(n) or PLANT(n))
        rows = []
        for (ex, ez), (lx, lz) in views:
            def gy(x, z):
                return max((int(np.nonzero(~wl[v[:, z-z0, x-x0]])[0].max()) if (~wl[v[:, z-z0, x-x0]]).any() else 0) for v in (a, b))+y0+1
            ey = gy(ex, ez)+1.7; ly = gy(lx, lz)+0.5
            if k == 'M15' and (ex, ez) == (1234, 1096): ey += 4
            ia = eye_img(a, (x0, y0, z0), (ex+.5, ey, ez+.5), (lx+.5, ly, lz+.5)); ib = eye_img(b, (x0, y0, z0), (ex+.5, ey, ez+.5), (lx+.5, ly, lz+.5))
            label(ia, 'pre  eye %d,%.0f,%d -> %d,%d' % (ex, ey, ez, lx, lz)); label(ib, 'post')
            row = Image.new('RGB', (ia.width*2+6, ia.height), (255, 255, 255)); row.paste(ia, (0, 0)); row.paste(ib, (ia.width+6, 0)); rows.append(row)
        out = Image.new('RGB', (rows[0].width, sum(r.height+6 for r in rows)), (255, 255, 255)); y = 0
        for r in rows: out.paste(r, (0, y)); y += r.height+6
        out.save(OUT/f'{k}_눈높이_전후.png'); print('저장', k, flush=True)
        for tk, (tx0, tx1, tz0, tz1, sc) in TOPS.items():
            if not tk.startswith(k if k not in ('M14N', 'M14W') else '#'): continue
            cr = (tz0-z0, tz1-z0, tx0-x0, tx1-x0); ia = top_img(a, sc, cr); ib = top_img(b, sc, cr)
            vert = ia.width > ia.height*1.3
            o = Image.new('RGB', (ia.width, ia.height*2+6) if vert else (ia.width*2+6, ia.height), (255, 255, 255)); o.paste(ia, (0, 0)); o.paste(ib, (0, ia.height+6) if vert else (ia.width+6, 0))
            o.save(OUT/f'{tk}_위_전후.png'); print('저장', tk, o.size, flush=True)
