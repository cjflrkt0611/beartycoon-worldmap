"""04-1A 그림 (읽기 전용 자료로만 그림, 월드 쓰기 없음). 출력 Preview/04-1A_*.png
1 전체평면  2 복구_위에서  3 복구_눈높이  4 동굴①·② 단면  5 동굴①·② 단별평면  6 분위기 시안  7 다리 대안
실행: python -I Source/04-1A_그림.py [항목번호...]
"""
import sys, json, math
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont

WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'; QA = WS/'QA'; PV = WS/'Preview'; ROOT = WS.parent
WIND = ROOT/'바람마을/BearTycoon_B3_Wind/WorldPainter'
OX, OZ, N = 4104, 1054, 1792
F = lambda s: ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', s)
FB = lambda s: ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', s)
ROCK, AIR, POOL, OUT, LAD, BUB, MET, CRY, LIT, PATH, FALL, DOOR, SOUL = range(13)
VC = {ROCK: (112, 112, 116), AIR: (34, 36, 44), POOL: (45, 110, 205), OUT: (196, 214, 232), LAD: (168, 118, 58), BUB: (170, 235, 255), MET: (48, 40, 58),
      CRY: (186, 120, 235), LIT: (255, 222, 120), PATH: (176, 156, 112), FALL: (130, 190, 245), DOOR: (215, 215, 222), SOUL: (90, 66, 48)}
BASE = {'grass_block': (104, 160, 68), 'dirt': (134, 96, 67), 'podzol': (110, 80, 45), 'coarse_dirt': (120, 88, 60), 'gravel': (135, 128, 125),
        'stone': (125, 125, 125), 'andesite': (136, 136, 138), 'cobblestone': (115, 115, 115), 'mossy_cobblestone': (100, 120, 95), 'tuff': (108, 109, 102),
        'snow_block': (240, 246, 250), 'snow': (240, 246, 250), 'dirt_path': (160, 130, 75), 'water': (55, 90, 190), 'calcite': (223, 224, 220),
        'diorite': (188, 188, 188), 'granite': (149, 103, 85), 'spruce_planks': (115, 85, 50), 'spruce_slab': (115, 85, 50), 'spruce_stairs': (115, 85, 50),
        'stone_bricks': (122, 122, 122), 'stone_brick_stairs': (122, 122, 122), 'stone_brick_slab': (122, 122, 122), 'mossy_stone_bricks': (110, 125, 100),
        'polished_andesite': (140, 142, 142), 'packed_ice': (140, 175, 235), 'ice': (150, 185, 240), 'moss_block': (89, 109, 45), 'clay': (160, 165, 178)}

def load():
    D = np.load(ED/'04-1A_판독.npz'); nm = json.loads((ED/'04-1A_판독_이름.json').read_text(encoding='utf8'))['ws']
    A = np.load(ED/'04-1A_복구.npz')
    return D, nm, A

def colors_ws(D, nm):
    pal = np.array([BASE.get(n, (150, 150, 150) if 'leaves' not in n else (80, 130, 60)) for n in nm], np.float32)
    return pal[D['ws_gid']]

def hill(h, col, step=1, light=1.0):
    t = h.astype(np.float32)
    sh = np.clip(1+0.045*(np.roll(t, 1, 0)-t)/step+0.03*(np.roll(t, 1, 1)-t)/step, 0.55, 1.35)
    hfac = 0.75+0.25*np.clip((t-70)/170, 0, 1)
    return np.clip(col*sh[..., None]*hfac[..., None]*light, 0, 255)

def after_colors(D, nm, A, col):
    g0 = D['ws_g'].astype(int); g1 = A['g_after'].astype(int)
    ch = g1 != g0
    gy, gx = np.gradient(g1.astype(float))
    steep = np.hypot(gx, gy) > 1.6
    c = col.copy()
    c[ch & steep] = BASE['stone']; c[ch & ~steep] = BASE['grass_block']
    gap = A['gap']; c[gap] = BASE['spruce_planks']
    return c

def art_layer(D, before=True):
    P = np.load(ED/'04-1A_인공블록.npy').astype(int)
    return P

def label(img, text, sub=None, size=18):
    d = ImageDraw.Draw(img); d.rectangle([0, 0, img.width, size+8], fill=(0, 0, 0)); d.text((6, 2), text, font=F(size), fill=(255, 255, 255))
    if sub: d.text((6, img.height-size-4), sub, font=F(size-4), fill=(255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0))
    return img

def hstack(ims, gap=8, bg=(20, 20, 20)):
    W = sum(i.width for i in ims)+gap*(len(ims)-1); H = max(i.height for i in ims)
    c = Image.new('RGB', (W, H), bg); x = 0
    for i in ims: c.paste(i, (x, 0)); x += i.width+gap
    return c

def vstack(ims, gap=8, bg=(20, 20, 20)):
    W = max(i.width for i in ims); H = sum(i.height for i in ims)+gap*(len(ims)-1)
    c = Image.new('RGB', (W, H), bg); y = 0
    for i in ims: c.paste(i, (0, y)); y += i.height+gap
    return c

# ---------------------------------------------------------------- 1 전체 평면
def fig_plan():
    D, nm, A = load(); R = json.loads((QA/'04-1A_실측.json').read_text(encoding='utf8')); TM = json.loads((QA/'04-1A_시간.json').read_text(encoding='utf8'))
    RB = json.loads((QA/'04-1A_복구.json').read_text(encoding='utf8'))
    s = 2
    col = colors_ws(D, nm)
    img = hill(D['ws_g'], col)
    # 동굴 발자국(파낼 범위) 반투명
    for key in ('①', '②'):
        Z = np.load(ED/f'04-1A_동굴{key}.npz'); L = Z['L']; b = Z['box']
        foot = ((Z['carved']) & (L != OUT)).any(0)
        sl = np.s_[b[1]-OZ:b[4]-OZ, b[0]-OX:b[3]-OX]
        sub = img[sl]; sub[foot] = sub[foot]*0.35+np.array([0, 230, 255])*0.65
    img = img[::s, ::s]
    im = Image.fromarray(img.astype(np.uint8)).convert('RGB')
    d = ImageDraw.Draw(im)
    P = lambda x, z: ((x-OX)/s, (z-OZ)/s)
    gA = A['g_after'].astype(int)
    # 다리(상판 보수 후 Y)
    for br in R['bridges']:
        (x0, z0), (x1, z1) = br['start'], br['end']
        xs = np.linspace(x0, x1, br['length']+1).round().astype(int); zs = np.linspace(z0, z1, br['length']+1).round().astype(int)
        yy = gA[zs-OZ, xs-OX]; br['y_min'] = int(yy.min()); br['y_start'] = int(yy[0]); br['y_end'] = int(yy[-1])
        d.line([P(x0, z0), P(x1, z1)], fill=(255, 235, 120), width=3)
        mx, mz = P((x0+x1)/2, (z0+z1)/2)
        d.text((mx+5, mz-8), f"다리{br['id']} {br['length']}칸 {br['walk_s']:.0f}초", font=F(13), fill=(255, 240, 160), stroke_width=2, stroke_fill=(0, 0, 0))
    for gp in RB['deck_gaps']:
        x0, z0, x1, z1 = gp['box']; cx, cz = P((x0+x1)/2, (z0+z1)/2)
        d.line([(cx-7, cz-7), (cx+7, cz+7)], fill=(255, 40, 40), width=4); d.line([(cx-7, cz+7), (cx+7, cz-7)], fill=(255, 40, 40), width=4)
        d.text((cx-60, cz+8), '상판 끊김→보수', font=F(12), fill=(255, 120, 120), stroke_width=2, stroke_fill=(0, 0, 0))
    # 다리 쉼터(대안 B)
    for (x, z, t) in [(4636, 1820, '쉼터·꺾임(B)'), (5278, 2010, '쉼터(B)')]:
        cx, cz = P(x, z); d.ellipse([cx-6, cz-6, cx+6, cz+6], outline=(120, 255, 120), width=3)
        d.text((cx+9, cz-6), t, font=F(12), fill=(160, 255, 160), stroke_width=2, stroke_fill=(0, 0, 0))
    # 대안 C
    c = TM['대안C']; (xa, xb), zc = c['x'], c['z']
    for x in range(xa, xb, 6): d.line([P(x, zc), P(min(x+3, xb), zc)], fill=(255, 140, 255), width=3)
    d.text((P(xa, zc)[0]+2, P(xa, zc)[1]+30), f'대안 C 다리 {c["span"]}칸', font=F(13), fill=(255, 170, 255), stroke_width=2, stroke_fill=(0, 0, 0))
    # 지금 진입로(삭제)
    for k, e in RB['entrances'].items():
        x0, z0, x1, z1 = e['box']
        d.rectangle([P(x0, z0), P(x1, z1)], outline=(255, 60, 60), width=2)
        d.text((P(x1, z0)[0]+4, P(x1, z0)[1]), f'{k} 삭제', font=FB(13), fill=(255, 90, 90), stroke_width=2, stroke_fill=(0, 0, 0))
    # 고원 이름
    for p in R['plateaus']:
        cx, cz = P(*p['center'])
        d.text((cx-40, cz-10), f"{p['name'].split('(')[0]} Y{p['summit_median']}", font=FB(15), fill=(255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0))
    # 새 노선: 길 끝 → 입구 → 정상
    T1, T2 = TM['①오르기_기포기둥'], TM['②오르기_기포굴뚝']
    for (road, mouth, summit, txt) in [((4303, 1977), (4314, 1977), (4429, 1957), f"① 폭포 동굴 {T1['walk_s']:.0f}초(기포)/{TM['①오르기_걷는길']['walk_s']:.0f}초(걷는 길)"),
                                       ((5352, 2252), (5352, 2251), (5433, 2215), f"② 폭포 동굴 {T2['walk_s']:.0f}초(기포)/{TM['②오르기_걷는길']['walk_s']:.0f}초(걷는 길)")]:
        d.line([P(*road), P(*mouth), P(*summit)], fill=(0, 255, 255), width=3)
        for q in (mouth, summit):
            cx, cz = P(*q); d.ellipse([cx-6, cz-6, cx+6, cz+6], fill=(0, 255, 255), outline=(0, 0, 0))
        cx, cz = P(*mouth)
        d.text((cx+4 if mouth[0] < 4400 else cx-60, cz+14 if mouth[0] < 4400 else cz+10), txt, font=FB(14), fill=(140, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0))
    for (x, z, t) in [(4460, 1951, '정상① 지정점'), (5433, 2215, '정상② 지정점')]:
        cx, cz = P(x, z); d.rectangle([cx-4, cz-4, cx+4, cz+4], outline=(255, 255, 255), width=2)
    # 옆 표
    side = Image.new('RGB', (470, im.height), (24, 26, 30)); ds = ImageDraw.Draw(side)
    y = 10
    def line(t, c=(230, 230, 230), f=F(15), dy=22):
        nonlocal y; ds.text((12, y), t, font=f, fill=c); y += dy
    line('바람 고원 동선 — 지금 → 설계', (255, 255, 255), FB(19), 30)
    cur = TM['현재']
    line('접경 길 끝 → 진입 고원 정상 (걷기/달리기)', (255, 230, 150), FB(15))
    line(f"  지금 ① 남서 사다리 143칸: {cur['①길끝→정상']['walk_s']:.0f} / {cur['①길끝→정상']['run_s']:.0f}초", (255, 140, 140))
    line(f"  지금 ② 남동 사다리 145칸: {cur['②길끝→정상']['walk_s']:.0f} / {cur['②길끝→정상']['run_s']:.0f}초", (255, 140, 140))
    line(f"  설계 ① 기포 기둥 길: {T1['walk_s']:.0f} / {T1['run_s']:.0f}초  걷는 길: {TM['①오르기_걷는길']['walk_s']:.0f} / {TM['①오르기_걷는길']['run_s']:.0f}초", (140, 255, 255))
    line(f"  설계 ② 기포 굴뚝 길: {T2['walk_s']:.0f} / {T2['run_s']:.0f}초  걷는 길: {TM['②오르기_걷는길']['walk_s']:.0f} / {TM['②오르기_걷는길']['run_s']:.0f}초", (140, 255, 255))
    line('  목표 90초 이하 [제안]', (200, 200, 200), F(13), 26)
    line('내려오기 (정상 → 맨 아래 웅덩이)', (255, 230, 150), FB(15))
    line(f"  ① 단별 뛰어내림 {TM['①내리기_단별']['walk_s']:.0f}초 · 균열 낙하로 {TM['①내리기_균열낙하']['walk_s']:.0f}초", (140, 255, 255))
    line(f"  ② 단별 뛰어내림 {TM['②내리기_단별']['walk_s']:.0f}초 · 철문 지름길 {TM['②내리기_철문지름길(밖까지)']['walk_s']:.0f}초", (140, 255, 255))
    line('  지금: 사다리를 거꾸로 내려옴 약 61초 이상', (255, 140, 140), F(14), 28)
    line('정상 → 중앙 사원 (걷기)', (255, 230, 150), FB(15))
    line(f"  ① 지금(다리5 끊김) {cur['①정상→사원(지금, 다리5 끊김)']['walk_s']:.0f}초 → 상판 보수 {cur['①정상→사원(상판 보수)']['walk_s']:.0f}초", (230, 230, 230))
    line(f"     + 대안 C 암교 {TM['대안C']['w_summit_to_temple_walk']:.0f}초", (255, 170, 255))
    line(f"  ② {cur['②정상→사원']['walk_s']:.0f}초 (직선 610칸이라 60초 목표는 불가)", (230, 230, 230), F(15), 28)
    line('고원 사이 다리 (걷기)', (255, 230, 150), FB(15))
    for br in R['bridges']:
        line(f"  다리{br['id']} {br['link']} {br['length']}칸 Y{br['y_start']}→{br['y_min']}→{br['y_end']}  {br['walk_s']:.0f}초", (230, 230, 230), F(14), 20)
    y += 8
    line('범례', (255, 255, 255), FB(15))
    for c, t in [((0, 230, 255), '새 폭포 동굴(파낼 범위)·새 노선'), ((255, 60, 60), '없앨 진입로 E1–E6'), ((255, 235, 120), '다리(유지)'), ((255, 40, 40), '상판 끊김 2곳(보수)'),
                 ((120, 255, 120), '다리 쉼터·꺾임(대안 B)'), ((255, 140, 255), '대안 C(사용자 결정)')]:
        ds.rectangle([14, y+4, 30, y+16], fill=c); ds.text((38, y), t, font=F(14), fill=(230, 230, 230)); y += 21
    out = hstack([label(im, '바람 고원 전체 평면 (작업장 월드 03-2B2 직후, 1칸=2블록)'), side], gap=0)
    out.save(PV/'04-1A_전체평면.png'); print('1 전체평면')

# ---------------------------------------------------------------- 3D 눈높이(높이 지도 열 렌더)
def render_eye(g, col, cam, look, W=560, H=330, fov=70, maxd=460, pitch=0.0, lad=None, art=None):
    cx, cz, cy = cam; dx, dz = look[0]-cx, look[1]-cz
    n_ = math.hypot(dx, dz); dx, dz = dx/n_, dz/n_
    img = np.zeros((H, W, 3), np.float32)
    rows = np.arange(H)[:, None]
    ybuf = np.full(W, H, np.float32)
    sky = (np.array([150, 190, 235])[None, :]*(1-np.linspace(0, 1, H)[:, None])+np.array([210, 222, 235])[None, :]*np.linspace(0, 1, H)[:, None])
    img[:] = sky[:, None, :]
    ang = np.radians(np.linspace(-fov/2, fov/2, W)); ca, sa = np.cos(ang), np.sin(ang)
    rx = dx*ca-dz*sa; rz = dz*ca+dx*sa
    focal = (W/2)/math.tan(math.radians(fov/2)); hor = H/2+pitch*focal
    Hm, Wm = g.shape
    d = 1.0
    prev_top = None
    while d < maxd:
        x = np.clip((cx+rx*d-OX).astype(int), 0, Wm-1); z = np.clip((cz+rz*d-OZ).astype(int), 0, Hm-1)
        top = g[z, x].astype(np.float32)+1
        dist = d*np.cos(ang)
        ts = hor-(top-cy)/dist*focal
        fog = min(1.0, d/maxd)**1.4
        ctop = col[z, x]; cside = np.array([118, 118, 120], np.float32)[None, :]*np.ones((W, 1))
        x2 = np.clip(x+1, 0, Wm-1); z2 = np.clip(z+1, 0, Hm-1)
        shade = np.clip(1+0.06*(g[z, x2]-g[z, x])+0.08*(g[z2, x]-g[z, x]), 0.6, 1.25)[:, None]
        # 측면 줄무늬(지층)
        for (a, b, c) in ((ts, ts+focal*1.2/dist, ctop*shade), (ts+focal*1.2/dist, ybuf, cside*0.85*shade)):
            m = (rows >= a[None, :]) & (rows < np.minimum(b, ybuf)[None, :])
            cc = c*(1-fog)+np.array([200, 215, 230])*fog
            img[m] = np.broadcast_to(cc[None], (H, W, 3))[m]
        if lad is not None:
            ln = lad['n'][z, x] > 0
            if ln.any():
                a = hor-(lad['hi'][z, x]+1-cy)/dist*focal; b = hor-(lad['lo'][z, x]-cy)/dist*focal
                m = (rows >= a[None, :]) & (rows < np.minimum(b, ybuf)[None, :]) & ln[None, :]
                img[m] = (190, 120, 40)
        if art is not None:
            an = art['n'][z, x] > 0
            if an.any():
                a = hor-(art['hi'][z, x]+1-cy)/dist*focal; b = a+focal*1.0/dist
                m = (rows >= a[None, :]) & (rows < np.minimum(b, ybuf)[None, :]) & an[None, :]
                img[m] = (150, 100, 55)
        ybuf = np.minimum(ybuf, np.maximum(ts, 0))
        d += 0.5 if d < 60 else (1.0 if d < 160 else 2.0)
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))

def fig_restore():
    D, nm, A = load(); RB = json.loads((QA/'04-1A_복구.json').read_text(encoding='utf8'))
    col = colors_ws(D, nm); colA = after_colors(D, nm, A, col)
    g0 = D['ws_g']; g1 = A['g_after']
    Pp = np.load(ED/'04-1A_인공블록.npy').astype(int)   # 흙길·덩굴 제외 인공 블록
    art_n = np.zeros((N, N), bool)
    vis = Pp[:, 1] >= g0[Pp[:, 2]-OZ, Pp[:, 0]-OX]-1
    art_n[Pp[vis, 2]-OZ, Pp[vis, 0]-OX] = True
    tiles = []
    boxes = {'E1': (4370, 2030, 4470, 2115), 'E2': (5310, 2215, 5395, 2290), 'E3': (4715, 1250, 4795, 1370), 'E4': (4880, 2150, 5225, 2400),
             'E5': (5250, 2095, 5600, 2300), 'E6': (4300, 1850, 4460, 1960)}
    for k, (x0, z0, x1, z1) in boxes.items():
        sl = np.s_[z0-OZ:z1-OZ, x0-OX:x1-OX]
        s = max(1, int(560/(x1-x0)))
        a = hill(g0[sl], col[sl]); a[art_n[sl]] = (230, 120, 40)
        b = hill(g1[sl], colA[sl])
        bridge_keep = art_n[sl] & ~(nd.binary_dilation(np.isin(np.arange(1), [0]), iterations=0) if False else np.zeros_like(art_n[sl]))
        ia = Image.fromarray(a.astype(np.uint8)).resize(((x1-x0)*s, (z1-z0)*s), Image.NEAREST)
        ib = Image.fromarray(b.astype(np.uint8)).resize(((x1-x0)*s, (z1-z0)*s), Image.NEAREST)
        e = RB['entrances'][k]
        t = hstack([label(ia, f'{k} 지금', size=16), label(ib, f'{k} 복구 후(설계 시뮬레이션)', size=16)])
        cap = Image.new('RGB', (t.width, 46), (20, 20, 20)); dc = ImageDraw.Draw(cap)
        dc.text((6, 2), e['name'][:70], font=F(14), fill=(255, 230, 160))
        dc.text((6, 22), f"바뀌는 열 {e['terrain_cols']:,} · 메움 {e['raise_blocks']:,} · 깎음 {e['lower_blocks']:,} · 속 굴 메움 {e['gallery_fill_blocks']:,} · 블록 제거 {e['art']['total']:,} (사다리 {e['art']['ladder']}, 판 {e['art']['plank_slab']}, 울타리 {e['art']['fence']}, 석재 {e['art']['stonebrick']})", font=F(13), fill=(220, 220, 220))
        tiles.append(vstack([t, cap], gap=0))
    rows = [hstack(tiles[0:2]), hstack(tiles[2:3]+tiles[5:6]), tiles[3], tiles[4]]
    out = vstack([label(Image.new('RGB', (1200, 30), (0, 0, 0)), '진입로 삭제·복구 전후 (위에서, 주황 = 사다리·휴식참·울타리·석재 블록)')]+rows)
    out.save(PV/'04-1A_복구_위에서.png'); print('2 복구_위에서')
    # 눈높이
    lad = dict(n=D['ws_lad_n'], lo=D['ws_lad_lo'], hi=D['ws_lad_hi'])
    artm = dict(n=(D['ws_art_n'] > 0).astype(np.int16), hi=D['ws_art_hi'])
    # 다리는 유지: 복구 후 그림에서도 다리 상판(B3 다리 발자국 안 인공 블록)은 남김
    S = json.loads((WIND/'settings.json').read_text(encoding='utf8'))
    keep = np.zeros((N, N), bool)
    for b in S['bridges']:
        (xa, za), (xb, zb) = b['start_xz'], b['end_xz']; keep[min(za, zb)-4:max(za, zb)+5, min(xa, xb)-4:max(xa, xb)+5] = True
    art2 = dict(n=((D['ws_art_n'] > 0) & keep).astype(np.int16), hi=D['ws_art_hi'])
    cams = [('E1 남서 사다리(고원① 남서면)', (4405, 2250, 92), (4421, 2070), 0.50),
            ('E2 남동 사다리(고원② 남면)', (5330, 2400, 84), (5352, 2250), 0.55),
            ('E3 NW 다리(설산 패드→NW 고원)', (4640, 1305, 205), (4752, 1310), 0.18),
            ('E4 옛 진입 A(S 고원 남면)', (5030, 2520, 82), (5040, 2300), 0.33),
            ('E5 옛 진입 B(고원② 남동부)', (5560, 2420, 82), (5480, 2230), 0.33),
            ('E6 W 고원 서벽 옛 다리 홈', (4150, 1890, 120), (4345, 1888), 0.33)]
    rows = []
    for name, cam, look, pitch in cams:
        a = render_eye(g0, col, cam, look, pitch=pitch, lad=lad, art=artm)
        b = render_eye(g1, colA, cam, look, pitch=pitch, art=art2)
        rows.append(hstack([label(a, f'{name} — 지금', size=15), label(b, '복구 후(설계 시뮬레이션)', size=15)]))
    out = vstack([hstack(rows[0:2], gap=12), hstack(rows[2:4], gap=12), hstack(rows[4:6], gap=12)], gap=10)
    out.save(PV/'04-1A_복구_눈높이.png'); print('3 복구_눈높이')

# ---------------------------------------------------------------- 단면·평면
PRI = [FALL, BUB, LAD, DOOR, SOUL, POOL, MET, CRY, LIT, PATH, AIR]
def project(L, axis, sl_mask=None):
    """axis 방향으로 우선순위 투영. 반환 라벨 2D."""
    out = np.full(np.delete(L.shape, axis), -1, np.int16)
    for lab in PRI[::-1]:
        m = (L == lab).any(axis)
        out[m] = lab
    return out

def draw_lab(lab2, rock_bg, s, flip=True):
    H, W = lab2.shape
    img = np.zeros((H, W, 3), np.uint8)
    img[:] = (196, 214, 232)
    img[rock_bg] = VC[ROCK]
    for k, c in VC.items():
        if k in (ROCK, OUT): continue
        img[lab2 == k] = c
    if flip: img = img[::-1]
    return Image.fromarray(img).resize((W*s, H*s), Image.NEAREST)

def fig_sections():
    J = json.loads((QA/'04-1A_동굴설계.json').read_text(encoding='utf8'))
    # ① X-Y 투영(Z 띠 1925–1995)
    Z = np.load(ED/'04-1A_동굴①.npz'); L = Z['L']; x0, z0, y0, x1, z1, y1 = Z['box']
    band = L[:, 1925-z0:1995-z0, :]
    lab = project(band, 1)
    rock = (L[:, 1960-z0, :] == ROCK) | ((band == ROCK).all(1))
    rock = (L[:, 1960-z0, :] != OUT)
    s = 4
    im = draw_lab(lab, rock & (lab < 0), s)
    d = ImageDraw.Draw(im)
    Y = lambda y: (y1-1-y)*s
    Xp = lambda x: (x-x0)*s
    for y in range(80, 221, 20):
        d.line([(0, Y(y)), (12, Y(y))], fill=(255, 255, 255)); d.text((14, Y(y)-8), f'Y{y}', font=F(12), fill=(255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0))
    info = J['①']['info']
    for t in info['tiers']:
        d.text((Xp(4462), Y(t['ys'])-10), f"{t['n']} 수면 Y{t['ys']}" + (f"  ↓폭포 {t['fall']}" if t.get('fall') else '  (깊이 5, 균열 낙하 받이)'), font=FB(15), fill=(255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0))
        d.line([(Xp(4440), Y(t['ys'])), (Xp(4460), Y(t['ys']))], fill=(80, 160, 255), width=2)
    for kind, x, y, z, txt in J['①']['marks']:
        px, py = Xp(x), Y(y)
        d.ellipse([px-5, py-5, px+5, py+5], outline=(255, 255, 0), width=2)
        d.text((px+8, py-8), txt.split(':')[0].split('(')[0], font=F(13), fill=(255, 255, 140), stroke_width=2, stroke_fill=(0, 0, 0))
    leg = [(FALL, '폭포(떨어지는 물)'), (POOL, '웅덩이'), (BUB, '기포 기둥(F4 커튼 속)'), (LAD, '덩굴·사다리'), (PATH, '선반·길 바위'), (LIT, '빛(바닥 빛·발광)'), (AIR, '동굴 공기'), (ROCK, '바위')]
    lg = Image.new('RGB', (420, im.height), (24, 26, 30)); dl = ImageDraw.Draw(lg); yy = 40
    dl.text((10, 8), '범례', font=FB(16), fill=(255, 255, 255))
    for k, t in leg:
        dl.rectangle([12, yy+3, 30, yy+17], fill=VC[k]); dl.text((38, yy), t, font=F(14), fill=(230, 230, 230)); yy += 24
    yy += 10
    for s_ in info['segs']:
        dl.text((10, yy), f'{s_[0]}: Y{s_[3]}→{s_[4]}', font=FB(13), fill=(200, 230, 255)); yy += 18
        txt = s_[5]
        for part in [txt[i:i+28] for i in range(0, len(txt), 28)][:3]:
            dl.text((18, yy), part, font=F(12), fill=(180, 180, 180)); yy += 16
    out = hstack([label(im, '동굴 ① 열린 수직 홀형 — 세로 단면(서→동, Z1925–1995 투영)', size=16, sub='입구 M1 서벽 발치 Y73 · 천장 균열 정상 Y218 · 단 사이 폭포 21–33'), lg], gap=0)
    out.save(PV/'04-1A_동굴①_단면.png'); print('4 ①단면')
    # ② 펼친 단면: 입구 → R1 → R2 → R3 → R4 → R5
    Z = np.load(ED/'04-1A_동굴②.npz'); L = Z['L']; x0, z0, y0, x1, z1, y1 = Z['box']
    chain = [(5340, 2262), (5377, 2228), (5410, 2232), (5398, 2186), (5452, 2192), (5432, 2213), (5398, 2222)]
    pts = []
    for a, b in zip(chain[:-1], chain[1:]):
        n = int(math.dist(a, b))
        for t in np.linspace(0, 1, max(n, 1), endpoint=False): pts.append((a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t, math.atan2(b[1]-a[1], b[0]-a[0])))
    W_ = len(pts); Hh = y1-y0
    lab = np.full((Hh, W_), -1, np.int16); rock = np.zeros((Hh, W_), bool)
    for i, (x, z, th) in enumerate(pts):
        nx_, nz_ = -math.sin(th), math.cos(th)
        col_l = []
        for k in range(-14, 15):
            xi, zi = int(round(x+nx_*k))-x0, int(round(z+nz_*k))-z0
            if 0 <= xi < L.shape[2] and 0 <= zi < L.shape[1]: col_l.append(L[:, zi, xi])
        C = np.stack(col_l, 1)
        for labk in PRI[::-1]:
            lab[(C == labk).any(1), i] = labk
        xi, zi = int(round(x))-x0, int(round(z))-z0
        rock[:, i] = L[:, zi, xi] != OUT
    s = 4
    im = draw_lab(lab, rock & (lab < 0), s)
    d = ImageDraw.Draw(im)
    Y = lambda y: (y1-1-y)*s
    for y in range(80, 231, 20):
        d.line([(0, Y(y)), (12, Y(y))], fill=(255, 255, 255)); d.text((14, Y(y)-8), f'Y{y}', font=F(12), fill=(255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0))
    info = J['②']['info']
    acc = np.cumsum([0]+[math.dist(a, b) for a, b in zip(chain[:-1], chain[1:])])
    for r, sx in zip(info['rooms'], acc[1:6]):
        ty = Y(r['pool'])-56 if r['pool'] < 100 else Y(r['pool'])+6
        d.text((sx*s-40, ty), f"{r['n'].split(' ')[0]} 수면 Y{r['pool']}", font=FB(15), fill=(255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0))
        d.text((sx*s-40, ty+20), ' '.join(r['n'].split(' ')[1:]), font=F(13), fill=(230, 230, 230), stroke_width=2, stroke_fill=(0, 0, 0))
    lg = Image.new('RGB', (300, im.height), (24, 26, 30)); dl = ImageDraw.Draw(lg); yy = 10
    dl.text((10, yy), '오르기(방 사이 굴)', font=FB(15), fill=(255, 255, 255)); yy += 26
    for l in info['links']:
        dl.text((10, yy), f'{l[0]}  +{l[2]}', font=F(13), fill=(200, 230, 255)); yy += 18
        for part in [l[3][i:i+24] for i in range(0, len(l[3]), 24)][:3]:
            dl.text((18, yy), part, font=F(12), fill=(180, 180, 180)); yy += 16
    yy += 6
    for k, t in [(FALL, '폭포'), (POOL, '웅덩이'), (BUB, '기포 굴뚝'), (LAD, '덩굴·사다리'), (MET, '운석 조각'), (CRY, '수정'), (DOOR, '철문'), (AIR, '동굴 공기')]:
        dl.rectangle([12, yy+3, 30, yy+17], fill=VC[k]); dl.text((38, yy), t, font=F(13), fill=(230, 230, 230)); yy += 21
    out = hstack([label(im, '동굴 ② 이어진 방형 — 펼친 세로 단면(입구 M2 → R1 → R2 → R3 → R4 → R5, 굴 따라 ±14 투영)'), lg], gap=0)
    out.save(PV/'04-1A_동굴②_단면.png'); print('4 ②단면')

def fig_tierplans():
    J = json.loads((QA/'04-1A_동굴설계.json').read_text(encoding='utf8'))
    for key in ('①', '②'):
        Z = np.load(ED/f'04-1A_동굴{key}.npz'); L = Z['L']; x0, z0, y0, x1, z1, y1 = Z['box']; path = Z['path']; pm = Z['pathmode']
        info = J[key]['info']
        if key == '①':
            levels = [(t['n'], t['ys'], (4378, 1926, 4456, 1996)) for t in info['tiers']]
        else:
            levels = [(r['n'], r['pool'], (r['c'][0]-24, r['c'][1]-20, r['c'][0]+24, r['c'][1]+20)) for r in info['rooms']]
        tiles = []
        for name, ys, (bx0, bz0, bx1, bz1) in levels:
            sub = L[ys-3-y0:ys+5-y0]
            lab = project(sub, 0)
            rock = (L[ys+1-y0] != OUT)
            lab2 = lab[bz0-z0:bz1-z0, bx0-x0:bx1-x0]; rk = rock[bz0-z0:bz1-z0, bx0-x0:bx1-x0]
            s = 6 if key == '①' else 7
            im = draw_lab(lab2, rk & (lab2 < 0), s, flip=False)
            d = ImageDraw.Draw(im)
            sel = (path[:, 1] >= ys-2) & (path[:, 1] <= ys+30)
            for (x, y, z), mm in zip(path[sel], pm[sel]):
                c = {'shelf': (255, 255, 255), 'ladder': (255, 170, 60), 'curtain': (120, 255, 255)}.get(str(mm), (255, 255, 255))
                px, pz = (x-bx0)*s, (z-bz0)*s
                if 0 <= px < im.width and 0 <= pz < im.height: d.ellipse([px-3, pz-3, px+3, pz+3], fill=c)
            for f in info['falls']:
                fx, fz = f[1]
                if key == '①':
                    nm_ = f[0]; hit = nm_.split(' ')[1].split('→')
                    if name not in hit: continue
                else:
                    if name.split(' ')[0] not in f[0].split(' ')[1].split('→'): continue
                px, pz = (fx-bx0)*s, (fz-bz0)*s
                d.text((px-14, pz-22), '폭포', font=FB(13), fill=(200, 240, 255), stroke_width=2, stroke_fill=(0, 0, 0))
                jx, jz = px+4*s, pz+3*s
                d.polygon([(jx, jz-8), (jx-7, jz+6), (jx+7, jz+6)], outline=(255, 80, 80), width=2)
            for kind, x, y, z, txt in J[key]['marks']:
                if abs(y-ys) <= 8:
                    px, pz = (x-bx0)*s, (z-bz0)*s
                    if 0 <= px < im.width and 0 <= pz < im.height:
                        d.text((px+4, pz-6), kind, font=FB(13), fill=(255, 255, 120), stroke_width=2, stroke_fill=(0, 0, 0))
            tiles.append(label(im, f'{name} · 수면 Y{ys} (Y{ys-3}–{ys+4} 투영)', size=15))
        rows = [hstack(tiles[i:i+3]) for i in range(0, len(tiles), 3)]
        leg = Image.new('RGB', (rows[0].width, 40), (24, 26, 30)); dl = ImageDraw.Draw(leg)
        dl.text((8, 8), '흰 점 = 선반 길, 주황 점 = 덩굴·사다리, 하늘 점 = 커튼 뒤 길, 빨간 세모 = 뛰어내리는 자리(아래 단 웅덩이로), 파랑 = 웅덩이, 연파랑 = 폭포', font=F(15), fill=(230, 230, 230))
        out = vstack(rows+[leg])
        out.save(PV/f'04-1A_동굴{key}_단별평면.png'); print('5', key)

# ---------------------------------------------------------------- 분위기 시안(블록 모형 광선 렌더)
def render_vox(L, box, cam, look, up_pitch=0.0, W=760, H=430, fov=78, maxd=110, step=0.25):
    x0, z0, y0 = box[0], box[1], box[2]
    ny, nz, nx = L.shape
    solid = np.isin(L, (ROCK, PATH, MET, CRY, LIT, DOOR, SOUL, LAD))
    # 카메라가 바위·물 속이면 가장 가까운 동굴 공기 칸(머리 위 1칸도 공기)으로 옮김
    air = (L == AIR) & np.roll(L == AIR, -1, 0)
    ci = (int(cam[1])-y0, int(cam[2])-z0, int(cam[0])-x0)
    if not air[ci]:
        dist, ind = nd.distance_transform_edt(~air, return_indices=True)
        j = tuple(ind[:, ci[0], ci[1], ci[2]])
        cam = (j[2]+x0+0.5, j[0]+y0+0.6, j[1]+z0+0.5)
    water = np.isin(L, (POOL,))
    # 빛: 발광(LIT·CRY) 거리, 하늘 구멍 아래(위로 바위 없음), 물 둘레 젖은 바위
    dl = nd.distance_transform_edt(~np.isin(L, (LIT, CRY)))
    blk = np.isin(L, (ROCK, PATH, MET, DOOR, SOUL))
    skyopen = np.flip(np.cumprod(np.flip(~blk, 0), 0), 0).astype(bool) & ~blk
    wet = nd.distance_transform_edt(~np.isin(L, (POOL, FALL, BUB))) <= 3
    bright = np.clip(1.3-dl/14.0, 0.28, 1.3)
    bright = np.maximum(bright, skyopen*1.2)
    cx, cy, cz = cam
    dx, dy, dz = look[0]-cx, look[1]-cy, look[2]-cz
    n = math.sqrt(dx*dx+dy*dy+dz*dz); dx, dy, dz = dx/n, dy/n, dz/n
    # 카메라 기저
    fwd = np.array([dx, dy, dz]); right = np.cross(fwd, [0, 1, 0]); right /= np.linalg.norm(right); up = np.cross(right, fwd)
    f = (W/2)/math.tan(math.radians(fov/2))
    u = (np.arange(W)-W/2)[None, :]/f; v = (H/2-np.arange(H))[:, None]/f
    dirs = fwd[None, None, :]+u[..., None]*right[None, None, :]+v[..., None]*up[None, None, :]
    dirs /= np.linalg.norm(dirs, axis=2, keepdims=True)
    col = np.zeros((H, W, 3), np.float32); alive = np.ones((H, W), bool); trans = np.ones((H, W), np.float32)
    prev = np.stack([np.full((H, W), cx), np.full((H, W), cy), np.full((H, W), cz)], 2)
    pi_prev = np.floor(prev).astype(int)
    t = 0.3
    while t < maxd and alive.any():
        p = np.array([cx, cy, cz])[None, None, :]+dirs*t
        pi = np.floor(p).astype(int)
        ix, iy, iz = pi[..., 0]-x0, pi[..., 1]-y0, pi[..., 2]-z0
        inside = (ix >= 0) & (ix < nx) & (iy >= 0) & (iy < ny) & (iz >= 0) & (iz < nz)
        ixc, iyc, izc = np.clip(ix, 0, nx-1), np.clip(iy, 0, ny-1), np.clip(iz, 0, nz-1)
        lab = np.where(inside, L[iyc, izc, ixc], OUT)
        br = np.where(inside, bright[iyc, izc, ixc], 1.0)
        wt = np.where(inside, wet[iyc, izc, ixc], False)
        # 면 방향
        dif = pi-pi_prev
        face = np.argmax(np.abs(dif), axis=2)
        fsh = np.choose(face, [0.82, 1.0, 0.70])
        fog = min(1.0, t/maxd)
        hit = alive & np.isin(lab, (ROCK, PATH, MET, CRY, LIT, DOOR, SOUL, LAD))
        if hit.any():
            base = np.zeros((H, W, 3), np.float32)
            for k in (ROCK, PATH, MET, CRY, LIT, DOOR, SOUL, LAD):
                base[lab == k] = VC[k]
            # 젖은 바위: 이끼 낀 녹회색 + 점무늬
            mw = (lab == ROCK) & wt
            base[mw] = (80, 100, 82)
            noise = (((pi[..., 0]*73856093) ^ (pi[..., 1]*19349663) ^ (pi[..., 2]*83492791)) % 7)/30.0
            base *= (0.9+noise)[..., None]
            emis = np.isin(lab, (LIT, CRY))
            light = np.where(lab == LIT, 1.3, np.where(lab == CRY, 0.95, br*fsh))
            c = base*light[..., None]
            c = c*(1-fog*0.85)+np.array([18, 20, 26])*fog*0.85
            col[hit] += (trans[..., None]*c)[hit]
            alive &= ~hit
        sky = alive & (lab == OUT)
        if sky.any():
            col[sky] += (trans[..., None]*np.array([215, 230, 245])*1.1)[sky]; alive &= ~sky
        wm = alive & (lab == POOL)
        if wm.any():
            c = np.array([40, 105, 190])*np.clip(br, 0.35, 1.2)[..., None]
            col[wm] += (trans[..., None]*c*0.85)[wm]; trans[wm] *= 0.15
            alive &= ~(wm & (trans < 0.2))
        fm = alive & np.isin(lab, (FALL, BUB))
        if fm.any():
            c = np.where((lab == BUB)[..., None], np.array([200, 245, 255]), np.array([150, 200, 250]))*np.clip(br, 0.5, 1.3)[..., None]
            a = 0.10
            col[fm] += (trans[..., None]*c*a)[fm]; trans[fm] *= (1-a)
        pi_prev = pi
        t += step
    col[alive] += (trans[..., None]*np.array([14, 15, 20]))[alive]
    # 하늘 빛줄기: 화면 밝은 부분 번짐
    img = np.clip(col, 0, 255)
    glow = nd.gaussian_filter(np.clip(img-200, 0, None), sigma=(6, 6, 0))
    img = np.clip(img+glow*0.6, 0, 255)
    return Image.fromarray(img.astype(np.uint8))

def fig_mood():
    Z = np.load(ED/'04-1A_동굴①.npz'); L = Z['L']; b = Z['box']
    a = render_vox(L, b, (4396.5, 145.6, 1962.5), (4436, 160, 1955))
    a = label(a, '분위기 시안 ① 중간 단: S3 서벽 선반(Y142)에서 동쪽 계단 폭포(P3·P4·P5)와 F4 기포 기둥을 바라봄', size=16,
              sub='블록 모형 광선 렌더(설계 근사). 실제 재질·이끼·점적석·발광 이끼·물안개 입자는 B에서 다듬음')
    a.save(PV/'04-1A_분위기_①중간단.png')
    a2 = render_vox(L, b, (4416.5, 80.6, 1975.5), (4428, 200, 1957), fov=84)
    a2 = label(a2, '분위기 시안 ① 맨 아래: P1 둘레에서 올려다본 나선 선반(S1)과 겹겹이 쌓인 웅덩이 턱(P2–P5)', size=16, sub='블록 모형 광선 렌더(설계 근사). 천장 균열은 위 단에 가려 이 시점에선 안 보임')
    a2.save(PV/'04-1A_분위기_①올려다봄.png')
    Z = np.load(ED/'04-1A_동굴②.npz'); L = Z['L']; b = Z['box']
    c = render_vox(L, b, (5420.5, 199.2, 2220.5), (5437, 204, 2211), fov=86)
    c = label(c, '분위기 시안 ② 맨 위 운석 방(R5): 둥근 방 가운데 운석 조각(어두운 암석·수정), 뒤쪽 웅덩이', size=16, sub='블록 모형 광선 렌더(설계 근사). 천장 구멍(지름 9)은 시점 위쪽 — 빛줄기·입자는 B에서 확인')
    c.save(PV/'04-1A_분위기_②운석방.png')
    print('6 분위기')

# ---------------------------------------------------------------- 다리 대안
def fig_bridges():
    D, nm, A = load(); R = json.loads((QA/'04-1A_실측.json').read_text(encoding='utf8')); TM = json.loads((QA/'04-1A_시간.json').read_text(encoding='utf8'))
    g = A['g_after'].astype(int); g0 = D['ws_g'].astype(int)
    panels = []
    for bid, rest_frac, jog in ((5, 0.77, 5), (3, 0.5, 0)):
        br = [b for b in R['bridges'] if b['id'] == bid][0]
        (x0, z0), (x1, z1) = br['start'], br['end']; n = br['length']
        xs = np.linspace(x0, x1, n+1).round().astype(int); zs = np.linspace(z0, z1, n+1).round().astype(int)
        y_now = g0[zs-OZ, xs-OX]; y_fix = g[zs-OZ, xs-OX]
        W_, H_ = 900, 300
        im = Image.new('RGB', (W_, H_), (28, 30, 36)); d = ImageDraw.Draw(im)
        ymin, ymax = 150, 250
        Xp = lambda i: 40+i*(W_-80)/n; Yp = lambda y: H_-30-(y-ymin)*(H_-60)/(ymax-ymin)
        for yy in range(160, 251, 20):
            d.line([(36, Yp(yy)), (W_-36, Yp(yy))], fill=(55, 58, 66)); d.text((2, Yp(yy)-8), f'Y{yy}', font=F(11), fill=(170, 170, 170))
        d.line([(Xp(i), Yp(y)) for i, y in enumerate(y_now)], fill=(255, 90, 90), width=2)
        d.line([(Xp(i), Yp(y)) for i, y in enumerate(y_fix)], fill=(255, 235, 120), width=3)
        ri = int(n*rest_frac) if bid == 5 else int(np.argmin(y_fix))
        d.rectangle([Xp(ri-5), Yp(y_fix[ri])-2, Xp(ri+5), Yp(y_fix[ri])+8], outline=(120, 255, 120), width=3)
        d.text((Xp(ri-5), Yp(y_fix[ri])+12), '쉼터 11×11' + (f' + 옆으로 {jog}칸 꺾임' if jog else ''), font=F(13), fill=(160, 255, 160))
        d.text((10, 6), f"다리{bid} {br['link']} {br['axis']}축 {n}칸  Y{y_fix[0]}→{y_fix.min()}→{y_fix[-1]}(보수 후)  걷기 {br['walk_s']:.0f}초 / 달리기 {br['run_s']:.0f}초", font=FB(15), fill=(255, 255, 255))
        d.text((10, 28), '빨강 = 지금 저장 지형(끊김 포함), 노랑 = 상판 보수 후, 초록 = 대안 B 쉼터 자리', font=F(13), fill=(200, 200, 200))
        panels.append(im)
    # 대안 비교 표 + C 평면
    c = TM['대안C']
    tb = Image.new('RGB', (900, 330), (24, 26, 30)); d = ImageDraw.Draw(tb)
    rows = [('안', '내용', '시간 효과(걷기)', '판단'),
            ('필수', '다리5 남끝·다리6 서끝 상판 3칸 끊김 보수(B3 상판)', f"고원①→사원 {TM['현재']['①정상→사원(지금, 다리5 끊김)']['walk_s']:.0f}→{TM['현재']['①정상→사원(상판 보수)']['walk_s']:.0f}초", '반드시'),
            ('A', '그대로(보수만)', '다리5 61초, 다리3 41초', '단조로움 그대로'),
            ('B (기본)', '다리5 최저점 쉼터+5칸 꺾임, 다리3 최저점 쉼터', '+2–3초, 30초 토막 둘', '추천'),
            ('C (결정 필요)', f"고원①–중앙 X축 다리 {c['span']}칸 (Z{c['z']}, Y{c['arch_y'][0]}→{c['arch_y'][1]})", f"고원①→사원 {TM['현재']['①정상→사원(상판 보수)']['walk_s']:.0f}→{c['w_summit_to_temple_walk']:.0f}초", '7번째 다리'),
            ('D', '다리5를 동굴·능선 통로로', '—', '불가(받칠 암반 없음)')]
    yy = 10
    for r in rows:
        xs_ = [10, 120, 560, 720]
        for x, t in zip(xs_, r):
            d.text((x, yy), t if len(t) < 48 else t[:47]+'…', font=FB(13) if r is rows[0] else F(13), fill=(255, 255, 255) if r is rows[0] else (220, 220, 220))
        yy += 40 if r is not rows[0] else 28
    out = vstack([label(Image.new('RGB', (900, 30), (0, 0, 0)), '다리 대안 비교 — 가장 긴 다리 5(263칸)·3(175칸)')]+panels+[tb])
    out.save(PV/'04-1A_다리대안.png'); print('7 다리')

if __name__ == '__main__':
    which = set(sys.argv[1:]) or {'1', '2', '4', '5', '6', '7'}
    if '1' in which: fig_plan()
    if '2' in which or '3' in which: fig_restore()
    if '4' in which: fig_sections()
    if '5' in which: fig_tierplans()
    if '6' in which: fig_mood()
    if '7' in which: fig_bridges()
