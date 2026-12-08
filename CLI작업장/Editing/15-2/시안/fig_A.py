"""시안 A 그림(읽기만): 정본 창을 읽고 plan_둑턱.json 을 메모리에서 얹어 전/후 비교.
1줄: 위에서 본 전 | 후 | 바뀜(빨강=깎음, 파랑=메움, 진할수록 깊음, 검정 테두리=길)
2줄: 옆모습 단면(턱을 가로지르는 한 줄) 전 | 후   3줄: 눈높이 전 | 후
python -I -X utf8 fig_A.py <plan.json> <이름> <x> <z> [반경=40] [축=auto] [단면위치]"""
import sys, json, math, importlib.util, re
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장')
sp = importlib.util.spec_from_file_location('g', str(WS/'Source/09-2_그림.py')); G = importlib.util.module_from_spec(sp); sp.loader.exec_module(G)
io = G.io
plan_p, name, cx, cz = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
R = int(sys.argv[5]) if len(sys.argv) > 5 else 40
AX = sys.argv[6] if len(sys.argv) > 6 else 'auto'
OUTP = WS/'Preview/15-2'/f'시안_{name}.png'
try: FT = ImageFont.truetype('malgun.ttf', 15); FS = ImageFont.truetype('malgun.ttf', 13)
except Exception: FT = FS = None
def kid(k):
    m = re.match(r'([^\[]+)(?:\[(.*)\])?$', k); props = dict(p.split('=') for p in m.group(2).split(',')) if m.group(2) else {}
    return io.REG.get(m.group(1), **props)
cells = json.load(open(plan_p, encoding='utf8'))['칸']
x0, z0 = cx-R, cz-R; w = h = 2*R
A, ax, az = G.load(G.AR, x0, z0, w, h); B = A.copy()
sel = [c for c in cells if ax <= c['x'] < ax+A.shape[2] and az <= c['z'] < az+A.shape[1]]
mism = 0
for c in sel:
    y, z, x = c['y']+64, c['z']-az, c['x']-ax
    if io.REG.keys[A[y, z, x]] != c['전']: mism += 1
    B[y, z, x] = kid(c['후'])
C = np.load(WS/'Editing/15-0/길/길칸.npz'); OX, OZ = [int(v) for v in C['origin']]; ROAD = C['ROAD']
RD = np.zeros(A.shape[1:], bool)
zi0, xi0 = az-OZ, ax-OX
zz0, xx0 = max(0, zi0), max(0, xi0); zz1, xx1 = min(ROAD.shape[0], zi0+A.shape[1]), min(ROAD.shape[1], xi0+A.shape[2])
if zz1 > zz0 and xx1 > xx0: RD[zz0-zi0:zz1-zi0, xx0-xi0:xx1-xi0] = ROAD[zz0:zz1, xx0:xx1]
N = io.REG.names
OPEN = set('air cave_air void_air short_grass tall_grass fern large_fern bush snow leaf_litter wildflowers firefly_bush dandelion poppy cornflower oxeye_daisy azure_bluet pink_petals short_dry_grass tall_dry_grass dead_bush sweet_berry_bush moss_carpet'.split())
def ground(V):
    N = io.REG.names
    s = np.array([not (n in OPEN or n.endswith(('_leaves', '_log', '_wood')) or n in ('water', 'lava')) for n in N])[V]
    g = V.shape[0]-1-np.argmax(s[::-1], 0); g[~s.any(0)] = 0; return g
ga, gb = ground(A), ground(B)
S = 5
ia = G.top_img(A).resize((A.shape[2]*S, A.shape[1]*S), Image.NEAREST); ib = G.top_img(B).resize((B.shape[2]*S, B.shape[1]*S), Image.NEAREST)
d = (gb-ga).astype(np.float32)
cm = np.full(d.shape+(3,), 235, np.uint8)
cm[d < 0] = np.stack([np.full((d < 0).sum(), 255), np.clip(235+d[d < 0]*28, 40, 235), np.clip(235+d[d < 0]*28, 40, 235)], 1).astype(np.uint8)
cm[d > 0] = np.stack([np.clip(235-d[d > 0]*50, 40, 235), np.clip(235-d[d > 0]*40, 60, 235), np.full((d > 0).sum(), 255)], 1).astype(np.uint8)
edge = RD & ~nd.binary_erosion(RD)
cm[edge] = (30, 30, 30)
ic = Image.fromarray(cm).resize((A.shape[2]*S, A.shape[1]*S), Image.NEAREST)
# 단면 축: 턱을 가로지르게 — 길 거리장의 기울기 방향
dist = nd.distance_transform_edt(~RD) if RD.any() else np.zeros(RD.shape)
gzz, gxx = np.gradient(nd.gaussian_filter(dist, 3))
li, lj = cz-az, cx-ax
axis = AX if AX != 'auto' else ('x' if abs(gxx[li, lj]) >= abs(gzz[li, lj]) else 'z')
for im_ in (ia, ib, ic):
    dr = ImageDraw.Draw(im_)
    if axis == 'x': dr.line([(0, li*S+S//2), (im_.width, li*S+S//2)], fill=(255, 0, 255), width=1)
    else: dr.line([(lj*S+S//2, 0), (lj*S+S//2, im_.height)], fill=(255, 0, 255), width=1)
SC = int(sys.argv[7]) if len(sys.argv) > 7 else 18
def section(V, g):
    col, air = G.pal()
    sl = V[:, li, :] if axis == 'x' else V[:, :, lj]
    c0 = lj if axis == 'x' else li
    a_, b_ = max(0, c0-SC), min(sl.shape[1], c0+SC+1)
    g0 = np.r_[(ga[li, a_:b_] if axis == 'x' else ga[a_:b_, lj]), (gb[li, a_:b_] if axis == 'x' else gb[a_:b_, lj])]
    ylo, yhi = int(g0.min())-4, int(g0.max())+6
    gc = int(min(ga[li, lj], gb[li, lj]))
    if yhi-ylo > 44: ylo, yhi = max(ylo, gc-20), min(yhi, gc+24)
    sub = sl[ylo:yhi+1, a_:b_][::-1]
    img = col[sub].copy(); img[air[sub]] = (200, 220, 245)
    k = 10
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).resize((sub.shape[1]*k, sub.shape[0]*k), Image.NEAREST)
    dr = ImageDraw.Draw(im)
    for yy in range(0, im.height, k*5): dr.line([(0, yy), (6, yy)], fill=(0, 0, 0))
    cxp = (c0-a_)*k+k//2; dr.line([(cxp, 0), (cxp, 6)], fill=(255, 0, 255), width=2)
    rr = RD[li, a_:b_] if axis == 'x' else RD[a_:b_, lj]
    for i_, r_ in enumerate(rr):
        if r_: dr.line([(i_*k, im.height-3), (i_*k+k-1, im.height-3)], fill=(0, 0, 0), width=3)
    return im, ylo-64, yhi-64
sa, ylo, yhi = section(A, ga); sb, _, _ = section(B, gb)
# 눈높이: 턱에서 길 반대쪽으로 물러나 바라봄
n_ = np.array([gxx[li, lj], gzz[li, lj]]); n_ = n_/(np.linalg.norm(n_)+1e-6)          # 길→둑 방향(x,z)
tg = np.array([-n_[1], n_[0]])
cam_xz = np.array([cx, cz]) + tg*30 - n_*7
if not (0 <= cam_xz[0]-ax < A.shape[2] and 0 <= cam_xz[1]-az < A.shape[1]): cam_xz = np.array([cx, cz]) - tg*30 - n_*7
ACROSS = len(sys.argv) > 8 and sys.argv[8] == 'across'
if ACROSS: cam_xz = np.array([cx, cz]) - n_*26 + tg*14
ci, cj = int(np.clip(cam_xz[1]-az, 0, A.shape[1]-1)), int(np.clip(cam_xz[0]-ax, 0, A.shape[2]-1))
cy = int(ga[ci, cj]-64+6) if not ACROSS else int(max(ga[max(0, ci-3):ci+4, max(0, cj-3):cj+4].max(), ga[li, lj])-64+5)
dv = np.array([cx, cz])-cam_xz; yaw = math.degrees(math.atan2(-dv[0], dv[1]))
dist_ = np.hypot(*dv); pitch = float(np.clip(math.degrees(math.atan2(cy-(min(ga[li, lj], gb[li, lj])-64), dist_)), 4, 30))
ea = G.eye_img(A, ax, -64, az, (cam_xz[0], cy, cam_xz[1]), yaw, pitch, W=520, H=300, fov=75, far=120)
eb = G.eye_img(B, ax, -64, az, (cam_xz[0], cy, cam_xz[1]), yaw, pitch, W=520, H=300, fov=75, far=120)
W = ia.width*3+40; Hh = 40+ia.height+30+sa.height+30+ea.height+20
cv = Image.new('RGB', (max(W, ea.width*2+30), Hh), (250, 250, 250)); dr = ImageDraw.Draw(cv)
nch = int((gb != ga).sum())
dr.text((10, 6), f'{name}  중심 ({cx},{cz}) 창 {2*R}×{2*R}  바뀐 열 {nch}  바뀐 칸 {len(sel)}  (전 블록 불일치 {mism})   자홍 선 = 단면 자리({axis}축)', fill=(0, 0, 0), font=FT)
y = 30
for k, (im_, t) in enumerate(((ia, '위에서 본 전(지금 정본)'), (ib, '위에서 본 후(시안)'), (ic, '바뀜: 빨강 깎음 / 파랑 메움 / 검정 길 테두리'))):
    dr.text((10+k*(ia.width+10), y), t, fill=(0, 0, 0), font=FS); cv.paste(im_, (10+k*(ia.width+10), y+16))
y += 16+ia.height+10
dr.text((10, y), f'옆모습 단면 전 (Y{ylo}–{yhi})', fill=(0, 0, 0), font=FS); cv.paste(sa, (10, y+16))
dr.text((20+sa.width, y), '옆모습 단면 후', fill=(0, 0, 0), font=FS); cv.paste(sb, (20+sa.width, y+16))
y += 16+sa.height+10
dr.text((10, y), f'눈높이 전  카메라 ({int(cam_xz[0])},{cy},{int(cam_xz[1])})', fill=(0, 0, 0), font=FS); cv.paste(ea, (10, y+16))
dr.text((20+ea.width, y), '눈높이 후', fill=(0, 0, 0), font=FS); cv.paste(eb, (20+ea.width, y+16))
cv = cv.crop((0, 0, cv.width, y+16+ea.height+8))
cv.save(OUTP); print(OUTP, '바뀐열', nch, '칸', len(sel), '불일치', mism, '축', axis)
