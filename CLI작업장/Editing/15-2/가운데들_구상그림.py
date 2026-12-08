"""15-2 가운데 들(넓힌 범위: x1300–3950, z1550–2950, 큰 구멍 포함) 구상 그림(읽기만, 세계 쓰기 0).
판독 자료 모자이크_후.npz 의 땅 높이에 구상(왕의 언덕, 샘→구멍 골짜기·개울)을 얹어 전/후 위에서 본 음영 지도와 비스듬한 3D 그림, 개울 단면을 그린다.
출력 Preview/15-2/가운데들_구상_지도.png, _3D.png, _단면.png"""
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); OUT = WS/'Preview/15-2'
d = np.load(WS/'Editing/15-1/모자이크_후.npz', allow_pickle=True)
X0, X1, Z0, Z1 = 1300, 3950, 1550, 2950
hg = d['hg'][Z0:Z1, X0:X1].astype(float); hga = d['hga'][Z0:Z1, X0:X1].astype(float); hf = d['hf'][Z0:Z1, X0:X1].astype(float)
art = d['art'][Z0:Z1, X0:X1]; tree = d['tree'][Z0:Z1, X0:X1]; top = d['top'][Z0:Z1, X0:X1]; names = [str(n) for n in d['names']]
H0 = np.maximum(hga, np.where(hf > -900, hf, -999))
H = H0.copy(); ZZ, XX = np.mgrid[Z0:Z1, X0:X1]
rng = np.random.default_rng(7)
def noise(sig): a = nd.gaussian_filter(rng.standard_normal(H.shape), sig); return a/a.std()
# ② 왕의 언덕: 1960,2170 둘레, 길쭉하고 한쪽이 가파른 자연 언덕(+40)
cx, cz = 1960, 2170
u = (XX-cx)*np.cos(.5)+(ZZ-cz)*np.sin(.5); v = -(XX-cx)*np.sin(.5)+(ZZ-cz)*np.cos(.5)
r = np.sqrt((u/170)**2+(v/115)**2)*(1+0.12*noise(25))
hill = 42*np.exp(-r**2*2.2)*(1+0.25*np.tanh(u/60))
H = np.maximum(H, hg+hill)
# ① 샘 → 거인 뼈 옆 → 꺼진 골 → 큰 구멍으로 떨어지는 개울
P = np.array([(2505, 1873), (2545, 1915), (2620, 1905), (2700, 1880), (2790, 1868), (2880, 1930), (2895, 2040), (2935, 2150), (3020, 2225), (3120, 2285), (3212, 2322)], float)
t = np.linspace(0, 1, len(P)); tt = np.linspace(0, 1, 600)
px = np.interp(tt, t, P[:, 0]) + 6*np.sin(tt*31); pz = np.interp(tt, t, P[:, 1]) + 6*np.cos(tt*23)
gpath = nd.gaussian_filter1d(hg[(pz-Z0).astype(int).clip(0, hg.shape[0]-1), (px-X0).astype(int).clip(0, hg.shape[1]-1)], 4)
floor = np.minimum(np.minimum.accumulate(gpath) - 1.5, np.linspace(92, 64, len(tt)))
floor = np.minimum.accumulate(floor); floor[0] = min(floor[0], 92)
print('개울 바닥', floor[0], floor[-1], '최대 깎는 깊이', float((gpath-floor).max()), '깎는 깊이 중앙', float(np.median(gpath-floor)))
width = np.interp(tt, [0, .45, .75, 1], [10, 22, 34, 46])
M = np.zeros(H.shape, bool); M[(pz-Z0).astype(int).clip(0, H.shape[0]-1), (px-X0).astype(int).clip(0, H.shape[1]-1)] = True
dist, (iz, ix) = nd.distance_transform_edt(~M, return_indices=True)
# 가장 가까운 개울 점의 t
tmap = np.full(H.shape, np.nan); tmap[(pz-Z0).astype(int).clip(0, H.shape[0]-1), (px-X0).astype(int).clip(0, H.shape[1]-1)] = tt
tn = tmap[iz, ix]; fl = np.interp(tn, tt, floor); wd = np.interp(tn, tt, width)
carve = fl + np.maximum(0, dist-3)*(0.55+0.15*noise(6))
H = np.where((dist < wd*2.2) & (carve < H) & (art == 0), carve, H)
water = dist <= 2.5
hole = (np.hypot(XX-3230, ZZ-2324) < 21)
# ④ 틈 3곳, ⑤ 작은 흔적
cracks = [(1880, 2440, .35), (2330, 2660, -.5), (1560, 2000, .9)]
rng2 = np.random.default_rng(11); crumbs = []
while len(crumbs) < 38:
    x, z = rng2.uniform(1360, 3900), rng2.uniform(1680, 2880)
    if np.hypot(x-cx, z-cz) < 120 or np.hypot(x-3230, z-2324) < 60: continue
    if all(np.hypot(x-a, z-b) > 120*rng2.uniform(.5, 1.3) for a, b in crumbs): crumbs.append((x, z))
# ---------------- 색
def base_color(Hh, wet):
    col = np.zeros(Hh.shape+(3,))
    g = np.array([94, 150, 60.]); st = np.array([135, 135, 135.]); sd = np.array([215, 200, 150.])
    nm = np.array(names)[top]
    col[:] = g
    col[np.isin(nm, ['stone', 'andesite', 'tuff', 'cobblestone', 'gravel', 'calcite', 'deepslate', 'diorite'])] = st
    col[np.isin(nm, ['sand', 'sandstone'])] = sd
    col[tree] = col[tree]*0.62
    col[art > 0] = [175, 95, 175]
    col[wet] = [55, 105, 215]
    return col
def shade(Hh):
    gz, gx = np.gradient(nd.gaussian_filter(Hh, .8)); ls = (-gx*1.0 - gz*1.0)/np.sqrt(2)
    return np.clip(0.78 + ls*0.22, 0.35, 1.25)[..., None]
wet0 = hf > -900
before = base_color(H0, wet0)*shade(H0)
wet1 = wet0 | water
after = base_color(H, wet1)
# 구역 색(살짝)
zone = np.zeros(H.shape, int)
zone[(np.hypot((XX-2760)/260, (ZZ-2080)/190) < 1)] = 1                       # 가 쓰러진 거인 들
zone[(ZZ > 2480) & (XX < 2380)] = 2                                           # 나 옛 왕국 전쟁터
zone[(ZZ < 2120) & (XX < 1900)] = 3                                           # 다 녹슨 기계 꽃들
zone[(np.hypot((XX-3260)/330, (ZZ-2330)/260) < 1)] = 4                        # 라 꺼진 땅(구멍 둘레)
zcol = {1: [205, 170, 95], 2: [150, 110, 150], 3: [150, 160, 90], 4: [120, 105, 90]}
wz = nd.gaussian_filter((zone > 0).astype(float), 18)
for k, c in zcol.items():
    m = nd.gaussian_filter((zone == k).astype(float), 18)[..., None]
    after = after*(1-0.45*m) + np.array(c)*0.45*m
after[wet1] = [55, 105, 215]
after = after*shade(H)
def contour(img, HH):
    q = np.floor(nd.gaussian_filter(HH, 2)/8); e = (q != np.roll(q, 1, 0)) | (q != np.roll(q, 1, 1))
    img = img.copy(); img[e] = img[e]*0.7; return img
before = contour(before, H0); after = contour(after, H)
hillm = (hill > 6)[..., None]; after = np.where(hillm, after*1.12 + 10, after)
def to_img(a): return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
S = 2
ib = to_img(before[::S, ::S]); ia = to_img(after[::S, ::S])
f = ImageFont.truetype('malgun.ttf', 22); fs = ImageFont.truetype('malgun.ttf', 16); fb = ImageFont.truetype('malgun.ttf', 26)
def P2(x, z): return ((x-X0)/S, (z-Z0)/S)
da = ImageDraw.Draw(ia, 'RGBA')
def tag(n, x, z, col):
    a, b = P2(x, z); da.ellipse([a-15, b-15, a+15, b+15], fill=(255, 255, 255, 240), outline=col, width=3); da.text((a-7, b-14), n, fill=col, font=f)
da.ellipse([*P2(cx-12, cz-12), *P2(cx+12, cz+12)], fill=(120, 20, 20, 255))
for x, z, ang in cracks:
    a, b = P2(x, z); dx, dz = 30*np.cos(ang), 30*np.sin(ang); da.line([a-dx, b-dz, a+dx, b+dz], fill=(20, 20, 20, 255), width=5)
for x, z in crumbs:
    a, b = P2(x, z); da.ellipse([a-5, b-5, a+5, b+5], fill=(255, 225, 0, 255), outline=(80, 60, 0))
a, b = P2(3230, 2324); da.ellipse([a-14, b-14, a+14, b+14], outline=(255, 255, 255, 255), width=3)
tag('1', 2650, 1945, (20, 70, 200)); tag('2', cx+60, cz-95, (170, 0, 0)); tag('구', 3230, 2275, (60, 40, 20))
for n, x, z, col in [('가', 2880, 1960, (150, 100, 0)), ('나', 1650, 2780, (110, 40, 110)), ('다', 1500, 1760, (70, 90, 20)), ('라', 3460, 2470, (80, 60, 40))]: tag(n, x, z, col)
for n, x, z in [('4', 1880, 2405), ('4', 2330, 2625), ('4', 1560, 1965)]: tag(n, x, z, (0, 0, 0))
# 지금 소재 이름(전 그림)
db = ImageDraw.Draw(ib, 'RGBA')
for n, x, z in [('거인 뼈', 2740, 2088), ('그루터기', 1848, 2348), ('성문', 2401, 2557), ('영묘', 2134, 2722), ('거상', 1421, 2633), ('분홍 샘', 2505, 1873), ('봉화탑', 1602, 2306), ('큰 구멍', 3230, 2324)]:
    a, b = P2(x, z); db.ellipse([a-4, b-4, a+4, b+4], fill=(255, 255, 255)); db.text((a+6, b-10), n, fill=(255, 255, 255), font=fs, stroke_width=2, stroke_fill=(0, 0, 0))
W = ib.width; Hh = ib.height
canvas = Image.new('RGB', (W+380, Hh*2+90), (250, 250, 248)); D = ImageDraw.Draw(canvas)
D.text((10, 8), '지금 (정본 판독, 위=북)  x1300–3950  z1550–2950', fill=(0, 0, 0), font=fb); canvas.paste(ib, (0, 44))
D.text((10, Hh+52), '구상 (높이는 계산으로 얹은 모습, 칸 단위 설계 아님)', fill=(0, 0, 0), font=fb); canvas.paste(ia, (0, Hh+88))
L = ['가운데 들 구상', '', '이야기: 거인이 쓰러지며', '옛 왕국이 무너진 들', '', '① 분홍 샘 → 거인 뼈 옆 →', '   꺼진 골 → 큰 구멍으로', '   떨어지는 개울(약 850칸)', '② 왕의 언덕(+40) 꼭대기', '   부러진 망루(Y175쯤)', '구  큰 구멍: 개울이 폭포로', '   떨어지는 지하 입구', '', '구역(바닥·잎 색을 다르게)', '가 쓰러진 거인 들(마른 풀)', '나 옛 왕국 전쟁터(보랏빛)', '다 녹슨 기계 꽃들(열린 들)', '라 꺼진 땅(구멍 둘레 금)', '', '④ 땅 갈라진 틈(지하 방)', '⑤ 노란 점: 작은 흔적 38곳', '   (자리는 예시)', '', '길은 내지 않는다', '(지금 큰길만 그대로)']
y = Hh+92
for i, s in enumerate(L): D.text((W+14, y), s, fill=(0, 0, 0), font=fb if i == 0 else fs); y += 34 if i == 0 else 24
canvas.save(OUT/'가운데들_구상_지도.png')
# ---------------- 3D (PIL, 떠 있는 수평선 방식: 남쪽 위에서 북쪽을 비스듬히)
def oblique(HH, col, ttl, marks):
    k = 3; sc = 1.0; A = 0.55; B = 3.0
    Hs = HH[::k, ::k]; Cs = col[::k, ::k]; nz, nx = Hs.shape
    W = nx; Ht = int(nz*A + 260*B/k*1.0) + 60
    img = np.full((Ht, W, 3), [205, 225, 245], float); hor = np.full(W, Ht, int)
    base = 40
    sy0 = (base + (nz-1)*A + (260-Hs[nz-1])*B/k).astype(int)
    for xi in range(W): img[max(sy0[xi], 0):, xi] = [150, 130, 105]; hor[xi] = max(sy0[xi], 0)
    for zi in range(nz-2, -1, -1):
        sy = (base + zi*A + (260-Hs[zi])*B/k).astype(int)
        for xi in range(W):
            y0 = sy[xi]
            if y0 < hor[xi]:
                img[max(y0, 0):hor[xi], xi] = Cs[zi, xi]*(0.92 if zi % 2 else 1.0); hor[xi] = max(y0, 0)
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).resize((W*2, Ht*2), Image.LANCZOS)
    dd = ImageDraw.Draw(im)
    def proj(x, z, h): return (2*(x-X0)/k, 2*(base + (z-Z0)/k*A + (260-h)*B/k))
    for (x, z, h0, h1, txt) in marks:
        a0 = proj(x, z, h0); a1 = proj(x, z, h1)
        if h1 > h0: dd.line([a0, a1], fill=(110, 25, 25), width=8)
        dd.text((a1[0]+8, a1[1]-30), txt, fill=(0, 0, 0), font=f, stroke_width=3, stroke_fill=(255, 255, 255))
    dd.text((14, 10), ttl, fill=(0, 0, 0), font=fb, stroke_width=3, stroke_fill=(255, 255, 255))
    return im
mk0 = [(2740, 2088, 121, 121, '거인 뼈'), (3230, 2324, 90, 90, '큰 구멍'), (1960, 2170, 95, 95, '(언덕 놓을 자리)')]
mk1 = [(cx, cz, float(H[cz-Z0, cx-X0]), 175, '부러진 망루 Y175'), (2740, 2088, 121, 121, '거인 뼈'), (3230, 2324, 90, 90, '큰 구멍으로 폭포'), (2505, 1873, 100, 100, '분홍 샘')]
i0 = oblique(H0, before, '지금 — 남쪽 위에서 북쪽을 봄(높이 3배 과장)', mk0); i1 = oblique(H, after, '구상 — 같은 자리', mk1)
cv = Image.new('RGB', (i0.width, i0.height+i1.height+10), (255, 255, 255)); cv.paste(i0, (0, 0)); cv.paste(i1, (0, i0.height+10)); cv.save(OUT/'가운데들_구상_3D.png')
# ---------------- 단면: 개울 따라
idx_z = (pz-Z0).astype(int).clip(0, H.shape[0]-1); idx_x = (px-X0).astype(int).clip(0, H.shape[1]-1)
dl = np.r_[0, np.cumsum(np.hypot(np.diff(px), np.diff(pz)))]
Wc, Hc = 1400, 460; img = Image.new('RGB', (Wc, Hc), (245, 248, 252)); dc = ImageDraw.Draw(img)
def q(dv, y): return (60 + dv/dl[-1]*(Wc-120), Hc-40 - (y-15)/(150-15)*(Hc-90))
g0 = [q(a, b) for a, b in zip(dl, H0[idx_z, idx_x])]; dc.polygon([q(0, 15)]+g0+[q(dl[-1], 15)], fill=(200, 185, 155))
dc.line([q(a, b) for a, b in zip(dl, H[idx_z, idx_x])], fill=(40, 90, 220), width=5)
dc.line([q(dl[-1], 64), q(dl[-1], 25)], fill=(40, 90, 220), width=5)
for y in range(20, 151, 20): a = q(0, y); dc.text((10, a[1]-9), f'Y{y}', fill=(80, 80, 80), font=fs); dc.line([a, q(dl[-1], y)], fill=(225, 225, 225))
for tx, dv, y in [('분홍 샘 Y96', dl[10], 118), ('거인 뼈 머리 북쪽 → 동쪽 옆', dl[np.argmin(np.hypot(px-2790, pz-1868))], 104), ('꺼진 골: 지금 땅보다 5–19칸 낮게(중앙 8칸)', dl[330], 125), ('큰 구멍으로 폭포 약 40칸', dl[-1]-330, 40)]:
    dc.text(q(dv, y), tx, fill=(0, 0, 0), font=f)
dc.text((60, 8), '개울 단면 (가로 = 개울 따라 간 거리 약 850칸, 베이지 = 지금 땅, 파랑 = 구상 개울 바닥)', fill=(0, 0, 0), font=f)
img.save(OUT/'가운데들_구상_단면.png')
print('ok')
