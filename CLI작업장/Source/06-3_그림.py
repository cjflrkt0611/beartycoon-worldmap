"""06-3 그림(읽기만): 위에서 높이 음영 전후(항목별), 눈높이 전후, /tp 판독(후 월드).
출력: Preview/06-3_위_<항목>.png, 06-3_눈높이_전후.png, QA/06-3_tp.json
실행: python -I Source/06-3_그림.py [위|눈|tp]"""
import sys, json, time, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
ED = WS/'Editing'; PV = WS/'Preview'; QA = WS/'QA'; BK = WS/'백업/06-3'
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
X0, Z0 = 3072, 0
ARG = sys.argv[1:] or ['위', '눈', 'tp']
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
import importlib.util
_spec = importlib.util.spec_from_file_location('sh', WS/'Source/06-1_음영.py'); SH = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(SH)
A = np.load(ED/'06-3_전판독.npz'); B = np.load(ED/'06-3_후판독.npz')
NB = json.loads((ED/'06-3_후이름.json').read_text(encoding='utf8')); bB = np.array(NB['바이옴'])
def ft(sz): return ImageFont.truetype('malgun.ttf', sz)
def wat(S): return (S['fl'] > S['g']) & ~S['flv']
def shade(S, x0, z0, x1, z1, sc, title):
    sl = (slice(z0-Z0, z1-Z0), slice(x0-X0, x1-X0))
    im = Image.fromarray(SH.shade(S['g'][sl].astype(np.int32), wat(S)[sl]))
    if sc != 1: im = im.resize((int((x1-x0)*sc), int((z1-z0)*sc)), Image.NEAREST if sc > 1 else Image.BILINEAR)
    d = ImageDraw.Draw(im)
    d.text((6, 4), f'{title}  X{x0}–{x1} Z{z0}–{z1}', fill=(255, 255, 255), font=ft(15), stroke_width=2, stroke_fill=(0, 0, 0))
    step = 50 if (x1-x0) <= 700 else (100 if (x1-x0) <= 1500 else 500)
    for k in range((x0//step+1)*step, x1, step): d.line([((k-x0)*sc, 0), ((k-x0)*sc, 7)], fill=(255, 255, 0)); d.text(((k-x0)*sc+2, 22), str(k), fill=(255, 255, 0), font=ft(11), stroke_width=1, stroke_fill=(0, 0, 0))
    for k in range((z0//step+1)*step, z1, step): d.line([(0, (k-z0)*sc), (7, (k-z0)*sc)], fill=(255, 255, 0)); d.text((9, (k-z0)*sc-7), str(k), fill=(255, 255, 0), font=ft(11), stroke_width=1, stroke_fill=(0, 0, 0))
    return im
def pair(a, b, gap=8, vertical=False):
    if vertical:
        im = Image.new('RGB', (a.width, a.height+b.height+gap), (255, 255, 255)); im.paste(a, (0, 0)); im.paste(b, (0, a.height+gap))
    else:
        im = Image.new('RGB', (a.width+b.width+gap, a.height), (255, 255, 255)); im.paste(a, (0, 0)); im.paste(b, (a.width+gap, 0))
    return im
BOX = {'T2c_툰드라북해안': (3450, 40, 4920, 380, 0.9), 'T2c동_03-1네모띠': (4400, 120, 4920, 380, 1.8), 'T6_산맥동면': (4620, 280, 5180, 1260, 0.9),
       'T6_바람북동_계단단': (4940, 890, 5460, 1280, 1.5), 'T7_툰드라막대': (3550, 450, 4350, 1200, 1.0), 'T9_사막동쪽아치이음매': (5380, 3280, 5720, 3640, 1.8),
       '원뿔_툰드라북쪽바위능선': (4170, 170, 4450, 440, 2.0), '동해안_물결': (5250, 2200, 6000, 3400, 0.7), '계단띠_바람저지예': (5050, 1990, 5330, 2270, 2.0),
       '거울창_사막바닥예': (4530, 3450, 4810, 3730, 2.0), '전체': (3072, 0, 6000, 4608, 0.3)}
if '위' in ARG:
    for nm, (x0, z0, x1, z1, sc) in BOX.items():
        vert = (x1-x0) > 1.4*(z1-z0)
        pair(shade(A, x0, z0, x1, z1, sc, f'전 {nm}'), shade(B, x0, z0, x1, z1, sc, f'후 {nm}'), vertical=vert).save(PV/f'06-3_위_{nm}.png')
    log('위 그림')
def surf_y(S, x, z):
    return int(max(S['g'][z-Z0, x-X0], S['fl'][z-Z0, x-X0] if S['fl'][z-Z0, x-X0] > S['g'][z-Z0, x-X0] else -999))
if '눈' in ARG:
    from b41_vol import load_box, clear_cache
    from b41_render import render, label, grid, COL
    COL.update({'mossy_cobblestone': (95, 110, 85), 'tuff': (110, 110, 100), 'orange_terracotta': (160, 85, 40), 'terracotta': (150, 92, 66), 'red_terracotta': (140, 60, 45),
                'brown_terracotta': (77, 51, 36), 'white_terracotta': (210, 178, 161), 'light_gray_terracotta': (135, 107, 98), 'yellow_terracotta': (186, 133, 35),
                'coarse_dirt': (119, 85, 59), 'sandstone': (216, 203, 155), 'smooth_sandstone': (223, 214, 170), 'red_sand': (190, 102, 33), 'snow_block': (240, 248, 250),
                'packed_ice': (141, 180, 250), 'blue_ice': (116, 167, 253), 'ice': (145, 183, 253), 'powder_snow': (248, 253, 253), 'andesite': (136, 136, 137), 'calcite': (223, 224, 220)})
    VIEWS = [('1 T2c 툰드라 북해안(바다에서 남쪽)', (4050, 40), (4050, 260), (40, 200), 12, 420),
             ('2 T2c 동쪽 03-1 네모 띠(바다에서 남쪽)', (4650, 120), (4650, 300), (40, 220), 12, 300),
             ('3 T6 산맥 동쪽 면(동쪽 저지에서 서쪽)', (5120, 760), (4820, 760), (60, 250), 8, 420),
             ('4 T6 바람 북동 계단 단(동쪽에서 서쪽)', (5440, 1090), (5120, 1080), (90, 220), 10, 380),
             ('5 T7 툰드라 돌 둔덕(남동에서)', (3960, 780), (3909, 713), (60, 200), 6, 200),
             ('6 T9 아치 이음매(동쪽 외벽 위에서 서쪽)', (5690, 3440), (5560, 3440), (90, 220), 12, 260),
             ('7 원뿔 툰드라 북쪽 바위 능선(남쪽에서)', (4310, 470), (4310, 306), (60, 260), 10, 260),
             ('8 동해안(바다에서 서쪽)', (5930, 2800), (5650, 2800), (40, 160), 15, 400)]
    ims = []
    for title, (cx, cz), (lx, lz), (y0, y1), up, R in VIEWS:
        dx, dz = lx-cx, lz-cz; L = math.hypot(dx, dz)
        bx0, bx1 = int(min(cx, cx+dx/L*R))-70, int(max(cx, cx+dx/L*R))+70
        bz0, bz1 = int(min(cz, cz+dz/L*R))-70, int(max(cz, cz+dz/L*R))+70
        bx0, bz0 = max(bx0, X0), max(bz0, Z0); bx1, bz1 = min(bx1, 6000), min(bz1, Z0+4608)
        for tag, S, src in (('전', A, BK), ('후', B, REGION)):
            clear_cache()
            V = load_box(bx0, bz0, bx1, bz1, y0, y1, src=src, fallback=REGION)
            cy = surf_y(S, cx, cz)+1.7+up
            ly = surf_y(S, lx, lz)+0.5
            im = render(V, (bx0, y0, bz0), (cx+0.5, cy, cz+0.5), (lx+0.5, ly, lz+0.5), W=560, H=315, fov=78, maxd=R, step=0.35 if R < 300 else 0.6)
            ims.append(label(im, f'{tag} {title}', f'눈 ({cx},{int(cy)},{cz}) → ({lx},{lz})'))
        log(title)
    grid(ims, 2).save(PV/'06-3_눈높이_전후.png')
    log('눈높이 그림')
if 'tp' in ARG:
    PASS_ = ('air', 'cave_air', 'short_grass', 'fern', 'leaf_litter', 'moss_carpet', 'bush', 'firefly_bush', 'short_dry_grass', 'dandelion', 'poppy', 'pink_petals', 'wildflowers',
             'azure_bluet', 'oxeye_daisy', 'cornflower', 'tall_grass', 'large_fern', 'snow', 'dead_bush', 'tall_dry_grass')
    from b41_vol import load_box
    from b31_io import REG
    NBk = np.array(NB['블록'])
    def yaw_to(x, z, tx, tz): return round(math.degrees(math.atan2(-(tx-x), tz-z)))
    def tp(name, x, z, tx, tz, prefer=None, pitch=5):
        best = None
        for r in range(0, 30):
            for ddx in range(-r, r+1):
                for ddz in range(-r, r+1):
                    if max(abs(ddx), abs(ddz)) != r: continue
                    xx, zz = x+ddx, z+ddz
                    if B['fl'][zz-Z0, xx-X0] > B['g'][zz-Z0, xx-X0]: continue
                    if prefer and NBk[B['gid'][zz-Z0, xx-X0]] not in prefer: continue
                    y = int(B['g'][zz-Z0, xx-X0])+1
                    V = load_box(xx, zz, xx+1, zz+1, y-1, y+2, src=REGION, fallback=None)
                    nm = [REG.names[V[k, 0, 0]] for k in range(3)]
                    if nm[1] in PASS_ and nm[2] in PASS_ and nm[0] not in ('water', 'lava') and not nm[0].endswith('leaves'):
                        best = (xx, y, zz, nm[0], str(bB[B['bio'][zz-Z0, xx-X0]])); break
                if best: break
            if best: break
        if not best: return dict(이름=name, 실패=True)
        xx, y, zz, blk, bio = best
        return dict(이름=name, tp=f'/tp @s {xx} {y} {zz} {yaw_to(xx, zz, tx, tz)} {pitch}', 발밑=blk, 바이옴=bio)
    P = [('T2c 툰드라 북해안 언덕 위(해안·바다 쪽 북쪽 보기)', 4000, 190, 4000, 60), ('T2c 동쪽 옛 네모 띠 자리(서쪽 보기)', 4700, 250, 4500, 250),
         ('T6 산맥 동쪽 면 발치(산록에서 능선 보기)', 4960, 720, 4790, 720), ('T6 산맥 동쪽 면 옛 곧은 절벽 X5057(서쪽 보기)', 5090, 630, 4950, 630),
         ('T6 바람 북동 옛 계단 단(북서 보기)', 5250, 1110, 5100, 990), ('T7 툰드라 돌 둔덕 녹인 자리(북서 보기)', 3925, 728, 3880, 690, ('snow_block', 'stone', 'andesite', 'grass_block')),
         ('T9 아치 이음매 비탈 위(아치 덱 보기)', 5640, 3450, 5520, 3440), ('원뿔 툰드라 북쪽 바위 능선(꼭대기 보기)', 4310, 400, 4310, 306),
         ('동해안 고친 해안 언덕(바다 쪽 동쪽 보기)', 5700, 2850, 5900, 2850), ('사막 바닥 거울 창 풀린 자리(남쪽 보기)', 4670, 3560, 4670, 3700)]
    out = [tp(*p) for p in P]
    (QA/'06-3_tp.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
    for o in out: print(o)
log('끝')
