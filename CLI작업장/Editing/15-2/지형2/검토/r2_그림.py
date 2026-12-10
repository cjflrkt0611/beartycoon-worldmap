"""독립 검토 2: 가지 능선·고목 원 둘레·봉우리 단면 그림(설계.npz만, 세계 0). PIL만 씀."""
import json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 16); FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 12)
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); E = WS/'Editing/15-2/지형2/엘프'; OUT = WS/'Editing/15-2/지형2/검토'
s = np.load(E/'설계.npz'); BX0, BZ0 = [int(v) for v in s['origin']]; G, NEW = s['G'].astype(float), s['NEW'].astype(float); D = NEW-G
js = json.load(open(E/'설계_수치.json', encoding='utf8'))
SZ, SX = G.shape; ZZ, XX = np.mgrid[BZ0:BZ0+SZ, BX0:BX0+SX]; CX, CZ = 960, 2880
t = np.load(OUT/'r1_곧은턱.npz'); t0, t1 = t['t0'], t['t1']; NS = t1 & ~t0
def shade(H):
    gz, gx = np.gradient(H); a = np.radians(315); e = np.radians(40)
    sl = np.arctan(np.hypot(gx, gz)); asp = np.arctan2(-gx, gz)
    return np.clip(np.sin(e)*np.cos(sl)+np.cos(e)*np.sin(sl)*np.cos(a-asp), 0, 1)
S0, S1 = shade(G), shade(NEW)
def rgb(S, masks=()):
    C = np.dstack([S, S, S])*0.85+0.1
    for m, col, al in masks: C[m] = C[m]*(1-al)+np.array(col)*al
    return Image.fromarray((np.clip(C, 0, 1)*255).astype(np.uint8))
def contour_mask(F, levels):
    m = np.zeros(F.shape, bool)
    for L in levels:
        a = F >= L; m[:, 1:] |= a[:, 1:] != a[:, :-1]; m[1:] |= a[1:] != a[:-1]
    return m
CM = contour_mask(D, [10, 20, 30, 40, 50, 60]); CMn = contour_mask(D, [-10, -20, -30])
def title(im, txt):
    out = Image.new('RGB', (im.width, im.height+24), 'white'); out.paste(im, (0, 24)); ImageDraw.Draw(out).text((4, 2), txt, fill='black', font=FS); return out
def grid(ims, cols):
    w = max(i.width for i in ims); h = max(i.height for i in ims); rows = (len(ims)+cols-1)//cols
    out = Image.new('RGB', (w*cols, h*rows), 'white')
    for k, im in enumerate(ims): out.paste(im, ((k % cols)*w, (k//cols)*h))
    return out
# 1. 가지 능선 5줄 위에서 본 음영 전/후 (후: 새 곧은 턱 빨강, 올림 등고선 하늘색 10칸마다, 깎음 등고선 노랑, 길 초록)
spurs = js['가지능선']; paths = js['가지길']; ims = []
for (a0, ln), pth in zip(spurs, paths):
    p = np.array(pth); cx, cz = p[:, 0].mean(), p[:, 1].mean(); h = max(np.ptp(p[:, 0]), np.ptp(p[:, 1]))/2+80
    x0, x1 = int(max(cx-h, BX0)), int(min(cx+h, BX0+SX-1)); z0, z1 = int(max(cz-h, BZ0)), int(min(cz+h, BZ0+SZ-1))
    sl = (slice(z0-BZ0, z1-BZ0), slice(x0-BX0, x1-BX0))
    pm = np.zeros(G.shape, bool); ix = (p[:, 0].astype(int)-BX0).clip(0, SX-1); iz = (p[:, 1].astype(int)-BZ0).clip(0, SZ-1); pm[iz, ix] = True
    a = rgb(S0[sl]); b = rgb(S1[sl], [(CM[sl], (0.2, 0.8, 1), 0.8), (CMn[sl], (1, 0.9, 0.2), 0.8), (NS[sl], (1, 0.1, 0.1), 0.9), (pm[sl], (0.1, 0.9, 0.1), 1)])
    sc = 520/max(a.width, a.height); a = a.resize((int(a.width*sc), int(a.height*sc))); b = b.resize(a.size)
    ims += [title(a, f'가지 {a0}° 지금 (x{x0}-{x1}, z{z0}-{z1})'), title(b, f'가지 {a0}° 설계: 빨강=새 곧은 턱, 하늘=올림 10칸 등고선')]
grid(ims, 2).save(OUT/'검토_가지능선_전후.png')
# 단면 그리기 도우미
def plot(series, w=520, h=260, ttl='', marks=()):
    allx = np.concatenate([x for x, y, c in series]); ally = np.concatenate([y for x, y, c in series])
    xa, xb = allx.min(), allx.max(); ya, yb = ally.min()-5, ally.max()+5
    sc = min((w-40)/(xb-xa), (h-40)/(yb-ya))      # 같은 축척
    im = Image.new('RGB', (w, h), 'white'); dr = ImageDraw.Draw(im)
    X = lambda v: 30+(v-xa)*sc; Y = lambda v: h-15-(v-ya)*sc
    for yy in range(int(ya//20*20), int(yb)+1, 20):
        dr.line([(30, Y(yy)), (w, Y(yy))], fill=(225, 225, 225)); dr.text((0, Y(yy)-7), str(yy), fill='gray', font=FS)
    for mx, col in marks: dr.line([(X(mx), 20), (X(mx), h)], fill=col)
    for x, y, c in series: dr.line(list(zip(X(x), Y(y))), fill=c, width=2)
    dr.text((34, 2), ttl, fill='black', font=FS); return im
# 2. 가지 능선 가로 단면
ims = []
for (a0, ln), pth in zip(spurs, paths):
    p = np.array(pth)
    for fr in (0.25, 0.5, 0.75):
        i = int(fr*(len(p)-1)); q = p[i]; tg = p[min(i+3, len(p)-1)]-p[max(i-3, 0)]; tg = tg/np.hypot(*tg); nrm = np.array([-tg[1], tg[0]])
        ss = np.arange(-100, 101); xs = (q[0]+ss*nrm[0]).astype(int)-BX0; zs = (q[1]+ss*nrm[1]).astype(int)-BZ0
        ok = (xs >= 0) & (xs < SX) & (zs >= 0) & (zs < SZ)
        ims.append(plot([(ss[ok], G[zs[ok], xs[ok]], (150, 150, 150)), (ss[ok], NEW[zs[ok], xs[ok]], (220, 30, 30))], ttl=f'가지 {a0}° {int(fr*100)}% ({int(q[0])},{int(q[1])}) 가로 단면 회색=지금 빨강=설계'))
grid(ims, 3).save(OUT/'검토_가지능선_가로단면.png')
# 3. 봉우리·안부 반지름 단면 + 고목 원 r210(초록 세로선)
ims = []
for a0 in [60, 235, 290, 110, 20, 262, 318, 350]:
    r = np.arange(120, 600); th = np.radians(a0); xs = (CX+r*np.cos(th)).astype(int)-BX0; zs = (CZ+r*np.sin(th)).astype(int)-BZ0
    ok = (xs >= 0) & (xs < SX) & (zs >= 0) & (zs < SZ)
    ra = np.hypot(xs+BX0-1040, zs+BZ0-2880); mk = []
    if np.abs(ra[ok]-210).min() < 2: mk.append((r[ok][np.argmin(np.abs(ra[ok]-210))], (0, 170, 0)))
    ims.append(plot([(r[ok], G[zs[ok], xs[ok]], (150, 150, 150)), (r[ok], NEW[zs[ok], xs[ok]], (220, 30, 30))], w=620, ttl=f'{a0}° 반지름 단면(같은 축척) 초록=고목 원 r210', marks=mk))
grid(ims, 2).save(OUT/'검토_봉우리안부_반지름단면.png')
# 4. 고목 원 둘레 반지름 방향 경사 3↑ (전/후)
RA = np.hypot(XX-1040, ZZ-2880)
def radg(H):
    gz, gx = np.gradient(H); return np.abs(gz*(ZZ-2880)/np.maximum(RA, 1)+gx*(XX-1040)/np.maximum(RA, 1))
circ = np.zeros(G.shape, bool)
for rr in (210, 225):
    circ |= np.abs(RA-rr) < 0.6
x0, x1, z0, z1 = 790, 1290, 2630, 3130; sl = (slice(z0-BZ0, z1-BZ0), slice(x0-BX0, x1-BX0)); ims = []
for H, S, ttl in ((G, S0, '지금'), (NEW, S1, '설계')):
    m = (radg(H) >= 3) & (RA > 205) & (RA < 280)
    ims.append(title(rgb(S[sl], [(m[sl], (1, 0.5, 0), 0.6), (circ[sl], (0, 0.9, 0), 1)]), f'{ttl}: 고목 원 둘레 반지름 방향 경사 3↑(주황), 초록 원 = r210·r225'))
grid(ims, 2).save(OUT/'검토_고목원둘레_경사.png')
# 5. 전체: 설계 음영 + 바뀐 양 등고선 + 새 곧은 턱 + 각도 선
im = rgb(S1, [(CM, (0.2, 0.8, 1), 0.8), (CMn, (1, 0.9, 0.2), 0.8), (NS, (1, 0.1, 0.1), 0.9)])
dr = ImageDraw.Draw(im)
for a0 in (60, 235, 290, 110, 20, 262, 318):
    th = np.radians(a0); dr.line([(CX-BX0+150*np.cos(th), CZ-BZ0+150*np.sin(th)), (CX-BX0+470*np.cos(th), CZ-BZ0+470*np.sin(th))], fill=(255, 0, 255))
    dr.text((CX-BX0+480*np.cos(th)-10, CZ-BZ0+480*np.sin(th)-8), f'{a0}°', fill=(255, 0, 255), font=FB)
im = im.resize((int(im.width*0.85), int(im.height*0.85)))
title(im, '설계 음영 + 올림 등고선(하늘, 10칸마다) + 깎음 등고선(노랑) + 새 곧은 턱 16칸↑(빨강) + 각도 선(보라)').save(OUT/'검토_전체_바뀐양등고선.png')
print('끝')
