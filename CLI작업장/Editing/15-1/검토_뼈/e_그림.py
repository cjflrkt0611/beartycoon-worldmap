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
render(near_terrain, 315, 38, 2.0, '검토_뼈_45_남서.png', '45도 남서쪽 위에서 봄(오른쪽 아래=남쪽 손, 왼쪽 위=북쪽 발)  빨간 번호=결함, C=상자', marks=MK)
render(near_terrain, 135, 38, 2.0, '검토_뼈_45_북동.png', '45도 북동쪽 위에서 봄(가까운 쪽=북쪽 발)', marks=MK)
render(bones_only, 270, 0, 3.0, '검토_뼈_서쪽옆.png', '서쪽에서 본 옆모습(뼈만, 왼쪽=북쪽 발 / 오른쪽=남쪽 손)', bone_tint=False)
render(near_terrain, 270, 8, 3.0, '검토_뼈_서쪽옆_땅.png', '서쪽 옆모습(땅 포함, 8도 위)', marks=MK)
# 위에서: 맨 위 칸 색 + 음영, 뼈는 밝게
def topimg(Vv, sc, x0, x1, z0, z1, title, fname, marks=(), mark_all=None):
    sub = Vv[:, z0 - Z0:z1 - Z0, x0 - X0:x1 - X0]; s = ~NS[sub] & ~thin[sub]
    h = s.shape[0] - 1 - np.argmax(s[::-1], 0); ii, jj = np.indices(h.shape)
    c = PAL[sub[h, ii, jj]]
    gy, gx = np.gradient(h.astype(float)); shade = np.clip(1 + 0.18 * (-gx - gy), 0.55, 1.3)
    c = c * shade[..., None] * (0.75 + 0.25 * (h - h.min()) / max(1, np.ptp(h)))[..., None]
    im = Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)).resize(((x1 - x0) * sc, (z1 - z0) * sc), Image.NEAREST); dr = ImageDraw.Draw(im)
    if mark_all is not None:
        for (mx, mz) in mark_all: dr.rectangle([(mx - x0) * sc, (mz - z0) * sc, (mx - x0 + 1) * sc - 1, (mz - z0 + 1) * sc - 1], outline=(255, 0, 0))
    for (mx, my, mz, lab_) in marks:
        pu, pv = (mx - x0 + .5) * sc, (mz - z0 + .5) * sc; r = 4 * sc
        dr.ellipse([pu - r, pv - r, pu + r, pv + r], outline=(230, 0, 0), width=2); dr.text((pu + r + 2, pv - 6), lab_, fill=(230, 0, 0))
    for zz in range(z0 - z0 % 50 + 50, z1, 50): dr.text((2, (zz - z0) * sc), f'z{zz}', fill=(0, 0, 0))
    for xx in range(x0 - x0 % 50 + 50, x1, 50): dr.text(((xx - x0) * sc, 2), f'x{xx}', fill=(0, 0, 0))
    dr.text((4, im.size[1] - 14), title, fill=(0, 0, 0)); im.save(PV/fname); print(fname, im.size)
topimg(V, 2, 2640, 2860, 1830, 2330, '위에서(북=위). 빨간 원 번호=결함', '검토_뼈_위.png', marks=MK)
topimg(PRE, 2, 2640, 2860, 1830, 2330, '설치 직전(되돌린 뒤) 위에서', '검토_뼈_위_설치전.png')
fl = json.load(open(OUT/'d26_결과.json', encoding='utf8'))
topimg(V, 6, 2660, 2780, 1835, 1945, '북쪽 발 둘레 숲 가장자리(빨간 네모=새로 뜬 잎)', '검토_뼈_발숲.png', mark_all=[(o['좌표'][0], o['좌표'][2]) for o in fl])
topimg(PRE, 6, 2660, 2780, 1835, 1945, '북쪽 발 둘레 설치 전', '검토_뼈_발숲_설치전.png')
# 땅 높이(뼈 뺀) 등고선: 높이 짝홀 띠 → 곧은 동서 턱이 보임
def contour(G, title, fname):
    sub = G[1830 - Z0:2330 - Z0, 2640 - X0:2860 - X0].astype(int)
    band = (sub % 2 == 0); c = np.where(band[..., None], [200, 190, 160], [150, 170, 120]).astype(float)
    c *= (0.7 + 0.3 * (sub - sub.min()) / max(1, np.ptp(sub)))[..., None]
    pad = D['pad'][1830 - Z0:2330 - Z0, 2640 - X0:2860 - X0]; edge = pad & ~nd.binary_erosion(pad); c[edge] = [200, 0, 0]
    im = Image.fromarray(c.astype(np.uint8)).resize((440, 1000), Image.NEAREST); ImageDraw.Draw(im).text((4, 4), title, fill=(0, 0, 0)); im.save(PV/fname); print(fname)
contour(M['G1'], '지금 땅 높이 띠(1칸마다 색 바뀜, 빨강=판 가장자리)', '검토_뼈_땅띠_지금.png')
contour(M['G0'], '설치 전 땅 높이 띠', '검토_뼈_땅띠_설치전.png')
