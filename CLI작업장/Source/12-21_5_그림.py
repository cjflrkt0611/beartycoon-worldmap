"""12-21 5단계 그림(읽기만): 지역마다 4곳(바뀐 열이 가장 몰린 곳 2 + 무작위 2), 줄마다
전 위에서(빨강 = 바뀐 열) / 후 위에서 / 전 눈높이 / 후 눈높이(같은 시점, 시점이 블록 속이면 올림).
사용: 12-21_5_그림.py   → Preview\\12-21\\전후_<지역>.png, Editing\\12-21\\그림자리.json"""
import sys, importlib.util, pathlib, json
sp = importlib.util.spec_from_file_location('k21', str(pathlib.Path(__file__).with_name('12-21_공통.py'))); K = importlib.util.module_from_spec(sp); sp.loader.exec_module(K)
import numpy as np
from scipy import ndimage as ndi
from PIL import Image, ImageDraw, ImageFont
C, F, io, P, ED, PV, W = K.C, K.F, K.io, K.P, K.ED, K.PV, K.W
FONT = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 13)
M0 = K.mosaic('전'); M1 = K.mosaic('후'); nm0, nm1 = M0['names'], M1['names']
fx = np.zeros((W, W), bool)
for pz in sorted(ED.glob('결정*.npz')): fx |= np.load(pz)['fix'] != 0
H0 = M0['hg'].astype(np.int16); H1 = M1['hg'].astype(np.int16)
chg = fx | (H0 != H1)
zmap, zn = K.zone_map()
dens = ndi.uniform_filter(chg.astype(np.float32), 32)
rng = np.random.default_rng(1221)
spots = {}
for z_i, name in enumerate(zn):
    m = chg & (zmap == z_i)
    if m.sum() < 20: continue
    zz, xx = np.nonzero(m); o = []
    order = np.argsort(-dens[zz, xx])
    for k in order:
        x, z = int(xx[k]), int(zz[k])
        if 70 <= x < 5930 and 70 <= z < 5930 and all(abs(x - a) + abs(z - b) > 150 for a, b, _ in o): o.append((x, z, '몰린 곳'))
        if len(o) >= 2: break
    for k in rng.permutation(len(zz)):
        x, z = int(xx[k]), int(zz[k])
        if 70 <= x < 5930 and 70 <= z < 5930 and all(abs(x - a) + abs(z - b) > 150 for a, b, _ in o): o.append((x, z, '무작위'))
        if len(o) >= 4: break
    spots[name] = o


def topimg(M, nm, x, z, r=24, sc=5):
    h = np.where(M['hf'] > M['hg'], M['hf'], M['hg'])[z - r:z + r, x - r:x + r].astype(np.float32); t = M['top'][z - r:z + r, x - r:x + r]
    CT = np.array([C.color_of(str(n)) for n in nm], np.float32); im = CT[t]
    ab = M['ab'][z - r:z + r, x - r:x + r]; sn = np.array([str(n) == 'snow' for n in nm])[ab]; im[sn] = (249, 254, 254)
    hn = (h - h.min()) / max(1.0, h.max() - h.min()); im = im * (0.45 + 0.75 * hn[..., None])
    sh = np.clip(1 + 0.10 * (h - np.roll(h, 1, 0)) + 0.07 * (h - np.roll(h, 1, 1)), .55, 1.4)[..., None]; im = np.clip(im * sh, 0, 255).astype(np.uint8)
    im = np.repeat(np.repeat(im, sc, 0), sc, 1); b = chg[z - r:z + r, x - r:x + r]; bm = np.repeat(np.repeat(b, sc, 0), sc, 1); ed = bm & ~ndi.binary_erosion(bm)
    return im, ed


def vol(d, x0, x1, z0, z1, y0, y1, base=None):
    if d == K.BASE: return C.load_box(K.BASE, x0, x1, z0, z1, y0, y1)
    V = base.copy()
    for rx in {x0 >> 9, (x1 - 1) >> 9}:
        for rz in {z0 >> 9, (z1 - 1) >> 9}:
            if (K.DST / f'r.{rx}.{rz}.mca').exists():
                ax0, ax1, az0, az1 = max(x0, rx * 512), min(x1, rx * 512 + 512), max(z0, rz * 512), min(z1, rz * 512 + 512)
                V[:, az0 - z0:az1 - z0, ax0 - x0:ax1 - x0] = C.load_box(K.DST, ax0, ax1, az0, az1, y0, y1)
    return V


rec = {}
for name, lst in spots.items():
    rows = []; rec[name] = []
    for x, z, kind in lst:
        a, ed = topimg(M0, nm0, x, z); b, _ = topimg(M1, nm1, x, z); a = a.copy(); a[ed] = (255, 40, 40); b = b.copy(); b[ed] = (255, 120, 120)
        y = int(max(M1['hg'][z, x], M0['hg'][z, x])) - 64
        x0, z0 = x - 60, z - 60; y0 = max(-64, y - 40); y1 = min(320, y + 60)
        V0 = vol(K.BASE, x0, x + 60, z0, z + 60, y0, y1); V1 = vol(K.DST, x0, x + 60, z0, z + 60, y0, y1, base=V0)
        airt = C.tables()['air']; up = 0
        eye = [x - 9.5, y + 5.5, z + 11.5]
        while up < 30:
            ok = True
            for V in (V0, V1):
                ex, ey, ez = int(np.floor(eye[0])) - x0, int(np.floor(eye[1] + up)) - y0, int(np.floor(eye[2])) - z0
                if 0 <= ey < V.shape[0] and not airt[V[ey, ez, ex]]: ok = False
                if 0 <= ey + 1 < V.shape[0] and not airt[V[ey + 1, ez, ex]]: ok = False
            if ok: break
            up += 2
        look = (x + .5, y, z + .5)
        for _try in range(6):          # 시점 앞이 나무·바위로 막혀 그림이 거의 한 색이면 더 올림
            e = (eye[0], eye[1] + up, eye[2])
            e0 = np.array(C.eye_img(V0, (x0, y0, z0), e, look, size=(360, 240), maxd=70)); e1 = np.array(C.eye_img(V1, (x0, y0, z0), e, look, size=(360, 240), maxd=70))
            sky = (np.abs(e1.astype(int) - np.array([150, 190, 235])).sum(2) < 30).mean()
            if sky > 0.03 or up >= 40: break
            up += 8
        row = Image.new('RGB', (240 * 2 + 360 * 2 + 18, 260), (255, 255, 255)); d_ = ImageDraw.Draw(row)
        row.paste(Image.fromarray(a), (0, 20)); row.paste(Image.fromarray(b), (246, 20)); row.paste(Image.fromarray(e0), (492, 20)); row.paste(Image.fromarray(e1), (858, 20))
        n48 = int(chg[z - 24:z + 24, x - 24:x + 24].sum())
        d_.text((2, 2), f'{name} ({x},{z}) {kind} · 48칸 안 바뀐 열 {n48} — 전 위에서(빨강=바뀐 열) / 후 위에서 / 전 눈높이 / 후 눈높이' + (f' (시점 +{up} 올림)' if up else ''), fill=(0, 0, 0), font=FONT)
        rows.append(row); rec[name].append(dict(x=x, z=z, 종류=kind, 바뀐열48=n48, 시점올림=up))
    im = Image.new('RGB', (rows[0].width, sum(r.height for r in rows)), (255, 255, 255)); yy = 0
    for r in rows: im.paste(r, (0, yy)); yy += r.height
    fnm = name.replace('·', '')
    im.save(PV / f'전후_{fnm}.png'); P('그림', name, len(rows))
json.dump(rec, open(ED / '그림자리.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
