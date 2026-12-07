"""15-1 검토 뼈: 그림(위·서쪽 옆·45° 두 방향·북쪽 발 숲·판 높이 등고선)."""
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
OUT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-1\검토_뼈')
PV = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Preview\15-1'); PV.mkdir(parents=True, exist_ok=True)
D = np.load(OUT/'vol.npz'); V, PRE, DM = D['V'], D['PRE'], D['DM']; Y0 = int(D['Y0']); X0, Z0 = [int(a) for a in D['origin']]
names = json.load(open(OUT/'names.json', encoding='utf8')); bn = [n.split('[')[0].split(':')[-1] for n in names]
M = np.load(OUT/'masks.npz')
COL = {'bone_block': (232, 226, 200), 'calcite': (244, 244, 238), 'diorite': (205, 205, 205), 'tuff': (112, 112, 100), 'dripstone_block': (150, 115, 88), 'moss_block': (92, 135, 52),
       'grass_block': (96, 150, 62), 'dirt': (130, 95, 65), 'coarse_dirt': (112, 84, 58), 'rooted_dirt': (140, 100, 72), 'stone': (125, 125, 125), 'gravel': (138, 132, 126),
       'oak_leaves': (52, 104, 40), 'dark_oak_leaves': (38, 82, 30), 'dirt_path': (160, 132, 82), 'water': (60, 90, 200), 'chest': (170, 110, 40), 'lantern': (255, 205, 80),
       'short_grass': (100, 160, 64), 'moss_carpet': (96, 140, 56), 'fern': (80, 140, 60), 'leaf_litter': (150, 110, 60), 'andesite': (135, 135, 135), 'snow': (245, 245, 250)}
def col(n):
    if n in COL: return COL[n]
    if n.endswith(('_log', '_wood')): return (92, 66, 40)
    if n.endswith('_leaves'): return (50, 100, 40)
    if 'fence' in n: return (110, 85, 50)
    return (150, 140, 130)
PAL = np.array([col(n) for n in bn], float)
NS = np.array([n in ('air', 'cave_air', 'void_air') for n in bn])
thin = np.array([n in ('short_grass', 'tall_grass', 'fern', 'leaf_litter', 'moss_carpet', 'vine', 'snow', 'bush', 'firefly_bush', 'large_fern') or n.endswith(('tulip', 'carpet')) or n in ('dandelion', 'poppy', 'wildflowers', 'pink_petals') for n in bn])
dm = DM >= 0
def render(mask_fn, az, el, scale, fname, title, bone_tint=True, marks=()):
    m = mask_fn()
    exp = m & ~nd.binary_erosion(m, structure=nd.generate_binary_structure(3, 1), border_value=0)
    k, i, j = np.nonzero(exp)
    x = j + X0; z = i + Z0; y = k + Y0 - 64
    a, e = np.radians(az), np.radians(el)
    sx = x * np.cos(a) - z * np.sin(a); d = x * np.sin(a) + z * np.cos(a)
    sy = y * np.cos(e) - d * np.sin(e); dep = d * np.cos(e) + y * np.sin(e)        # 큰 dep = 멀리(보는 이는 -d 쪽)
    u = np.round((sx - sx.min()) * scale).astype(int); v = np.round((sy.max() - sy) * scale).astype(int)
    Wd, Ht = u.max() + int(scale) + 2, v.max() + int(scale) + 2
    c = PAL[V[k, i, j]].copy()
    top = np.zeros_like(k, bool); kk = np.minimum(k + 1, V.shape[0] - 1); top = ~m[kk, i, j]
    sh = np.where(top, 1.0, 0.72)
    # 옆면 방향 음영(빛: 북서 위)
    c *= sh[:, None]
    isb = dm[k, i, j]
    if bone_tint: c[~isb] = c[~isb] * 0.8 + np.array([20, 20, 20]) * 0.2
    fog = (dep.max() - dep) / max(1, np.ptp(dep)); c = c * (1 - 0.25 * fog[:, None]) + 200 * 0.25 * fog[:, None]
    img = np.full((Ht, Wd, 3), 245, float); zb = np.full((Ht, Wd), np.inf)
    s = max(1, int(np.ceil(scale)))
    order = np.argsort(dep)                                                       # 멀리서부터 그려 가까운 것이 덮음
    for du in range(s):
        for dv in range(s):
            uu, vv = u[order] + du, v[order] + dv
            img[vv, uu] = c[order]
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)); dr = ImageDraw.Draw(im)
    for (mx, my, mz, lab_) in marks:
        msx = mx * np.cos(a) - mz * np.sin(a); md = mx * np.sin(a) + mz * np.cos(a); msy = my * np.cos(e) - md * np.sin(e)
        pu, pv = (msx - sx.min()) * scale, (sy.max() - msy) * scale
        dr.ellipse([pu - 9, pv - 9, pu + 9, pv + 9], outline=(220, 0, 0), width=2); dr.text((pu + 11, pv - 6), lab_, fill=(220, 0, 0))
    dr.text((6, 4), title, fill=(0, 0, 0))
    im.save(PV/fname); print(fname, im.size)
foot = nd.binary_dilation(dm.any(0), iterations=14)
Sall = ~NS[V] & ~thin[V]
G1 = M['G1']
def near_terrain():
    kk = np.arange(V.shape[0])[:, None, None]
    return (Sall & foot[None] & (kk >= G1[None] - 2)) | (dm & ~NS[np.where(dm, DM, 0)] & ~thin[np.where(dm, DM, 0)])
def bones_only():
    return dm & ~NS[np.where(dm, DM, 0)] & ~thin[np.where(dm, DM, 0)]
MK = [(2736, 96, 1872, '1'), (2737, 98, 1897, '1'), (2693, 107, 1923, '1'), (2740, 77, 2075, '2'), (2708, 91, 2280, '2'), (2702, 75, 2161, '3'), (2725, 79, 2032, '4'), (2735, 74, 2127, 'C')]
def boxed(fn, za, zb):
    def g():
        m = fn(); zz = np.arange(m.shape[1]) + Z0; m[:, (zz < za) | (zz > zb), :] = False; return m
    return g
render(boxed(near_terrain, 2020, 2310), 315, 35, 4.0, '검토_뼈_45_남서_가슴팔.png', 'SW 45 chest+arms z2020-2310', marks=MK)
render(boxed(near_terrain, 1860, 2070), 135, 35, 4.0, '검토_뼈_45_북동_다리.png', 'NE 45 leg+pelvis z1860-2070', marks=MK)
render(boxed(bones_only, 1860, 2080), 270, 0, 5.0, '검토_뼈_서쪽옆_북.png', 'W side bones z1860-2080 (left=N foot)', bone_tint=False)
render(boxed(bones_only, 2080, 2310), 270, 0, 5.0, '검토_뼈_서쪽옆_남.png', 'W side bones z2080-2310 (right=S hand)', bone_tint=False)
