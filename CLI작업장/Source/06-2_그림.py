"""06-2 그림(읽기만): 위에서 높이 음영 전후(네 섬 + 중앙점·방향선, 항목별 확대), 눈높이 전후, /tp 판독.
출력: Preview/06-2_위_<항목>.png, 06-2_눈높이_전후.png, QA/06-2_tp.json
실행: python -I Source/06-2_그림.py [위|눈|tp]"""
import sys, json, time, math, importlib.util
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
ED = WS/'Editing'; QA = WS/'QA'; PV = WS/'Preview'
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'; BK = WS/'백업/06-2'
ARG = sys.argv[1:] or ['위', '눈', 'tp']
X0, Z0 = 2560, 4096
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
spec = importlib.util.spec_from_file_location('sh', WS/'Source/06-1_음영.py'); SH = importlib.util.module_from_spec(spec); spec.loader.exec_module(SH)
A = np.load(ED/'06-2_전판독.npz'); B = np.load(ED/'06-2_후판독.npz')
NB = json.loads((ED/'06-2_후이름.json').read_text(encoding='utf8')); bB = np.array(NB['바이옴'])
QJ = json.loads((QA/'06-2_검수.json').read_text(encoding='utf8'))
CX, CZ = QJ['포니해변']['중앙']
def ft(sz): return ImageFont.truetype('malgun.ttf', sz)
def wat(S): return (S['fl'] > S['g']) & ~S['flv']
def shade(S, x0, z0, x1, z1, sc, title, lines=()):
    g = S['g'].astype(np.int32); w = wat(S)
    sl = (slice(z0-Z0, z1-Z0), slice(x0-X0, x1-X0))
    im = Image.fromarray(SH.shade(g[sl], w[sl]))
    if sc != 1: im = im.resize((int((x1-x0)*sc), int((z1-z0)*sc)), Image.BILINEAR if sc < 1 else Image.NEAREST)
    d = ImageDraw.Draw(im); f = ft(11)
    step = 100 if (x1-x0) > 300 else 50
    for x in range((x0//step+1)*step, x1, step):
        px = (x-x0)*sc; d.line([(px, 0), (px, im.height)], fill=(60, 60, 60)); d.text((px+2, 16), str(x), fill=(255, 255, 255), font=f, stroke_width=1, stroke_fill=(0, 0, 0))
    for z in range((z0//step+1)*step, z1, step):
        pz = (z-z0)*sc; d.line([(0, pz), (im.width, pz)], fill=(60, 60, 60)); d.text((2, pz+2), str(z), fill=(255, 255, 255), font=f, stroke_width=1, stroke_fill=(0, 0, 0))
    for (ax, az, bx, bz, col, lab) in lines:
        d.line([((ax-x0)*sc, (az-z0)*sc), ((bx-x0)*sc, (bz-z0)*sc)], fill=col, width=2)
        if lab: d.text(((ax-x0)*sc+4, (az-z0)*sc-14), lab, fill=col, font=ft(12), stroke_width=1, stroke_fill=(0, 0, 0))
    r = 6; d.ellipse([((CX-x0)*sc-r, (CZ-z0)*sc-r), ((CX-x0)*sc+r, (CZ-z0)*sc+r)], outline=(255, 40, 40), width=3)
    d.rectangle([0, 0, d.textlength(title, font=ft(13))+10, 15], fill=(0, 0, 0)); d.text((5, 0), title, fill=(255, 255, 255), font=ft(13))
    return im
def pair(a, b, gap=8, vertical=False):
    if vertical:
        out = Image.new('RGB', (max(a.width, b.width), a.height+b.height+gap), (25, 25, 25)); out.paste(a, (0, 0)); out.paste(b, (0, a.height+gap)); return out
    out = Image.new('RGB', (a.width+b.width+gap, max(a.height, b.height)), (25, 25, 25)); out.paste(a, (0, 0)); out.paste(b, (a.width+gap, 0)); return out
if '위' in ARG:
    prof = QJ['포니해변']['단면']; mid = prof[len(prof)//2]['자리']
    def ray(px, pz, ux, uz, L, col, lab): return (px, pz, px+ux*L, pz+uz*L, col, lab)
    def toC(px, pz, col, lab):
        return (px, pz, CX, CZ, col, lab)
    # 해변 바깥 법선(검수 평균 법선 대신 단면 첫·끝을 잇는 현의 법선)
    a, b = prof[1]['자리'], prof[-3]['자리']; tx, tz = b[0]-a[0], b[1]-a[1]; L = math.hypot(tx, tz); nx, nz = tz/L, -tx/L
    lines_after = [toC(mid[0], mid[1], (255, 220, 60), f"포니 새 해변 → 중앙 (해변 법선과 {QJ['포니해변']['해변전체법선각']}°)"), ray(mid[0], mid[1], nx, nz, 160, (90, 255, 255), '해변 법선'),
                   toC(3297, 4528, (255, 255, 255), '버려진 섬 부두'), toC(3517, 4551, (255, 255, 255), '아칼라 부두1'), toC(3549, 4622, (255, 255, 255), '아칼라 부두2'),
                   toC(3610, 5040, (255, 255, 255), '멜레멜레 착지 만'), toC(3287, 4866, (255, 255, 255), '포니 부두')]
    lines_before = [toC(2880, 5030, (255, 160, 60), '포니 옛 서쪽 해변'), toC(3297, 4528, (255, 255, 255), ''), toC(3517, 4551, (255, 255, 255), ''), toC(3549, 4622, (255, 255, 255), ''),
                    toC(3610, 5040, (255, 255, 255), ''), toC(3287, 4866, (255, 255, 255), '')]
    pair(shade(A, 2800, 4140, 4090, 5350, 0.7, '전 네 섬 (빨간 원 = 네 섬 중앙)', lines_before), shade(B, 2800, 4140, 4090, 5350, 0.7, '후 네 섬', lines_after)).save(PV/'06-2_위_네섬.png')
    BOXES = {'포니북동_새해변': ((3220, 4840, 3420, 5070), 3, False), '포니_옛서쪽해변': ((2820, 4900, 3000, 5160), 3, False), '아칼라': ((3440, 4140, 3970, 4690), 1.2, False),
             '포니_전체': ((2820, 4830, 3420, 5350), 1.2, False)}
    for nm, (bx, sc, vert) in BOXES.items():
        pair(shade(A, *bx, sc, f'전 {nm}'), shade(B, *bx, sc, f'후 {nm}'), vertical=vert).save(PV/f'06-2_위_{nm}.png')
    log('위 그림')
def surf_y(S, x, z):
    return int(max(S['g'][z-Z0, x-X0], S['fl'][z-Z0, x-X0] if S['fl'][z-Z0, x-X0] > S['g'][z-Z0, x-X0] else -999))
if '눈' in ARG:
    from b41_vol import load_box, clear_cache
    from b41_render import render, label, grid, COL
    COL.update({'mossy_cobblestone': (95, 110, 85), 'tuff': (110, 110, 100), 'seagrass': (40, 110, 60), 'jungle_leaves': (50, 120, 30), 'jungle_log': (90, 70, 40),
                'orange_terracotta': (160, 85, 40), 'terracotta': (150, 92, 66), 'red_terracotta': (140, 60, 45), 'brown_terracotta': (77, 51, 36), 'white_terracotta': (210, 178, 161),
                'moss_block': (89, 109, 45), 'coarse_dirt': (119, 85, 59), 'sandstone': (216, 203, 155), 'basalt': (80, 80, 85), 'blackstone': (42, 36, 41)})
    VIEWS = [('1 포니 새 해변에서 중앙 바다 쪽', (3346, 4996), (int(CX), int(CZ)), (45, 140), 0, 520),
             ('2 중앙 해역 배 위에서 포니 쪽', (3420, 4800), (3345, 4995), (45, 140), 0, 260),
             ('3 포니 옛 서쪽 해변 자리(바다에서 동쪽)', (2815, 5035), (2920, 5035), (45, 140), 0, 200),
             ('4 아칼라 위에서(남서 하늘에서 북동)', (3520, 4760), (3740, 4380), (50, 190), 90, 520)]
    ims = []
    for title, (cx, cz), (lx, lz), (y0, y1), up, R in VIEWS:
        dx, dz = lx-cx, lz-cz; L = math.hypot(dx, dz)
        bx0, bx1 = int(min(cx, cx+dx/L*R))-60, int(max(cx, cx+dx/L*R))+60
        bz0, bz1 = int(min(cz, cz+dz/L*R))-60, int(max(cz, cz+dz/L*R))+60
        bx0, bz0 = max(bx0, X0), max(bz0, Z0); bx1, bz1 = min(bx1, X0+1536), min(bz1, Z0+1536)
        for tag, S, src in (('전', A, BK), ('후', B, REGION)):
            clear_cache()
            V = load_box(bx0, bz0, bx1, bz1, y0, y1, src=src, fallback=REGION)
            cy = surf_y(S, cx, cz)+1.7+up
            ly = surf_y(S, lx, lz)+0.5
            im = render(V, (bx0, y0, bz0), (cx+0.5, cy, cz+0.5), (lx+0.5, ly, lz+0.5), W=560, H=315, fov=78, maxd=R, step=0.35 if R < 300 else 0.6)
            ims.append(label(im, f'{tag} {title}', f'눈 ({cx},{int(cy)},{cz}) → ({lx},{lz})'))
        log(title)
    grid(ims, 2).save(PV/'06-2_눈높이_전후.png')
    log('눈높이 그림')
if 'tp' in ARG:
    PASS_ = ('air', 'cave_air', 'short_grass', 'fern', 'leaf_litter', 'moss_carpet', 'bush', 'firefly_bush', 'short_dry_grass', 'dandelion', 'poppy', 'pink_petals', 'wildflowers',
             'azure_bluet', 'oxeye_daisy', 'cornflower', 'tall_grass', 'large_fern')
    from b41_vol import load_box
    from b31_io import REG
    def yaw_to(x, z, tx, tz): return round(math.degrees(math.atan2(-(tx-x), tz-z)))
    def tp(name, x, z, tx, tz, prefer=None, pitch=5):
        best = None
        NBk = np.array(NB['블록'])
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
    P = [('포니 새 해변 가운데(중앙 바다 쪽 보기)', 3340, 4990, int(CX), int(CZ)), ('포니 새 해변 남동 끝(해변 따라 북서 보기)', 3368, 5018, 3315, 4960),
         ('포니 부두 끝(중앙 해역·새 해변 보기)', 3287, 4858, int(CX), int(CZ), ('spruce_planks',)), ('포니 옛 서쪽 해변 바위 해안(남쪽 보기)', 2858, 4985, 2900, 5100, ('stone', 'andesite', 'mossy_cobblestone', 'cobblestone')),
         ('포니 옛 서쪽 해변 자갈 만(길 끝, 바다 보기)', 2875, 5009, 2820, 5009, ('gravel',)), ('포니 옛 서쪽 해변 녹색 절벽 발치(북쪽 보기)', 2925, 5050, 2900, 4950, ('moss_block', 'mossy_cobblestone')),
         ('아칼라 동해안 아래 새 곶(서쪽 섬 쪽 보기)', 3925, 4490, 3700, 4480), ('아칼라 안쪽 만 동쪽 기슭(기울어진 만 보기)', 3830, 4300, 3700, 4300)]
    out = [tp(*p) for p in P]
    (QA/'06-2_tp.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
    for o in out: print(o)
log('끝')
