"""검토4 p7: 정본(후)·백업(전)에서 읽은 지도(p2)로 같은 자리 눈높이 전/후, 위에서 본 전/후·차이 그림. 나무는 빼고 지형·물·재질만. 읽기만.
그림: CLI작업장/Preview/15-2/가운데들_정본검토_*.png"""
import os, sys, json
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rd
PV = rd.WS/'Preview/15-2'
FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 18); FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 14)
MAT = {'grass_block': (0.42, 0.62, 0.30), 'dirt': (0.55, 0.40, 0.27), 'coarse_dirt': (0.52, 0.38, 0.27), 'rooted_dirt': (0.55, 0.40, 0.27), 'podzol': (0.45, 0.33, 0.20),
       'gravel': (0.58, 0.55, 0.53), 'stone': (0.50, 0.50, 0.50), 'andesite': (0.55, 0.55, 0.55), 'tuff': (0.42, 0.43, 0.38), 'cobblestone': (0.45, 0.45, 0.45),
       'mossy_cobblestone': (0.40, 0.48, 0.36), 'mud': (0.24, 0.21, 0.23), 'clay': (0.62, 0.65, 0.72), 'sand': (0.86, 0.81, 0.62), 'sandstone': (0.84, 0.79, 0.60),
       'moss_block': (0.35, 0.50, 0.22), 'granite': (0.60, 0.45, 0.40), 'diorite': (0.75, 0.75, 0.75), 'dirt_path': (0.58, 0.48, 0.30), 'calcite': (0.85, 0.85, 0.85)}
FACE_STONE = (0.50, 0.50, 0.50); FACE_DIRT = (0.50, 0.37, 0.25)


def load(R):
    m = np.load(rd.HERE/f'p2_{R}_지도.npz'); names = m['names']; X0, Z0 = [int(v) for v in m['origin']]
    lut = np.array([MAT.get(n, (0.35, 0.33, 0.33)) for n in names])
    S = {}
    for st in ('b', 'a'):
        GY = m['GY'+st].astype(float); WT = m['WT'+st].astype(float); TOP = m['TOP'+st]; A1 = m['A1'+st]
        wat = (WT > -999) & (WT >= GY)
        H = np.where(wat, WT, GY)
        C = lut[TOP].copy()
        cov = np.isin(names[A1], ['fern', 'large_fern', 'bush', 'short_grass', 'tall_grass', 'firefly_bush'])
        C[cov & (names[TOP] == 'grass_block')] *= 0.85
        lit = np.isin(names[A1], ['leaf_litter']); C[lit & (names[TOP] == 'grass_block')] = C[lit & (names[TOP] == 'grass_block')]*0.7+np.array([0.55, 0.42, 0.22])*0.3
        gz, gx = np.gradient(H); lam = np.clip(0.88+(-gx*0.5+gz*0.35)*0.10, 0.5, 1.25); C = C*lam[..., None]
        C[wat] = (0.24, 0.44, 0.80)
        art = m['SID'+st]; artm = np.zeros(H.shape, bool)
        FS_, FD_ = m['FACEs_'+('a' if st == 'a' else 'b')], m['FACEd_'+('a' if st == 'a' else 'b')]
        FC = np.where(((FS_ > FD_) & (FS_ > 0))[..., None], np.array(FACE_STONE), np.where((FD_ > 0)[..., None], np.array(FACE_DIRT), np.array((0.46, 0.44, 0.29))))
        rockt = np.isin(names[TOP], ['stone', 'andesite', 'tuff', 'cobblestone', 'mossy_cobblestone']); FC[rockt] = C[rockt]/np.maximum(lam[rockt][..., None], 0.5)*0.9
        S[st] = dict(H=H, C=np.clip(C, 0, 1), FC=FC, wat=wat)
    return S, X0, Z0, m


def render(st, X0, Z0, ex, ez, yaw, eye=1.6, pitch=0.0, W=900, Hs=420, fov=80, far=700, eye_abs=None):
    H, C, FC = st['H'], st['C'], st['FC']; SZ, SX = H.shape
    sky = np.array([0.78, 0.86, 0.95]); img = np.ones((Hs, W, 3))*sky; ybuf = np.full(W, Hs)
    rel = np.radians(np.linspace(-fov/2, fov/2, W)); ang = np.radians(yaw)+rel; f = (W/2)/np.tan(np.radians(fov/2)); hz = Hs*0.5+np.tan(np.radians(pitch))*f
    ey = (H[int(ez-Z0), int(ex-X0)]+1+eye) if eye_abs is None else eye_abs
    for dist in np.arange(1.0, far, 0.6):
        xs = ex+np.cos(ang)*dist; zs = ez+np.sin(ang)*dist
        inb = (xs >= X0) & (xs < X0+SX) & (zs >= Z0) & (zs < Z0+SZ)
        xi = np.clip((xs-X0).astype(int), 0, SX-1); zi = np.clip((zs-Z0).astype(int), 0, SZ-1)
        h = H[zi, xi]+1; dc = dist*np.cos(rel)
        sy = (hz-(h-ey)*f/dc).astype(int); blk = np.maximum((f/dc).astype(int), 1); fog = min(dist/far, 1)*0.5
        for i in np.nonzero(inb & (sy < ybuf))[0]:
            top = max(sy[i], 0); c = C[zi[i], xi[i]]*(1-fog)+sky*fog; fc = FC[zi[i], xi[i]]*0.8*(1-fog)+sky*fog
            mid = min(top+blk[i], ybuf[i])
            img[top:mid, i] = c; img[mid:ybuf[i], i] = fc; ybuf[i] = top
    return Image.fromarray((np.clip(img, 0, 1)*255).astype(np.uint8))


def eye_pair(R, views, fname):
    S, X0, Z0, m = load(R); rows = []
    for i_, (t, ex, ez, yaw, eye, pitch) in enumerate(views):
        a = render(S['b'], X0, Z0, ex, ez, yaw, eye, pitch); b = render(S['a'], X0, Z0, ex, ez, yaw, eye, pitch)
        gyb, gya = int(m['GYb'][ez-Z0, ex-X0]), int(m['GYa'][ez-Z0, ex-X0])
        im = Image.new('RGB', (1820, 456), 'white'); im.paste(a, (0, 34)); im.paste(b, (920, 34)); d = ImageDraw.Draw(im)
        d.text((5, 6), f'{i_+1}. 전(백업) — {t}  서는 곳 ({ex},{gyb+1},{ez}) 눈 +{eye}', fill='black', font=FS)
        d.text((925, 6), f'{i_+1}. 후(정본 지금)  서는 곳 ({ex},{gya+1},{ez})', fill='darkred', font=FB)
        rows.append(im)
    big = Image.new('RGB', (1820, 456*len(rows)), 'white')
    for i, im in enumerate(rows): big.paste(im, (0, 456*i))
    big.save(PV/fname); print('저장', fname)


def top_pair(R, fname, crop=None, k=1, marks=()):
    S, X0, Z0, m = load(R)
    if crop is None: crop = (X0, Z0, X0+S['a']['H'].shape[1], Z0+S['a']['H'].shape[0])
    x0, z0, x1, z1 = crop; sl = (slice(z0-Z0, z1-Z0), slice(x0-X0, x1-X0))
    D = (S['a']['H']-S['b']['H'])[sl]
    Dc = np.ones(D.shape+(3,)); pos = np.clip(D/10, 0, 1); neg = np.clip(-D/10, 0, 1)
    Dc[..., 0] = 1-neg*0.9; Dc[..., 1] = 1-np.maximum(pos, neg)*0.8; Dc[..., 2] = 1-pos*0.9
    ims = [Image.fromarray((S[st]['C'][sl]*255).astype(np.uint8)) for st in ('b', 'a')]+[Image.fromarray((Dc*255).astype(np.uint8))]
    ims = [im.resize((im.size[0]*k, im.size[1]*k), Image.NEAREST) for im in ims]
    w, h = ims[0].size; can = Image.new('RGB', (w*3+40, h+44), 'white'); d = ImageDraw.Draw(can)
    for j, im in enumerate(ims): can.paste(im, (j*(w+20), 40))
    d.text((5, 6), f'전(백업)  ({x0},{z0})–({x1},{z1})  1칸={k}px, 위=북', fill='black', font=FS); d.text((w+25, 6), '후(정본 지금)', fill='darkred', font=FB)
    d.text((2*w+45, 6), '차이: 파랑=깎음, 빨강=올림(10칸에서 진함)', fill='black', font=FS)
    for off in (0, w+20, 2*(w+20)):
        for x in range((x0//100+1)*100, x1, 100):
            d.line([(off+(x-x0)*k, 40), (off+(x-x0)*k, 48)], fill='black'); d.text((off+(x-x0)*k+2, 40), str(x), fill='black', font=FS)
        for z in range((z0//100+1)*100, z1, 100):
            d.line([(off, 40+(z-z0)*k), (off+8, 40+(z-z0)*k)], fill='black'); d.text((off+10, 40+(z-z0)*k-8), str(z), fill='black', font=FS)
        for (mx, mz, lab) in marks:
            if x0 <= mx < x1 and z0 <= mz < z1:
                px, pz = off+(mx-x0)*k, 40+(mz-z0)*k; d.ellipse([px-4, pz-4, px+4, pz+4], outline='yellow', width=2); d.text((px+6, pz-8), lab, fill='yellow', font=FS)
    can.save(PV/fname); print('저장', fname, can.size)


if __name__ == '__main__':
    which = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if which in ('all', 'top'):
        top_pair('빈1', '가운데들_정본검토_빈1_위.png', marks=[(3230, 2324, '구멍'), (3471, 2358, '못1'), (3386, 2462, '못2')])
        top_pair('빈2', '가운데들_정본검토_빈2_위.png', marks=[(2402, 2301, '작은바위'), (1975, 2175, '망루'), (2636, 2395, '제단')])
        top_pair('빈1', '가운데들_정본검토_빈1_위_벼랑확대.png', crop=(3200, 2180, 3520, 2600), k=2, marks=[(3230, 2324, '구멍'), (3471, 2358, '못1'), (3386, 2462, '못2')])
        top_pair('빈1', '가운데들_정본검토_빈1_위_골확대.png', crop=(3120, 1980, 3520, 2320), k=2, marks=[(3230, 2324, '구멍')])
    if which in ('all', 'eye'):
        eye_pair('빈1', [('동쪽 낮은 들에서 서쪽(구멍·벼랑 쪽)', 3600, 2400, 180, 1.6, 0), ('북쪽 골에서 남남동(골·벼랑)', 3270, 2165, 67.5, 1.6, 0),
                         ('남쪽에서 북쪽(벼랑 남쪽 끝·못2)', 3330, 2640, -90, 1.6, 0), ('구멍 테두리에서 동쪽(둑 여부)', 3290, 2300, 0, 1.6, 0),
                         ('못1 남동쪽 낮은 땅에서 서쪽 벼랑 면', 3480, 2420, 190, 1.6, 0), ('북동 들 30칸 위에서 남서쪽 내려다봄(벼랑 전체)', 3500, 2200, 135, 30, -12)], '가운데들_정본검토_빈1_눈높이.png')
        eye_pair('빈2', [('망루 옆에서 동쪽(구릉들)', 1997, 2175, 0, 1.6, 0), ('망루 옆 땅에서 14칸 위로 떠서 동쪽', 1997, 2175, 0, 14, -6),
                         ('남쪽 성문에서 북쪽', 2320, 2585, -90, 1.6, 0)], '가운데들_정본검토_빈2_눈높이.png')
