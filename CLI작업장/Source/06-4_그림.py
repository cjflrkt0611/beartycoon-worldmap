"""06-4 그림(읽기만): 위에서 높이 음영 + 용암 전후(화산 전체·갈래별), 눈높이 전후, /tp 판독(후 월드).
출력: Preview/06-4_위_<항목>.png, 06-4_눈높이_전후.png, QA/06-4_tp.json
실행: python -I Source/06-4_그림.py [위|눈|tp]"""
import sys, json, time, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
ED = WS/'Editing'; PV = WS/'Preview'; QA = WS/'QA'; BK = WS/'백업/06-4'
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
X0, Z0 = 0, 0
ARG = sys.argv[1:] or ['위', '눈', 'tp']
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
import importlib.util
_spec = importlib.util.spec_from_file_location('sh', WS/'Source/06-1_음영.py'); SH = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(SH)
A = np.load(ED/'06-4_전판독.npz'); B = np.load(ED/'06-4_후판독.npz')
NA = json.loads((ED/'06-4_전이름.json').read_text(encoding='utf8')); NB = json.loads((ED/'06-4_후이름.json').read_text(encoding='utf8'))
bB = np.array(NB['바이옴'])
def ft(sz): return ImageFont.truetype('malgun.ttf', sz)
def wat(S): return (S['fl'] > S['g']) & ~S['flv']
def lav(S): return (S['fl'] > S['g']) & S['flv']
MATC = {'basalt': (78, 79, 86), 'blackstone': (40, 34, 40), 'magma_block': (150, 62, 20), 'obsidian': (22, 16, 36), 'tuff': (112, 113, 104), 'smooth_basalt': (72, 72, 78)}
def shade(S, N, x0, z0, x1, z1, sc, title, mat=True):
    sl = (slice(z0-Z0, z1-Z0), slice(x0-X0, x1-X0))
    g = S['g'][sl].astype(np.int32); w = wat(S)[sl]; lv = lav(S)[sl]
    gl = np.where(lv, S['fl'][sl].astype(np.int32), g)
    rgb = SH.shade(gl, w).astype(np.float32)
    if mat:
        nm = np.array(N['블록'])[S['gid'][sl]]
        for k, c in MATC.items():
            m = (nm == k) & ~lv
            rgb[m] = rgb[m]*0.35+np.array(c)*0.65
    rgb[lv] = (255, 105, 10)
    im = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))
    if sc != 1: im = im.resize((int((x1-x0)*sc), int((z1-z0)*sc)), Image.NEAREST if sc > 1 else Image.BILINEAR)
    d = ImageDraw.Draw(im)
    d.text((6, 4), f'{title}  X{x0}–{x1} Z{z0}–{z1}', fill=(255, 255, 255), font=ft(15), stroke_width=2, stroke_fill=(0, 0, 0))
    step = 50 if (x1-x0) <= 700 else (100 if (x1-x0) <= 1500 else 250)
    for k in range((x0//step+1)*step, x1, step): d.line([((k-x0)*sc, 0), ((k-x0)*sc, 7)], fill=(255, 255, 0)); d.text(((k-x0)*sc+2, 22), str(k), fill=(255, 255, 0), font=ft(11), stroke_width=1, stroke_fill=(0, 0, 0))
    for k in range((z0//step+1)*step, z1, step): d.line([(0, (k-z0)*sc), (7, (k-z0)*sc)], fill=(255, 255, 0)); d.text((9, (k-z0)*sc-7), str(k), fill=(255, 255, 0), font=ft(11), stroke_width=1, stroke_fill=(0, 0, 0))
    return im
def pair(a, b, gap=8, vertical=False):
    if vertical:
        im = Image.new('RGB', (a.width, a.height+b.height+gap), (255, 255, 255)); im.paste(a, (0, 0)); im.paste(b, (0, a.height+gap))
    else:
        im = Image.new('RGB', (a.width+b.width+gap, a.height), (255, 255, 255)); im.paste(a, (0, 0)); im.paste(b, (a.width+gap, 0))
    return im
BOX = {'화산전체': (256, 227, 1940, 2010, 0.5), '동쪽갈래E': (1480, 1060, 1800, 1640, 1.2), '남쪽갈래S_V2': (1220, 1340, 1720, 1820, 1.1),
       '건널자리_W_V4': (680, 1440, 1300, 1860, 1.0), '서쪽갈래W2_남서구덩이': (540, 1240, 800, 1840, 1.1)}
if '위' in ARG:
    for nm, (x0, z0, x1, z1, sc) in BOX.items():
        vert = (x1-x0) > 1.3*(z1-z0)
        pair(shade(A, NA, x0, z0, x1, z1, sc, f'전 {nm}'), shade(B, NB, x0, z0, x1, z1, sc, f'후 {nm}'), vertical=vert).save(PV/f'06-4_위_{nm}.png')
    log('위 그림')
def surf_y(S, x, z):
    return int(max(S['g'][z-Z0, x-X0], S['fl'][z-Z0, x-X0] if S['fl'][z-Z0, x-X0] > S['g'][z-Z0, x-X0] else -999))
VIEWS = [('1 분출구 줄기 V2가 내려오는 곳(북쪽 위에서 남쪽)', (1428, 1340), (1452, 1470), (50, 130), 10, 200),
         ('2 V4 줄기가 W와 합쳐지는 곳(북쪽에서 남쪽)', (930, 1520), (955, 1640), (50, 120), 9, 170),
         ('3 동쪽 발치 천 E(남쪽에서 북쪽)', (1660, 1420), (1630, 1220), (50, 120), 7, 240),
         ('4 남쪽 갈래 S 갈라짐·섬(동쪽에서 서쪽)', (1470, 1555), (1350, 1580), (50, 120), 6, 180),
         ('5 건널 자리(길 위에서 서쪽 W 시작 보기)', (1152, 1760), (1080, 1775), (50, 120), 5, 150),
         ('6 W2 낙차 → 남서 구덩이(남쪽에서 북쪽)', (690, 1420), (705, 1300), (40, 120), 8, 170)]
if '눈' in ARG:
    from b41_vol import load_box, clear_cache
    from b41_render import render, label, grid, COL
    COL.update({'lava': (235, 105, 20), 'magma_block': (150, 62, 20), 'tuff': (110, 110, 100), 'dirt_path': (150, 122, 75), 'gravel': (130, 124, 120)})
    ims = []
    for title, (cx, cz), (lx, lz), (y0, y1), up, R in VIEWS:
        dx, dz = lx-cx, lz-cz; L = math.hypot(dx, dz)
        bx0, bx1 = int(min(cx, cx+dx/L*R))-70, int(max(cx, cx+dx/L*R))+70
        bz0, bz1 = int(min(cz, cz+dz/L*R))-70, int(max(cz, cz+dz/L*R))+70
        bx0, bz0 = max(bx0, 0), max(bz0, 0)
        for tag, S, src in (('전', A, BK), ('후', B, REGION)):
            clear_cache()
            V = load_box(bx0, bz0, bx1, bz1, y0, y1, src=src, fallback=REGION)
            cy = surf_y(S, cx, cz)+1.7+up
            ly = surf_y(S, lx, lz)+0.5
            im = render(V, (bx0, y0, bz0), (cx+0.5, cy, cz+0.5), (lx+0.5, ly, lz+0.5), W=560, H=315, fov=78, maxd=R, step=0.3)
            ims.append(label(im, f'{tag} {title}', f'눈 ({cx},{int(cy)},{cz}) → ({lx},{lz})'))
        log(title)
    grid(ims, 2).save(PV/'06-4_눈높이_전후.png')
    log('눈높이 그림')
if 'tp' in ARG:
    PASS_ = ('air', 'cave_air', 'short_grass', 'fern', 'leaf_litter', 'moss_carpet', 'bush', 'firefly_bush', 'short_dry_grass', 'dandelion', 'poppy', 'pink_petals', 'wildflowers',
             'azure_bluet', 'oxeye_daisy', 'cornflower', 'tall_grass', 'large_fern', 'snow', 'dead_bush', 'tall_dry_grass')
    from b41_vol import load_box
    from b31_io import REG
    NBk = np.array(NB['블록'])
    lavaB = lav(B)
    from scipy import ndimage as nd
    LD = nd.distance_transform_edt(~lavaB)
    def yaw_to(x, z, tx, tz): return round(math.degrees(math.atan2(-(tx-x), tz-z)))
    def tp(name, x, z, tx, tz, mind=3, pitch=10):
        best = None
        for r in range(0, 30):
            for ddx in range(-r, r+1):
                for ddz in range(-r, r+1):
                    if max(abs(ddx), abs(ddz)) != r: continue
                    xx, zz = x+ddx, z+ddz
                    if B['fl'][zz, xx] > B['g'][zz, xx] or LD[zz, xx] < mind: continue
                    y = int(B['g'][zz, xx])+1
                    V = load_box(xx, zz, xx+1, zz+1, y-1, y+2, src=REGION, fallback=None)
                    nm = [REG.names[V[k, 0, 0]] for k in range(3)]
                    if nm[1] in PASS_ and nm[2] in PASS_ and nm[0] not in ('water', 'lava', 'magma_block') and not nm[0].endswith('leaves'):
                        best = (xx, y, zz, nm[0], str(bB[B['bio'][zz, xx]]), float(LD[zz, xx])); break
                if best: break
            if best: break
        if not best: return dict(이름=name, 실패=True)
        xx, y, zz, blk, bio, ld = best
        return dict(이름=name, tp=f'/tp @s {xx} {y} {zz} {yaw_to(xx, zz, tx, tz)} {pitch}', 발밑=blk, 바이옴=bio, 용암까지=round(ld, 1))
    P = [('V2 분출구(줄기가 내려오는 곳, 남쪽 보기)', 1420, 1368, 1450, 1460), ('V2 낙차 3단(남쪽 보기)', 1452, 1398, 1440, 1420),
         ('S 갈라짐·긴 섬(서쪽 보기)', 1380, 1580, 1360, 1565), ('E 동쪽 발치 천(북쪽 보기)', 1670, 1330, 1655, 1250),
         ('E·S 시작 남동 웅덩이 둑(서쪽 보기)', 1700, 1560, 1640, 1585), ('건널 자리 길 위(서쪽 W 시작 보기)', 1152, 1780, 1110, 1786),
         ('V4가 W와 합쳐지는 곳(남쪽 보기)', 930, 1560, 950, 1600), ('W2 낙차 → 남서 구덩이(북쪽 보기)', 680, 1360, 700, 1305)]
    out = [tp(*p) for p in P]
    (QA/'06-4_tp.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
    for o in out: print(o)
log('끝')
