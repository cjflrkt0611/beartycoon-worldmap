"""06-6 그림(읽기만): 위에서 높이 음영 전후(지역별·자리별), 눈높이 전후(툰드라 3·로비 2·바람 4, 절벽을 아래에서 올려다보기 포함), /tp 12곳 판독(후 월드).
눈높이 자리: 고정 + 자동(바람 몸체 면이 높은 가장자리, 로비 고원 둘레 절벽: 바깥 40칸에서 면을 올려다봄)
출력: Preview/06-6_위_<자리>.png, 06-6_눈높이_<지역>.png, QA/06-6_그림좌표.json, QA/06-6_tp.json
실행: python -I Source/06-6_그림.py [위|눈|tp]"""
import sys, json, time, math
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
ED = WS/'Editing'; PV = WS/'Preview'; QA = WS/'QA'; BK = WS/'백업/06-6'
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
X0, Z0 = 2048, 0
ARG = sys.argv[1:] or ['위', '눈', 'tp']
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
import importlib.util
_spec = importlib.util.spec_from_file_location('sh', WS/'Source/06-1_음영.py'); SH = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(SH)
A = np.load(ED/'06-6_전판독.npz'); B = np.load(ED/'06-6_후판독.npz'); F = np.load(ED/'06-6_고정잠금.npz'); D = np.load(ED/'06-6_설계.npz')
NB = json.loads((ED/'06-6_후이름.json').read_text(encoding='utf8')); bB = np.array(NB['바이옴'])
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
BOX = {'툰드라_전체': (3480, 0, 6000, 1540, 0.4), '로비_전체': (2048, 2290, 3960, 3960, 0.45), '바람_전체': (4240, 1290, 6000, 2610, 0.5),
       '03-1_마루남쪽_계단식턱': (4700, 850, 5000, 1150, 2.0), '03-1_북봉서쪽': (4600, 600, 4900, 900, 2.0), '툰드라_북쪽해안절벽': (3700, 120, 4100, 420, 1.5),
       '로비_고원남쪽절벽': (3000, 3550, 3300, 3850, 2.0), '로비_고원북쪽절벽': (2900, 2560, 3300, 2860, 1.8), '로비_서쪽산록': (2300, 2850, 2700, 3250, 1.5),
       '바람_몸체사이저지': (4900, 1950, 5200, 2250, 2.0), '바람_북서사면': (4300, 1350, 4600, 1650, 2.0), '바람_동쪽저지': (5500, 1700, 5900, 2100, 1.5)}
if '위' in ARG:
    for nm, (x0, z0, x1, z1, sc) in BOX.items():
        vert = (x1-x0) > 1.4*(z1-z0)
        pair(shade(A, x0, z0, x1, z1, sc, f'전 {nm}'), shade(B, x0, z0, x1, z1, sc, f'후 {nm}'), vertical=vert).save(PV/f'06-6_위_{nm}.png')
    log('위 그림')
g = A['g'].astype(np.int32); H, W = g.shape
def surf_y(S, x, z):
    return int(max(S['g'][z-Z0, x-X0], S['fl'][z-Z0, x-X0] if S['fl'][z-Z0, x-X0] > S['g'][z-Z0, x-X0] else -999))
def face_spots(mask, n, minh=20, sep=150):
    """mask 가장자리 열 중 바깥 이웃이 minh↑ 낮은 곳 → (면 x,z, 바깥 방향) 높이차 큰 순, sep 칸 떨어지게"""
    pad = np.pad(g, 1, mode='edge'); out = []
    nbs = ((1, 0), (-1, 0), (0, 1), (0, -1))
    hs = np.stack([pad[1+a:1+a+H, 1+b:1+b+W] for a, b in nbs])
    drop = g-hs.min(0)
    cand = mask & (drop >= minh) & ~F['KEEP'] | (mask & (drop >= minh) & F['BODY'])
    zz, xx = np.nonzero(cand)
    order = np.argsort(-drop[zz, xx])
    for k in order:
        z, x = int(zz[k]), int(xx[k])
        if any(abs(x+X0-a) < sep and abs(z+Z0-b) < sep for a, b, _ in out): continue
        # 바깥 방향: σ6 경사 내리막
        gs_ = nd.gaussian_filter(g[max(0, z-12):z+13, max(0, x-12):x+13].astype(float), 4)
        gz, gx = np.gradient(gs_); cz, cx = min(12, z), min(12, x)
        v = np.array([-gx[cz, cx], -gz[cz, cx]]); v = v/max(np.hypot(*v), 1e-6)
        ok = False
        for dd in (40, 30, 50, 25, 60, 35, 70):
            ox, oz = int(x+X0+v[0]*dd), int(z+Z0+v[1]*dd)
            if not (0 <= oz-Z0 < H and 0 <= ox-X0 < W) or wat(B)[oz-Z0, ox-X0]: continue
            ring = (slice(max(0, oz-Z0-3), oz-Z0+4), slice(max(0, ox-X0-3), ox-X0+4))
            if (B['top'][ring] > B['g'][ring]+1).any(): continue           # 나무 수관 밑은 피함
            if g[oz-Z0, ox-X0] > g[z, x]-8: continue                         # 면보다 충분히 낮은 곳에서 올려다봄
            ok = True; break
        if not ok: continue
        out.append((x+X0, z+Z0, (ox, oz)))
        if len(out) >= n: break
    return out
if '눈' in ARG or 'tp' in ARG:
    REGm = F['REGION']
    rim_lob = (REGm == 3) & (g >= 140)
    rim_lob = rim_lob & ~nd.binary_erosion(rim_lob, iterations=2)
    body_edge = F['BODY'] & ~nd.binary_erosion(F['BODY'], iterations=1)
    body_edge &= ~nd.binary_dilation(F['E16'] | F['OHK'] | F['ART6'] | F['ROAD3'] | F['SOFT'] | F['R31'], iterations=8)   # 면 다듬기를 한 곳만
    tun_cliff = (REGm == 1) & D['CLIFFZ'] & D['MOD']
    WSP = face_spots(body_edge, 3, 30, 250)
    LSP = face_spots(rim_lob, 2, 12, 400)
    TSP = face_spots(tun_cliff, 1, 10, 300)
    # 바람 몸체 사이 저지: 바람 지역 바뀐 사면 열 중 Y≤110, (5100,2000)에 가장 가까운 곳 → 북쪽 몸체 쪽 보기
    lowm = (REGm == 2) & D['MOD'] & (g <= 110) & ~wat(B)
    zz_, xx_ = np.nonzero(lowm); k_ = np.argmin(np.hypot(xx_+X0-5100, zz_+Z0-2000)); LOWW = (int(xx_[k_]+X0), int(zz_[k_]+Z0))
    VIEWS = {'툰드라': [('03-1 계단식 턱(남쪽 골짜기에서 마루 쪽)', (4880, 1215), (4840, 990), 4, 300), ('03-1 동쪽 사면(동쪽에서 서쪽 마루)', (5060, 960), (4870, 940), 4, 300)]
             + [(f'툰드라 절벽 올려다보기 ({x},{z})', o, (x, z), 1, 160) for x, z, o in TSP],
             '로비': [(f'로비 고원 절벽 올려다보기 ({x},{z})', o, (x, z), 1, 160) for x, z, o in LSP],
             '바람': [(f'바람 고원 몸체 면 올려다보기 ({x},{z})', o, (x, z), 1, 160) for x, z, o in WSP] + [('바람 몸체 사이 저지 사면', LOWW, (LOWW[0], LOWW[1]-160), 8, 260)]}
    (QA/'06-6_그림좌표.json').write_text(json.dumps({k: [dict(제목=a, 눈=list(b), 봄=list(c)) for a, b, c, _, _ in v] for k, v in VIEWS.items()}, ensure_ascii=False, indent=1), encoding='utf8')
if '눈' in ARG:
    from b41_vol import load_box, clear_cache
    from b41_render import render, label, grid, COL
    COL.update({'mossy_cobblestone': (95, 110, 85), 'tuff': (110, 110, 100), 'coarse_dirt': (119, 85, 59), 'snow_block': (240, 248, 250), 'snow': (245, 250, 252),
                'packed_ice': (141, 180, 250), 'blue_ice': (116, 167, 253), 'ice': (145, 183, 253), 'powder_snow': (248, 253, 253), 'andesite': (136, 136, 137), 'calcite': (223, 224, 220),
                'cobblestone': (122, 122, 122), 'gravel': (131, 127, 126)})
    for reg, vs in VIEWS.items():
        ims = []
        for title, (cx, cz), (lx, lz), up, R in vs:
            dx, dz = lx-cx, lz-cz; L = max(math.hypot(dx, dz), 1)
            bx0, bx1 = int(min(cx, cx+dx/L*R))-70, int(max(cx, cx+dx/L*R))+70
            bz0, bz1 = int(min(cz, cz+dz/L*R))-70, int(max(cz, cz+dz/L*R))+70
            bx0, bz0 = max(bx0, X0), max(bz0, Z0); bx1, bz1 = min(bx1, 6000), min(bz1, Z0+H)
            cyb = surf_y(A, cx, cz)
            y0 = max(40, min(cyb, surf_y(A, lx, lz))-40); y1 = min(319, max(int(A['g'][bz0-Z0:bz1-Z0, bx0-X0:bx1-X0].max())+6, cyb+40))
            for tag, S, src in (('전', A, BK), ('후', B, REGION)):
                clear_cache()
                V = load_box(bx0, bz0, bx1, bz1, y0, y1, src=src, fallback=REGION)
                cy = surf_y(S, cx, cz)+1.7+up
                ly = surf_y(S, lx, lz)+0.5 if R > 200 else (surf_y(S, lx, lz)*0.6+cy*0.4)
                im = render(V, (bx0, y0, bz0), (cx+0.5, cy, cz+0.5), (lx+0.5, ly, lz+0.5), W=560, H=315, fov=80, maxd=R, step=0.35 if R < 300 else 0.6)
                ims.append(label(im, f'{tag} {title}', f'눈 ({cx},{int(cy)},{cz}) → ({lx},{lz})'))
            log(reg, title)
        grid(ims, 2).save(PV/f'06-6_눈높이_{reg}.png')
    log('눈높이 그림')
if 'tp' in ARG:
    PASS_ = ('air', 'cave_air', 'short_grass', 'fern', 'leaf_litter', 'moss_carpet', 'bush', 'firefly_bush', 'short_dry_grass', 'dandelion', 'poppy', 'pink_petals', 'wildflowers',
             'azure_bluet', 'oxeye_daisy', 'cornflower', 'tall_grass', 'large_fern', 'snow', 'dead_bush', 'tall_dry_grass')
    from b41_vol import load_box
    from b31_io import REG
    NBk = np.array(NB['블록'])
    def yaw_to(x, z, tx, tz): return round(math.degrees(math.atan2(-(tx-x), tz-z)))
    def tp(name, x, z, tx, tz, pitch=-10):
        best = None
        for r in range(0, 30):
            for ddx in range(-r, r+1):
                for ddz in range(-r, r+1):
                    if max(abs(ddx), abs(ddz)) != r: continue
                    xx, zz = x+ddx, z+ddz
                    if B['fl'][zz-Z0, xx-X0] > B['g'][zz-Z0, xx-X0]: continue
                    y = int(B['g'][zz-Z0, xx-X0])+1
                    V = load_box(xx, zz, xx+1, zz+1, y-1, y+2, src=REGION, fallback=None)
                    nm = [REG.names[V[k, 0, 0]] for k in range(3)]
                    if nm[1] in PASS_ and nm[2] in PASS_ and nm[0] not in ('water', 'lava') and not nm[0].endswith('leaves'):
                        best = (xx, y, zz, nm[0], nm[1], str(bB[B['bio'][zz-Z0, xx-X0]])); break
                if best: break
            if best: break
        if not best: return dict(이름=name, 실패=True)
        xx, y, zz, blk, cov, bio = best
        return dict(이름=name, tp=f'/tp @s {xx} {y} {zz} {yaw_to(xx, zz, tx, tz)} {pitch}', 발밑=blk, 발칸=cov, 바이옴=bio)
    P = [('툰드라 03-1 계단식 턱(남쪽 골짜기 머리에서 마루 보기)', 4880, 1215, 4840, 990), ('툰드라 03-1 동쪽 사면(마루 보기)', 5060, 960, 4870, 940),
         ('툰드라 북쪽 해안 절벽 위(바다 보기)', 3900, 260, 3900, 120)]
    P += [(f'툰드라 절벽 발치(면 올려다보기)', o[0], o[1], x, z) for x, z, o in TSP]
    P += [(f'로비 고원 절벽 발치(면 올려다보기)', o[0], o[1], x, z) for x, z, o in LSP] + [('로비 서쪽 산록 사면', 2500, 3050, 2700, 3050)]
    P += [(f'바람 고원 몸체 면 앞(올려다보기)', o[0], o[1], x, z) for x, z, o in WSP] + [('바람 몸체 사이 저지 사면', LOWW[0], LOWW[1], LOWW[0], LOWW[1]-160), ('바람 동쪽 저지 사면', 5700, 1900, 5500, 1900)]
    out = [tp(*p) for p in P]
    (QA/'06-6_tp.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
    for o in out: print(o)
log('끝')
