"""05-0B1 그림(판독 열 근사 — 실제 게임 화면 아님). 왼쪽 전 / 오른쪽 후.
 (1) 바이옴 지도 전후(묶음, 1픽셀 = 4블록)  (2) 세 재질 지도 전후(묶음, 1픽셀 = 2블록, 흰 안산암·보라 회백토·주황 거친 흙)
 (3) 수관 걷은 바닥 전후(묶음 1픽셀 = 2블록 + 확대 3곳 1블록 = 2픽셀)  (4) 눈높이 전후 10자리(쌍둥이산 산록 층 1은 2자리 따로)
출력: Preview/05-0B1_*.png, QA/05-0B1_그림좌표.json. 실행: python -I Source/05-0B1_그림.py"""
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
J = json.loads((ED/'05-0B1_설계.json').read_text(encoding='utf8')); Z = np.load(ED/'05-0B1_설계.npz')
w = J['창']; WX0, WZ0, WX1, WZ1 = w['x0'], w['z0'], w['x1'], w['z1']
BX0, BZ0, BX1, BZ1 = 0, 2048, 2048, 5120          # 묶음 21리전 바깥 상자
sl = (slice(BZ0, BZ1), slice(BX0, BX1))
A, na, ba = load_read('05-0B1_전'); B, nb, bb = load_read('05-0B1_적용후')
out = dict(지도=[], 위=[], 눈높이=[])
def side(ims, gap=8):
    c = Image.new('RGB', (sum(i.width for i in ims)+gap*(len(ims)-1), max(i.height for i in ims)), (255, 255, 255)); ox = 0
    for i in ims: c.paste(i, (ox, 0)); ox += i.width+gap
    return c
# (1) 바이옴 지도
allb = sorted(set(ba) | set(bb))
def biomap(S, bn):
    b4 = np.array(bn, dtype=object)[S['bio'][sl][2::4, 2::4]]
    g4 = S['g'][sl][2::4, 2::4].astype(np.float32); gz, gx = np.gradient(g4); sh = np.clip(1.0-0.025*gx-0.03*gz, 0.7, 1.2)[..., None]
    rgb = np.array([[BCOL.get(n, (255, 0, 255)) for n in row] for row in b4], np.float32)*sh
    wat = (S['fl'][sl] > S['g'][sl])[2::4, 2::4]; rgb[wat] = rgb[wat]*0.55 + np.array([40, 70, 160])*0.45
    return Image.fromarray(np.uint8(np.clip(rgb, 0, 255))).resize((1024, 1536), Image.Resampling.NEAREST)
ims = []
for nm, S, bn in (('전', A, ba), ('후', B, bb)):
    im = biomap(S, bn); label(im, f'B1 바이옴 {nm} (1픽셀 = 2블록, 물은 어둡게)', sz=22); ims.append(im)
c = side(ims); d = ImageDraw.Draw(c)
used = sorted(set(np.unique(np.array(ba, dtype=object)[A['bio'][sl][2::4, 2::4]])) | set(np.unique(np.array(bb, dtype=object)[B['bio'][sl][2::4, 2::4]])))
leg = Image.new('RGB', (c.width, 40*((len(used)+5)//6)+10), (255, 255, 255)); dl = ImageDraw.Draw(leg); f = font(18)
for k, n in enumerate(used):
    xx, yy = 10+(k % 6)*340, 8+(k//6)*40; dl.rectangle([xx, yy, xx+26, yy+26], fill=BCOL.get(n, (255, 0, 255)), outline=(0, 0, 0)); dl.text((xx+34, yy+2), n, font=f, fill=(0, 0, 0))
c2 = Image.new('RGB', (c.width, c.height+leg.height), (255, 255, 255)); c2.paste(c, (0, 0)); c2.paste(leg, (0, c.height))
c2.save(PV/'05-0B1_바이옴지도_전후.png'); out['지도'].append('05-0B1_바이옴지도_전후.png')
# (2) 세 재질 지도
C3 = {'andesite': (255, 255, 255), 'podzol': (150, 70, 190), 'coarse_dirt': (245, 140, 30)}
def matmap(S, names, s_):
    NN_ = np.array(names, dtype=object); gid = NN_[S['gid'][s_]]; g_ = S['g'][s_]; fl_ = S['fl'][s_]
    lum = {'grass_block': 70, 'gravel': 135, 'stone': 150, 'tuff': 120, 'sand': 200, 'mud': 45, 'moss_block': 95, 'rooted_dirt': 110, 'dirt': 105, 'cobblestone': 140}
    L = np.full(gid.shape, 120, np.int32)
    for k, v in lum.items(): L[gid == k] = v
    L = np.clip(L + ((g_ - np.median(g_))*0.6).astype(np.int32), 0, 230)
    img = np.stack([L*0.85, L, L*0.85], -1).astype(np.uint8)
    for k, cc in C3.items(): img[gid == k] = cc
    img[gid == 'mud'] = (70, 55, 45)
    wat = fl_ > g_; img[wat] = (60, 100, 190)
    return img
ims = []
for nm, S, n_ in (('전', A, na), ('후', B, nb)):
    im = Image.fromarray(matmap(S, n_, sl)).resize((1024, 1536), Image.Resampling.BOX); label(im, f'B1 세 재질 {nm}  흰 안산암·보라 회백토·주황 거친 흙·갈색 진흙', sz=20); ims.append(im)
side(ims).save(PV/'05-0B1_세재질지도_전후.png'); out['지도'].append('05-0B1_세재질지도_전후.png')
# (3) 수관 걷은 바닥: 묶음 전체(축소) + 확대 3곳
def floor(S, n_, b_, s_, scale):
    return render(S['g'][s_], S['gid'][s_], S['cov'][s_], S['top'][s_], S['tid'][s_], S['fl'][s_], S['bio'][s_], n_, b_, scale=scale, canopy=0.0, plants=True)
ims = []
for nm, S, n_, b_ in (('전', A, na, ba), ('후', B, nb, bb)):
    im = floor(S, n_, b_, sl, 1).resize((1024, 1536), Image.Resampling.BOX); label(im, f'B1 수관 걷은 바닥 {nm} (지표 식물 색)', sz=22); ims.append(im)
side(ims).save(PV/'05-0B1_위_묶음전체.png'); out['위'].append('05-0B1_위_묶음전체.png')
CROPS = [('엘프숲', 1250, 2600), ('쌍둥이산산록', 1560, 3560), ('늪가장자리', 760, 3500), ('늪안', 1500, 4400), ('시험구역경계', 1100, 2280)]
for nm, x, z in CROPS:
    s_ = (slice(z, z+300), slice(x, x+300)); ims = []
    for snm, S, n_, b_ in (('전', A, na, ba), ('후', B, nb, bb)):
        im = floor(S, n_, b_, s_, 2); label(im, f'{nm} {snm}  X{x}–{x+300} Z{z}–{z+300}', sz=16); ims.append(im)
    fn = f'05-0B1_위_{nm}.png'; side(ims).save(PV/fn); out['위'].append(fn)
# (4) 눈높이: 조건에 맞는 칸 중 씨앗 좌표에서 가장 가까운 곳
g = A['g']; land = (g > -64) & (A['fl'] <= g)
EDITf = np.zeros((6000, 6000), bool); EDITf[WZ0:WZ1, WX0:WX1] = Z['EDIT']
ROCKf = np.zeros((6000, 6000), bool); ROCKf[WZ0:WZ1, WX0:WX1] = Z['ROCK']
TZf = np.zeros((6000, 6000), bool); TZf[WZ0:WZ1, WX0:WX1] = Z['TZ']
bnB = np.array(bb, dtype=object); NB = np.array(nb, dtype=object)
RM = region_map()[0]
def pick(seed, cond, r=160):
    x0, z0 = seed; s_ = (slice(z0-r, z0+r), slice(x0-r, x0+r))
    m = cond(s_) & EDITf[s_] & land[s_] & (NB[B['cov'][s_]] == 'air') & ~np.isin(NB[B['tid'][s_]], [n for n in nb if 'leaves' in n]) | (cond(s_) & EDITf[s_] & land[s_] & (B['top'][s_] > B['g'][s_]+4))
    m &= (NB[B['cov'][s_]] != 'oak_log')
    zz, xx = np.nonzero(m)
    if not len(zz): return seed
    k = np.argmin((zz-r)**2 + (xx-r)**2); return (int(xx[k])+x0-r, int(zz[k])+z0-r)
def bio_is(*names): return lambda s_: np.isin(bnB[B['bio'][s_]], names)
rockd = ndi.uniform_filter(ROCKf.astype(np.float32), 25)
VIEWS = [('엘프숲안', (1400, 2950), lambda s_: bio_is('dark_forest')(s_) & (RM[s_] == 2), (1, 0.3)),
         ('엘프숲가장자리', (640, 2700), lambda s_: bio_is('forest')(s_) & (RM[s_] == 2), (1, -0.2)),
         ('쌍둥이산산록_층1_①', (1600, 3640), lambda s_: (rockd[s_] > 0.15) & ~ROCKf[s_], None),
         ('쌍둥이산산록_층1_②', (1900, 3700), lambda s_: (rockd[s_] > 0.15) & ~ROCKf[s_], None),
         ('쌍둥이산정상부', (1720, 3740), lambda s_: (g[s_] > 170) & bio_is('meadow', 'stony_peaks')(s_), None),
         ('늪가장자리_늪에서숲', (880, 3560), lambda s_: bio_is('swamp')(s_), (0, -1)),
         ('늪안', (1550, 4480), lambda s_: bio_is('swamp')(s_) & (RM[s_] == 13), (1, 0.2)),
         ('연결지대초지', (1640, 2950), lambda s_: bio_is('plains', 'meadow', 'sunflower_plains')(s_), (0.3, 1)),
         ('쌍둥이산초원', (1500, 3900), lambda s_: bio_is('meadow')(s_) & (g[s_] < 150), None),
         ('시험구역경계', (1175, 2300), lambda s_: ~TZf[s_] & (ndi.distance_transform_edt(~TZf[s_]) < 12), (-1, 0))]
for nm, seed, cond, look in VIEWS:
    x, z = pick(seed, cond)
    if look is None:       # 산록: 오르막에서 60° 돌린 방향(비탈을 비스듬히 봄), 정상부: 서봉 쪽
        gs = ndi.gaussian_filter(g[z-20:z+21, x-20:x+21].astype(np.float32), 4); gz_, gx_ = np.gradient(gs); ux, uz = float(gx_[20, 20]) or 1e-3, float(gz_[20, 20])
        ca_, sa_ = np.cos(np.radians(70)), np.sin(np.radians(70)); look = (ux*ca_ - uz*sa_, ux*sa_ + uz*ca_)
        if nm == '쌍둥이산정상부': look = (1749-x, 3775-z)
        if nm.startswith('쌍둥이산산록'):        # 비탈에서 15블록 내려간 곳에서 봄
            n_ = np.hypot(ux, uz); x = int(round(x - 15*ux/n_)); z = int(round(z - 15*uz/n_))
    dx, dz = look
    cy = float(g[z, x]) + 2.6
    yaw = (np.degrees(np.arctan2(-dx, dz))) % 360
    ims = []
    for snm, S, n_, b_ in (('전', A, na, ba), ('후', B, nb, bb)):
        im = render_eye(S, n_, b_, (x+0.5, z+0.5, cy), (dx, dz)); label(im, f'{nm}  {snm}', sz=17); ims.append(im)
    label(ims[1], f'/tp @s {x} {int(g[z, x])+1} {z} {yaw:.0f} 10', xy=(6, 400), sz=15)
    fn = f'05-0B1_눈높이_{nm}.png'; side(ims, 6).save(PV/fn)
    out['눈높이'].append(dict(그림=fn, 이름=nm, x=x, y=int(g[z, x])+1, z=z, yaw=round(float(yaw)), 바이옴_후=str(bnB[B['bio'][z, x]])))
    print(nm, x, z, flush=True)
(QA/'05-0B1_그림좌표.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
print('끝', len(out['지도']), len(out['위']), len(out['눈높이']))
