"""16-0 늪 개선안 그림(읽기만): 안마다 위에서 본 지금/안 + 대표 자리 눈높이 지금/안.
python -I -X utf8 m5_그림.py A|B|C|D|전체"""
import sys, json, math
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\설계시안')
import c0_공통 as C
import v0_눈높이 as V0
HERE = Path(__file__).resolve().parent
FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 18); FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 14)
d = np.load(HERE/'판독_늪개선.npz'); M = np.load(HERE/'늪_마스크.npz'); A = np.load(HERE/'안_개념.npz')
S = json.load(open(HERE/'안_수치.json', encoding='utf8'))
X0, Z0, X1, Z1 = [int(v) for v in d['box']]
HG = d['hg'].astype(np.int32); WY = d['wy'].astype(np.int32); WET = WY > HG
SW, SEA, IW, LAND, VIL = M['SW'], M['SEA'], M['IW'], M['LAND'], M['VIL']
RGB0 = d['rgb'].astype(np.float32); VY = d['vy'].astype(np.int32)
MUD = np.array([86, 72, 62], np.float32); MOSS = np.array([90, 112, 46], np.float32); WATC = np.array([55, 95, 200], np.float32)
SAND = np.array([210, 196, 150], np.float32); GRASS = np.array([92, 150, 58], np.float32)
LEAF = {0: (70, 112, 38), 1: (62, 120, 40), 2: (44, 92, 28), 3: (120, 100, 80)}
TRUNK = {0: (110, 60, 50), 1: (105, 85, 55), 2: (70, 50, 35), 3: (150, 130, 105)}
rng = np.random.default_rng(77)

OKL = (~WET) & (HG >= 66) & ~d['art'] & ~d['tree']
def snap(x, z, r=50):
    sub = OKL[z-Z0-r:z-Z0+r, x-X0-r:x-X0+r]; zz, xx = np.nonzero(sub); k = np.argmin((zz-r)**2+(xx-r)**2)
    return int(xx[k]+x-r), int(zz[k]+z-r)
def f3(yaw):
    f = (yaw-90+180) % 360-180
    names = {0: '남', 45: '남서', 90: '서', 135: '북서', 180: '북', -180: '북', -135: '북동', -90: '동', -45: '남동'}
    nm_ = names[min(names, key=lambda a: abs(a-f))]
    return f'F3 {f:.0f}, {nm_}쪽'

def autocam(CH, box, Hafter=None, rmin=12, rmax=140, step=6):
    """바뀐 칸(CH)이 앞에 많이 보이는 자리·방향: 둘레 30칸 안에서 높은 마른 땅(지은 뒤 기준)만 후보"""
    Ha = HG if Hafter is None else Hafter
    okl = OKL & (Ha >= 66) & ~CH
    loc = nd.maximum_filter(Ha, 41)
    a, b, c, e = box; best = (-1, None)
    czs, cxs = np.nonzero(CH); 
    for z in range(b, e, step):
        for x in range(a, c, step):
            zi, xi = z-Z0, x-X0
            if not okl[zi, xi] or Ha[zi, xi] < loc[zi, xi]-2: continue
            dx = cxs+X0-x; dz = czs+Z0-z; dd = np.hypot(dx, dz); m = (dd > rmin) & (dd < rmax)
            if m.sum() < 50: continue
            ang = np.degrees(np.arctan2(dz[m], dx[m])) % 360
            for yaw in range(0, 360, 20):
                da = np.abs((ang-yaw+180) % 360-180); n = int((da < 32).sum())
                if n > best[0]: best = (n, (x, z, yaw))
    return best[1]
def tpline(cx, cz):
    return f'/tp @s {cx} {int(HG[cz-Z0, cx-X0])+1} {cz}'

def topimg(rgb, vy, box, k, marks=None):
    a, b, c, e = box
    sh = C.shade_rgb(np.clip(rgb, 0, 255).astype(np.uint8), vy)[b-Z0:e-Z0, a-X0:c-X0]
    return Image.fromarray(sh).resize((int((c-a)*k), int((e-b)*k)), Image.LANCZOS)

def axes(dr, ox, oy, box, k):
    a, b, c, e = box
    for x in range((a//100+1)*100, c, 100):
        dr.line([(ox+(x-a)*k, oy), (ox+(x-a)*k, oy+6)], fill='black')
        if x % 200 == 0: dr.text((ox+(x-a)*k-14, oy+6), str(x), fill='black', font=FS)
    for z in range((b//100+1)*100, e, 100):
        dr.line([(ox, oy+(z-b)*k), (ox+6, oy+(z-b)*k)], fill='black')
        if z % 200 == 0: dr.text((ox+8, oy+(z-b)*k-8), str(z), fill='black', font=FS)

def pair_top(rgb0, vy0, rgb1, vy1, box, k, title0, title1, notes, cams, fname, draw_extra=None):
    i0 = topimg(rgb0, vy0, box, k); i1 = topimg(rgb1, vy1, box, k)
    w, h = i0.size
    import textwrap
    lines = [l for t in notes for l in textwrap.wrap(t, max(40, int((w*2+30)/13.5)))]
    can = Image.new('RGB', (w*2+30, h+60+22*len(lines)), 'white'); can.paste(i0, (10, 34)); can.paste(i1, (w+20, 34)); dr = ImageDraw.Draw(can)
    dr.text((10, 6), title0, fill='black', font=FB); dr.text((w+20, 6), title1, fill='darkred', font=FB)
    for ox in (10, w+20): axes(dr, ox, 34, box, k)
    a, b = box[:2]
    for n_, (cx, cz, yaw) in enumerate(cams):
        for ox in (10, w+20):
            p = (ox+(cx-a)*k, 34+(cz-b)*k); r = math.radians(yaw)
            dr.ellipse([p[0]-6, p[1]-6, p[0]+6, p[1]+6], outline='magenta', width=3)
            dr.line([p, (p[0]+math.cos(r)*40, p[1]+math.sin(r)*40)], fill='magenta', width=3)
            dr.text((p[0]+8, p[1]-22), f'눈{n_+1}', fill='magenta', font=FB)
    if draw_extra: draw_extra(dr, w+20, 34, box, k)
    for i, t in enumerate(lines): dr.text((10, h+44+22*i), t, fill='black', font=FS)
    can.save(C.PV/fname); print('저장', fname, can.size)

def eye_pair(H0, RGB_0, WT0, H1, RGB_1, WT1, vox1, cam, yaw, title, fname, pitch=-3, R=300, vox0=None):
    a = V0.render(H0, RGB_0, WT0, (X0, Z0), cam, yaw, pitch, vox0, size=(820, 440), R=R, fog=480)
    b = V0.render(H1, RGB_1, WT1, (X0, Z0), cam, yaw, pitch, vox1, size=(820, 440), R=R, fog=480)
    can = Image.new('RGB', (1660, 500), 'white'); can.paste(a, (0, 54)); can.paste(b, (840, 54)); dr = ImageDraw.Draw(can)
    dr.text((6, 6), '지금', fill='black', font=FB); dr.text((846, 6), '안', fill='darkred', font=FB)
    dr.text((6, 30), title, fill='black', font=FS)
    can.save(C.PV/fname); print('저장', fname)

def tree_vox(trees, near, R=320):
    """나무 개념 복셀(칸 설계 아님): 맹그로브 = 뿌리 아치+줄기+잎, 덩굴 참나무 = 줄기+넓은 잎+덩굴, 짙은 참나무 = 2×2 줄기+큰 잎, 고사목 = 벗긴 줄기"""
    vox = {}
    cx, cz = near
    for (x, z, kind, cr) in trees:
        x, z, kind = int(x), int(z), int(kind)
        if math.hypot(x-cx, z-cz) > R: continue
        zi, xi = z-Z0, x-X0
        base = max(int(HG[zi, xi]), int(WY[zi, xi]) if WET[zi, xi] else -999)+1
        r2 = np.random.default_rng(x*7919+z)
        tc = TRUNK[kind]; lc = np.array(LEAF[kind], float)
        if kind == 3:
            hgt = int(r2.integers(3, 7))
            for y in range(base, base+hgt): vox[(x, y, z)] = tc
            if r2.random() < 0.6: vox[(x+1, base+hgt-2, z)] = tc
            continue
        if kind == 0:   # 맹그로브: 뿌리
            for dx, dz in ((-1, 0), (1, 0), (0, -1), (0, 1), (-2, 0), (0, 2)):
                if r2.random() < 0.7:
                    for y in range(int(HG[zi+dz, xi+dx])+1, base+2): vox[(x+dx, y, z+dz)] = (95, 70, 55)
            hgt = int(r2.integers(5, 8)); tw = 1
        elif kind == 1: hgt = int(r2.integers(4, 7)); tw = 1
        else: hgt = int(r2.integers(5, 8)); tw = 2
        for y in range(base, base+hgt):
            for ox in range(tw):
                for oz in range(tw): vox[(x+ox, y, z+oz)] = tc
        top = base+hgt; ri = int(math.ceil(cr)); flat = 0.55 if kind == 1 else 0.75
        for dx in range(-ri, ri+1):
            for dz in range(-ri, ri+1):
                for dy in range(-2, 3):
                    rr = math.sqrt(dx*dx+dz*dz+(dy/flat)**2)
                    if rr <= cr*(0.85+0.3*r2.random()):
                        vox[(x+dx, top+dy, z+dz)] = tuple(lc*(0.85+0.3*r2.random()))
        if kind == 1:   # 덩굴
            for _ in range(5):
                dx, dz = int(r2.integers(-ri, ri+1)), int(r2.integers(-ri, ri+1))
                if dx*dx+dz*dz > cr*cr: continue
                for y in range(top-2-int(r2.integers(1, 4)), top-2): vox[(x+dx, y, z+dz)] = (60, 100, 35)
    return vox

def ruin_vox(x0, z0, kind):
    """잠긴 폐허 개념 복셀. kind 1 = 수문 탑(네모, 한쪽이 무너짐), 2 = 별관 벽 조각"""
    vox = {}; r2 = np.random.default_rng(x0+z0)
    SB, MB, CB = (122, 121, 120), (105, 118, 95), (110, 108, 106)
    pick = lambda: [SB, MB, CB][int(r2.integers(0, 3))]
    if kind == 1:
        w, l = 11, 9
        for dx in range(w):
            for dz in range(l):
                edge = dx in (0, w-1) or dz in (0, l-1)
                if not edge: continue
                hcap = 80-int(max(0, dx-3)*1.4)-int(r2.integers(0, 3))      # 동쪽으로 무너짐
                for y in range(63, max(hcap, 67)):
                    if dz in (0, l-1) and dx in (4, 5, 6) and 70 <= y <= 74: continue      # 수문 구멍
                    vox[(x0+dx, y, z0+dz)] = pick()
        for dz in range(-3, l+3):           # 수문 양 날개 잠긴 벽
            for y in range(63, 68):
                if r2.random() < 0.8: vox[(x0-1-int(abs(dz-4) > 5), y, z0+dz)] = pick()
        for _ in range(9):                  # 떨어진 돌
            vox[(x0+w+int(r2.integers(0, 6)), 66+int(r2.integers(0, 2)), z0+int(r2.integers(-2, l+2)))] = pick()
    else:
        segs = [((0, 0), (8, 0), 72), ((0, 0), (0, 6), 69), ((11, 3), (11, 10), 71), ((3, 9), (8, 9), 68)]
        for (a, b), (c, e), top in segs:
            n_ = max(abs(c-a), abs(e-b))
            for t in range(n_+1):
                x = x0+a+round((c-a)*t/max(n_, 1)); z = z0+b+round((e-b)*t/max(n_, 1))
                tt = top-int(r2.integers(0, 3))-(t % 5 == 4)*2
                for y in range(63, tt): vox[(x, y, z)] = pick()
        for dx in range(1, 11):
            for dz in range(1, 9):
                if r2.random() < 0.45: vox[(x0+dx, 66, z0+dz)] = (120, 118, 112)   # 물에 닿은 돌 바닥
    return vox

def base_rgb():
    r = RGB0.copy(); return r

def run_A():
    NEWW = A['NEWW']; HG_A = A['HG_A']
    rgb1 = RGB0.copy(); vy1 = VY.copy()
    rim = nd.binary_dilation(NEWW, iterations=2) & ~NEWW & ~WET & SW
    rgb1[rim] = rgb1[rim]*0.4+MUD*0.6
    rgb1[NEWW] = WATC*(1-0.06*A['NEWDEP'][NEWW, None]); vy1[NEWW] = 66
    s = S['A']; zs = s['구역']
    box = (1090, 3970, 2300, 4980); k = 0.5
    def extra(dr, ox, oy, bx, k):
        for zn, z in zs.items():
            a, b, c, e = z['상자']; dr.text((ox+(a-bx[0])*k+4, oy+(b-bx[1])*k+2), zn.split(' ')[0], fill=(160, 0, 0), font=FB)
    notes = [f"안 A 물길 그물·못 무리(개념, 칸 설계 아님). 새 물 {s['새물칸']:,}칸(깊이 1: {s['깊이']['1']:,} · 2: {s['깊이']['2']:,} · 3: {s['깊이']['3']:,}), 물 맨 위 Y66(늪과 같음).",
             f"물:땅 {s['물대땅_전']} → {s['물대땅_후']}(늪 바이옴 범위). 구역 A1–A4: " + ', '.join(f"{n.split(' ')[0]} {v['새물칸']:,}칸·물길 {v['물길줄']}·못 {v['못']}" for n, v in zs.items()),
             f"남은 땅은 둔덕(지름 12–60, 수면 +1~+4) 무리로 남음: 구역 안 땅 덩어리 {s['구역안_땅덩어리']['전']} → {s['구역안_땅덩어리']['후']}. 물 샘 후보 {s['물샘후보']}, 길·마을·학원·설치 상자 둘레와 겹침 {s['길_마을_학원_설치상자와_겹침']}.",
             '파랑(오른쪽) = 새 물길·못, 물가 2칸 = 진흙. 길·장대 마을·학원·바다 둘레는 비움(길 5칸, 마을 10칸, 바다 8칸 안 파지 않음).']
    cams = [(1238, 4638, 0), autocam(NEWW, (1110, 3990, 1390, 4440), HG_A)]; print('A 자리', cams)
    pair_top(RGB0, VY, rgb1, vy1, box, k, '지금', '안 A 물길 그물·못 무리', notes, cams, '늪개선_A_위.png', extra)
    # 눈높이: 눈1
    cx, cz, yaw = cams[0]
    WT0 = np.where(WET, WY, -999); WT1 = np.where(WET | NEWW, np.where(NEWW, 66, WY), -999)
    y = HG[cz-Z0, cx-X0]+2.62
    y = HG_A[cz-Z0, cx-X0]+1+1.62
    eye_pair(HG, RGB0, WT0, HG_A, rgb1, WT1, None, (cx+.5, y, cz+.5), yaw, f'눈1: A2 서남 들 ({tpline(cx, cz)}, {f3(yaw)}) — 풀밭이 물길·못 사이 둔덕으로 바뀜', '늪개선_A_눈높이1.png', pitch=-7)
    pair_top(RGB0, VY, rgb1, vy1, (1110, 4530, 1530, 4930), 1.4, '지금 (확대: A2 서남 들)', '안 A', ['A2 확대. 파랑 = 새 물길(폭 2–12)·못, 물가 2칸 진흙. 남은 땅 = 둔덕 무리. 바다와 이어진 낮은 시내(Y62) 둘레 8칸·수면보다 낮은 마른 땅 3칸 안은 파지 않음(물 샘 0).'], [cams[0]], '늪개선_A_위_확대1.png')
    pair_top(RGB0, VY, rgb1, vy1, (1540, 3985, 1880, 4260), 1.5, '지금 (확대: A3 큰 물 북동 땅)', '안 A', ['A3 확대. 큰 물 북동 땅에 물길·못. 북쪽 곧은길(x 약 1880) 5칸 안은 파지 않음.'], [], '늪개선_A_위_확대2.png')

def run_B():
    CROWN = A['CROWN']; LILY = A['LILY']; trees = A['trees']; CORR = A['CORR']
    rgb1 = RGB0.copy(); vy1 = VY.copy()
    cov = LAND & (C.np.random.default_rng(5).random(HG.shape) < 0.35) & ~CROWN
    rgb1[cov] = rgb1[cov]*0.5+np.array([70, 120, 45])*0.5
    mudp = LAND & (nd.gaussian_filter(np.random.default_rng(6).standard_normal(HG.shape), 5) > 0.9) & (HG-66 <= 2)
    rgb1[mudp] = rgb1[mudp]*0.3+MUD*0.7
    rgb1[LILY] = (45, 125, 45)
    for kind in range(4):
        m = np.zeros_like(SW)
        for (x, z, kk, cr) in trees:
            if int(kk) != kind: continue
            r_ = int(math.ceil(cr)); xi, zi = int(x)-X0, int(z)-Z0
            yy, xx = np.ogrid[-r_:r_+1, -r_:r_+1]
            sub = m[zi-r_:zi+r_+1, xi-r_:xi+r_+1]; sub |= (yy**2+xx**2 <= cr*cr)[:sub.shape[0], :sub.shape[1]]
        rgb1[m] = LEAF[kind]
    s = S['B']; box = (1090, 3970, 2410, 5000); k = 0.5
    def extra(dr, ox, oy, bx, k):
        zz, xx = np.nonzero(CORR[bx[1]-Z0:bx[3]-Z0, bx[0]-X0:bx[2]-X0] & ~nd.binary_erosion(CORR[bx[1]-Z0:bx[3]-Z0, bx[0]-X0:bx[2]-X0], iterations=2))
        for z_, x_ in zip(zz[::9], xx[::9]): dr.point((ox+x_*k, oy+z_*k), fill=(255, 255, 255))
    notes = [f"안 B 젖은 숲 무리·물가 덮개·수련(개념). 나무 {s['나무']:,}그루: " + ', '.join(f'{k_} {v}' for k_, v in s['종류'].items()) + '(자작 0).',
             f"나무 덮임 {s['나무덮임_전']}% → {s['나무덮임_후']}%(늪 범위). 숲은 물가 14칸 안에 몰고 무리형(짙은 무리 + 드문 외톨이). 수련 {s['수련칸']:,}칸(물의 {s['수련_물대비']}%, 물가 7칸 안).",
             f"땅 덮개(고사리·큰 고사리·이끼 깔개·풀·반딧불이 덤불·푸른 난초 조금) 18.6% → 목표 50%(약 {s['덮개_더할칸']:,}칸 더함), 낮은 땅(+0~+2)에 진흙 얼룩 무리.",
             '흰 점선 = 나무 안 심는 시선 통로 3줄(북쪽 곧은길→학원, 장대 마을 섬→학원, 석교→학원). 길 3칸·마을 6칸·학원·설치 상자 둘레는 비움.']
    cams = [(*snap(1652, 4140), 180), (*snap(2088, 4266), 165)]
    pair_top(RGB0, VY, rgb1, vy1, box, k, '지금', '안 B 젖은 숲 무리·덮개·수련', notes, cams, '늪개선_B_위.png', extra)
    cx, cz, yaw = cams[0]
    WT = np.where(WET, WY, -999)
    vox = tree_vox(trees, (cx, cz), R=300)
    # 수련은 물 위 얇은 칸 대신 물 색으로(그림 단순화)
    rgbW = rgb1.copy()
    y = HG[cz-Z0, cx-X0]+2.62
    eye_pair(HG, RGB0, WT, HG, rgb1, WT, vox, (cx+.5, y, cz+.5), yaw, f'눈1: 큰 물 북쪽 섬 띠 ({tpline(cx, cz)}, {f3(yaw)}) — 물가 맹그로브·덩굴 참나무 무리, 물 건너 숲 섬', '늪개선_B_눈높이1.png')
    cx, cz, yaw = cams[1]; y = HG[cz-Z0, cx-X0]+2.62
    vox = {q: c for q, c in tree_vox(trees, (cx, cz), R=300).items() if math.hypot(q[0]-cx, q[2]-cz) > 14}
    eye_pair(HG, RGB0, WT, HG, rgb1, WT, vox, (cx+.5, y, cz+.5), yaw, f'눈2: 장대 마을 섬 ({tpline(cx, cz)}, {f3(yaw)}) — 마을 섬 둘레 물가 숲(널판 길·집 둘레 6칸은 비움). 남서쪽 학원 쪽은 시선 통로로 트임', '늪개선_B_눈높이2.png')

def run_C():
    HG_C = A['HG_C']; TID = A['TID']; GOL = A['GOL']; HUMM = A['HUMM']; BIOCH = A['BIOCH']; newSWB = A['newSWB']
    rgb1 = RGB0.copy(); vy1 = VY.copy()
    tf = TID & ~GOL
    mix = nd.gaussian_filter(np.random.default_rng(8).standard_normal(HG.shape), 4) > 0.2
    rgb1[tf & mix] = MUD; rgb1[tf & ~mix] = SAND*0.8+MUD*0.2
    rgb1[GOL] = (70, 110, 190); vy1[tf] = 62; vy1[GOL] = 62
    hm = HUMM > 0; vy1[hm] = (VY[hm]+HUMM[hm]).astype(np.int32)
    rgb1[hm] = rgb1[hm]*0.75+np.array([80, 120, 45])*0.25
    # 바이옴 바뀌는 곳 표시(풀색 차이)
    to_sw = BIOCH & newSWB & ~WET; to_pl = BIOCH & ~newSWB & ~WET
    SWB0 = M['SWB']; EB = np.zeros_like(SW); EB[4060-Z0:4600-Z0, 2150-X0:2420-X0] = True
    rgb0 = RGB0.copy()
    pl0 = EB & ~SWB0 & ~WET & ~SEA; pl1 = EB & ~newSWB & ~WET & ~SEA
    rgb0[pl0] = rgb0[pl0]*0.55+np.array([235, 215, 120])*0.45; rgb1[pl1] = rgb1[pl1]*0.55+np.array([235, 215, 120])*0.45
    s = S['C']; box = (1860, 4060, 2420, 5180); k = 0.62
    def extra(dr, ox, oy, bx, k):
        SWB = M['SWB']
        for m_, col in ((SWB, (255, 255, 255)), (newSWB, (255, 60, 60))):
            e_ = m_ & ~nd.binary_erosion(m_); e_ &= ~SEA
            zz, xx = np.nonzero(e_[bx[1]-Z0:bx[3]-Z0, bx[0]-X0:bx[2]-X0])
            sel = (xx+bx[0] > 2150)
            for z_, x_ in zip(zz[sel][::3], xx[sel][::3]): dr.point((ox+x_*k, oy+z_*k), fill=col)
    notes = [f"안 C 남·동 띠(개념). 남쪽 띠 바닷가 갯벌 {s['갯벌열']:,}열(땅 Y67↓ → Y62 드러난 갯벌, 진흙·모래 무리), 갯골 {s['갯골열']:,}열(바닷물 Y62가 들어옴, 폭 3–5).",
             f"둔덕 {s['둔덕수']}개(지름 12–60, +2~+5, 길쭉·비대칭, 무리로) {s['둔덕높인열']:,}열. 남쪽 띠 밋밋 64칸 타일 {s['남쪽띠_밋밋타일']}개가 대상.",
             f"동쪽 띠: 노랑 칠 = 들(plains) 바이옴, 나머지 = 늪. 지금 경계는 비스듬한 곧은 변(x 2232→2296, 20칸마다 4칸씩) → 안에서는 ±40칸 굽혀 늪 혀·들 혀가 엇갈리게, 바이옴 바꿀 열 {s['바이옴바꿀열']:,}.",
             '갯벌은 바다와 이어진 물(Y62)이라 늪 물(Y66)과 8칸↑ 떨어뜨림(물 샘 없음). 길·설치 상자 둘레 4–6칸 비움.']
    cams = [autocam((HUMM > 0) | TID, (1900, 4800, 2380, 5120), HG_C), (*snap(2330, 4330), 180)]; print('C 자리', cams)
    pair_top(rgb0, VY, rgb1, vy1, box, k, '지금', '안 C 남·동 띠 둔덕·갯벌·경계 굽힘', notes, cams, '늪개선_C_위.png', None)
    cx, cz, yaw = cams[0]
    WT0 = np.where(WET, WY, -999); WT1 = np.where(WET | GOL, np.where(GOL, 62, WY), -999)
    y = HG[cz-Z0, cx-X0]+2.62
    y = HG_C[cz-Z0, cx-X0]+2.62
    eye_pair(HG, RGB0, WT0, HG_C, rgb1, WT1, None, (cx+.5, y, cz+.5), yaw, f'눈1: 남쪽 띠 ({tpline(cx, cz)}, {f3(yaw)}) — 둔덕 무리와 바닷가 갯벌', '늪개선_C_눈높이.png', pitch=-6)

def run_D():
    s = S['D']; rgb1 = RGB0.copy(); vy1 = VY.copy(); vox = {}
    for r, kind in zip(s['폐허'], (1, 2)):
        v = ruin_vox(r['x'], r['z'], kind); vox.update(v)
        for (x, y, z), c in v.items():
            zi, xi = z-Z0, x-X0
            if y+1 > vy1[zi, xi] or WET[zi, xi]:
                if y >= 66: rgb1[zi, xi] = c; vy1[zi, xi] = max(vy1[zi, xi], y)
    box = (1090, 3970, 2300, 4980); k = 0.5
    def extra(dr, ox, oy, bx, k):
        for sg in s['곧은물가_목록']:
            if sg['방향'] == '남북': p = [(sg['x'], sg['z'][0]), (sg['x'], sg['z'][1])]
            else: p = [(sg['x'][0], sg['z']), (sg['x'][1], sg['z'])]
            dr.line([(ox+(x-bx[0])*k, oy+(z-bx[1])*k) for x, z in p], fill=(255, 220, 0), width=4)
        for c in s['좁은둑_끊을곳']:
            dr.rectangle([ox+(c['x'][0]-bx[0])*k, oy+(c['z'][0]-bx[1])*k, ox+(c['x'][1]-bx[0])*k, oy+(c['z'][1]-bx[1])*k], outline=(255, 130, 0), width=3)
        for r in s['폐허']:
            p = (ox+(r['x']-bx[0])*k, oy+(r['z']-bx[1])*k); dr.ellipse([p[0]-9, p[1]-9, p[0]+9, p[1]+9], outline=(200, 0, 0), width=3)
            dr.text((p[0]+10, p[1]-10), r['이름'].split(' ')[0], fill=(200, 0, 0), font=FB)
    notes = ['안 D 볼거리 2곳 + 물가 다듬기(개념). D1 잠긴 옛 수문 탑: 큰 물 북쪽 넓은 곳 (1622,4212), 바닥 11×9 네모 탑이 동쪽으로 무너짐, 물 위 Y67–80, 수문 구멍, 잠긴 날개벽.',
             'D2 반쯤 잠긴 별관 터: 학원 남동 물 (1985,4686), 벽 조각 4개(높이 2–7)와 물에 닿은 돌 바닥. 둘 다 학원(레아 루카리아) 옛 흔적, 물속 상자 보물 1(선택).',
             f"노랑 = 곧은 물가 16칸↑ {s['곧은물가_다듬을곳']}곳(장대 마을 둘레 뺌) → 물가를 ±3–6칸 들쭉날쭉하게. 주황 네모 = 양쪽이 물인 좁은 둑 {len(s['좁은둑_끊을곳'])}곳 → 1–2곳 끊어 섬으로.",
             '빨강 원 = 폐허 자리. 둘 다 길·마을에서 떨어진 물 위(길까지 ' + ', '.join(str(int(r['그자리']['길까지'])) for r in s['폐허']) + '칸).']
    cams = [(*snap(1775, 4215), 180), (*snap(1900, 4690), 0)]
    pair_top(RGB0, VY, rgb1, vy1, box, k, '지금', '안 D 잠긴 폐허 2곳 + 곧은 물가·좁은 둑 다듬기', notes, cams, '늪개선_D_위.png', extra)
    cx, cz, yaw = cams[0]
    WT = np.where(WET, WY, -999); y = HG[cz-Z0, cx-X0]+2.62
    eye_pair(HG, RGB0, WT, HG, RGB0, WT, vox, (cx+.5, y, cz+.5), yaw, f'눈1: 큰 물 동쪽 물가 ({tpline(cx, cz)}, {f3(yaw)}) — 물 건너 잠긴 수문 탑(D1)', '늪개선_D_눈높이1.png', R=320)
    cx, cz, yaw = cams[1]; y = HG[cz-Z0, cx-X0]+2.62
    eye_pair(HG, RGB0, WT, HG, RGB0, WT, vox, (cx+.5, y, cz+.5), yaw, f'눈2: 학원 동쪽 물가 ({tpline(cx, cz)}, {f3(yaw)}) — 반쯤 잠긴 별관 터(D2)', '늪개선_D_눈높이2.png', R=200)

for k_ in (sys.argv[1:] or ['A', 'B', 'C', 'D']):
    {'A': run_A, 'B': run_B, 'C': run_C, 'D': run_D}[k_]()
