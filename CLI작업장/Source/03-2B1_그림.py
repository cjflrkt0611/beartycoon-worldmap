"""03-2B1 그림(읽기만): 적용 전(03-2A 판독 = 원본 W07) / 저장 후(03-2B1 재판독) 비교.
1) 위에서 본 전후 재질 지도: W2, W3, W11 화산–황혼 (맨 위 블록 색 + 바이옴 색 + 음영, 나무 수관 포함, 바뀐 바닥 테두리 분홍)
2) 플레이어 눈높이 근접 전후: 접경마다 예고대 시작·관문(혼합대 중앙)·진입대 끝 (흙길 위 지점, 진행 방향을 바라봄)
   — 열 단위 판독(지면·덮개·줄기·수관 최상단)으로 그린 근사 3D(나무 줄기·수관 모양은 단순화)
3) 관문 1·2 전후(위에서 본 확대 + 눈높이)
출력: Preview/03-2B1_*.png, QA/03-2B1_그림좌표.json
실행: python -I Source/03-2B1_그림.py"""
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
S1 = load('03-2B1_저장후판독.npz', '03-2B1_저장후_블록이름.json', '03-2B1_저장후_바이옴이름.json')
M = np.load(ED/'03-2A_측정.npz'); p = M['p'].astype(np.float32); pair = M['pair']; own = M['own']
wz = np.load(ROOT/'통합월드_W07/Editing/01_W구역_W05.npz')['mask']
DOM = domains(wz, pair); ANY = DOM['TT'] | DOM['TW'] | DOM['VT']
CH = np.load(ED/'03-2B1_검수.npz'); chg = CH['chg_floor']; Z = np.load(ED/'03-2B1_설계.npz'); GM = Z['gm']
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
# ---------------- 1) 위에서 본 전후 ----------------
BOX = {'W2': ('TT', (2700, 60, 4300, 1960), 2), 'W3': ('TW', (3860, 60, 5900, 2000), 3), 'W11_화산황혼': ('VT', (380, 80, 2800, 2400), 3)}
for nm, (t, box, st) in BOX.items():
    a = topdown(S0, box, st); b = topdown(S1, box, st, outline=chg & DOM[t])
    pair_img(a, b, f'{nm} 전 (원본 W07)', f'{nm} 후 (B1, 분홍=바닥 바뀐 곳)', f'X{box[0]}–{box[2]} Z{box[1]}–{box[3]}, 1픽셀={st}블록').save(PV/f'03-2B1_전후_위_{nm}.png')
print('위 지도')
# ---------------- 2) 눈높이 ----------------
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
pathm = np.array(S1['names'], dtype=object)[S1['gid']] == 'dirt_path'
ps = ndi.gaussian_filter(np.where(p >= 0, p, 0), 12)
gzp, gxp = np.gradient(ps)
VIEWS = []
for nm, t in (('W2', 'TT'), ('W3', 'TW'), ('W11_화산황혼', 'VT')):
    for tag, pt in (('예고대시작', 0.08), ('관문_혼합대중앙', 0.5), ('진입대끝', 0.92)):
        dom = DOM[t] & (S1['fl'] <= S1['g']) & (np.abs(p-pt) < 0.04) & ~ndi.binary_dilation(own > 0, iterations=24)
        # 흙길 위 지점 우선, 둘레 96칸 안 바뀐 칸이 많은 곳
        cand = dom & pathm
        if cand.sum() < 20: cand = dom
        zz, xx = np.nonzero(cand[::4, ::4]); zz *= 4; xx *= 4
        if len(zz) == 0: continue
        def clear(z, x):   # 카메라 둘레 9칸 안에 나무·구조물이 없어야(전후 모두) 앞이 가리지 않는다
            ok_ = True
            for S_ in (S0, S1):
                w_ = np.s_[max(z-9, 0):z+10, max(x-9, 0):x+10]
                ok_ &= bool(((S_['top'][w_]-S_['g'][w_]) <= 2).all())
            return ok_
        score = np.array([chg[max(z-96, 0):z+96, max(x-96, 0):x+96].mean()+(1.0 if clear(z, x) else -5) for z, x in zip(zz[::7], xx[::7])])
        k = int(np.argmax(score)); z, x = int(zz[::7][k]), int(xx[::7][k])
        lx, lz = float(gxp[z, x]), float(gzp[z, x])
        if abs(lx)+abs(lz) < 1e-6: lx, lz = 1.0, 0.0
        cy = float(max(S1['g'][z, x], S0['g'][z, x]))+1.62+3
        a = render_eye(S0, (x, z, cy), (lx, lz)); b = render_eye(S1, (x, z, cy), (lx, lz))
        ang = (np.degrees(np.arctan2(-lx, lz)) + 360) % 360
        fn = f'03-2B1_눈높이_{nm}_{tag}.png'
        pair_img(a, b, f'{nm} {tag} 전', f'{nm} {tag} 후', f'/tp {x} {int(cy-3)} {z}  (바라보는 방향 yaw {ang:.0f}°, p={p[z, x]:.2f}, 눈높이+3)').save(PV/fn)
        VIEWS.append(dict(그림=fn, 접경=nm, 지점=tag, x=x, y=int(S1['g'][z, x])+1, z=z, yaw=round(float(ang)), p=round(float(p[z, x]), 2)))
        print(fn, x, z)
# ---------------- 3) 관문 ----------------
GT = json.loads((QA/'03-2B1_설계수치.json').read_text(encoding='utf8'))['관문']
for gt in GT:
    X0, Z0, X1, Z1 = gt['상자']; pad = 40
    box = (X0-pad, Z0-pad, X1+pad, Z1+pad)
    a = topdown(S0, box, 1).resize(((box[2]-box[0])*4, (box[3]-box[1])*4), Image.NEAREST)
    b = topdown(S1, box, 1, outline=GM).resize(((box[2]-box[0])*4, (box[3]-box[1])*4), Image.NEAREST)
    pair_img(a, b, f'관문 {gt["번호"]} 전(위)', f'관문 {gt["번호"]} 후(위, 분홍=지형 바뀐 곳)', f'X{X0}–{X1} Z{Z0}–{Z1}').save(PV/f'03-2B1_관문{gt["번호"]}_위.png')
    cxg, czg = (X0+X1)//2, Z1+45
    cy = float(S1['g'][czg, cxg])+1.62+6
    a = render_eye(S0, (cxg, czg, cy), (0, -1), maxd=260, pitch=0.05); b = render_eye(S1, (cxg, czg, cy), (0, -1), maxd=260, pitch=0.05)
    pair_img(a, b, f'관문 {gt["번호"]} 전(눈높이, 북쪽을 봄)', f'관문 {gt["번호"]} 후', f'/tp {cxg} {int(cy-6)} {czg}  yaw 180°(북)').save(PV/f'03-2B1_관문{gt["번호"]}_눈높이.png')
    VIEWS.append(dict(그림=f'03-2B1_관문{gt["번호"]}_눈높이.png', 접경=f'관문{gt["번호"]}', 지점='남쪽에서 북쪽', x=cxg, y=int(S1['g'][czg, cxg])+1, z=czg, yaw=180))
(QA/'03-2B1_그림좌표.json').write_text(json.dumps(VIEWS, ensure_ascii=False, indent=1), encoding='utf8')
print('끝', len(VIEWS))
