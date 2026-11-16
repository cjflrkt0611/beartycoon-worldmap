"""05-0B5 그림(판독 열 근사 — 실제 게임 화면 아님, 날씨·하늘색 없음). 왼쪽 전 / 오른쪽 후.
 (1) 바이옴 지도 전후(묶음 X1456–6000 Z1968–6000, 1픽셀 = 4블록) + 사막·섬 확대(1픽셀 = 2블록)  (2) 세 재질(+테라코타) 지도 전후
 (3) 수관 걷은 바닥 전후(묶음 + 확대 1블록 = 2픽셀)  (4) 눈높이 전후 15자리
출력: Preview/05-0B5_*.png, QA/05-0B5_그림좌표.json. 실행: python -I Source/05-0B5_그림.py"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from b50_공통 import *
from b50_그림 import label, render, font
src = (Path(__file__).resolve().parent/'05-0A2_그림.py').read_text(encoding='utf8'); src = src[:src.index('ST = [')]
G2 = {'__file__': str(Path(__file__).resolve().parent/'05-0A2_그림.py')}; exec(compile(src, '05-0A2_그림_함수', 'exec'), G2); render_eye = G2['render_eye']
src3 = (Path(__file__).resolve().parent/'05-0A_그림.py').read_text(encoding='utf8'); i0 = src3.index('BCOL = {'); i1 = src3.index('\n', src3.index("'?': (0, 0, 0)}"))
G3 = {}; exec(src3[i0:i1], G3); BCOL = G3['BCOL']
BCOL.update({'lukewarm_ocean': (40, 110, 200), 'deep_lukewarm_ocean': (30, 85, 170), 'warm_ocean': (70, 175, 225), 'wooded_badlands': (150, 100, 50), 'sparse_jungle': (80, 170, 60),
             'badlands': (205, 105, 55), 'savanna': (185, 175, 80), 'desert': (235, 215, 120), 'beach': (230, 220, 160)})
J = json.loads((ED/'05-0B5_설계.json').read_text(encoding='utf8')); Z = np.load(ED/'05-0B5_설계.npz')
w = J['창']; WX0, WZ0, WX1, WZ1 = w['x0'], w['z0'], w['x1'], w['z1']
A, na, ba = load_read('05-0B5_전'); B, nb, bb = load_read('05-0B5_적용후')
out = dict(지도=[], 위=[], 눈높이=[])
def side(ims, gap=8):
    c = Image.new('RGB', (sum(i.width for i in ims)+gap*(len(ims)-1), max(i.height for i in ims)), (255, 255, 255)); ox = 0
    for i in ims: c.paste(i, (ox, 0)); ox += i.width+gap
    return c
def biomap(S, bn, s_, step):
    b4 = np.array(bn, dtype=object)[S['bio'][s_][step//2::step, step//2::step]]
    g4 = S['g'][s_][step//2::step, step//2::step].astype(np.float32); gz, gx = np.gradient(g4); sh = np.clip(1.0-0.1*gx/step*4-0.12*gz/step*4, 0.7, 1.2)[..., None]
    rgb = np.array([[BCOL.get(n.split(':')[-1], (255, 0, 255)) for n in row] for row in b4], np.float32)*sh
    wat = (S['fl'][s_] > S['g'][s_])[step//2::step, step//2::step]
    rgb[wat] = rgb[wat]*0.7 + np.array([40, 70, 160])*0.3
    return Image.fromarray(np.uint8(np.clip(rgb, 0, 255)))
def legend(width, used):
    leg = Image.new('RGB', (width, 34*((len(used)+5)//6)+10), (255, 255, 255)); dl = ImageDraw.Draw(leg); f = font(17)
    for k, n in enumerate(used):
        xx, yy = 10+(k % 6)*(width//6), 8+(k//6)*34; dl.rectangle([xx, yy, xx+24, yy+24], fill=BCOL.get(n.split(':')[-1], (255, 0, 255)), outline=(0, 0, 0)); dl.text((xx+32, yy+2), n, font=f, fill=(0, 0, 0))
    return leg
def stack(c, leg):
    c2 = Image.new('RGB', (c.width, c.height+leg.height), (255, 255, 255)); c2.paste(c, (0, 0)); c2.paste(leg, (0, c.height)); return c2
SLB = (slice(WZ0, WZ1), slice(WX0, WX1))
for nmf, s_, step, ttl in (('05-0B5_바이옴지도_전후.png', SLB, 4, '1픽셀 = 4블록'), ('05-0B5_바이옴지도_사막확대.png', (slice(2400, 4400), slice(4000, 6000)), 2, '사막 X4000–6000 Z2400–4400, 1픽셀 = 2블록'),
                           ('05-0B5_바이옴지도_섬확대.png', (slice(4050, 5450), slice(2750, 4200)), 2, '네 섬 X2750–4200 Z4050–5450, 1픽셀 = 2블록')):
    ims = []
    for nm, S, bn in (('전', A, ba), ('후', B, bb)):
        im = biomap(S, bn, s_, step); label(im, f'B5 바이옴 {nm} ({ttl}, 물 어둡게)', sz=18); ims.append(im)
    c = side(ims)
    used = sorted(set(np.unique(np.array(ba, dtype=object)[A['bio'][s_][2::4, 2::4]])) | set(np.unique(np.array(bb, dtype=object)[B['bio'][s_][2::4, 2::4]])))
    stack(c, legend(c.width, used)).save(PV/nmf); out['지도'].append(nmf)
C3 = {'andesite': (255, 255, 255), 'podzol': (150, 70, 190), 'coarse_dirt': (245, 140, 30)}
TC = {'terracotta': (165, 95, 65), 'red_terracotta': (140, 50, 40), 'orange_terracotta': (200, 110, 40), 'yellow_terracotta': (200, 160, 50), 'white_terracotta': (215, 190, 175),
      'light_gray_terracotta': (150, 120, 110), 'brown_terracotta': (90, 60, 40), 'red_sand': (200, 110, 50)}
def matmap(S, names, s_):
    NN_ = np.array(names, dtype=object); gid = NN_[S['gid'][s_]]; g_ = S['g'][s_]; fl_ = S['fl'][s_]
    lum = {'grass_block': 70, 'gravel': 135, 'stone': 150, 'tuff': 120, 'sand': 200, 'mud': 45, 'moss_block': 95, 'rooted_dirt': 110, 'dirt': 105, 'cobblestone': 140}
    L = np.full(gid.shape, 120, np.int32)
    for k, v in lum.items(): L[gid == k] = v
    L = np.clip(L + ((g_ - np.median(g_))*0.3).astype(np.int32), 0, 230)
    img = np.stack([L*0.85, L, L*0.85], -1).astype(np.uint8)
    img[gid == 'grass_block'] = (70, 105, 55)
    for k, cc in C3.items(): img[gid == k] = cc
    for k, cc in TC.items(): img[gid == k] = cc
    img[gid == 'mud'] = (70, 55, 45); img[gid == 'sand'] = (220, 205, 150); img[gid == 'mossy_cobblestone'] = (90, 120, 80)
    wat = fl_ > g_; img[wat] = (60, 100, 190)
    return img
ims = []
for nm, S, n_ in (('전', A, na), ('후', B, nb)):
    im = Image.fromarray(matmap(S, n_, SLB)).resize(((WX1-WX0)//4, (WZ1-WZ0)//4), Image.Resampling.BOX); label(im, f'B5 재질 {nm}  흰 안산암·보라 회백토·주황 거친 흙·갈색 테라코타(색 테라코타 각 색)·초록 잔디', sz=14); ims.append(im)
side(ims).save(PV/'05-0B5_세재질지도_전후.png'); out['지도'].append('05-0B5_세재질지도_전후.png')
def floor(S, n_, b_, s_, scale):
    return render(S['g'][s_], S['gid'][s_], S['cov'][s_], S['top'][s_], S['tid'][s_], S['fl'][s_], S['bio'][s_], n_, b_, scale=scale, canopy=0.0, plants=True)
ims = []
for nm, S, n_, b_ in (('전', A, na, ba), ('후', B, nb, bb)):
    im = floor(S, n_, b_, SLB, 1).resize(((WX1-WX0)//4, (WZ1-WZ0)//4), Image.Resampling.BOX); label(im, f'B5 수관 걷은 바닥 {nm}', sz=18); ims.append(im)
side(ims).save(PV/'05-0B5_위_묶음전체.png'); out['위'].append('05-0B5_위_묶음전체.png')
CROPS = [('사막외벽바깥_남', 5250, 3950), ('타원고리자리', 4280, 2560), ('테라코타띠자리_동', 5600, 3100), ('붉은모래띠', 5500, 3900), ('사막북쪽_사바나', 4700, 2520),
         ('포니', 2960, 4930), ('멜레멜레', 3680, 4920), ('아칼라', 3560, 4280), ('버려진섬', 2930, 4290), ('로비사막연결', 3850, 2900), ('B4경계_r94', 4750, 2380), ('B1경계_r39', 1700, 4640)]
for nm, x, z in CROPS:
    s_ = (slice(z, z+300), slice(x, x+300)); ims = []
    for snm, S, n_, b_ in (('전', A, na, ba), ('후', B, nb, bb)):
        im = floor(S, n_, b_, s_, 2); label(im, f'{nm} {snm}  X{x}–{x+300} Z{z}–{z+300}', sz=16); ims.append(im)
    fn = f'05-0B5_위_{nm}.png'; side(ims).save(PV/fn); out['위'].append(fn)
    ims = []
    for snm, S, n_ in (('전', A, na), ('후', B, nb)):
        im = Image.fromarray(matmap(S, n_, s_)).resize((600, 600), Image.Resampling.NEAREST); label(im, f'{nm} 재질 {snm}', sz=16); ims.append(im)
    fn = f'05-0B5_재질_{nm}.png'; side(ims).save(PV/fn); out['위'].append(fn)
g = A['g']; land = (g > -64) & (A['fl'] <= g)
def full(k):
    a = np.zeros((6000, 6000), bool); h, w_ = Z[k].shape; a[WZ0:WZ0+h, WX0:WX0+w_] = Z[k]; return a
ZMf = full('ZM'); M5f = full('M5'); APNf = full('APN'); LKf = full('LAKESIDE')
bnB = np.array(bb, dtype=object); NB = np.array(nb, dtype=object); NA = np.array(na, dtype=object)
LEAFB = [n for n in nb if 'leaves' in n]
def pick(seed, cond, r=120):
    x0, z0 = seed; s_ = (slice(z0-r, z0+r), slice(x0-r, x0+r))
    m = cond(s_) & ZMf[s_] & land[s_] & ~np.isin(NB[B['tid'][s_]], LEAFB) & ~np.isin(NB[B['cov'][s_]], [n for n in nb if n not in ('air', 'short_grass', 'short_dry_grass', 'fern', 'leaf_litter', 'bush', 'dead_bush', 'wildflowers')])
    zz, xx = np.nonzero(m)
    if not len(zz): return seed
    k = np.argmin((zz-r)**2 + (xx-r)**2); return (int(xx[k])+x0-r, int(zz[k])+z0-r)
def bio_is(*names): return lambda s_: np.isin(bnB[B['bio'][s_]], names)
def blk_is(*names): return lambda s_: np.isin(NA[A['gid'][s_]], names)
ANY = lambda s_: np.ones(g[s_].shape, bool)
VIEWS = [('사막외벽바깥_남', (5390, 4120), lambda s_: APNf[s_], (0.3, -1)),
         ('타원고리자리', (4430, 2660), ANY, (1, 0.6)),
         ('테라코타띠자리_동', (5780, 3250), lambda s_: APNf[s_], (-1, 0)),
         ('붉은모래띠', (5640, 4030), ANY, (-1, -0.3)),
         ('사바나_사막북서', (4600, 2700), bio_is('savanna'), (1, 0.4)),
         ('사막분지', (4990, 3250), bio_is('desert'), (0, 1)),
         ('포니협곡_고원', (3080, 5100), bio_is('wooded_badlands'), (1, 0.2)),
         ('포니새해변', (3337, 4993), ANY, (0.37, -0.93)),
         ('멜레멜레화원', (3823, 5066), bio_is('meadow'), (1, 0)),
         ('아칼라호수', (3700, 4560), lambda s_: LKf[s_], (0, -1)),
         ('버려진섬', (3077, 4438), bio_is('plains'), (1, 0.3)),
         ('로비사막연결', (3980, 3150), ANY, (1, 0)),
         ('B3경계_r76', (3700, 3450), lambda s_: M5f[s_], (-1, 0.3)),
         ('B4경계_r94', (4900, 2530), lambda s_: M5f[s_], (0, 1)),
         ('B1경계_r39', (1900, 4750), lambda s_: M5f[s_], (1, 0))]
for nm, seed, cond, look in VIEWS:
    x, z = pick(seed, cond)
    dx, dz = look
    cy = float(g[z, x]) + 2.6
    yaw = (np.degrees(np.arctan2(-dx, dz))) % 360
    ims = []
    for snm, S, n_, b_ in (('전', A, na, ba), ('후', B, nb, bb)):
        im = render_eye(S, n_, b_, (x+0.5, z+0.5, cy), (dx, dz)); label(im, f'{nm}  {snm}', sz=17); ims.append(im)
    label(ims[1], f'/tp @s {x} {int(g[z, x])+1} {z} {yaw:.0f} 10', xy=(6, 400), sz=15)
    fn = f'05-0B5_눈높이_{nm}.png'; side(ims, 6).save(PV/fn)
    out['눈높이'].append(dict(그림=fn, 이름=nm, x=x, y=int(g[z, x])+1, z=z, yaw=round(float(yaw)), 바이옴_전=str(np.array(ba, dtype=object)[A['bio'][z, x]]), 바이옴_후=str(bnB[B['bio'][z, x]]),
                           바닥_전=str(NA[A['gid'][z, x]]), 덮개_전=str(NA[A['cov'][z, x]]), 바닥_후=str(NB[B['gid'][z, x]]), 덮개_후=str(NB[B['cov'][z, x]])))
    print(nm, x, z, flush=True)
(QA/'05-0B5_그림좌표.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
print('끝', len(out['지도']), len(out['위']), len(out['눈높이']))
