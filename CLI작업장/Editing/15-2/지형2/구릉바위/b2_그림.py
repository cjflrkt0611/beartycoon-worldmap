"""k4 구릉·바위 옮김 그림(읽기만): 지금 정본 높이지도(b1) = 전, k4 설계 상자(k4_설계.npz)를 얹은 것 = 후.
위에서 본 전/후/차이, 눈높이 전/후. 나무는 빼고 지형·물·재질만(높이지도 광선 그림). → CLI작업장/Preview/15-2/구릉바위_*.png"""
import sys, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).parent; PV = HERE.parents[3]/'Preview/15-2'; PV.mkdir(parents=True, exist_ok=True)
FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 18); FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 14)
MAT = {'grass_block': (0.42, 0.62, 0.30), 'dirt': (0.55, 0.40, 0.27), 'coarse_dirt': (0.52, 0.38, 0.27), 'rooted_dirt': (0.55, 0.40, 0.27), 'podzol': (0.45, 0.33, 0.20),
       'gravel': (0.58, 0.55, 0.53), 'stone': (0.50, 0.50, 0.50), 'andesite': (0.56, 0.56, 0.56), 'tuff': (0.42, 0.43, 0.38), 'cobblestone': (0.40, 0.40, 0.40),
       'mossy_cobblestone': (0.36, 0.45, 0.32), 'mud': (0.24, 0.21, 0.23), 'clay': (0.62, 0.65, 0.72), 'sand': (0.86, 0.81, 0.62), 'sandstone': (0.84, 0.79, 0.60),
       'moss_block': (0.35, 0.50, 0.22), 'granite': (0.60, 0.45, 0.40), 'diorite': (0.75, 0.75, 0.75), 'dirt_path': (0.58, 0.48, 0.30), 'calcite': (0.85, 0.85, 0.85),
       'pale_moss_block': (0.55, 0.58, 0.52), 'snow_block': (0.95, 0.95, 0.97)}
ROCK = {'stone', 'andesite', 'tuff', 'cobblestone', 'mossy_cobblestone', 'granite', 'diorite'}
def nm_of(keys): return np.array([k.split('[')[0].split(':')[-1] for k in keys])
def maps(R):
    m = np.load(HERE/f'지도_{R}.npz'); k = np.load(HERE/'k4_설계.npz')
    X0, Z0 = [int(v) for v in m['origin']]; nmM = nm_of(m['keys']); nmK = nm_of(k['keys'])
    GY = m['GY'].astype(float); TOPn = nmM[m['TOP']]; WT = m['WT'].astype(float); A1n = nmM[m['A1']]
    p = 'C' if R == '빈2' else 'D'; kx, kz = int(k[p+'_X0']), int(k[p+'_Z0']); gB, gA = k[p+'_gB'], k[p+'_gA']; tB, tA = nmK[k[p+'_topB']], nmK[k[p+'_topA']]
    sl = (slice(kz-Z0, kz-Z0+gB.shape[0]), slice(kx-X0, kx-X0+gB.shape[1]))
    mism = int((GY[sl] != gB).sum())
    out = {}
    for st, g_, t_ in (('b', None, None), ('a', gA, tA)):
        H = GY.copy(); T = TOPn.copy()
        if g_ is not None: H[sl] = g_; T[sl] = t_
        wat = (WT > -999) & (WT >= H); Hh = np.where(wat, WT, H)
        C = np.array([MAT.get(n, (0.35, 0.33, 0.33)) for n in T.ravel()]).reshape(H.shape+(3,))
        cov = np.isin(A1n, ['fern', 'large_fern', 'bush', 'short_grass', 'tall_grass', 'firefly_bush']) & (T == 'grass_block'); C[cov] *= 0.88
        gz, gx = np.gradient(Hh); lam = np.clip(0.88+(-gx*0.5+gz*0.35)*0.10, 0.5, 1.25); C = C*lam[..., None]; C[wat] = (0.24, 0.44, 0.80)
        FC = np.where(np.isin(T, list(ROCK))[..., None], C/np.maximum(lam[..., None], 0.5)*0.9, np.array((0.47, 0.42, 0.28)))
        out[st] = dict(H=Hh, C=np.clip(C, 0, 1), FC=np.clip(FC, 0, 1))
    return out, X0, Z0, mism
def render(st, X0, Z0, ex, ez, yaw, eye=1.6, pitch=0.0, W=900, Hs=420, fov=80, far=700, eye_abs=None):
    H, C, FC = st['H'], st['C'], st['FC']; SZ, SX = H.shape
    sky = np.array([0.78, 0.86, 0.95]); img = np.ones((Hs, W, 3))*sky; ybuf = np.full(W, Hs)
    rel = np.radians(np.linspace(-fov/2, fov/2, W)); ang = np.radians(yaw)+rel; f = (W/2)/np.tan(np.radians(fov/2)); hz = Hs*0.5+np.tan(np.radians(pitch))*f
    ey = (H[int(ez-Z0), int(ex-X0)]+1+eye) if eye_abs is None else eye_abs
    for dist in np.arange(1.0, far, 0.5):
        xs = ex+0.5+np.cos(ang)*dist; zs = ez+0.5+np.sin(ang)*dist
        inb = (xs >= X0) & (xs < X0+SX) & (zs >= Z0) & (zs < Z0+SZ)
        xi = np.clip((xs-X0).astype(int), 0, SX-1); zi = np.clip((zs-Z0).astype(int), 0, SZ-1)
        h = H[zi, xi]+1; dc = dist*np.cos(rel)
        sy = (hz-(h-ey)*f/dc).astype(int); blk = np.maximum((f/dc).astype(int), 1); fog = min(dist/far, 1)*0.5
        for i in np.nonzero(inb & (sy < ybuf))[0]:
            top = max(sy[i], 0); c = C[zi[i], xi[i]]*(1-fog)+sky*fog; fc = FC[zi[i], xi[i]]*0.8*(1-fog)+sky*fog
            mid = min(top+blk[i], ybuf[i]); img[top:mid, i] = c; img[mid:ybuf[i], i] = fc; ybuf[i] = top
    return Image.fromarray((np.clip(img, 0, 1)*255).astype(np.uint8)), ey
def eye_pair(R, views, fname):
    S, X0, Z0, mism = maps(R); rows = []
    for i_, (t, ex, ez, yaw, eye, pitch, fov) in enumerate(views):
        a, ey = render(S['b'], X0, Z0, ex, ez, yaw, eye, pitch, fov=fov); b, _ = render(S['a'], X0, Z0, ex, ez, yaw, eye, pitch, fov=fov, eye_abs=ey)
        im = Image.new('RGB', (1820, 456), 'white'); im.paste(a, (0, 34)); im.paste(b, (920, 34)); d = ImageDraw.Draw(im)
        d.text((5, 6), f'{i_+1}. 전(지금 정본) — {t}  눈 ({ex},{ey:.1f},{ez}) 시야 {fov}°', fill='black', font=FS)
        d.text((925, 6), f'{i_+1}. 후(k4 설계)', fill='darkred', font=FB)
        rows.append(im)
    big = Image.new('RGB', (1820, 456*len(rows)), 'white')
    for i, im in enumerate(rows): big.paste(im, (0, 456*i))
    big.save(PV/fname); print('저장', fname, '지도-설계 전 높이 다른 칸', mism)
def top_pair(R, fname, crop, k=1, marks=()):
    S, X0, Z0, mism = maps(R); x0, z0, x1, z1 = crop; sl = (slice(z0-Z0, z1-Z0), slice(x0-X0, x1-X0))
    D = (S['a']['H']-S['b']['H'])[sl]; Dc = np.ones(D.shape+(3,)); pos = np.clip(D/10, 0, 1); neg = np.clip(-D/10, 0, 1)
    Dc[..., 0] = 1-neg*0.9; Dc[..., 1] = 1-np.maximum(pos, neg)*0.8; Dc[..., 2] = 1-pos*0.9
    def contour(st):          # 3칸마다 등고선(어둡게)으로 구릉 꼴이 보이게
        H = S[st]['H'][sl]; c = S[st]['C'][sl].copy(); q = np.floor(H/3)
        e = np.zeros(H.shape, bool); e[1:] |= q[1:] != q[:-1]; e[:, 1:] |= q[:, 1:] != q[:, :-1]; c[e] *= 0.72; return c
    ims = [Image.fromarray((contour(st)*255).astype(np.uint8)) for st in ('b', 'a')]+[Image.fromarray((Dc*255).astype(np.uint8))]
    ims = [im.resize((im.size[0]*k, im.size[1]*k), Image.NEAREST) for im in ims]
    w, h = ims[0].size; can = Image.new('RGB', (w*3+40, h+44), 'white'); d = ImageDraw.Draw(can)
    for j, im in enumerate(ims): can.paste(im, (j*(w+20), 40))
    d.text((5, 6), f'전(지금 정본) ({x0},{z0})–({x1},{z1}) 1칸={k}px 위=북', fill='black', font=FS); d.text((w+25, 6), '후(k4 설계)', fill='darkred', font=FB)
    d.text((2*w+45, 6), '차이: 파랑=낮춤, 빨강=올림(10칸에서 진함)', fill='black', font=FS)
    step = 100 if (x1-x0) > 200 else 20
    for off in (0, w+20, 2*(w+20)):
        for x in range((x0//step+1)*step, x1, step): d.line([(off+(x-x0)*k, 40), (off+(x-x0)*k, 48)], fill='black'); d.text((off+(x-x0)*k+2, 40), str(x), fill='black', font=FS)
        for z in range((z0//step+1)*step, z1, step): d.line([(off, 40+(z-z0)*k), (off+8, 40+(z-z0)*k)], fill='black'); d.text((off+10, 40+(z-z0)*k-8), str(z), fill='black', font=FS)
        for (mx, mz, lab, col) in marks:
            if x0 <= mx < x1 and z0 <= mz < z1:
                px, pz = off+(mx-x0)*k, 40+(mz-z0)*k; d.ellipse([px-4, pz-4, px+4, pz+4], outline=col, width=2); d.text((px+6, pz-8), lab, fill=col, font=FS)
    can.save(PV/fname); print('저장', fname, can.size)
if __name__ == '__main__':
    hm = [(2140, 2056, '북서', 'yellow'), (2174, 2250, '옛 가운데서', 'cyan'), (2198, 2189, '새 가운데서', 'magenta'), (2177, 2446, '남서', 'yellow'), (2381, 2396, '가운데', 'yellow'), (2473, 2183, '동', 'yellow'), (2280, 2180, '석재바닥', 'white')]
    top_pair('빈2', '구릉바위_구릉_위.png', (1990, 1990, 2530, 2530), 1, hm)
    top_pair('빈2', '구릉바위_구릉_위_확대.png', (2080, 2130, 2340, 2300), 2, [(2174, 2250, '옛', 'cyan'), (2198, 2189, '새', 'magenta'), (2285, 2180, '석재바닥', 'white')])
    top_pair('빈1', '구릉바위_바위_위.png', (3290, 2255, 3440, 2365), 4, [(3290, 2300, '눈', 'yellow'), (3335, 2308, '옛 바위', 'cyan'), (3369, 2300, '새 바위', 'magenta')])
    eye_pair('빈2', [('옛 구릉 남쪽 들(2200,2335)에서 북쪽', 2200, 2335, -92, 1.6, 0, 80), ('같은 자리 10칸 위에서 북쪽', 2200, 2335, -92, 10, -4, 80),
                     ('남동쪽 들(2300,2330)에서 북서쪽(세 구릉 쪽)', 2300, 2330, -120, 1.6, 0, 80), ('북서 구릉 위(2129,2055)에서 남쪽(서쪽 셋 줄)', 2129, 2055, 78, 1.6, -2, 50)], '구릉바위_구릉_눈높이.png')
    eye_pair('빈1', [('구멍 테두리(3290,83,2300)에서 동쪽', 3290, 2300, 0, 1.62, 0, 80), ('같은 자리 동쪽 확대', 3290, 2300, 2, 1.62, 0, 36),
                     ('동쪽 낮은 들(3425,2306)에서 서쪽 벼랑 밑', 3425, 2306, 180, 1.62, 0, 70)], '구릉바위_바위_눈높이.png')
