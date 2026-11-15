"""03-3E 그림(읽기만): 위에서 수계 전후(높이 음영 + 물), 눈높이 전후 9자리, /tp 좌표 판독.
출력: Preview/03-3E_위_전후.png, 03-3E_위_확대_*.png, 03-3E_눈높이_전후.png, QA/03-3E_tp.json
실행: python -I Source/03-3E_그림.py [위|눈|tp] (없으면 모두)"""
import sys, json, time, math
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
ED = WS/'Editing'; QA = WS/'QA'; PV = WS/'Preview'
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'; BK = WS/'백업/03-3E'
X0, Z0 = 512, 2048
ARG = sys.argv[1:] or ['위', '눈', 'tp']
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
A = np.load(ED/'03-3E_전판독.npz'); B = np.load(ED/'03-3E_후판독.npz'); D = np.load(ED/'03-3E_설계.npz')
NB = json.loads((ED/'03-3E_후이름.json').read_text(encoding='utf8'))
nB = np.array(NB['블록']); bB = np.array(NB['바이옴'])
road = D['road']
_fz, _fx = np.nonzero(D['FILL'] & (np.abs(np.arange(D['FILL'].shape[0])[:, None]+Z0-3900) < 3))
OXM = int(np.median(_fx))+X0 if len(_fx) else 1100           # 옛 남서 물길 Z3900 줄의 가운데 X
def ft(sz): return ImageFont.truetype('malgun.ttf', sz)

def shade(S, x0, z0, x1, z1, scale, title, marks=()):
    g = S['g'].astype(float); w = (S['fl'] > S['g']) & ~S['flv']
    sl = (slice(z0-Z0, z1-Z0), slice(x0-X0, x1-X0))
    gg = g[sl]; gx = np.gradient(gg, axis=1); gz = np.gradient(gg, axis=0)
    sh = np.clip(0.8+0.25*(-gx-gz), 0.3, 1.3)
    hn = np.clip((gg-55)/70, 0, 1)
    rgb = np.stack([0.30+0.55*hn, 0.50+0.40*hn, 0.25+0.55*hn], -1)*sh[..., None]
    ww = w[sl]
    dep = np.clip((S['fl'][sl]-S['g'][sl])/12.0, 0, 1)
    rgb[ww] = np.stack([0.20-0.12*dep, 0.45-0.25*dep, 0.90-0.25*dep], -1)[ww]
    rgb[road[sl] & ~ww] = (0.95, 0.85, 0.25)
    im = Image.fromarray((np.clip(rgb, 0, 1)*255).astype(np.uint8))
    if scale != 1: im = im.resize(((x1-x0)//scale, (z1-z0)//scale), Image.BOX)
    dr = ImageDraw.Draw(im); f = ft(11)
    step = 100 if (x1-x0)//scale > 400 or scale == 1 else 200
    for x in range((x0//step+1)*step, x1, step):
        dr.line([((x-x0)//scale, 0), ((x-x0)//scale, im.height)], fill=(70, 70, 70)); dr.text(((x-x0)//scale+2, 14), str(x), fill=(255, 255, 255), font=f)
    for z in range((z0//step+1)*step, z1, step):
        dr.line([(0, (z-z0)//scale), (im.width, (z-z0)//scale)], fill=(70, 70, 70)); dr.text((2, (z-z0)//scale+2), str(z), fill=(255, 255, 255), font=f)
    for (mx, mz, t) in marks:
        px, pz = (mx-x0)//scale, (mz-z0)//scale
        dr.ellipse([px-4, pz-4, px+4, pz+4], outline=(255, 40, 40), width=2); dr.text((px+6, pz-7), t, fill=(255, 255, 255), font=ft(12), stroke_width=2, stroke_fill=(0, 0, 0))
    dr.rectangle([0, 0, dr.textlength(title, font=ft(13))+10, 14], fill=(0, 0, 0)); dr.text((5, 0), title, fill=(255, 255, 255), font=ft(13))
    return im
def pair(a, b, gap=8):
    out = Image.new('RGB', (a.width+b.width+gap, max(a.height, b.height)), (25, 25, 25)); out.paste(a, (0, 0)); out.paste(b, (a.width+gap, 0)); return out

MARKS = [(1490, 2930, '호수'), (1478, 2752, '샘·습지'), (1591, 3091, '강 출구'), (1680, 3360, '길 아래 굴'), (1689, 3413, '분기 여울'),
         (1783, 3684, '① 협곡'), (1790, 3840, '해자'), (1545, 3955, '② 길 굴'), (1552, 4004, '② 늪 입구'), (1336, 4150, 'T5 서쪽 둑')]
if '위' in ARG:
    pair(shade(A, 900, 2250, 2300, 4600, 2, '전(작업 전) 위에서: 높이 음영 + 물(파랑) + 길(노랑)'),
         shade(B, 900, 2250, 2300, 4600, 2, '후(03-3E) 위에서', MARKS)).save(PV/'03-3E_위_전후.png')
    for nm, box, sc in (('호수·수원', (1280, 2650, 1720, 3200), 1), ('강·분기·협곡', (1540, 3050, 1880, 3760), 1), ('해자·늪입구', (1480, 3740, 1880, 4100), 1),
                        ('늪둑T5', (1260, 3920, 2280, 4560), 2), ('옛남서물길', (900, 2950, 1600, 4560), 2)):
        pair(shade(A, *box, sc, f'전 {nm}'), shade(B, *box, sc, f'후 {nm}')).save(PV/f'03-3E_위_확대_{nm}.png')
    log('위 그림')

def surf_y(S, x, z):
    i, j = z-Z0, x-X0
    return int(max(S['g'][i, j], S['fl'][i, j] if S['fl'][i, j] > S['g'][i, j] else -999))
if '눈' in ARG:
    from b41_vol import load_box, clear_cache
    from b41_render import render, label, grid, COL
    COL.update({'dark_oak_wood': (60, 46, 30), 'dark_oak_log': (60, 46, 30), 'dark_oak_leaves': (45, 85, 30), 'oak_wood': (100, 80, 50),
                'leaf_litter': (120, 95, 50), 'mud': (60, 55, 60), 'mushroom_stem': (200, 195, 185), 'red_mushroom_block': (180, 40, 40),
                'brown_mushroom_block': (150, 110, 80), 'seagrass': (40, 110, 60), 'sugar_cane': (130, 180, 90), 'bush': (70, 120, 45),
                'large_fern': (80, 130, 60), 'azalea_leaves': (80, 120, 50), 'flowering_azalea_leaves': (110, 120, 80), 'birch_wood': (200, 200, 190),
                'rooted_dirt': (140, 100, 75), 'chiseled_stone_bricks': (120, 120, 120), 'lily_pad': (40, 120, 40), 'firefly_bush': (70, 110, 50),
                'pink_petals': (230, 160, 190), 'wildflowers': (200, 200, 90), 'blue_orchid': (60, 150, 220)})
    C = {k: D[k] for k in ('CT', 'CB1', 'CB2')}
    def cl(key, f): c = C[key][int(f*(len(C[key])-1))]; return (int(round(c[0])), int(round(c[1])))
    fz, fx = np.nonzero(D['FILL'] & (np.abs(np.arange(D['FILL'].shape[0])[:, None]+Z0-3900) < 3))
    oxm = int(np.median(fx))+X0 if len(fx) else 1100
    VIEWS = [('1 호수 가운데에서(북동쪽 물가)', (1470, 2950), (1560, 2860)),
             ('2 수원(샘·습지 → 호수)', (1470, 2735), (1485, 2830)),
             ('3 강 중간(물 위에서 하류 쪽)', cl('CT', 0.40), cl('CT', 0.62)),
             ('4 분기점 여울', (1684, 3388), (1692, 3450)),
             ('5 협곡 입구(① 갈래 물 위에서 남쪽)', cl('CB1', 0.45), cl('CB1', 0.75)),
             ('6 해자(협곡 물길에서 남쪽)', (1797, 3735), (1795, 3830)),
             ('7 늪 입구(② 갈래 물 위에서 하구 쪽)', cl('CB2', 0.93), (1575, 4060)),
             ('8 옛 남서 물길 자리', (oxm, 3860), (oxm-20, 3980)),
             ('9 T5 늪 서쪽 둑', (1395, 4140), (1320, 4135))]
    ims = []
    for title, (cx, cz), (lx, lz) in VIEWS:
        dx, dz = lx-cx, lz-cz; L = math.hypot(dx, dz)
        R = 150
        bx0, bx1 = int(min(cx, cx+dx/L*R))-40, int(max(cx, cx+dx/L*R))+40
        bz0, bz1 = int(min(cz, cz+dz/L*R))-40, int(max(cz, cz+dz/L*R))+40
        row = []
        for tag, S, src in (('전', A, BK), ('후', B, REGION)):
            clear_cache()
            V = load_box(bx0, bz0, bx1, bz1, 50, 150, src=src, fallback=REGION)
            cy = surf_y(S, cx, cz)+1.7
            ly = surf_y(S, lx, lz)+0.5
            im = render(V, (bx0, 50, bz0), (cx+0.5, cy, cz+0.5), (lx+0.5, ly, lz+0.5), W=560, H=320, fov=78, maxd=170, step=0.35)
            row.append(label(im, f'{tag} {title}', f'눈 ({cx},{int(cy)},{cz}) → ({lx},{lz})'))
        ims += row
        log(title)
    grid(ims, 2).save(PV/'03-3E_눈높이_전후.png')
    log('눈높이 그림')

if 'tp' in ARG:
    PASS_ = ('air', 'cave_air', 'short_grass', 'fern', 'leaf_litter', 'moss_carpet', 'bush', 'firefly_bush', 'short_dry_grass', 'dandelion', 'poppy', 'pink_petals', 'wildflowers')
    from b41_vol import load_box
    from b31_io import REG
    def tp(name, x, z, face):
        best = None
        for r in range(0, 12):
            for ddx in range(-r, r+1):
                for ddz in range(-r, r+1):
                    if max(abs(ddx), abs(ddz)) != r: continue
                    xx, zz = x+ddx, z+ddz; i, j = zz-Z0, xx-X0
                    if B['fl'][i, j] > B['g'][i, j]: continue
                    y = int(B['g'][i, j])+1
                    V = load_box(xx, zz, xx+1, zz+1, y-1, y+2, src=REGION, fallback=None)
                    nm = [REG.names[V[k, 0, 0]] for k in range(3)]
                    if nm[1] in PASS_ and nm[2] in PASS_ and nm[0] not in ('water', 'lava') and not nm[0].endswith('leaves'):
                        best = (xx, y, zz, nm[0], str(bB[B['bio'][i, j]])); break
                if best: break
            if best: break
        if not best: return dict(이름=name, 실패=True)
        xx, y, zz, blk, bio = best
        return dict(이름=name, tp=f'/tp @s {xx} {y} {zz} {face} 10', 발밑=blk, 바이옴=bio, 근처물Y=int(B['fl'][z-Z0, x-X0]) if B['fl'][z-Z0, x-X0] > B['g'][z-Z0, x-X0] else None)
    P = [('호수 북동쪽 물가(호수 전경)', 1592, 2860, 120), ('수원 샘·습지', 1470, 2735, 0), ('강 중간 물가', int(D['CT'][len(D['CT'])//2][0])+8, int(D['CT'][len(D['CT'])//2][1]), 90),
         ('북쪽 고리길 아래 굴(다리 자리)', 1680, 3352, 0), ('분기점 여울(통나무 다리 자리)', 1684, 3404, 0), ('① 협곡 입구', 1770, 3500, -20),
         ('협곡 물길 → 해자(보스 공간 북쪽 길)', 1797, 3780, 0), ('② 길 굽이 굴(다리 자리)', 1545, 3945, 0), ('② 늪 입구', 1540, 3985, -30),
         ('옛 남서 물길 자리(메움)', OXM, 3900, 0), ('T5 늪 서쪽 둑', 1380, 4140, 90)]
    out = [tp(*p) for p in P]
    (QA/'03-3E_tp.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
    for o in out: print(o)
log('끝')
