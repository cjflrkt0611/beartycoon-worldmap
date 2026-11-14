"""03-2B1 보정 그림(읽기만). 전 = 03-2A 판독(원본 W07), 후 = 03-2B1보정 재판독.
1) 전후 확대 타일(자기 검사): 유형별 범위를 600×400블록 격자로 나눠 바닥 변경 100열 이상 또는 바이옴 변경 2,000열 이상인 칸만
   1블록 = 2픽셀로 전(위)·후(아래) 렌더. 지면이 보이게 수관은 반투명(35%), 줄기는 점 → Preview/03-2B1보정_타일_<유형>_X####_Z####.png
2) 문제 1–5 위치 확대(게임처럼 수관 포함, 위 = 원본, 가운데 = 0011, 아래 = 보정) → Preview/03-2B1보정_문제{1..5}.png
3) 0011 눈높이 9장 중 0011과 달라진 지점(시야 300블록 안 바닥·바이옴 차이)만 다시 → Preview/03-2B1보정_눈높이_*.png, 관문 2 눈높이는 문제5 그림 안
좌표: QA/03-2B1보정_그림좌표.json
실행: python -I Source/03-2B1보정_그림.py"""
import sys, json
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import numpy as np
from scipy import ndimage as ndi
from PIL import Image, ImageDraw, ImageFont
from b21_접경 import *
ED = WS/'Editing'; PV = WS/'Preview'; QA = WS/'QA'; ROOT = WS.parent
FONT = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 18); FONTS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 14)
def load(npz, nfile, bfile):
    D = np.load(ED/npz); n = json.loads((ED/nfile).read_text(encoding='utf8')); b = json.loads((ED/bfile).read_text(encoding='utf8'))
    return dict(g=D['g'].astype(np.int32), gid=D['gid'], cov=D['cov'], top=D['top'].astype(np.int32), tid=D['tid'], bio=D['bio'], fl=D['fl'], names=n, bnames=b)
S0 = load('03-2A_판독.npz', '03-2A_블록이름.json', '03-2A_바이옴이름.json')
S1 = load('03-2B1보정_저장후판독.npz', '03-2B1보정_저장후_블록이름.json', '03-2B1보정_저장후_바이옴이름.json')
S00 = load('03-2B1_저장후판독.npz', '03-2B1_저장후_블록이름.json', '03-2B1_저장후_바이옴이름.json')   # 0011 저장본(바뀐 지점 판단·대조용)
M = np.load(ED/'03-2A_측정.npz'); p = M['p'].astype(np.float32); pair = M['pair']; own = M['own']
wz = np.load(ROOT/'통합월드_W07/Editing/01_W구역_W05.npz')['mask']
DOM = domains(wz, pair); ANY = DOM['TT'] | DOM['TW'] | DOM['VT']
CH = np.load(ED/'03-2B1보정_검수.npz'); chg = CH['chg_floor']; chgB = CH['dbio']; Z = np.load(ED/'03-2B1보정_설계.npz'); GM = Z['gm']
H, W = p.shape
BASE = {'grass_block': (110, 170, 70), 'dirt': (134, 96, 67), 'podzol': (110, 80, 45), 'coarse_dirt': (120, 88, 60), 'gravel': (135, 128, 125), 'clay': (160, 165, 178),
        'stone': (125, 125, 125), 'andesite': (136, 136, 138), 'cobblestone': (115, 115, 115), 'mossy_cobblestone': (100, 120, 95), 'tuff': (108, 109, 102),
        'smooth_basalt': (72, 72, 78), 'basalt': (80, 80, 86), 'blackstone': (42, 36, 42), 'snow_block': (245, 250, 252), 'snow': (240, 246, 250), 'powder_snow': (245, 250, 252),
        'ice': (150, 185, 240), 'packed_ice': (140, 175, 235), 'blue_ice': (120, 160, 240), 'sand': (219, 207, 160), 'red_sand': (190, 103, 33), 'sandstone': (216, 203, 155),
        'dirt_path': (148, 122, 66), 'water': (55, 90, 190), 'mud': (60, 57, 61), 'moss_block': (89, 109, 45), 'calcite': (223, 224, 220), 'diorite': (188, 188, 188),
        'granite': (149, 103, 85), 'deepslate': (80, 80, 82), 'terracotta': (152, 94, 67), 'obsidian': (20, 18, 30), 'magma_block': (140, 60, 20),
        'oak_log': (105, 85, 50), 'dark_oak_log': (60, 45, 25), 'spruce_log': (60, 45, 30), 'birch_log': (215, 215, 205), 'dark_oak_wood': (60, 45, 25),
        'leaf_litter': (150, 100, 50), 'short_grass': (110, 170, 70), 'fern': (100, 150, 70), 'tall_grass': (110, 170, 70)}
FOL = {'maple': (190, 60, 40), 'copper': (200, 110, 50), 'amber': (215, 165, 50), 'russet': (160, 70, 45), 'olive': (130, 140, 60), 'forest': (80, 140, 50), 'plains': (100, 160, 60),
       'taiga': (70, 120, 80), 'snowy_taiga': (70, 110, 90), 'snowy_plains': (80, 120, 100), 'windswept_hills': (90, 135, 90), 'pale_garden': (140, 145, 130),
       'frozen_peaks': (90, 120, 110), 'snowy_slopes': (90, 120, 110), 'ocean': (80, 130, 60)}
GRS = {'maple': (150, 150, 70), 'copper': (160, 150, 70), 'amber': (170, 160, 70), 'russet': (140, 130, 70), 'olive': (130, 150, 70), 'forest': (95, 165, 70), 'plains': (120, 180, 80),
       'taiga': (110, 160, 95), 'snowy_taiga': (125, 165, 140), 'snowy_plains': (125, 165, 140), 'windswept_hills': (120, 165, 115), 'pale_garden': (150, 160, 145)}
def color_tables(S):
    n = S['names']; bn = S['bnames']
    base = np.array([BASE.get(x, (150, 40, 150) if not ('leaves' in x or x.endswith('_log')) else (90, 140, 60)) for x in n], np.float32)
    isleaf = np.array(['leaves' in x for x in n]); isgrass = np.array([x in ('grass_block', 'short_grass', 'fern', 'tall_grass') for x in n])
    spr = np.array(['spruce_leaves' in x for x in n]); birch = np.array(['birch_leaves' in x for x in n])
    fol = np.array([FOL.get(b, (90, 140, 60)) for b in bn], np.float32); grs = np.array([GRS.get(b, (110, 170, 70)) for b in bn], np.float32)
    islog = np.array([x.endswith('_log') or x.endswith('_wood') for x in n])
    return base, isleaf, isgrass, spr, birch, fol, grs, islog
def surf_color(S, sl):
    base, isleaf, isgrass, spr, birch, fol, grs, islog = color_tables(S)
    tid = S['tid'][sl].astype(np.int32); gid = S['gid'][sl].astype(np.int32); cov = S['cov'][sl].astype(np.int32); bio = S['bio'][sl].astype(np.int32)
    n = S['names']; snowc = n.index('snow') if 'snow' in n else -1; lit = n.index('leaf_litter') if 'leaf_litter' in n else -1
    col = base[gid].copy()
    col[isgrass[gid]] = grs[bio[isgrass[gid]]]
    col[cov == snowc] = BASE['snow']; col[cov == lit] = col[cov == lit]*0.5+np.array(BASE['leaf_litter'])*0.5
    lf = isleaf[tid]
    c2 = fol[bio]; c2[spr[tid]] = (55, 90, 65); c2[birch[tid]] = (120, 160, 70)
    col[lf] = c2[lf]
    return col, lf
def topdown(S, box, step, outline=None):
    x0, z0, x1, z1 = box; sl = np.s_[z0:z1:step, x0:x1:step]
    col, lf = surf_color(S, sl)
    t = S['top'][sl].astype(np.float32)
    sh = np.clip(1+0.05*(np.roll(t, 1, 0)-t)/step+0.03*(np.roll(t, 1, 1)-t)/step, 0.65, 1.3)
    col = col*sh[..., None]
    wat = S['fl'][sl] > S['g'][sl]; col[wat] = BASE['water']
    out = ~ANY[sl]; col[out] = col[out]*0.6+40
    img = np.clip(col, 0, 255).astype(np.uint8)
    if outline is not None:
        o = outline[sl]; e = o & ~ndi.binary_erosion(o); img[e] = (255, 60, 200)
    return Image.fromarray(img)
def label(img, text, sub=None):
    d = ImageDraw.Draw(img); d.rectangle([0, 0, img.width, 26], fill=(0, 0, 0)); d.text((6, 2), text, font=FONT, fill=(255, 255, 255))
    if sub: d.text((6, img.height-22), sub, font=FONTS, fill=(255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0))
    return img
def pair_img(a, b, ta, tb, sub=None):
    a = label(a, ta, sub); b = label(b, tb, sub)
    c = Image.new('RGB', (a.width+b.width+8, max(a.height, b.height)), (20, 20, 20)); c.paste(a, (0, 0)); c.paste(b, (a.width+8, 0)); return c
def render_eye(S, cam, look, Wd=800, Hd=450, fov=70, maxd=420, pitch=-0.10):
    base, isleaf, isgrass, spr, birch, fol, grs, islog = color_tables(S)
    cx, cz, cy = cam; dx, dz = look
    n_ = np.hypot(dx, dz); dx, dz = dx/n_, dz/n_
    img = np.zeros((Hd, Wd, 3), np.float32); filled = np.zeros((Hd, Wd), bool)
    sky = np.linspace(0, 1, Hd)[:, None]
    skyc = (np.array([150, 190, 235])*(1-sky)+np.array([205, 220, 235])*sky)
    ang = np.radians(np.linspace(-fov/2, fov/2, Wd))
    ca, sa = np.cos(ang), np.sin(ang)
    rx = dx*ca - dz*sa; rz = dz*ca + dx*sa
    focal = (Wd/2)/np.tan(np.radians(fov/2)); horizon = Hd/2 - pitch*focal
    rows = np.arange(Hd)[:, None]
    n = S['names']; snowc = n.index('snow') if 'snow' in n else -1
    d = 1.0
    while d < maxd:
        x = np.clip((cx+rx*d).astype(np.int32), 0, W-1); z = np.clip((cz+rz*d).astype(np.int32), 0, H-1)
        g = S['g'][z, x].astype(np.float32); top = S['top'][z, x].astype(np.float32)
        gid = S['gid'][z, x].astype(np.int32); cov = S['cov'][z, x].astype(np.int32); tid = S['tid'][z, x].astype(np.int32); bio = S['bio'][z, x].astype(np.int32)
        wat = S['fl'][z, x] > S['g'][z, x]
        dist = d*np.cos(ang)
        def scr(yv): return horizon - (yv-cy)/dist*focal
        # 지면
        gc = base[gid].copy(); gg = isgrass[gid]; gc[gg] = grs[bio[gg]]
        gc[cov == snowc] = BASE['snow']
        gc[wat] = BASE['water']; gtop = np.where(wat, S['fl'][z, x].astype(np.float32)+1, g+1)
        # 경사 음영
        x2 = np.clip(x+1, 0, W-1); z2 = np.clip(z+1, 0, H-1)
        shade = np.clip(1+0.08*(S['g'][z, x2]-g)+0.10*(S['g'][z2, x]-g), 0.6, 1.25)
        gc = gc*shade[:, None]
        fog = min(1.0, d/maxd)**1.3
        t_s = scr(gtop); b_s = np.full(Wd, Hd, np.float32)
        m = (rows >= t_s[None, :]) & (rows < b_s[None, :]) & ~filled
        col = gc*(1-fog)+skyc[np.clip(t_s.astype(int), 0, Hd-1)]*fog if False else gc*(1-fog)+np.array([200, 215, 230])*fog
        img[m] = np.broadcast_to(col[None], (Hd, Wd, 3))[m]
        # 수관·줄기
        lf = isleaf[tid] & (top > g+1)
        if lf.any():
            fc = fol[bio].copy(); fc[spr[tid]] = (50, 85, 60); fc[birch[tid]] = (120, 160, 70)
            crown_lo = np.maximum(g+3, top-5)
            t2 = scr(top+1); b2 = scr(crown_lo)
            m2 = (rows >= t2[None, :]) & (rows < b2[None, :]) & lf[None, :] & ~filled
            # 잎 질감
            tex = 0.85+0.3*((np.arange(Hd)[:, None]*7+np.arange(Wd)[None, :]*13+int(d)) % 5 == 0)
            c2 = fc*(1-fog)+np.array([200, 215, 230])*fog
            img[m2] = (np.broadcast_to(c2[None], (Hd, Wd, 3))*tex[..., None])[m2]
            filled |= m2
        tr = islog[cov]
        if tr.any():
            t3 = scr(np.maximum(top-4, g+3)); b3 = scr(g+1)
            m3 = (rows >= t3[None, :]) & (rows < b3[None, :]) & tr[None, :] & ~filled
            c3 = base[cov]*(1-fog)+np.array([200, 215, 230])*fog
            img[m3] = np.broadcast_to(c3[None], (Hd, Wd, 3))[m3]
            filled |= m3
        filled |= m
        d += 0.5 if d < 30 else (1.0 if d < 120 else 2.0)
    img[~filled] = np.broadcast_to(skyc[:, None, :], (Hd, Wd, 3))[~filled]
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))

def tile_img(S, box, alpha=0.35):
    x0, z0, x1, z1 = box; sl = np.s_[z0:z1, x0:x1]
    base, isleaf, isgrass, spr, birch, fol, grs, islog = color_tables(S)
    gid = S['gid'][sl].astype(np.int32); cov = S['cov'][sl].astype(np.int32); bio = S['bio'][sl].astype(np.int32); tid = S['tid'][sl].astype(np.int32)
    n = S['names']; snowc = n.index('snow') if 'snow' in n else -1; lit = n.index('leaf_litter') if 'leaf_litter' in n else -1
    col = base[gid].copy(); gg = isgrass[gid]; col[gg] = grs[bio[gg]]
    col[cov == snowc] = BASE['snow']; col[cov == lit] = col[cov == lit]*0.5+np.array(BASE['leaf_litter'])*0.5
    g = S['g'][sl].astype(np.float32)
    sh = np.clip(1+0.07*(np.roll(g, 1, 0)-g)+0.05*(np.roll(g, 1, 1)-g), 0.6, 1.3); col = col*sh[..., None]
    lf = isleaf[tid] & (S['top'][sl] > S['g'][sl]+1)
    c2 = fol[bio]; c2[spr[tid]] = (55, 90, 65); c2[birch[tid]] = (120, 160, 70)
    col[lf] = col[lf]*(1-alpha)+c2[lf]*alpha
    col[islog[cov]] = (40, 28, 18)
    col[S['fl'][sl] > S['g'][sl]] = BASE['water']
    out = ~ANY[sl]; col[out] = col[out]*0.6+40
    return Image.fromarray(np.clip(col, 0, 255).astype(np.uint8)).resize(((x1-x0)*2, (z1-z0)*2), Image.NEAREST)
TILES = []
for _f in list(PV.glob('03-2B1보정_타일_*.png'))+list(PV.glob('03-2B1보정_눈높이_*.png')): _f.unlink()   # 이 스크립트가 전에 만든 그림만 지우고 다시 만든다
for t, (bx0, bz0, bx1, bz1) in (('TT', (2700, 60, 4300, 1960)), ('TW', (3860, 60, 5900, 2000)), ('VT', (380, 80, 2800, 2400))):
    for z0 in range(bz0, bz1, 400):
        for x0 in range(bx0, bx1, 600):
            box = (x0, z0, min(x0+600, bx1, W), min(z0+400, bz1, H))
            sl = np.s_[box[1]:box[3], box[0]:box[2]]
            nf = int((chg[sl] & DOM[t][sl]).sum()); nb = int((chgB[sl] & DOM[t][sl]).sum())
            if nf < 100 and nb < 2000: continue
            TILES.append((t, box, nf, nb))
for t, box, nf, nb in TILES:
    a = label(tile_img(S0, box), f'전(원본) X{box[0]}–{box[2]} Z{box[1]}–{box[3]}  1블록=2픽셀  [{t}]')
    b = label(tile_img(S1, box), f'후(B1 보정)  바닥 변경 {nf}열 · 바이옴 변경 {nb}열')
    c = Image.new('RGB', (a.width, a.height+b.height+8), (20, 20, 20)); c.paste(a, (0, 0)); c.paste(b, (0, a.height+8))
    c.save(PV/f'03-2B1보정_타일_{t}_X{box[0]:04d}_Z{box[1]:04d}.png')
print('타일', len(TILES))
# ---------------- 문제 1–5 ----------------
PROB = {1: ((3850, 40, 4450, 330), '북쪽 해안 눈 비탈'), 2: ((3900, 1210, 4250, 1320), 'W3 서쪽 사각 눈 녹음'), 3: ((3750, 1210, 4000, 1310), 'W2 남쪽 직선 눈 경계'),
        4: ((1750, 1880, 1900, 1930), 'W11 화산 4×4 격자 암반')}
for k, (box, nm) in PROB.items():
    sc = 2 if (box[2]-box[0]) > 300 else 4
    ims = []
    for S_, tag in ((S0, '전(원본)'), (S00, '0011'), (S1, '보정')):
        im = topdown(S_, box, 1).resize(((box[2]-box[0])*sc, (box[3]-box[1])*sc), Image.NEAREST)
        ims.append(label(im, f'문제 {k} {nm} — {tag}', f'X{box[0]}–{box[2]} Z{box[1]}–{box[3]}'))
    c = Image.new('RGB', (ims[0].width, sum(i.height for i in ims)+16), (20, 20, 20)); y = 0
    for im in ims: c.paste(im, (0, y)); y += im.height+8
    c.save(PV/f'03-2B1보정_문제{k}.png')
GT = json.loads((QA/'03-2B1보정_설계수치.json').read_text(encoding='utf8'))['관문']
g2 = [x for x in GT if x['번호'] == 2][0]; X0, Z0, X1, Z1 = g2['상자']; pad = 30
box = (X0-pad, Z0-pad, X1+pad, Z1+pad)
ims = [label(topdown(S_, box, 1).resize(((box[2]-box[0])*4, (box[3]-box[1])*4), Image.NEAREST), f'문제 5 관문 2 — {tag}(위)') for S_, tag in ((S0, '전'), (S00, '0011'), (S1, '보정'))]
cxg, czg = (X0+X1)//2, Z1+45
cy = float(S1['g'][czg, cxg])+1.62+6
eyes = [label(render_eye(S_, (cxg, czg, cy), (0, -1), maxd=260, pitch=0.05), f'관문 2 {tag}(눈높이, 북쪽)', f'/tp {cxg} {int(cy-6)} {czg}  yaw 180') for S_, tag in ((S0, '전'), (S00, '0011'), (S1, '보정'))]
Wd = max(sum(i.width for i in ims)+16, sum(i.width for i in eyes)+16)
c = Image.new('RGB', (Wd, max(i.height for i in ims)+max(i.height for i in eyes)+8), (20, 20, 20)); x = 0
for im in ims: c.paste(im, (x, 0)); x += im.width+8
x = 0; y = max(i.height for i in ims)+8
for im in eyes: c.paste(im, (x, y)); x += im.width+8
c.save(PV/'03-2B1보정_문제5.png')
print('문제 그림')
# ---------------- 눈높이(바뀐 지점만) ----------------
VIEWS = []
V0 = json.loads((QA/'03-2B1_그림좌표.json').read_text(encoding='utf8'))
nm1 = np.array(S1['names'], dtype=object); nm0 = np.array(S00['names'], dtype=object)
bn1 = np.array(S1['bnames'], dtype=object); bn0 = np.array(S00['bnames'], dtype=object)
for v in V0:
    if '관문' in v['접경']: continue
    x, z, yaw = v['x'], v['z'], v['yaw']
    lx, lz = -np.sin(np.radians(yaw)), np.cos(np.radians(yaw))
    sl = np.s_[max(z-300, 0):min(z+300, H), max(x-300, 0):min(x+300, W)]
    zz, xx = np.mgrid[sl]
    dx, dz = xx-x, zz-z; dist = np.hypot(dx, dz)
    cone = (dist < 300) & ((dx*lx+dz*lz) > np.cos(np.radians(40))*np.maximum(dist, 1e-6))
    d = (nm1[S1['gid'][sl]] != nm0[S00['gid'][sl]]) | (nm1[S1['cov'][sl]] != nm0[S00['cov'][sl]]) | (bn1[S1['bio'][sl]] != bn0[S00['bio'][sl]])
    nd = int((d & cone).sum())
    rec = dict(v); rec['0011과다른칸_시야300'] = nd
    if nd == 0:
        rec['다시그림'] = False; VIEWS.append(rec); continue
    cy = float(max(S1['g'][z, x], S0['g'][z, x]))+1.62+3
    a = render_eye(S0, (x, z, cy), (lx, lz)); b = render_eye(S1, (x, z, cy), (lx, lz))
    fn = v['그림'].replace('03-2B1_', '03-2B1보정_')
    pair_img(a, b, f"{v['접경']} {v['지점']} 전(원본)", f"{v['접경']} {v['지점']} 후(보정)", f"/tp {x} {int(cy-3)} {z}  (yaw {yaw}°, 눈높이+3, 0011과 다른 칸 {nd})").save(PV/fn)
    rec['다시그림'] = True; rec['그림'] = fn; VIEWS.append(rec); print(fn, nd)
VIEWS.append(dict(그림='03-2B1보정_문제5.png', 접경='관문2', 지점='남쪽에서 북쪽', x=cxg, y=int(S1['g'][czg, cxg])+1, z=czg, yaw=180))
(QA/'03-2B1보정_그림좌표.json').write_text(json.dumps(dict(타일=[dict(유형=t, 상자=b, 바닥변경=nf, 바이옴변경=nb) for t, b, nf, nb in TILES], 눈높이=VIEWS), ensure_ascii=False, indent=1, default=int), encoding='utf8')
print('끝')
