"""06-1 그림(읽기만): 위에서 높이 음영 전후(항목별·전체), 눈높이 전후, T12 높이 눈 칸 지도 전후, /tp 판독.
출력: Preview/06-1_위_<항목>.png, 06-1_위_전체.png, 06-1_눈높이_전후.png, 06-1_T12_높이눈칸.png, QA/06-1_tp.json
실행: python -I Source/06-1_그림.py [위|눈|t12|tp]"""
import sys, json, time, math, importlib.util
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
ED = WS/'Editing'; QA = WS/'QA'; PV = WS/'Preview'
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'; BK = WS/'백업/06-1'
ARG = sys.argv[1:] or ['위', '눈', 't12', 'tp']
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
spec = importlib.util.spec_from_file_location('sh', WS/'Source/06-1_음영.py'); SH = importlib.util.module_from_spec(spec); spec.loader.exec_module(SH)
A = np.load(ED/'06-1_전판독.npz'); B = np.load(ED/'06-1_후판독.npz')
NB = json.loads((ED/'06-1_후이름.json').read_text(encoding='utf8')); nB = np.array(NB['블록']); bB = np.array(NB['바이옴'])
def ft(sz): return ImageFont.truetype('malgun.ttf', sz)
def wat(S): return (S['fl'] > S['g']) & ~S['flv']
def shade(S, x0, z0, x1, z1, sc, title):
    g = S['g'].astype(np.int32); w = wat(S)
    im = Image.fromarray(SH.shade(g[z0:z1, x0:x1], w[z0:z1, x0:x1]))
    if sc != 1: im = im.resize((int((x1-x0)*sc), int((z1-z0)*sc)), Image.BILINEAR if sc < 1 else Image.NEAREST)
    d = ImageDraw.Draw(im); f = ft(11)
    step = 100 if (x1-x0)*sc > 300 else 200
    if (x1-x0) > 1500: step = 500
    for x in range((x0//step+1)*step, x1, step):
        px = (x-x0)*sc; d.line([(px, 0), (px, im.height)], fill=(60, 60, 60)); d.text((px+2, 16), str(x), fill=(255, 255, 255), font=f, stroke_width=1, stroke_fill=(0, 0, 0))
    for z in range((z0//step+1)*step, z1, step):
        pz = (z-z0)*sc; d.line([(0, pz), (im.width, pz)], fill=(60, 60, 60)); d.text((2, pz+2), str(z), fill=(255, 255, 255), font=f, stroke_width=1, stroke_fill=(0, 0, 0))
    d.rectangle([0, 0, d.textlength(title, font=ft(13))+10, 15], fill=(0, 0, 0)); d.text((5, 0), title, fill=(255, 255, 255), font=ft(13))
    return im
def pair(a, b, gap=8, vertical=False):
    if vertical:
        out = Image.new('RGB', (max(a.width, b.width), a.height+b.height+gap), (25, 25, 25)); out.paste(a, (0, 0)); out.paste(b, (0, a.height+gap)); return out
    out = Image.new('RGB', (a.width+b.width+gap, max(a.height, b.height)), (25, 25, 25)); out.paste(a, (0, 0)); out.paste(b, (a.width+gap, 0)); return out
BOXES = {'T1b_언덕동굴': ((319, 967, 619, 1267), 1.5, False), 'T1c_언덕동굴': ((1582, 1139, 1882, 1439), 1.5, False), 'T1d_언덕동굴': ((1188, 1577, 1488, 1877), 1.5, False),
         'T2a_북쪽해안': ((2200, 600, 3100, 1000), 1.0, True), 'T2b_로비남쪽해안': ((2950, 3640, 3850, 4000), 1.0, True),
         'T3_엘프숲도장': ((200, 2500, 1400, 3100), 0.8, True), 'T4_쌍둥이산': ((1450, 3400, 2100, 4050), 1.0, False),
         'T4남_꺾임선': ((1500, 3900, 2050, 4020), 1.6, True), 'T4북_줄무늬·경계': ((1500, 3440, 2080, 3660), 1.3, True),
         'T10·로비고원': ((2450, 2600, 3950, 3800), 0.5, False), 'T10_남쪽': ((2950, 3560, 3400, 3760), 1.5, True)}
if '위' in ARG:
    for nm, (bx, sc, vert) in BOXES.items():
        pair(shade(A, *bx, sc, f'전 {nm}'), shade(B, *bx, sc, f'후 {nm}'), vertical=vert).save(PV/f'06-1_위_{nm}.png')
    pair(shade(A, 0, 0, 4096, 5120, 0.25, '전 06-1 지역 전체'), shade(B, 0, 0, 4096, 5120, 0.25, '후 06-1')).save(PV/'06-1_위_전체.png')
    log('위 그림')
def surf_y(S, x, z):
    return int(max(S['g'][z, x], S['fl'][z, x] if S['fl'][z, x] > S['g'][z, x] else -999))
if '눈' in ARG:
    from b41_vol import load_box, clear_cache
    from b41_render import render, label, grid, COL
    COL.update({'dark_oak_wood': (60, 46, 30), 'dark_oak_log': (60, 46, 30), 'dark_oak_leaves': (45, 85, 30), 'oak_wood': (100, 80, 50), 'leaf_litter': (120, 95, 50),
                'mud': (60, 55, 60), 'seagrass': (40, 110, 60), 'bush': (70, 120, 45), 'large_fern': (80, 130, 60), 'rooted_dirt': (140, 100, 75), 'firefly_bush': (70, 110, 50),
                'pink_petals': (230, 160, 190), 'wildflowers': (200, 200, 90), 'tuff': (110, 110, 100), 'pale_oak_leaves': (160, 170, 150), 'pale_moss_block': (150, 160, 140),
                'snow': (240, 240, 245), 'snow_block': (240, 240, 245), 'short_dry_grass': (170, 160, 90), 'tall_dry_grass': (170, 160, 90), 'mossy_cobblestone': (95, 110, 85)})
    VIEWS = [('1 T1c 언덕(서쪽에서)', (1600, 1300), (1720, 1285), (50, 160)),
             ('2 T1b 언덕(남쪽에서)', (470, 1250), (470, 1120), (50, 160)),
             ('3 T1d 언덕(남서쪽에서)', (1230, 1840), (1335, 1725), (50, 160)),
             ('4 T2a 북쪽 해안(바다에서 남쪽 보기)', (2650, 760), (2650, 900), (40, 160)),
             ('5 T2b 로비 남쪽 해안(서쪽 보기)', (3560, 3830), (3330, 3830), (40, 170)),
             ('6 T3 엘프 숲 옛 도장 줄', (700, 2620), (800, 2540), (50, 170)),
             ('7 T4 남쪽 꺾임선(남쪽에서)', (1700, 4040), (1700, 3940), (55, 200)),
             ('8 T4 북쪽 경계(북쪽에서)', (1700, 3520), (1700, 3640), (55, 200)),
             ('9 T10 로비 고원 남쪽 절벽', (3150, 3760), (3150, 3640), (55, 230)),
             ('10 로비 고원 북쪽 절벽', (2950, 2640), (2950, 2760), (55, 230))]
    ims = []
    for title, (cx, cz), (lx, lz), (y0, y1) in VIEWS:
        dx, dz = lx-cx, lz-cz; L = math.hypot(dx, dz); R = 170
        bx0, bx1 = int(min(cx, cx+dx/L*R))-50, int(max(cx, cx+dx/L*R))+50
        bz0, bz1 = int(min(cz, cz+dz/L*R))-50, int(max(cz, cz+dz/L*R))+50
        for tag, S, src in (('전', A, BK), ('후', B, REGION)):
            clear_cache()
            V = load_box(bx0, bz0, bx1, bz1, y0, y1, src=src, fallback=REGION)
            cy = surf_y(S, cx, cz)+1.7+(6 if '고원' in title or 'T4' in title else 0)+(22 if 'T3' in title else 0)
            ly = surf_y(S, lx, lz)+0.5
            im = render(V, (bx0, y0, bz0), (cx+0.5, cy, cz+0.5), (lx+0.5, ly, lz+0.5), W=520, H=300, fov=78, maxd=190, step=0.35)
            ims.append(label(im, f'{tag} {title}', f'눈 ({cx},{int(cy)},{cz}) → ({lx},{lz})'))
        log(title)
    grid(ims, 2).save(PV/'06-1_눈높이_전후.png')
    log('눈높이 그림')
if 't12' in ARG:
    BINFO = json.loads((ED/'05-0A_바이옴정보.json').read_text(encoding='utf8'))
    def st(n): return n.split(':', 1)[1] if ':' in n else n
    ims = []
    for tag, S in (('전', A), ('후', B)):
        D3 = np.load(ED/f'06-1_3D바이옴_{tag}.npz')['B']; nm = json.loads((ED/f'06-1_3D바이옴_{tag}_이름.json').read_text(encoding='utf8'))
        cold = np.zeros(256, bool)
        for i, n in enumerate(nm):
            b = BINFO.get(st(n)); cold[i] = b is not None and b['기온'] <= 0.3 and bool(b['강수'])
        g = S['g'].astype(np.int32)[:4096, :2048]
        gmax = g.reshape(1024, 4, 512, 4).max((1, 3))
        Ltop = np.clip((gmax+8+64)//4, 0, 95)
        Lr = np.arange(96)[None, None, :]
        up = (cold[D3] & (D3 != 255) & (Lr > Ltop[..., None])).any(2)
        rgb = SH.shade(g[::4, ::4], wat(S)[:4096:4, :2048:4]).astype(np.float32)*0.75
        rgb[up] = (235, 40, 40)
        im = Image.fromarray(rgb.astype(np.uint8)).resize((512, 1024), Image.NEAREST)
        d = ImageDraw.Draw(im); d.rectangle([0, 0, 380, 16], fill=(0, 0, 0))
        d.text((4, 0), f'{tag} 높이 따라 눈 오는 칸(빨강, 지면 층 위) {int(up.sum()):,}칸', fill=(255, 255, 255), font=ft(13))
        ims.append(im)
    pair(*ims).save(PV/'06-1_T12_높이눈칸.png')
    log('T12 그림')
if 'tp' in ARG:
    PASS_ = ('air', 'cave_air', 'short_grass', 'fern', 'leaf_litter', 'moss_carpet', 'bush', 'firefly_bush', 'short_dry_grass', 'dandelion', 'poppy', 'pink_petals', 'wildflowers',
             'snow', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'tall_grass', 'large_fern')
    from b41_vol import load_box
    from b31_io import REG
    def tp(name, x, z, face):
        best = None
        for r in range(0, 14):
            for ddx in range(-r, r+1):
                for ddz in range(-r, r+1):
                    if max(abs(ddx), abs(ddz)) != r: continue
                    xx, zz = x+ddx, z+ddz
                    if B['fl'][zz, xx] > B['g'][zz, xx]: continue
                    y = int(B['g'][zz, xx])+1
                    V = load_box(xx, zz, xx+1, zz+1, y-1, y+2, src=REGION, fallback=None)
                    nm = [REG.names[V[k, 0, 0]] for k in range(3)]
                    if nm[1] in PASS_ and nm[2] in PASS_ and nm[0] not in ('water', 'lava') and not nm[0].endswith('leaves'):
                        best = (xx, y, zz, nm[0], str(bB[B['bio'][zz, xx]])); break
                if best: break
            if best: break
        if not best: return dict(이름=name, 실패=True)
        xx, y, zz, blk, bio = best
        return dict(이름=name, tp=f'/tp @s {xx} {y} {zz} {face} 10', 발밑=blk, 바이옴=bio)
    P = [('T1c 언덕(서쪽 산록에서 꼭대기 보기)', 1640, 1300, -90), ('T1b 언덕(남쪽에서)', 470, 1235, 180), ('T1d 언덕(남서쪽에서)', 1250, 1820, -135),
         ('T2a 북쪽 해안(옛 만을 메운 자리)', 2590, 880, 180), ('T2a 북쪽 해안 동쪽', 2850, 845, 90), ('T2b 로비 남쪽 해안', 3300, 3815, 90),
         ('T3 엘프 숲 옛 도장 줄(북쪽)', 760, 2560, 0), ('T4 남쪽 발치(낙석 산록)', 1700, 3995, 180), ('T4 북쪽 경계(돌출 암벽)', 1660, 3590, 0),
         ('T4 북쪽 옛 홈 줄무늬 자리', 1690, 3500, 0), ('T10 로비 고원 남쪽 절벽 밑', 3150, 3712, 180), ('T12 화산 서쪽 해안 산록(높이 눈 고친 곳)', 300, 1000, -90)]
    out = [tp(*p) for p in P]
    (QA/'06-1_tp.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
    for o in out: print(o)
log('끝')
