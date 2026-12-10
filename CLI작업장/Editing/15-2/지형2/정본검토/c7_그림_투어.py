"""15-2 엘프 고리 정본 검토 7 (읽기만): 위 그림(전/후/바뀐 양), 눈높이 그림(전/후), 곧은 턱 수, 투어 /tp 5곳(실제 판독)."""
import sys, json, collections, math
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
HERE = Path(__file__).parent
D = np.load(WS/'Editing/15-2/지형2/엘프/설계.npz'); G, NEW, PROT = D['G'], D['NEW'], D['PROT']; BX0, BZ0 = [int(v) for v in D['origin']]; SZ, SX = G.shape
S = np.load(HERE/'c6_겉면.npz'); SY0, SY1, SI0, SI1 = S['SY0'].astype(int), S['SY1'].astype(int), S['SI0'], S['SI1']; NM = [str(n) for n in S['names']]
C1 = np.load(HERE/'c1_열.npz'); TA, TB = C1['TA'], C1['TB']; RX0, RZ0 = [int(v) for v in C1['origin']]
GA = G.copy(); GB = G.copy(); ox = RX0-BX0
GA[:, ox:ox+1024] = TA[BZ0-RZ0:BZ0-RZ0+SZ]; GB[:, ox:ox+1024] = TB[BZ0-RZ0:BZ0-RZ0+SZ]
CX, CZ = 960, 2880
ZZ, XX = np.mgrid[BZ0:BZ0+SZ, BX0:BX0+SX]; RR = np.hypot(XX-CX, ZZ-CZ); TH = np.degrees(np.arctan2(ZZ-CZ, XX-CX)) % 360
# ---------------- 색
def colmap(SI, SY):
    pal = {}
    for i, n in enumerate(NM):
        n = n.split(':')[-1]
        c = (150, 150, 150)
        if 'grass_block' in n or n in ('moss_block',): c = (96, 140, 62)
        elif 'leaves' in n: c = (52, 92, 40) if 'dark' not in n else (38, 70, 30)
        elif n.endswith(('_log', '_wood')): c = (100, 76, 48)
        elif n in ('dirt', 'coarse_dirt', 'rooted_dirt', 'podzol', 'dirt_path', 'mud'): c = (125, 92, 62)
        elif n == 'stone': c = (128, 128, 128)
        elif n == 'andesite': c = (138, 138, 140)
        elif n == 'tuff': c = (100, 102, 94)
        elif n in ('water', 'ice'): c = (60, 90, 190)
        elif 'snow' in n: c = (235, 240, 245)
        elif 'sand' in n: c = (210, 200, 150)
        elif n == 'gravel': c = (120, 115, 112)
        elif 'glass' in n or n == 'glowstone': c = (200, 180, 90)
        pal[i] = c
    lut = np.array([pal.get(i, (150, 150, 150)) for i in range(len(NM))], float)
    return lut[SI]
def shade(H):
    gx = np.gradient(H.astype(float), axis=1); gz = np.gradient(H.astype(float), axis=0)
    n = np.dstack([-gx, np.ones_like(gx)*1.0, -gz]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    sun = np.array([-0.5, 0.75, -0.45]); sun /= np.linalg.norm(sun)
    return np.clip((n*sun).sum(2), 0.15, 1)
def topview(SY, SI, path, scale=1):
    img = colmap(SI, SY)*shade(SY)[..., None]*1.15
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    for a in range(0, 360, 30):
        r = math.radians(a); d.line([(CX-BX0, CZ-BZ0), (CX-BX0+430*math.cos(r), CZ-BZ0+430*math.sin(r))], fill=(255, 255, 255), width=1) if False else None
    im.save(path)
topview(SY0, SI0, HERE/'위_전.png'); topview(SY1, SI1, HERE/'위_후.png')
# 바뀐 양(지면)
dlt = (GA-GB).astype(float); img = np.zeros((SZ, SX, 3))
sh = shade(GA)
pos = np.clip(dlt/20, 0, 1); neg = np.clip(-dlt/30, 0, 1)
base = sh*200
img[..., 0] = base*(1-neg)+255*pos*0+base*0; img[..., 0] = np.clip(base+pos*(255-base), 0, 255)*(1-neg*0.8)
img[..., 1] = base*(1-pos*0.6)*(1-neg*0.6)
img[..., 2] = np.clip(base+neg*(255-base), 0, 255)*(1-pos*0.8)
Image.fromarray(img.astype(np.uint8)).save(HERE/'위_바뀐양.png')
# ---------------- 곧은 턱(3칸↑ 높이차가 x 또는 z 축으로 16칸 넘게 곧게 이어짐) 전/후, 바뀐 열 둘레만
def straight(H, zone):
    n = 0
    for ax in (0, 1):
        dd = np.abs(np.diff(H, axis=ax)) >= 3
        z_ = zone[1:] if ax == 0 else zone[:, 1:]
        dd &= z_
        # 턱은 축에 수직 방향으로 이어지는 줄: ax=0(z 방향 차) → x 방향으로 이어짐
        lab, k = nd.label(dd, np.array([[0, 0, 0], [1, 1, 1], [0, 0, 0]]) if ax == 0 else np.array([[0, 1, 0], [0, 1, 0], [0, 1, 0]]))
        if k: sz = np.bincount(lab.ravel())[1:]; n += int(sz[sz >= 16].sum())
    return n
CHGZ = nd.binary_dilation(GA != GB, np.ones((9, 9), bool))
st = dict(곧은턱16_전=straight(GB, CHGZ), 곧은턱16_후=straight(GA, CHGZ))
# 바뀐 양 경계가 원(같은 반지름)으로 도는가: 바뀐 칸 가장자리의 반지름 분포 표준편차
edge = (GA != GB) & ~nd.binary_erosion(GA != GB)
st['바뀐곳_가장자리_반지름'] = dict(평균=round(float(RR[edge].mean()), 1), 표준편차=round(float(RR[edge].std()), 1))
st['후_최고지면'] = int(GA.max()); st['후_최고겉면(나무포함)'] = int(SY1[GA != GB].max())
# ---------------- 눈높이 그림(높이지도 광선)
def render(SY, SI, eye, yaw, pitch=0.0, fov=80, W=960, Hh=440, far=650):
    if SI is None:      # 나무 뺀 지형: 경사로 색
        gm = np.maximum(np.abs(np.gradient(SY.astype(float), axis=0)), np.abs(np.gradient(SY.astype(float), axis=1)))
        col = np.where((gm > 1.6)[..., None], np.array([128, 128, 128.]), np.array([96, 140, 62.]))
    else: col = colmap(SI, SY)
    shd = shade(SY)
    out = np.zeros((Hh, W, 3), np.uint8); out[:] = (170, 200, 235)
    f = (W/2)/math.tan(math.radians(fov/2)); hor = Hh/2+pitch*f
    ex, ey, ez = eye
    for i in range(W):
        a = math.radians(yaw)+math.atan((i-W/2)/f); ca = math.cos(a-math.radians(yaw))
        ybuf = Hh; d = 1.0
        while d < far and ybuf > 0:
            x = int(ex+d*math.cos(a))-BX0; z = int(ez+d*math.sin(a))-BZ0
            if not (0 <= x < SX and 0 <= z < SZ): break
            h = SY[z, x]+1
            sy = int(hor-(h-ey)/(d*ca)*f)
            if sy < ybuf:
                c = col[z, x]*shd[z, x]*1.15; fog = min(d/far, 1)**1.3
                c = c*(1-fog)+np.array([170, 200, 235])*fog
                out[max(sy, 0):ybuf, i] = np.clip(c, 0, 255); ybuf = max(sy, 0)
            d += 0.25+d*0.004
    return Image.fromarray(out)
def stand(x, z):
    """(x,z) 둘레 4칸에서 설 수 있는 자리: 겉면=자연 지면(나무·물 아님), 지킬 곳 아님 상관없음"""
    best = None
    for r in range(0, 6):
        for dz in range(-r, r+1):
            for dx in range(-r, r+1):
                zi, xi = z+dz-BZ0, x+dx-BX0
                if not (0 <= zi < SZ and 0 <= xi < SX): continue
                n = NM[SI1[zi, xi]].split(':')[-1]
                if SY1[zi, xi] == GA[zi, xi] and n not in ('water',) and not n.endswith('_leaves'):
                    return x+dx, int(GA[zi, xi])+1, z+dz, n
    return best
def yaw_mc(fx, fz, tx, tz): return round(math.degrees(math.atan2(-(tx-fx), tz-fz)), 1)
def crest_pt(a, H, mode='max'):
    r = np.radians(a); rs = np.arange(150, 421); xs = (CX+rs*np.cos(r)).astype(int); zs = (CZ+rs*np.sin(r)).astype(int)
    h = nd.median_filter(H, 5)[zs-BZ0, xs-BX0]; i = int(np.argmax(h)); return int(xs[i]), int(zs[i]), int(h[i])
tour = []
FX, FZ = 1310, 2822   # 폭포 상자 가운데
for nm_, a in (('봉우리 235°', 235), ('봉우리 290°', 290), ('안부 318°', 318), ('안부 110°', 110)):
    x, z, h = crest_pt(a, GA); xb, zb, hb = crest_pt(a, GB)
    p = stand(x, z)
    tgt = (FX, FZ) if a == 318 else (CX, CZ)
    tour.append(dict(곳=nm_, 마루_후=[x, h, z], 마루_전=[xb, hb, zb], 설자리=p, 보는곳=tgt, yaw=yaw_mc(p[0], p[2], *tgt)))
# 고리 안 들에서 북동 테(315°)를 보는 자리: 145° 쪽 r 60–140, 지킬 곳(고목 원) 밖이 아니어도 됨, 트인 자리
cand = (RR > 60) & (RR < 140) & (np.abs((TH-145+180) % 360-180) < 20) & (SY1 == GA)
zz_, xx_ = np.nonzero(cand)
i = int(np.argmin(np.abs(RR[zz_, xx_]-100)+0.0)); bx, bz = int(xx_[i]+BX0), int(zz_[i]+BZ0)
nx, nz, nh = crest_pt(315, GA)
p = stand(bx, bz); tour.append(dict(곳='고리 안 들 → 북동 테', 설자리=p, 보는곳=[nx, nz], yaw=yaw_mc(p[0], p[2], nx, nz)))
# 판독: 발밑 블록·위 2칸·바이옴
for t in tour:
    x, y, z, _ = t['설자리']
    V, (X0, Z0) = L.read_box(x, z, x, z); c = V[:, z-Z0, x-X0]
    t['발밑'] = io.REG.names[c[y-1+64]]; t['머리위2칸'] = [io.REG.names[c[y+64]], io.REG.names[c[y+65]]]
    f = L.AR/f'r.{x//512}.{z//512}.mca'; raw = f.read_bytes(); root = io.parse(io.payload(raw, (z % 512//16)*32+x % 512//16))[1]
    b = io.chunk_biomes(root); n = (y+64)//16; k = ((y % 16)//4 << 4) | ((z % 16)//4 << 2) | ((x % 16)//4)
    t['바이옴'] = io.BIO.names[b[n, k]] if b[n, k] >= 0 else None
    t['tp'] = f"/tp @s {x} {y} {z} {t['yaw']} 0"
# 눈높이 그림(전/후 같은 자리·방향, 눈 = 각자 지면 +1.6, 안부 318 은 +6)
views = [('봉우리235', tour[0], 0), ('안부318_폭포쪽', tour[2], 4), ('안부110', tour[3], 4), ('고리안_북동테', tour[4], 3)]
for nm_, t, up in views:
    x, y, z, _ = t['설자리']; tx, tz = t['보는곳'][0], t['보는곳'][1]; yw = math.degrees(math.atan2(tz-z, tx-x))
    for tag, SY_, SI_, GG in (('전', SY0, SI0, GB), ('후', SY1, SI1, GA)):
        e = (x+0.5, GG[z-BZ0, x-BX0]+1.6+up, z+0.5)
        render(GG, None, e, yw, pitch=-0.05).save(HERE/f'눈_{nm_}_{tag}.png')
    print('그림', nm_, flush=True)
# 바깥에서 고리 전체(남서 높은 곳에서 북동으로)
for tag, SY_, SI_ in (('전', SY0, SI0), ('후', SY1, SI1)):
    render(SY_, SI_, (560, 330, 3330), math.degrees(math.atan2(2880-3290, 960-640)), pitch=-0.45, fov=70, far=900).save(HERE/f'눈_남서조감_{tag}.png')
json.dump(dict(st, 투어=tour), open(HERE/'c7_결과.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
print(json.dumps(dict(st, 투어=tour), ensure_ascii=False, indent=1, default=str))
