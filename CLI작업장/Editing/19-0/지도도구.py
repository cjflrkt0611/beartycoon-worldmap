"""19-0 양피지 지도 공용 도구: 실제 지형(바탕.npz, 12/18 정본)의 해안·강·숲·비탈 + 종이 + 펜 그림.
그림 요소는 모두 여기서 새로 그림(기존 게임 그림 안 씀)."""
import math, random
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = Path(__file__).resolve().parent; OUT = HERE.parents[2]/'output/19-0_지도시안'
W, H, SS, M, OX, OY = 2000, 1860, 2, 1.2, 100, 110
SZ = (W*SS, H*SS); u = SS
D = np.load(HERE/'바탕.npz', allow_pickle=True)
F = lambda n, s: ImageFont.truetype(n[0], int(s*SS), index=n[1])
GUNG = ('C:/Windows/Fonts/batang.ttc', 2); BAT = ('C:/Windows/Fonts/HANBatangB.ttf', 0)
P = lambda x, z: ((OX+x*M)*SS, (OY+z*M)*SS)

# ---------- 지형 바탕 ----------
def noise(h, w, cell, seed, octv=4):
    r = np.random.default_rng(seed); o = np.zeros((h, w), np.float32); a = 1; t = 0
    for k in range(octv):
        c = max(2, int(cell/2**k)); g = r.random((h//c+3, w//c+3)).astype(np.float32)
        im = Image.fromarray(g).resize((g.shape[1]*c, g.shape[0]*c), Image.BICUBIC)
        o += a*np.asarray(im)[:h, :w]; t += a; a *= .5
    return o/t
def canvas(a, order=1, wob=2.2):
    """1500 격자 → 그림 칸(W×H), 손그림처럼 살짝 흔들리게"""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    n1, n2 = noise(H, W, 34, 5, 3)-.5, noise(H, W, 34, 6, 3)-.5
    return ndi.map_coordinates(a, [(yy-OY)/M+n1*wob*2, (xx-OX)/M+n2*wob*2], order=order, mode='nearest')
wat = D['water'] > .5
core = ndi.distance_transform_edt(wat) > 13
core[:3] = core[-3:] = True; core[:, :3] = core[:, -3:] = True
sea0 = (ndi.distance_transform_edt(~core) < 15) & wat
lab, _ = ndi.label(sea0); edge = np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]]); sea0 = np.isin(lab, edge[edge > 0])
lab, _ = ndi.label(~sea0); sz = np.bincount(lab.ravel()); sea0 |= np.isin(lab, np.nonzero(sz < 900)[0])
sea0[1188:1210, 915:1010] = True; sea0 |= ndi.binary_opening(sea0, iterations=1)      # 남동 섬 북쪽 물속 바위 줄은 뭍이 아님
land0 = ndi.gaussian_filter((~sea0).astype(np.float32), 2.2)
inl = (wat & ~sea0).astype(np.float32)
inl[60:300, 960:1025] = np.maximum(inl[60:300, 960:1025], D['ice'][60:300, 960:1025] > .5)
volc = np.zeros_like(inl); volc[170:460, 130:450] = 1
hot = np.zeros_like(inl); hot[372:470, 335:440] = 1      # 온천 자리는 물
lava0 = ndi.gaussian_filter(inl*volc*(1-hot), .9); inl0 = ndi.gaussian_filter(inl*(1-volc*(1-hot)), .9)
h0 = ndi.gaussian_filter(D['h'], 3.0); gz, gx = np.gradient(h0); sl0 = np.hypot(gx, gz)
LAND = canvas(land0); INL = canvas(inl0); LAVA = canvas(lava0); land = LAND > .5
DSEA = ndi.distance_transform_edt(~land); DLAND = ndi.distance_transform_edt(land)
DCO = ndi.distance_transform_edt(~sea0)
def smooth(a, lo, hi): return np.clip((a-lo)/(hi-lo), 0, 1)
def line(a, b, w): return np.clip(w-np.maximum(a, b)+.5, 0, 1)     # a·b = 안팎 거리(한쪽은 0)
zz, xx = np.mgrid[0:1500, 0:1500]
def ell(cx, cz, rx, rz): return ((xx-cx)/rx)**2+((zz-cz)/rz)**2 < 1
R = {'plain': np.ones((1500, 1500)), 'volcano': ell(250, 270, 235, 215), 'twilight': ell(700, 345, 190, 150), 'elf': ell(225, 685, 185, 185),
     'snow': (D['snow']+D['ice'] > .35) & (zz < 420), 'wind': ell(1250, 455, 190, 150), 'desert': ell(1240, 860, 225, 200),
     'swamp': ell(440, 1130, 175, 170), 'twin': ell(440, 935, 75, 60), 'sea': (zz > 1035) & (xx > 680) & (xx < 1030), 'lobby': ell(800, 800, 185, 118)}
R0 = {k: v.astype(np.float32) for k, v in R.items()}
for k in R: R[k] = ndi.gaussian_filter(R[k].astype(np.float32), 9 if k == 'snow' else 14)
R['plain'] *= .12
def tint(pal):
    tot = sum(R[k] for k in pal)+1e-6; c = sum(R[k][..., None]*np.array(pal[k], np.float32) for k in pal)/tot[..., None]
    return np.stack([canvas(c[..., i], 1, 5) for i in range(3)], -1)

# ---------- 종이 ----------
def paper(base, seed, dark=.25, fib=.05, stain=3):
    n = noise(H, W, 420, seed, 5); f = noise(H, W, 9, seed+1, 3); r = np.random.default_rng(seed)
    v = 1+(n-.5)*dark*1.6+(f-.5)*fib*2+r.normal(0, .012, (H, W))
    yy, x2 = np.mgrid[0:H, 0:W]; e = np.minimum.reduce([yy, H-yy, x2, W-x2]).astype(np.float32)
    v *= 1-.34*np.exp(-np.clip(e+(n-.5)*160, 0, None)/75)
    for _ in range(stain):
        cx, cy, rr = r.uniform(.05, .95)*W, r.uniform(.05, .95)*H, r.uniform(70, 190)
        d = np.hypot(x2-cx, yy-cy)+(noise(H, W, 60, seed+9, 3)-.5)*50
        v *= 1-.05*(d < rr)-.11*np.exp(-((d-rr)/5)**2)
    c = np.array(base, np.float32)[None, None]*v[..., None]
    c[..., 2] *= 1-.12*(1-np.clip(v, 0, 1)); return c
def torn(img, seed, bg=(38, 28, 22), amp=26, burn=True):
    yy, x2 = np.mgrid[0:H, 0:W]; e = np.minimum.reduce([yy, H-1-yy, x2, W-1-x2]).astype(np.float32)
    e += (noise(H, W, 130, seed, 2)-.5)*amp*1.7+(noise(H, W, 22, seed+1, 3)-.5)*amp*.9-amp*1.05
    a = np.clip(e+.5, 0, 1)[..., None]
    if burn: img = img*(1-.62*np.exp(-np.clip(e, 0, None)/9)[..., None]*np.array([.8, 1, 1.15]))
    sh = np.roll(ndi.gaussian_filter(a[..., 0], 12), (10, 8), (0, 1))[..., None]
    b = np.array(bg, np.float32)*(.9+.2*noise(H, W, 90, 3, 3))[..., None]*(1-.6*sh)
    return np.clip(img*a+b*(1-a), 0, 255)

# ---------- 펜 ----------
def dk(c, f=.75): return tuple(int(v*f) for v in c)
class Pen:
    def __init__(s, ink, lw=2.2, seed=1, jit=1.2):
        s.im = Image.new('RGBA', SZ, (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im); s.ink = ink; s.lw = lw; s.r = random.Random(seed); s.j = jit
    def ln(s, pts, w=None, c=None, jit=None):
        j = (s.j if jit is None else jit)*SS*.5; o = []
        for (a, b), (e, f) in zip(pts, pts[1:]):
            n = max(1, int(math.hypot(e-a, f-b)/(14*SS)))
            o += [(a+(e-a)*i/n+(s.r.uniform(-j, j) if i else 0), b+(f-b)*i/n+(s.r.uniform(-j, j) if i else 0)) for i in range(n)]
        o.append(pts[-1]); s.d.line(o, fill=(c or s.ink)+(255,), width=max(1, int((w or s.lw)*SS)), joint='curve')
    def poly(s, pts, fill, w=None, c=None):
        s.d.polygon(pts, fill=tuple(fill)+(255,)); s.ln(list(pts)+[pts[0]], w, c)
    def blob(s, cx, cy, rx, ry, fill, w=None, n=14, rough=.12):
        T = [2*math.pi*i/n for i in range(n)]
        s.poly([(cx+rx*math.cos(t)*(1+s.r.uniform(-rough, rough)), cy+ry*math.sin(t)*(1+s.r.uniform(-rough, rough))) for t in T], fill, w)
def i_tree(p, x, y, k, f, s=1):
    q = s*u
    if k == 'pine':
        p.ln([(x, y), (x, y-6*q)]); p.poly([(x-8*q, y-5*q), (x, y-26*q), (x+8*q, y-5*q)], f); p.ln([(x+2*q, y-18*q), (x+4*q, y-9*q)], 1.2)
    elif k == 'palm':
        p.ln([(x, y), (x+2*q, y-9*q), (x+5*q, y-17*q)], 2.4)
        for a in (-160, -120, -60, -15, 20):
            t = math.radians(a); p.ln([(x+5*q, y-17*q), (x+5*q+6*q*math.cos(t), y-19*q+5*q*math.sin(t)), (x+5*q+11*q*math.cos(t), y-15*q+7*q*math.sin(t))], 2, dk(f, .6))
    else:
        p.ln([(x, y), (x, y-9*q)], 2.6); p.blob(x, y-16*q, 10*q, 9*q, f, rough=.1); p.ln([(x+3*q, y-21*q), (x+6*q, y-16*q), (x+3*q, y-11*q)], 1.2)
def i_mtn(p, x, y, w, h, f, snow=None):
    w *= u; h *= u
    L = [(x-w, y), (x-w*.62, y-h*.42), (x-w*.4, y-h*.55), (x-w*.14, y-h*.93), (x, y-h)]; Q = [(x+w*.2, y-h*.8), (x+w*.36, y-h*.52), (x+w*.66, y-h*.36), (x+w, y)]
    p.d.polygon(L+Q, fill=f+(255,)); p.d.polygon([(x, y-h)]+Q+[(x+w*.12, y), (x+w*.2, y-h*.35), (x+w*.02, y-h*.6)], fill=dk(f, .8)+(255,))
    if snow: p.d.polygon([(x, y-h), L[3], L[2], (x-w*.24, y-h*.5), (x-w*.12, y-h*.62), (x+w*.02, y-h*.48), (x+w*.16, y-h*.62), Q[1], Q[0]], fill=snow+(255,))
    p.ln(L+Q); p.ln([(x, y-h), (x+w*.02, y-h*.6), (x+w*.2, y-h*.35), (x+w*.12, y-h*.06)], 1.5)
    for i in range(5): t = .25+i*.15; p.ln([(x+w*t*.95, y-h*(1-t)*.86), (x+w*t*.72, y-h*(1-t)*.28)], 1.1)
def i_volcano(p, x, y, f, lava, s=1):
    q = s*u; B = [(x+a*q, y+b*q) for a, b in ((-74, 0), (-44, -34), (-22, -78), (-10, -74), (0, -79), (14, -73), (24, -80), (46, -36), (76, 0))]
    for cx, cy, r in ((14, -98, 13), (30, -112, 17), (10, -122, 15), (38, -134, 13)): p.blob(x+cx*q, y+cy*q, r*q, r*.8*q, f, 1.6, rough=.07)
    p.d.polygon(B, fill=f+(255,)); p.d.polygon(B[5:]+[(x+26*q, y)], fill=dk(f, .78)+(255,))
    p.d.polygon([(x+a*q, y+b*q) for a, b in ((-10, -74), (0, -79), (14, -73), (9, -50), (16, -26), (7, -6), (2, -28), (-5, -48))], fill=lava+(255,))
    p.ln(B, 2.8); p.ln([(x-10*q, y-74*q), (x-5*q, y-48*q), (x+2*q, y-28*q), (x+7*q, y-6*q)], 1.5); p.ln([(x+14*q, y-73*q), (x+9*q, y-50*q), (x+16*q, y-26*q)], 1.5)
    for i in range(6): p.ln([(x+(28+i*6)*q, y-(62-i*10)*q), (x+(24+i*6)*q, y-(36-i*7)*q)], 1.2)
def i_house(p, x, y, wall, roof, s=1):
    q = s*u; p.poly([(x-9*q, y), (x-9*q, y-10*q), (x+9*q, y-10*q), (x+9*q, y)], wall); p.poly([(x-12*q, y-9*q), (x, y-21*q), (x+12*q, y-9*q)], roof)
    p.d.rectangle([x-2*q, y-7*q, x+2*q, y], fill=p.ink+(255,))
def i_tower(p, x, y, w, h, wall, roof):
    p.poly([(x-w, y), (x-w, y-h), (x+w, y-h), (x+w, y)], wall); p.poly([(x-w*1.35, y-h), (x, y-h-w*2.6), (x+w*1.35, y-h)], roof); p.d.rectangle([x-w*.25, y-h*.75, x+w*.25, y-h*.5], fill=p.ink+(255,))
def i_castle(p, x, y, wall, roof, s=1):
    q = u*s; i_tower(p, x-17*q, y-4*q, 6*q, 30*q, wall, roof); i_tower(p, x+17*q, y-4*q, 6*q, 34*q, wall, roof); i_tower(p, x, y-6*q, 9*q, 46*q, wall, roof)
    p.poly([(x-28*q, y), (x-28*q, y-17*q), (x+28*q, y-17*q), (x+28*q, y)], wall)
    for i in range(-2, 3): p.d.rectangle([x+(i*11-3)*q, y-21*q, x+(i*11+3)*q, y-16*q], fill=wall+(255,), outline=p.ink+(255,), width=int(1.5*u))
    p.d.pieslice([x-6*q, y-13*q, x+6*q, y+12*q], 180, 360, fill=p.ink+(255,))
def i_pyr(p, x, y, f, s=1):
    q = s*u; p.poly([(x-48*q, y), (x-4*q, y-58*q), (x+16*q, y+10*q)], f); p.poly([(x+16*q, y+10*q), (x-4*q, y-58*q), (x+48*q, y-6*q)], dk(f, .72))
    for t in (.25, .45, .65, .84): p.ln([(x-4*q-44*q*t, y-58*q+58*q*t), (x-4*q+20*q*t, y-58*q+68*q*t), (x-4*q+52*q*t, y-58*q+52*q*t)], 1.2)
def i_bigtree(p, x, y, leaf, bark, s=1):
    q = s*u; p.poly([(x+a*q, y+b*q) for a, b in ((-40, 4), (-22, -6), (-13, -30), (-18, -56), (18, -56), (13, -30), (22, -6), (42, 5), (18, 1), (4, 7), (-14, 1))], bark)
    p.d.pieslice([x-7*q, y-16*q, x+7*q, y+14*q], 180, 360, fill=p.ink+(255,))
    for cx, cy, r in ((-40, -62, 25), (40, -62, 25), (-22, -86, 27), (24, -86, 27), (0, -102, 24), (0, -66, 28)): p.blob(x+cx*q, y+cy*q, r*q, r*.8*q, leaf, 2.2, 18, .06)
    for cx, cy in ((-44, -60), (-18, -84), (28, -82), (4, -62), (44, -58), (2, -102)): p.ln([(x+(cx-8)*q, y+cy*q), (x+cx*q, y+(cy+6)*q), (x+(cx+9)*q, y+(cy+1)*q)], 1.4)
def i_mesa(p, x, y, w, h, top, side):
    w *= u; h *= u; r = p.r
    T = [(x+w*math.cos(t)*(1+r.uniform(-.06, .06)), y-h+w*.36*math.sin(t)) for t in [2*math.pi*i/22 for i in range(22)]]
    fr = T[:12]; B = [(a*.93+x*.07, b+h*(1+r.uniform(-.1, .06))) for a, b in fr]
    p.poly(fr+B[::-1], side); p.poly(T, top)
    for a, b in list(zip(fr, B))[1:-1]: p.ln([a, (a[0]*.97+x*.03, (a[1]+b[1])/2), b], 1.3)
def i_ship(p, x, y, hull, sail, s=1):
    q = s*u; p.ln([(x, y-6*q), (x, y-46*q)], 2.4); p.poly([(x-2*q, y-44*q), (x-24*q, y-14*q), (x-2*q, y-12*q)], sail)
    p.poly([(x+3*q, y-42*q), (x+26*q, y-24*q), (x+22*q, y-12*q), (x+3*q, y-11*q)], sail); p.poly([(x-28*q, y-8*q), (x+30*q, y-9*q), (x+20*q, y+6*q), (x-18*q, y+6*q)], hull)
    for i in range(3): p.ln([(x+(-40+i*28)*q, y+10*q), (x+(-30+i*28)*q, y+6*q), (x+(-20+i*28)*q, y+10*q)], 1.6)
def i_reed(p, x, y, f):
    for a in (-7, -3, 1, 6): p.ln([(x+a*.4*u, y), (x+a*u, y-p.r.uniform(9, 15)*u)], 1.6, f)
    p.ln([(x-10*u, y+u), (x+10*u, y+u)], 1.2)
def i_dune(p, x, y): p.ln([(x-17*u, y), (x-5*u, y-7*u), (x+3*u, y-5*u), (x+17*u, y+u)], 1.6); p.ln([(x-3*u, y-6*u), (x+2*u, y-u), (x-2*u, y+4*u)], 1.1)
def i_altar(p, x, y, f, s=1):
    q = s*u
    for a in (-14, -5, 5, 14): p.poly([(x+(a-2)*q, y), (x+(a-2)*q, y-20*q), (x+(a+2)*q, y-20*q), (x+(a+2)*q, y)], f, 1.6)
    p.poly([(x-20*q, y-19*q), (x, y-30*q), (x+20*q, y-19*q)], f); p.poly([(x-20*q, y+4*q), (x-20*q, y), (x+20*q, y), (x+20*q, y+4*q)], f)
def i_bone(p, x, y, f):
    p.ln([(x, y-30*u), (x+2*u, y+26*u)], 4.4); p.ln([(x, y-30*u), (x+2*u, y+26*u)], 2.2, f)
    for i in range(5):
        t = y+(-18+i*9)*u
        for sg in (-1, 1): p.ln([(x, t), (x+sg*11*u, t-3*u), (x+sg*14*u, t+5*u)], 2.4)
def compass(p, x, y, r, f, f2, letters, font):
    r *= u
    for k in (1.0, .9, .34): p.d.ellipse([x-r*k, y-r*k, x+r*k, y+r*k], outline=p.ink+(255,), width=int(1.8*u))
    for i in range(32): t = math.pi*i/16; p.ln([(x+r*.9*math.cos(t), y+r*.9*math.sin(t)), (x+r*math.cos(t), y+r*math.sin(t))], 1.2, jit=0)
    for off, L, w in ((math.pi/4, .78, .15), (0, 1.22, .2)):
        for i in range(4):
            t = off+i*math.pi/2-math.pi/2; tip = (x+r*L*math.cos(t), y+r*L*math.sin(t))
            for sg, c in ((-1, f), (1, f2)): p.poly([(x, y), (x+r*w*math.cos(t+sg*math.pi/4)*1.2, y+r*w*math.sin(t+sg*math.pi/4)*1.2), tip], c, 1.4)
    for i, c in enumerate(letters): t = i*math.pi/2-math.pi/2; p.d.text((x+r*1.47*math.cos(t), y+r*1.47*math.sin(t)), c, font=font, fill=p.ink+(255,), anchor='mm')
def scatter(mask, gap, seed):
    """1500 격자 마스크 안에 서로 gap 이상 떨어진 점"""
    r = random.Random(seed); zs, xs = np.nonzero(mask); idx = list(range(len(xs))); r.shuffle(idx); g = {}; o = []
    for i in idx[:60000]:
        x, z = int(xs[i]), int(zs[i]); a, b = int(x//gap), int(z//gap)
        if all(math.hypot(x-qx, z-qz) >= gap for da in (-1, 0, 1) for db in (-1, 0, 1) for qx, qz in g.get((a+da, b+db), ())):
            g.setdefault((a, b), []).append((x, z)); o.append((x, z))
    return o
# 이름표·큰 그림이 놓일 자리는 나무를 비움: 가운데 x, z, 반폭, 반높이
NAMES = [('화산마을', 255, 432), ('황혼의 숲', 700, 462), ('툰드라', 1085, 262), ('바람마을', 1255, 578), ('엘프마을', 222, 806), ('로비마을', 792, 892),
         ('사막마을', 1238, 962), ('쌍둥이산', 588, 930), ('늪지대', 345, 1062), ('바다마을', 866, 1192)]
KEEP = [(x, z+5, 72, 30) for _, x, z in NAMES]+[(255, 690, 74, 66), (290, 270, 86, 90), (720, 365, 48, 38), (725, 318, 24, 24), (780, 800, 66, 42), (440, 925, 78, 56), (445, 1175, 42, 60),
        (1242, 860, 56, 52), (1110, 150, 42, 60), (690, 535, 24, 40), (1267, 430, 130, 85), (770, 1105, 34, 26), (780, 1280, 40, 30), (960, 1262, 34, 26), (925, 1075, 30, 45)]
free = np.ones((1500, 1500), bool)
for x, z, a, b in KEEP: free[max(0, z-b):z+b, max(0, x-a):x+a] = False
def warp(a, amp, cell, seed):     # 네모·타원 가장자리를 굽게
    n1, n2 = noise(1500, 1500, cell, seed, 3)-.5, noise(1500, 1500, cell, seed+1, 3)-.5
    return ndi.map_coordinates(a, [zz+n1*amp, xx+n2*amp], order=1, mode='nearest')
dens = warp(ndi.gaussian_filter(D['tree'], 7), 130, 80, 40); okland = (DCO > 9) & (ndi.gaussian_filter(inl, 4) < .04) & free
def hachure(p, gap=7, thr=1.5, c=None, seed=3, w=1.2):
    for x, z in scatter((sl0 > thr) & (DCO > 5) & (inl < .5), gap, seed):
        s = sl0[z, x]; l = min(13, 4+s*1.5)*u*M; a, b = P(x, z); p.ln([(a, b), (a-gx[z, x]/s*l, b-gz[z, x]/s*l)], w*min(1.7, .7+s*.14), c, jit=.5)
def text(p, x, z, t, font, fill, halo=None, hw=4, sp=0):
    a, b = P(x, z); ws = [font.getlength(c) for c in t]; a -= (sum(ws)+sp*u*(len(t)-1))/2
    for pas in (0, 1):
        q = a
        for c, w in zip(t, ws):
            if pas == 0 and halo: p.d.text((q, b), c, font=font, fill=halo+(255,), anchor='lm', stroke_width=int(hw*u), stroke_fill=halo+(255,))
            if pas == 1: p.d.text((q, b), c, font=font, fill=fill+(255,), anchor='lm')
            q += w+sp*u
def ribbon(p, x, z, t, font, fill, ink, pad=26, fold=True):
    a, b = P(x, z); w = font.getlength(t)/2+pad*u; h = font.size*.78
    if fold:
        for sg in (-1, 1): p.poly([(a+sg*(w-14*u), b-h*.3), (a+sg*(w+30*u), b-h*.3), (a+sg*(w+16*u), b+h*.5), (a+sg*(w+30*u), b+h*1.35), (a+sg*(w-14*u), b+h*1.35)], dk(fill, .8))
    p.poly([(a-w, b-h), (a+w, b-h), (a+w, b+h), (a-w, b+h)], fill, 2.4); p.d.text((a, b), t, font=font, fill=ink+(255,), anchor='mm')
def over(img, p):
    a = np.asarray(p.im.convert('RGBa').resize((W, H), Image.LANCZOS).convert('RGBA'), np.float32); al = a[..., 3:]/255; return img*(1-al)+a[..., :3]*al
def mix(img, a, c): a = a[..., None]; return img*(1-a)+np.array(c, np.float32)*a
def base_lines(img, ink, cw=2.6, waterc=None, lavac=None, rw=1.1):
    if waterc is not None: img = mix(img, smooth(INL, .35, .5)*land, waterc)
    if lavac is not None: img = mix(img, smooth(LAVA, .35, .5)*land, lavac)
    for A in (INL, LAVA):
        m = A > .42; img = mix(img, line(ndi.distance_transform_edt(m), ndi.distance_transform_edt(~m), rw)*.8*land, ink)
    return mix(img, line(DLAND, DSEA, cw)*.95, ink)
def run(J):
    for _, f in sorted(J, key=lambda t: t[0]): f()     # 남쪽 것이 위로
HOUSES = [(762, 792), (800, 788), (742, 812), (782, 818), (820, 812)]; VHOUSE = [(225, 398), (262, 404), (292, 396)]
DHOUSE = [(1298, 775), (1322, 785)]; SHOUSE = [(755, 1110), (782, 1104), (765, 1262), (800, 1268), (778, 1296), (948, 1262), (972, 1272)]
def kind(x, z):
    if 515 < x < 880 and 210 < z < 495: return 'round', 'fall'
    if z < 340 and x > 880: return 'pine', 'pine'
    if x < 400 and 500 < z < 870: return 'round', 'elf'
    if x > 1020 and 640 < z < 1060 or z > 1035 and x > 680: return 'palm', 'leaf'
    return 'round', 'leaf'
def icons(p, C, forest=15, small=1.0):
    J = []; add = lambda z, f, *a: J.append((z, lambda: f(p, *a)))
    for x, z in scatter(okland & (dens > .11), forest, 11):
        k, c = kind(x, z); add(z, i_tree, *P(x, z), k, p.r.choice(C['fall']) if c == 'fall' else C[c], small)
    for x, z, w, h in ((935, 92, 30, 44), (1060, 75, 34, 46), (1185, 90, 36, 54), (1225, 140, 34, 48), (1170, 190, 30, 42), (1285, 175, 34, 50), (1330, 225, 30, 42), (1250, 235, 30, 40), (1365, 275, 26, 34), (925, 190, 24, 34), (1200, 300, 26, 34)):
        add(z, i_mtn, *P(x, z), w, h, C['rock'], C['snowm'])
    for x, z, w, h in ((175, 120, 26, 28), (330, 115, 28, 30), (115, 235, 22, 26), (420, 200, 22, 26), (545, 205, 20, 22)): add(z, i_mtn, *P(x, z), w, h, C['vrock'])
    add(330, i_volcano, *P(290, 330), C['vrock'], C['lava'], 1.15); add(332, i_altar, *P(725, 334), C['wall']); add(170, i_castle, *P(1110, 172), C['wall'], C['iceroof'])
    add(955, i_mtn, *P(474, 958), 50, 74, C['rock']); add(957, i_mtn, *P(412, 962), 54, 84, C['rock']); add(1205, i_castle, *P(447, 1210), C['wall'], C['magic'], 1.05)
    add(905, i_pyr, *P(1242, 895), C['sand'], 1.15); add(740, i_bigtree, *P(255, 750), C['elf'], C['bark']); add(535, i_bone, *P(687, 535), C['wall'])
    for x, z, w, h in ((1172, 372, 27, 40), (1355, 380, 29, 42), (1262, 448, 66, 58), (1128, 492, 34, 44), (1355, 528, 31, 42), (1262, 534, 25, 34)): add(z, i_mesa, *P(x, z), w, h, C['grass'], C['rock'])
    a, b = P(1262, 448); add(449, i_altar, a, b-56*u, C['wall'])
    for L, wl, rf, s in ((HOUSES, 'wall', 'roof', 1.05), (VHOUSE, 'wall', 'vroof', .9), (DHOUSE, 'sand', 'wall', .85), (SHOUSE, 'wall', 'searoof', .95)):
        for x, z in L: add(z, i_house, *P(x, z), C[wl], C[rf], s)
    for x, z in scatter(okland & ell(1240, 870, 165, 125), 42, 5): add(z, i_dune, *P(x, z))
    for x, z in scatter(okland & ell(440, 1120, 130, 130), 24, 6): add(z, i_reed, *P(x, z), C['reed'])
    run(J)
def save(img, k): OUT.mkdir(parents=True, exist_ok=True); Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(OUT/f'시안_{k}.png'); print(k, 'ok')
