"""16-0 늪 개선 A·B 칸 설계 그림(읽기만): 칸 목록을 판독 배열에 얹어 위에서 본 전/후, 눈높이 전/후.
python -I -X utf8 k3_그림.py"""
import sys, json, math, collections, textwrap
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\설계시안')
import c0_공통 as C
import v0_눈높이 as V0
HERE = Path(__file__).resolve().parent; UP = HERE.parent
FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 18); FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 14)
d = np.load(UP/'판독_늪개선.npz')
X0, Z0, X1, Z1 = [int(v) for v in d['box']]
HG = d['hg'].astype(np.int32); WY = d['wy'].astype(np.int32); WET = WY > HG
RGB0 = d['rgb'].astype(np.float32); VY = d['vy'].astype(np.int32)
COL = {'water': (55, 95, 200), 'mud': (86, 72, 62), 'grass_block': (92, 150, 58), 'mangrove_leaves': (58, 110, 36), 'oak_leaves': (66, 118, 40),
       'dark_oak_leaves': (40, 86, 26), 'mangrove_log': (110, 60, 50), 'mangrove_roots': (92, 66, 52), 'oak_log': (105, 85, 55), 'oak_wood': (105, 85, 55),
       'dark_oak_log': (70, 50, 35), 'dark_oak_wood': (70, 50, 35), 'vine': (54, 96, 32), 'lily_pad': (40, 140, 40), 'fern': (80, 130, 50), 'large_fern': (76, 128, 48),
       'short_grass': (100, 150, 60), 'moss_carpet': (90, 112, 46), 'firefly_bush': (70, 105, 50), 'bush': (78, 120, 50), 'blue_orchid': (60, 150, 210)}
def nm(k): return k.split('[')[0].replace('minecraft:', '')
def col_of(n):
    if n in COL: return COL[n]
    if n.endswith('_leaves'): return (60, 110, 40)
    if n.endswith(('_log', '_wood')): return (100, 80, 55)
    return (128, 128, 128)
A = json.load(open(HERE/'늪물길_칸.json', encoding='utf8'))['칸']; B = json.load(open(HERE/'늪숲_칸.json', encoding='utf8'))['칸']
# ---- 후 2D: A 먼저(땅 높이·물), 그다음 B(맨 위 색)
H1 = HG.copy(); WT0 = np.where(WET, WY, -999); WT1 = WT0.copy(); RGB1 = RGB0.copy(); VY1 = VY.copy()
byc = collections.defaultdict(list)
for c in A: byc[(c['x'], c['z'])].append(c)
newW = np.zeros_like(WET)
for (x, z), cl in byc.items():
    zi, xi = z-Z0, x-X0
    if not (0 <= zi < HG.shape[0] and 0 <= xi < HG.shape[1]): continue
    solid = [c['y'] for c in cl if nm(c['후']) not in ('air', 'water')]
    wat = [c['y'] for c in cl if nm(c['후']) == 'water']
    airs = [c['y'] for c in cl if nm(c['후']) == 'air']
    if wat:
        newW[zi, xi] = True; WT1[zi, xi] = 66; H1[zi, xi] = min(wat)-1; VY1[zi, xi] = 66; RGB1[zi, xi] = np.array(COL['water'])*(1-0.06*(67-min(wat)))
    elif airs:
        t = max(solid) if solid else min(airs)-1; H1[zi, xi] = t; VY1[zi, xi] = t
        RGB1[zi, xi] = COL['mud'] if any(nm(c['후']) == 'mud' and c['y'] == t for c in cl) else RGB0[zi, xi]
    elif solid:
        RGB1[zi, xi] = COL[nm(cl[0]['후'])] if nm(cl[0]['후']) in COL else RGB0[zi, xi]
VOXB = {}; topB = {}
for c in B:
    n = nm(c['후'])
    if n == 'air': continue
    if n not in ('fern', 'short_grass', 'moss_carpet', 'firefly_bush', 'bush', 'blue_orchid', 'large_fern', 'lily_pad', 'mud'):
        VOXB[(c['x'], c['y'], c['z'])] = col_of(n)      # 풀·수련 같은 얇은 칸은 덩어리로 그리지 않고 땅·물 색으로만
    k = (c['x'], c['z'])
    if k not in topB or c['y'] > topB[k][0]: topB[k] = (c['y'], n)
for (x, z), (y, n) in topB.items():
    zi, xi = z-Z0, x-X0
    if not (0 <= zi < HG.shape[0] and 0 <= xi < HG.shape[1]): continue
    if n in ('fern', 'short_grass', 'moss_carpet', 'firefly_bush', 'bush', 'blue_orchid', 'large_fern'):
        RGB1[zi, xi] = RGB1[zi, xi]*0.45+np.array(col_of(n))*0.55
    elif n == 'lily_pad': RGB1[zi, xi] = col_of(n)
    elif y >= VY1[zi, xi]:
        RGB1[zi, xi] = col_of(n); VY1[zi, xi] = y
def topimg(rgb, vy, box, k):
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
def pair_top(box, k, t0, t1, notes, cams, fname, rgbs=None, n0=0):
    r0, v0, r1, v1 = rgbs or (RGB0, VY, RGB1, VY1)
    i0 = topimg(r0, v0, box, k); i1 = topimg(r1, v1, box, k); w, h = i0.size
    lines = [l for t in notes for l in textwrap.wrap(t, max(40, int((w*2+30)/13.5)))]
    can = Image.new('RGB', (w*2+30, h+60+22*len(lines)), 'white'); can.paste(i0, (10, 34)); can.paste(i1, (w+20, 34)); dr = ImageDraw.Draw(can)
    dr.text((10, 6), t0, fill='black', font=FB); dr.text((w+20, 6), t1, fill='darkred', font=FB)
    for ox in (10, w+20): axes(dr, ox, 34, box, k)
    a, b = box[:2]
    for n_, (cx, cz, yaw) in enumerate(cams):
        for ox in (10, w+20):
            p = (ox+(cx-a)*k, 34+(cz-b)*k); r = math.radians(yaw)
            dr.ellipse([p[0]-6, p[1]-6, p[0]+6, p[1]+6], outline='magenta', width=3)
            dr.line([p, (p[0]+math.cos(r)*40, p[1]+math.sin(r)*40)], fill='magenta', width=3)
            dr.text((p[0]+8, p[1]-22), f'눈{n0+n_+1}', fill='magenta', font=FB)
    for i, t in enumerate(lines): dr.text((10, h+44+22*i), t, fill='black', font=FS)
    can.save(C.PV/fname); print('저장', fname, can.size, flush=True)
def f3(yaw):
    f = (yaw-90+180) % 360-180
    names = {0: '남', 45: '남서', 90: '서', 135: '북서', 180: '북', -180: '북', -135: '북동', -90: '동', -45: '남동'}
    return f'F3 {f:.0f}, {names[min(names, key=lambda a: abs(a-f))]}쪽'
def eye_pair(cam, yaw, title, fname, voxsel, pitch=-6, R=260):
    cx, cy, cz = cam
    vb = {q: c for q, c in VOXB.items() if abs(q[0]-cx) < R and abs(q[2]-cz) < R and math.hypot(q[0]-cx, q[2]-cz) > 3} if voxsel else None
    a = V0.render(HG, RGB0, WT0, (X0, Z0), cam, yaw, pitch, None, size=(820, 440), R=R, fog=420)
    b = V0.render(H1, RGB1, WT1, (X0, Z0), cam, yaw, pitch, vb, size=(820, 440), R=R, fog=420)
    can = Image.new('RGB', (1660, 520), 'white'); can.paste(a, (0, 70)); can.paste(b, (840, 70)); dr = ImageDraw.Draw(can)
    dr.text((6, 6), '지금(정본)', fill='black', font=FB); dr.text((846, 6), '칸 설계 뒤(A 물길 + B 숲)', fill='darkred', font=FB)
    for i, l in enumerate(textwrap.wrap(title, 150)): dr.text((6, 30+18*i), l, fill='black', font=FS)
    can.save(C.PV/fname); print('저장', fname, flush=True)
SA = json.load(open(HERE/'늪물길_수치.json', encoding='utf8')); SB = json.load(open(HERE/'늪숲_수치.json', encoding='utf8'))
# 관찰 자리: 마른 땅(A·B 뒤에도 마른 땅·나무 없음), 둘레에서 높은 곳
OKL = ~WET & ~newW & (H1 >= 66) & ~d['art'] & ~d['tree']
for (x, z) in topB:
    if 0 <= z-Z0 < HG.shape[0] and 0 <= x-X0 < HG.shape[1] and topB[(x, z)][1] not in ('fern', 'short_grass', 'moss_carpet', 'firefly_bush', 'bush', 'blue_orchid', 'large_fern'): OKL[z-Z0, x-X0] = False
def snap(x, z, r=40):
    sub = OKL[z-Z0-r:z-Z0+r, x-X0-r:x-X0+r]; zz, xx = np.nonzero(sub); kk = np.argmin((zz-r)**2+(xx-r)**2)
    return int(xx[kk]+x-r), int(zz[kk]+z-r)
CAMS = [(*snap(1238, 4638), 0), (*snap(1652, 4140), 180), (*snap(1790, 4205), 90), (*snap(2089, 4265), 165)]
print('자리', [(c, int(H1[c[1]-Z0, c[0]-X0])) for c in CAMS], flush=True)
box = (1090, 3970, 2410, 5000)
pc = SB['부분']
pair_top(box, 0.5, '지금(정본 12/11 16:07)', '칸 설계 뒤: A 물길 + B 숲', [
    f"A 물길·못: {SA['칸']:,}칸(물 열 {SA['새물열']:,}, 깊이 1/2/3 = {SA['깊이'].get('1',0):,}/{SA['깊이'].get('2',0):,}/{SA['깊이'].get('3',0):,}), 물:땅 {SA['물대땅']}%, 물 샘 0, 곧은 물가 16칸↑ {SA['곧은물가16칸']}.",
    f"B 숲: {SB['그루']:,}그루(" + ', '.join(f'{k} {v}' for k, v in SB['종류'].items()) + f"), 수련 {pc.get('수련',0):,}칸, 땅 덮개 {SB['땅덮개_전']}% → {SB['땅덮개_후']}%. 자작 0.",
    '분홍 = 눈높이 그림 자리. 파랑 진할수록 깊음. 짙은 초록 점 = 새 나무 잎, 밝은 초록 = 수련.'], CAMS, '늪칸_위_전후.png')
pair_top((1100, 4480, 1500, 4880), 1.4, '지금 (확대: 서남 들 A2)', '칸 설계 뒤', ['서남 들 확대: 물길·못(파랑)과 물가 진흙, 물가 맹그로브·덩굴 참나무 무리, 수련.'], [CAMS[0]], '늪칸_위_확대1.png')
pair_top((1560, 4000, 1900, 4280), 1.5, '지금 (확대: 큰 물 북동 땅 A3)', '칸 설계 뒤', ['큰 물 북동 땅 확대: 물길·못과 숲 무리. 북쪽 곧은길 둘레 5칸은 파지 않음.'], CAMS[1:3], '늪칸_위_확대2.png', n0=1)
for i, (cx, cz, yaw) in enumerate(CAMS):
    y = H1[cz-Z0, cx-X0]+1+1.62
    eye_pair((cx+.5, y, cz+.5), yaw, f'눈{i+1}: /tp @s {cx} {int(H1[cz-Z0, cx-X0])+1} {cz} ({f3(yaw)}). 오른쪽은 칸 목록을 그대로 얹은 모습(물·진흙·나무·수련·덮개 칸). 풀·고사리·수련은 덩어리 대신 땅·물 색으로 칠함(수련은 그림 엔진이 물 색을 고정이라 눈높이에선 안 보임). 기존 나무는 양쪽 모두 그리지 않음.',
             f'늪칸_눈높이{i+1}.png', True)
# A 물길이 잘 보이는 높은 자리(구역 둘): 둘레 40칸 안 가장 높은 마른 땅 중 앞 15–90칸에 새 물이 많은 곳·방향
def bestcam(box):
    a, b, c, e = box; best = (-1, None); loc = nd.maximum_filter(H1, 41)
    czs, cxs = np.nonzero(newW)
    for z in range(b, e, 5):
        for x in range(a, c, 5):
            zi, xi = z-Z0, x-X0
            if not OKL[zi, xi] or H1[zi, xi] < loc[zi, xi]-1: continue
            dx = cxs+X0-x; dz = czs+Z0-z; dd = np.hypot(dx, dz); m = (dd > 15) & (dd < 90)
            if m.sum() < 200: continue
            ang = np.degrees(np.arctan2(dz[m], dx[m])) % 360
            for yaw in range(0, 360, 15):
                n = int((np.abs((ang-yaw+180) % 360-180) < 35).sum())
                if n > best[0]: best = (n, (x, z, yaw))
    return best[1]
for j, bx in enumerate([(1110, 3990, 1390, 4440), (1560, 4000, 1900, 4280)]):
    cx, cz, yaw = bestcam(bx); y = H1[cz-Z0, cx-X0]+1+1.62
    print('A 자리', cx, cz, yaw, int(H1[cz-Z0, cx-X0]), flush=True)
    eye_pair((cx+.5, y, cz+.5), yaw, f'눈{5+j}(A 물길 보기): /tp @s {cx} {int(H1[cz-Z0, cx-X0])+1} {cz} ({f3(yaw)}). 둘레에서 높은 마른 땅에서 새 물길·못을 내려다봄. 풀·수련은 색으로만, 기존 나무는 안 그림.',
             f'늪칸_눈높이{5+j}.png', True, pitch=-12)
