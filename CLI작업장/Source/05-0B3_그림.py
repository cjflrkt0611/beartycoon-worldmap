"""05-0B3 그림(판독 열 근사 — 실제 게임 화면 아님). 왼쪽 전 / 오른쪽 후.
 (1) 바이옴 지도 전후(묶음 X1824–4176 Z400–4176, 1픽셀 = 4블록) + 황혼 확대(1픽셀 = 2블록)  (2) 세 재질 지도 전후(흰 안산암·보라 회백토·주황 거친 흙)
 (3) 수관 걷은 바닥 전후(묶음 + 확대 1블록 = 2픽셀)  (4) 눈높이 전후 12자리
출력: Preview/05-0B3_*.png, QA/05-0B3_그림좌표.json. 실행: python -I Source/05-0B3_그림.py"""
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
J = json.loads((ED/'05-0B3_설계.json').read_text(encoding='utf8')); Z = np.load(ED/'05-0B3_설계.npz')
w = J['창']; WX0, WZ0, WX1, WZ1 = w['x0'], w['z0'], w['x1'], w['z1']
A, na, ba = load_read('05-0B3_전'); B, nb, bb = load_read('05-0B3_적용후')
out = dict(지도=[], 위=[], 눈높이=[])
def side(ims, gap=8):
    c = Image.new('RGB', (sum(i.width for i in ims)+gap*(len(ims)-1), max(i.height for i in ims)), (255, 255, 255)); ox = 0
    for i in ims: c.paste(i, (ox, 0)); ox += i.width+gap
    return c
def biomap(S, bn, s_, step):
    b4 = np.array(bn, dtype=object)[S['bio'][s_][step//2::step, step//2::step]]
    g4 = S['g'][s_][step//2::step, step//2::step].astype(np.float32); gz, gx = np.gradient(g4); sh = np.clip(1.0-0.1*gx/step*4-0.12*gz/step*4, 0.7, 1.2)[..., None]
    rgb = np.array([[BCOL.get(n, (255, 0, 255)) for n in row] for row in b4], np.float32)*sh
    wat = (S['fl'][s_] > S['g'][s_])[step//2::step, step//2::step]
    rgb[wat] = rgb[wat]*0.55 + np.array([40, 70, 160])*0.45
    return Image.fromarray(np.uint8(np.clip(rgb, 0, 255)))
def legend(width, used):
    leg = Image.new('RGB', (width, 34*((len(used)+5)//6)+10), (255, 255, 255)); dl = ImageDraw.Draw(leg); f = font(17)
    for k, n in enumerate(used):
        xx, yy = 10+(k % 6)*(width//6), 8+(k//6)*34; dl.rectangle([xx, yy, xx+24, yy+24], fill=BCOL.get(n, (255, 0, 255)), outline=(0, 0, 0)); dl.text((xx+32, yy+2), n, font=f, fill=(0, 0, 0))
    return leg
def stack(c, leg):
    c2 = Image.new('RGB', (c.width, c.height+leg.height), (255, 255, 255)); c2.paste(c, (0, 0)); c2.paste(leg, (0, c.height)); return c2
SLB = (slice(WZ0, WZ1), slice(WX0, WX1))
for nmf, s_, step, ttl in (('05-0B3_바이옴지도_전후.png', SLB, 4, '1픽셀 = 4블록'), ('05-0B3_바이옴지도_황혼확대.png', (slice(800, 2560), slice(1950, 3500)), 2, '황혼 X1950–3500 Z800–2560, 1픽셀 = 2블록')):
    ims = []
    for nm, S, bn in (('전', A, ba), ('후', B, bb)):
        im = biomap(S, bn, s_, step); label(im, f'B3 바이옴 {nm} ({ttl}, 물 어둡게)', sz=18); ims.append(im)
    c = side(ims)
    used = sorted(set(np.unique(np.array(ba, dtype=object)[A['bio'][s_][2::4, 2::4]])) | set(np.unique(np.array(bb, dtype=object)[B['bio'][s_][2::4, 2::4]])))
    stack(c, legend(c.width, used)).save(PV/nmf); out['지도'].append(nmf)
C3 = {'andesite': (255, 255, 255), 'podzol': (150, 70, 190), 'coarse_dirt': (245, 140, 30)}
def matmap(S, names, s_):
    NN_ = np.array(names, dtype=object); gid = NN_[S['gid'][s_]]; g_ = S['g'][s_]; fl_ = S['fl'][s_]
    lum = {'grass_block': 70, 'gravel': 135, 'stone': 150, 'tuff': 120, 'sand': 200, 'mud': 45, 'moss_block': 95, 'rooted_dirt': 110, 'dirt': 105, 'cobblestone': 140}
    L = np.full(gid.shape, 120, np.int32)
    for k, v in lum.items(): L[gid == k] = v
    L = np.clip(L + ((g_ - np.median(g_))*0.3).astype(np.int32), 0, 230)
    img = np.stack([L*0.85, L, L*0.85], -1).astype(np.uint8)
    img[gid == 'grass_block'] = (70, 105, 55)
    for k, cc in C3.items(): img[gid == k] = cc
    img[gid == 'mud'] = (70, 55, 45); img[gid == 'sand'] = (220, 205, 150)
    sn = (NN_[S['cov'][s_]] == 'snow') | (gid == 'snow_block'); img[sn] = (235, 240, 250)
    wat = fl_ > g_; img[wat] = (60, 100, 190)
    return img
ims = []
for nm, S, n_ in (('전', A, na), ('후', B, nb)):
    im = Image.fromarray(matmap(S, n_, SLB)).resize(((WX1-WX0)//4, (WZ1-WZ0)//4), Image.Resampling.BOX); label(im, f'B3 재질 {nm}  흰 안산암·보라 회백토·주황 거친 흙·회색 돌·초록 잔디·흰 눈', sz=15); ims.append(im)
side(ims).save(PV/'05-0B3_세재질지도_전후.png'); out['지도'].append('05-0B3_세재질지도_전후.png')
def floor(S, n_, b_, s_, scale):
    return render(S['g'][s_], S['gid'][s_], S['cov'][s_], S['top'][s_], S['tid'][s_], S['fl'][s_], S['bio'][s_], n_, b_, scale=scale, canopy=0.0, plants=True)
ims = []
for nm, S, n_, b_ in (('전', A, na, ba), ('후', B, nb, bb)):
    im = floor(S, n_, b_, SLB, 1).resize(((WX1-WX0)//4, (WZ1-WZ0)//4), Image.Resampling.BOX); label(im, f'B3 수관 걷은 바닥 {nm}', sz=18); ims.append(im)
side(ims).save(PV/'05-0B3_위_묶음전체.png'); out['위'].append('05-0B3_위_묶음전체.png')
# 수관 구멍 자리: 청소한 칸(RESET)이 가장 빽빽한 곳(황혼–로비 사이 W11·로비 북쪽)
RS_ = np.zeros((6000, 6000), np.float32); h_, w_ = Z['RESET'].shape; RS_[WZ0:WZ0+h_, WX0:WX0+w_] = Z['RESET']
RMf = region_map()[0]
dens = ndi.uniform_filter(RS_, 120); dens[~np.isin(RMf, [111, 6, 0])] = 0; dens[:1950, :] = 0; dens[2700:, :] = 0
zh, xh = np.unravel_index(np.argmax(dens), dens.shape); HOLE = (int(xh), int(zh))
CROPS = [('황혼체크무늬자리', 2400, 2050), ('황혼부채꼴자리', 3060, 1850), ('수관구멍자리', HOLE[0]-150, HOLE[1]-150), ('단풍4칸점자리', 2657, 1858),
         ('황혼북쪽눈경계', 2340, 860), ('로비고원', 3000, 2950), ('로비산록', 2300, 3050), ('서쪽경계_B2', 1900, 1200), ('서쪽경계_B1', 1900, 2700), ('r47_쌍둥이산동쪽', 2100, 3650)]
for nm, x, z in CROPS:
    s_ = (slice(z, z+300), slice(x, x+300)); ims = []
    for snm, S, n_, b_ in (('전', A, na, ba), ('후', B, nb, bb)):
        im = floor(S, n_, b_, s_, 2); label(im, f'{nm} {snm}  X{x}–{x+300} Z{z}–{z+300}', sz=16); ims.append(im)
    fn = f'05-0B3_위_{nm}.png'; side(ims).save(PV/fn); out['위'].append(fn)
    ims = []
    for snm, S, n_ in (('전', A, na), ('후', B, nb)):
        im = Image.fromarray(matmap(S, n_, s_)).resize((600, 600), Image.Resampling.NEAREST); label(im, f'{nm} 재질 {snm}', sz=16); ims.append(im)
    fn = f'05-0B3_재질_{nm}.png'; side(ims).save(PV/fn); out['위'].append(fn)
g = A['g']; land = (g > -64) & (A['fl'] <= g)
def full(k):
    a = np.zeros((6000, 6000), bool); h, w_ = Z[k].shape; a[WZ0:WZ0+h, WX0:WX0+w_] = Z[k]; return a
EDITf = full('EDIT'); ZMf = full('ZM')
bnB = np.array(bb, dtype=object); NB = np.array(nb, dtype=object)
LEAFB = [n for n in nb if 'leaves' in n]
def pick(seed, cond, r=120):
    x0, z0 = seed; s_ = (slice(z0-r, z0+r), slice(x0-r, x0+r))
    m = cond(s_) & ZMf[s_] & land[s_] & ~np.isin(NB[B['tid'][s_]], LEAFB)
    zz, xx = np.nonzero(m)
    if not len(zz): return seed
    k = np.argmin((zz-r)**2 + (xx-r)**2); return (int(xx[k])+x0-r, int(zz[k])+z0-r)
def bio_is(*names): return lambda s_: np.isin(bnB[B['bio'][s_]], names)
ANY = lambda s_: np.ones(g[s_].shape, bool)
sunf = bio_is('sunflower_plains')
zs_, xs_ = np.nonzero(np.isin(bnB[B['bio'][WZ0:WZ1, WX0:WX1]], ['sunflower_plains']))
SUNC = (int(np.median(xs_))+WX0, int(np.median(zs_))+WZ0) if len(zs_) else (3000, 2600)
VIEWS = [('황혼체크무늬자리', (2600, 2250), ANY, (0, -1)),
         ('황혼부채꼴자리', (3200, 2000), ANY, (-1, -0.2)),
         ('로비고원_meadow', (3150, 3060), bio_is('meadow'), (1, 0.3)),
         ('로비산록_plains', (2470, 3150), bio_is('plains'), (1, 0)),
         ('황혼로비_수관구멍자리', HOLE, ANY, (0, -1)),
         ('단풍4칸점자리', (2807, 2008), ANY, (0.3, -1)),
         ('황혼북쪽눈경계', (2488, 1060), ANY, (0, -1)),
         ('서쪽경계_B2쪽(X2048 Z1300)', (2080, 1300), ANY, (-1, 0)),
         ('서쪽경계_B1쪽(X2048 Z2800)', (2080, 2800), ANY, (-1, 0)),
         ('r47_쌍둥이산동쪽', (2420, 3800), ANY, (-1, -0.1)),
         ('로비바깥_sunflower', SUNC, sunf, (1, 0.5)),
         ('황혼안쪽_단풍', (2650, 1350), ANY, (1, 0.2))]
for nm, seed, cond, look in VIEWS:
    x, z = pick(seed, cond)
    dx, dz = look
    cy = float(g[z, x]) + 2.6
    yaw = (np.degrees(np.arctan2(-dx, dz))) % 360
    ims = []
    for snm, S, n_, b_ in (('전', A, na, ba), ('후', B, nb, bb)):
        im = render_eye(S, n_, b_, (x+0.5, z+0.5, cy), (dx, dz)); label(im, f'{nm}  {snm}', sz=17); ims.append(im)
    label(ims[1], f'/tp @s {x} {int(g[z, x])+1} {z} {yaw:.0f} 10', xy=(6, 400), sz=15)
    fn = f'05-0B3_눈높이_{nm}.png'; side(ims, 6).save(PV/fn)
    out['눈높이'].append(dict(그림=fn, 이름=nm, x=x, y=int(g[z, x])+1, z=z, yaw=round(float(yaw)), 바이옴_전=str(np.array(ba, dtype=object)[A['bio'][z, x]]), 바이옴_후=str(bnB[B['bio'][z, x]]),
                           바닥_후=str(NB[B['gid'][z, x]]), 덮개_후=str(NB[B['cov'][z, x]])))
    print(nm, x, z, flush=True)
out['수관구멍자리'] = HOLE; out['sunflower중심'] = SUNC
(QA/'05-0B3_그림좌표.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
print('끝', len(out['지도']), len(out['위']), len(out['눈높이']))
