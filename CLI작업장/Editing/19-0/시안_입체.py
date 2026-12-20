"""시안 2(알피지 세계지도)·3(타운맵): 높이밭 모형을 비스듬히 내려다봄.  python 시안_입체.py 2|3"""
from 모형 import *
NO = sys.argv[1] if len(sys.argv) > 1 else '2'; F = 1.5; RPG = NO == '2'; HERE = Path(__file__).resolve().parent
P2 = dict(sea=(24,74,104), water=(44,118,146), grass=(106,122,64), dry=(134,116,78), autumn=(158,122,56), snow=(226,234,242), sand=(206,180,128), red=(168,88,50), redtop=(202,148,88), stone=(150,144,132), dark=(104,94,98), lava=(255,128,30), ice=(142,192,222), dirt=(112,84,58), leaf=(72,100,42), leafau=(188,92,34), leafel=(52,104,52), leafsp=(54,84,66), leafpk=(226,150,172), log=(92,68,46), plank=(150,112,70), brick=(142,78,60), roofr=(158,62,42), roofd=(92,92,112), roofb=(70,96,152), roofs=(74,128,114), gold=(236,186,72), copper=(190,110,70), bone=(222,212,184), white=(226,220,208), swamp=(84,98,60), purple=(128,70,150), glow=(255,216,120), black=(26,20,22), fall=(214,236,246), flr=(206,66,52), fly=(236,196,70), flp=(222,124,160), thatch=(184,146,76), adobe=(206,180,140), pyr=(244,200,128), cloud=(240,236,230), rock=(124,114,102), moss=(86,118,54), ash=(102,88,82))
P3 = dict(sea=(86,190,236), water=(92,186,244), grass=(142,214,92), dry=(206,178,118), autumn=(244,196,96), snow=(240,248,255), sand=(250,228,164), red=(226,128,78), redtop=(246,190,112), stone=(186,188,196), dark=(112,98,108), lava=(255,132,44), ice=(162,220,250), dirt=(176,132,92), leaf=(84,180,84), leafau=(244,136,56), leafel=(58,172,100), leafsp=(74,158,130), leafpk=(255,170,198), log=(150,106,72), plank=(214,166,104), brick=(214,108,88), roofr=(238,92,74), roofd=(104,104,130), roofb=(84,126,216), roofs=(80,196,172), gold=(255,208,74), copper=(234,146,92), bone=(252,244,220), white=(252,250,244), swamp=(148,170,96), purple=(176,112,214), glow=(255,232,130), black=(58,48,66), fall=(232,248,255), flr=(246,92,82), fly=(255,220,84), flp=(255,154,192), thatch=(240,200,104), adobe=(250,222,176), pyr=(255,214,122), cloud=(255,255,255), rock=(176,160,148), moss=(112,196,92), ash=(164,136,126))
LUT = np.full((len(NAMES), 3), 128, np.float32)
for k, v in (P2 if RPG else P3).items(): LUT[ID[k]] = v
b = Hf(F); scene(b); h, w = b.TH.shape; Ys, Xs = np.mgrid[0:h, 0:w]
nz = lambda c, s, o=3: np.asarray(Image.fromarray(noise(c, s, o)).resize((w, h), Image.BICUBIC))


def view(Hh):      # 화면 세로 칸마다 보이는 깊이
    t = np.ceil(Ys-Hh*F).astype(np.int32); A = np.full((h, w), -1, np.int32); ok = (t < h) & (Hh > -500); np.maximum.at(A, (np.clip(t[ok], 0, h-1), Xs[ok]), Ys[ok]); return np.maximum.accumulate(A, 0), t


(H0, B0, M0), (H1, B1, M1) = b.L
v0, t0 = view(H0); t1 = np.ceil(Ys-H1*F).astype(np.int32); v0 = np.where(v0 < 0, 0, v0); c = np.flatnonzero(H1 > -500); ya, xa = c//w, c % w; a = np.clip(t1.ravel()[c], 0, h-1); e = np.clip((Ys-B1*F).ravel()[c].astype(np.int32), 0, h-1); n = np.maximum(e-a+1, 0)
k = np.repeat(np.arange(len(c)), n); sy = a[k]+np.arange(len(k))-np.repeat(np.cumsum(n)-n, n); v1 = np.full(h*w, -1, np.int32); np.maximum.at(v1, sy*w+xa[k], ya[k]); v1 = v1.reshape(h, w); q1 = np.where(v1 < 0, 0, v1); f1 = v1 > v0      # 떠 있는 것(잎·지붕·다리)은 윗면~밑면만 칠함
Y = np.where(f1, q1, v0); Hs = np.where(f1, H1[Y, Xs], H0[Y, Xs]); Ms = np.where(f1, M1[Y, Xs], M0[Y, Xs]); T = np.where(f1, t1[Y, Xs], t0[Y, Xs]); dep = Ys-T; YN = np.minimum(Y+1, h-1); gap = np.where(f1, t1[YN, Xs], t0[YN, Xs])-T; wall = (dep > 0) & (gap > 9)
zz = (Y-Ys)/F; c = wall & ~f1 & (zz < b.Us[Y, Xs]); Ms = np.where(c, b.U[Y, Xs], Ms)
# 빛: 왼쪽 위
def lit(Hh):
    G = np.where(Hh < -500, SEA, Hh); g = ndi.gaussian_filter(G, 1.2); gy, gx = np.gradient(g*F); gy *= .5; n = np.sqrt(gx*gx+gy*gy+1); return (gx*.62+gy*.30+.72)/n/.72, G
L0, G0 = lit(H0); L1, G1 = lit(H1); Gm = np.maximum(G0, G1); sh = np.zeros((h, w), np.float32)
for d in range(3, 90, 3):
    a, c = int(d*.95), int(d*.30); s = np.full((h, w), -99, np.float32); s[c:, a:] = Gm[:h-c, :w-a]; sh = np.maximum(sh, np.clip((s-Gm-d*.62)/3, 0, 1))
Lt = np.where(f1, L1[Y, Xs], L0[Y, Xs]); Sh = np.where(f1, sh[Y, Xs]*.3, sh[Y, Xs]); isea = (Ms == ID['sea']) & ~wall
col = LUT[Ms]; n1, n2, n3 = nz(120, 5), nz(22, 6), nz(7, 8, 2)
soft = np.isin(Ms, [ID[q] for q in 'grass dry autumn snow sand swamp moss redtop'.split()]); cliff = wall & soft & (dep > 4)
def blend(c, n, k): col[c] = col[c]*(1-k)+LUT[ID[n]]*k
col[cliff] = LUT[ID['rock']]; c = cliff & (Ms == ID['redtop']); col[c] = LUT[ID['red']]; c = cliff & (Ms == ID['snow']); col[c] = LUT[ID['rock']]*.6+LUT[ID['ice']]*.4; c = cliff & (Ms == ID['sand']); col[c] = LUT[ID['sand']]*.82
dy = np.abs(np.diff(Y, axis=1, prepend=Y[:, :1])); de = np.abs(np.diff(Y, axis=0, prepend=Y[:1])); X1 = np.abs(np.diff(Ms.astype(int), axis=1, prepend=Ms[:, :1])) > 0
streak = np.asarray(Image.fromarray(np.random.default_rng(4).random((h//26+2, w//4+2)).astype(np.float32)).resize((w, h), Image.BICUBIC))

if RPG:
    lum = np.where(wall, np.where(cliff, .66, .86), np.clip(Lt, .30, 1.45)); lum = lum*(1-.46*Sh); lum[cliff] *= (.70+.62*streak[cliff])*np.clip(1.12-dep[cliff]/90, .55, 1.1); k = soft & ~wall; lum[k] *= .80+.22*n1[k]+.30*n2[k]; k = ~soft; lum[k] *= .88+.24*n3[k]
    em = Ms == ID['cloud']; lum[em] = np.maximum(lum[em], .85); em = np.isin(Ms, [ID['lava'], ID['glow']]); lum[em] = 1.15; im = col*lum[..., None]; ao = np.clip((ndi.uniform_filter(Gm, 41)-Gm)/26, 0, .42)[Y, Xs]; im *= (1-ao*(~isea))[..., None]
    warm = np.array((1.10, 1.02, .88)); cool = np.array((.84, .92, 1.12)); q = np.clip((lum-.45)/.8, 0, 1)[..., None]; im *= cool*(1-q)+warm*q
    ds = ndi.distance_transform_edt(isea, sampling=(1, .6)).astype(np.float32); z = np.clip((ds+(n2-.5)*40)/230, 0, 1)[..., None]; wv = nz(60, 15, 4); S = np.array((64,150,158))*(1-z)+np.array((16,54,84))*z; S = S*(.82+.36*wv[..., None]); cr = np.clip(1-np.abs(np.sin((Ys*.9+n2*60+n1*70)/13.0))*9, 0, 1)*np.clip(n2*2.4-1.1, 0, 1); S += cr[..., None]*38
    for r_, a in ((4, .8), (20, .34), (38, .18)): S += (np.clip(1-np.abs(ds-r_-(n2-.5)*14)/(3.0 if r_ < 9 else 2.2), 0, 1)*a)[..., None]*(np.array((232,244,240))-S)
    im = np.where(isea[..., None], S*(1-.30*Sh[..., None]), im)
    # 붓질 느낌(쿠와하라)
    R = 3; best = np.full((h, w), 1e9, np.float32); out = im.astype(np.float32).copy(); g = im.mean(-1).astype(np.float32); u = lambda a: ndi.uniform_filter(a, R+1); m, m2 = u(g), u(g*g); va = m2-m*m; cm = np.stack([u(im[..., i].astype(np.float32)) for i in range(3)], -1)
    for a, c in ((-2, -2), (-2, 2), (2, -2), (2, 2)):
        V = np.roll(va, (a, c), (0, 1)); k = V < best; best[k] = V[k]; out[k] = np.roll(cm, (a, c), (0, 1))[k]
    im = out*.72+im*.28; ed = np.clip(np.maximum(dy, de)-9, 0, 24)/24; ed = np.clip(ndi.gaussian_filter(ed, .8)*1.2, 0, 1)*(~isea); im *= 1-.50*ed[..., None]
    glow = ndi.gaussian_filter((em*1.0).astype(np.float32), 16)[..., None]; im += glow*np.array((255,120,30))*.95
else:
    q = Lt*(1-.42*(Sh > .4)); lum = np.where(q > 1.22, 1.10, np.where(q > .86, 1.0, np.where(q > .55, .84, .70))); lum = np.where(wall, np.where(dep % 22 < 3, .74, .80), lum); lum[cliff & (dep < 7)] = .62; em = np.isin(Ms, [ID['lava'], ID['glow'], ID['cloud'], ID['fall']]); lum[em] = 1.0; im = col*lum[..., None]
    k = soft & ~wall & (((Xs+Ys) % 46 < 3) & ((Xs-Ys) % 46 < 12)); im[k] *= .93
    ds = ndi.distance_transform_edt(isea, sampling=(1, .75)); S = np.zeros((h, w, 3), np.float32)+(78,178,232)
    for r_, c_ in ((150, (96,194,240)), (84, (120,210,246)), (36, (160,228,250)), (9, (255,255,255))): S[ds < r_+(n2-.5)*(0 if r_ < 10 else 16)] = c_
    k = (ds > 160) & (((Xs//2+Ys) % 60 < 2) | ((Xs//2-Ys) % 60 < 2)); S[k] = (92,188,236); k = (Sh > .4) & (ds > 9); S[k] *= .86; im = np.where(isea[..., None], S, im)
    e = (np.maximum(dy, de*.9) > 11) | (X1 & ~soft & ~isea); e &= ~isea | (np.maximum(dy, de) > 11); e = ndi.binary_dilation(e, iterations=1); im[e] = im[e]*.28+np.array((52,44,72))*.72
c = ((Xs/F-1350)/36)**2+((Ys/F-614)/15)**2; im = im*np.clip(.16+.84*np.clip((c-.45)/.55, 0, 1), .16, 1)[..., None]      # 깊은 구멍
im = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).convert('RGB')
U = lambda Q: [(a*F, c*F) for a, c in Q]


def meteors(im, k=1.0):
    lay = Image.new('RGBA', im.size, 0); d = ImageDraw.Draw(lay)
    for hx, hy, tx, ty, q in ((1196,318,1362,112,11), (1062,292,1164,166,7), (1292,296,1384,184,6), (968,310,1036,228,4.8), (1012,230,1070,160,4.2)):
        l = math.dist((hx, hy), (tx, ty)); ux, uy = (tx-hx)/l, (ty-hy)/l; q *= k
        for g, c, e in (((1.5, (236,74,40,120), 1), (1.15, (255,140,44,220), .9), (.75, (255,214,96,245), .7), (.4, (255,252,224,255), .5)) if RPG else ((1.5, (58,44,76,255), 1.03), (1.15, (255,120,56,255), .95), (.75, (255,206,76,255), .72), (.36, (255,250,214,255), .45))):
            d.polygon(U([(hx-uy*q*g, hy+ux*q*g)]+[(hx-ux*q*g*math.cos(t)-uy*q*g*math.cos(t+1.5708)*-1, hy-uy*q*g*math.cos(t)+ux*q*g*math.cos(t+1.5708)*-1) for t in [1.5708-i*.2618 for i in range(0)]]+[(hx-ux*q*g*.9, hy-uy*q*g*.9), (hx+uy*q*g, hy-ux*q*g), (hx+ux*l*e, hy+uy*l*e)]), fill=c); d.ellipse(U([(hx-q*g, hy-q*g), (hx+q*g, hy+q*g)]), fill=c)
        if not RPG: d.ellipse(U([(hx-q*.5, hy-q*.5), (hx+q*.5, hy+q*.5)]), fill=(255,255,255,255))
    if RPG:
        a = np.asarray(lay, np.float32); g = np.stack([ndi.gaussian_filter(a[..., i]*a[..., 3]/255, 15) for i in range(3)], -1); im = Image.fromarray(np.clip(np.asarray(im, np.float32)+g*1.5, 0, 255).astype(np.uint8)); lay = lay.filter(ImageFilter.GaussianBlur(1.1))
    im.paste(lay, (0, 0), lay); return im


from PIL import ImageFilter
im = meteors(im); BIG = [k for k, v in LAB.items() if v[1] >= 25]; TOWN = ['화끈불끈마을', '잎새가 속삭이는 곳', '새벽녘마을', '매마린마을', '그믐달마을']; ISL = ['녹슨파도섬', '물방울개울가', '베른협곡', '꽃바람섬']; FALL = ['유성의 폭포', '깊은숨폭포']
def ctext(d, x, y, t, f, fill, **k): x0, y0, x1, y1 = d.textbbox((0, 0), t, font=f, stroke_width=k.get('stroke_width', 0)); d.text((x-(x0+x1)/2, y-(y0+y1)/2), t, font=f, fill=fill, **k); return x1-x0, y1-y0


if RPG:
    a = np.asarray(im, np.float32); ex = np.minimum(np.minimum(Xs, w-Xs)/1.5, np.minimum(Ys, h-Ys)); fo = np.clip((205+(nz(260, 31, 5)-.5)*420-ex)/170, 0, 1)*(nz(200, 41, 5)*.9+.45); fo = np.clip(ndi.gaussian_filter(fo, 8), 0, .93)[..., None]; fc = np.array((206,204,196))*(.72+.46*nz(120, 33, 5)[..., None]); a = a*(1-fo)+fc*fo
    vg = 1-.42*np.clip(np.hypot((Xs-w/2)/(w*.60), (Ys-h/2)/(h*.62))-.62, 0, 1)**1.3; a = (a*vg[..., None]/255).clip(0, 1); a = (a*a*(3-2*a)*.38+a*.62)*255; im = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    FB = 'C:/Windows/Fonts/HANBatangB.ttf'; d = ImageDraw.Draw(im, 'RGBA'); GO, GL, DK = (214,170,92), (255,232,172), (34,24,20)
    def gtext(x, y, t, z, sp=0, st=3):      # 금빛 글자
        f = ImageFont.truetype(FB, z); W_ = sum(f.getlength(c)+sp for c in t)-sp; L = Image.new('L', (int(W_)+60, z*2), 0); S = Image.new('L', L.size, 0); u = 30
        for c in t: ImageDraw.Draw(L).text((u, z*.4), c, font=f, fill=255, stroke_width=1 if z > 60 else 0); ImageDraw.Draw(S).text((u, z*.4), c, font=f, fill=255, stroke_width=st+1); u += f.getlength(c)+sp
        bb = L.getbbox(); X, Y_ = int(x-(bb[0]+bb[2])/2), int(y-(bb[1]+bb[3])/2); im.paste(DK, (X, Y_+3), S.filter(ImageFilter.GaussianBlur(2))); im.paste(DK, (X, Y_), S); g = np.linspace(0, 1, L.height); g = np.clip((g*L.height-bb[1])/(bb[3]-bb[1]), 0, 1)[:, None]; G = np.array((255,244,206))*(1-g)+np.array((226,168,82))*g; im.paste(Image.fromarray(np.repeat(G[:, None], L.width, 1).astype(np.uint8)), (X, Y_), L); return bb[2]-bb[0]
    def dia(x, y, r, c=GO): d.polygon([(x, y-r), (x+r, y), (x, y+r), (x-r, y)], fill=c+(255,), outline=DK+(255,))
    for t, ((x, y), z) in LAB.items():
        X, Y_ = x*F, y*F; f = ImageFont.truetype(FB, 43 if t in BIG else 31)
        if t in BIG:
            r = f.getlength(t)/2+46; e = 34; R_ = [(X-r, Y_-e), (X+r, Y_-e), (X+r+26, Y_), (X+r, Y_+e), (X-r, Y_+e), (X-r-26, Y_)]; sdw = Image.new('L', im.size, 0); ImageDraw.Draw(sdw).polygon([(a+3, c+8) for a, c in R_], fill=150); im.paste((10, 8, 8), (0, 0), sdw.filter(ImageFilter.GaussianBlur(7))); d = ImageDraw.Draw(im, 'RGBA')
            d.polygon(R_, fill=(40,27,24,226)); d.line(R_+[R_[0]], fill=GO+(255,), width=4); r2 = [(X-r+5, Y_-e+7), (X+r-5, Y_-e+7), (X+r+15, Y_), (X+r-5, Y_+e-7), (X-r+5, Y_+e-7), (X-r-15, Y_)]; d.line(r2+[r2[0]], fill=(150,108,58,255), width=1); dia(X-r-2, Y_, 8); dia(X+r+2, Y_, 8); gtext(X, Y_, t, 43, 2)
        else:
            r = f.getlength(t)/2; gtext(X, Y_, t, 31, 1, 4); d = ImageDraw.Draw(im, 'RGBA')
            for s in (-1, 1): d.line([(X+s*(r+16), Y_), (X+s*(r+44), Y_)], fill=GO+(230,), width=2); dia(X+s*(r+14), Y_, 6)
    X, Y_ = 1905*F, 1150*F; gtext(X, Y_, '우르시온', 138, 26, 6); d = ImageDraw.Draw(im, 'RGBA')
    for s in (-1, 1):
        for o, k in ((-112, 1), (112, 1)): d.line([(X+s*26, Y_+o), (X+s*330, Y_+o)], fill=GO+(255,), width=3); d.line([(X+s*60, Y_+o+9), (X+s*270, Y_+o+9)], fill=GO+(170,), width=1); dia(X+s*338, Y_+o, 8)
    for o in (-112, 112): dia(X, Y_+o, 15); dia(X, Y_+o, 7, DK)
    # 나침반
    X, Y_ = 300*F, 1120*F; d.ellipse([X-92, Y_-92, X+92, Y_+92], outline=GO+(255,), width=5, fill=(36,26,24,120)); d.ellipse([X-74, Y_-74, X+74, Y_+74], outline=GO+(200,), width=2)
    for i in range(16):
        t = i*math.pi/8; r = 132 if i % 4 == 0 else 78 if i % 2 == 0 else 0
        if r: q = (X+r*math.sin(t), Y_-r*math.cos(t)); n = (math.cos(t)*15, math.sin(t)*15); d.polygon([q, (X+n[0], Y_+n[1]), (X, Y_)], fill=(150,104,52,255)); d.polygon([q, (X-n[0], Y_-n[1]), (X, Y_)], fill=GL+(255,))
    dia(X, Y_, 12); gtext(X, Y_-158, 'N', 40)
    # 금테
    d = ImageDraw.Draw(im, 'RGBA')
    for q, e, c in ((0, 34, (38,25,22)), (34, 40, (120,80,40)), (40, 46, GO), (46, 49, GL), (49, 53, (46,30,24))):
        for B in ([q, q, w-q, e], [q, h-e, w-q, h-q], [q, q, e, h-q], [w-e, q, w-q, h-q]): d.rectangle(B, fill=c+(255,))
    d.rectangle([66, 66, w-66, h-66], outline=GO+(190,), width=2)
    for cx, sx in ((0, 1), (w, -1)):
        for cy, sy in ((0, 1), (h, -1)):
            p = lambda a, c: (cx+sx*a, cy+sy*c); d.polygon([p(0,0), p(190,0), p(150,44), p(96,60), p(60,96), p(44,150), p(0,190)], fill=(44,29,24,255)); d.line([p(150,47), p(96,62), p(62,96), p(47,150)], fill=GO+(255,), width=6, joint='curve'); d.line([p(130,40), p(84,52), p(52,84), p(40,130)], fill=GL+(255,), width=2); X, Y_ = p(40, 40); dia(X, Y_, 24); dia(X, Y_, 13, (150,40,36))
    for cx, cy in ((w/2, 42), (w/2, h-42), (42, h/2), (w-42, h/2)): dia(cx, cy, 24); dia(cx, cy, 13, (40,92,120))
    im.save(M.OUT/'시안2_알피지.png')
else:
    JU = str(HERE/'글꼴_주아/Jua-Regular.ttf'); jf = lambda z: ImageFont.truetype(JU, z); d = ImageDraw.Draw(im, 'RGBA'); IN, WH, YL = (52,48,84), (255,255,255), (255,206,64)
    clean = im.copy()
    def card(B, r, fill, ol=IN, wd=5, sdw=8): d.rounded_rectangle([B[0], B[1]+sdw, B[2], B[3]+sdw], r, fill=(30,26,60,90)); d.rounded_rectangle(B, r, fill=fill, outline=ol, width=wd)
    def paw(x, y, s, c): d.ellipse([x-s*.52, y-s*.05, x+s*.52, y+s*.72], fill=c); [d.ellipse([x+a*s-s*.2, y+e*s-s*.25, x+a*s+s*.2, y+e*s+s*.25], fill=c) for a, e in ((-.62,-.12), (-.24,-.52), (.24,-.52), (.62,-.12))]
    def icon(k, x, y, s=1.0):
        s *= 24
        if k == 'town': d.rounded_rectangle([x-s, y-s+4, x+s, y+s+4], 9, fill=(30,26,60,100)); d.rounded_rectangle([x-s, y-s, x+s, y+s], 9, fill=(255,108,84), outline=WH, width=4); d.rounded_rectangle([x-s-3, y-s-3, x+s+3, y+s+3], 11, outline=IN, width=3); d.polygon([(x-s*.6, y), (x, y-s*.58), (x+s*.6, y)], fill=WH); d.rectangle([x-s*.4, y, x+s*.4, y+s*.5], fill=WH)
        if k == 'isle': d.ellipse([x-s, y-s, x+s, y+s], fill=(60,190,170), outline=WH, width=4); d.ellipse([x-s-3, y-s-3, x+s+3, y+s+3], outline=IN, width=3); d.pieslice([x-s*.62, y-s*.25, x+s*.62, y+s*.85], 180, 360, fill=WH); d.polygon([(x-2, y-s*.2), (x+3, y-s*.7), (x+s*.5, y-s*.42)], fill=WH)
        if k == 'fall': d.ellipse([x-s*.85, y-s*.85, x+s*.85, y+s*.85], fill=(76,146,240), outline=WH, width=4); d.ellipse([x-s*.85-3, y-s*.85-3, x+s*.85+3, y+s*.85+3], outline=IN, width=3); d.polygon([(x, y-s*.55), (x+s*.36, y+s*.12), (x-s*.36, y+s*.12)], fill=WH); d.ellipse([x-s*.38, y-s*.22, x+s*.38, y+s*.5], fill=WH)
        if k == 'fast': d.polygon([(x, y-s*1.2), (x+s*1.1, y), (x, y+s*1.2), (x-s*1.1, y)], fill=(66,86,200), outline=WH, width=4); d.polygon([(x, y-s*1.38), (x+s*1.28, y), (x, y+s*1.38), (x-s*1.28, y)], outline=IN, width=3); paw(x, y-1, s*.6, WH)
        if k == 'base': d.rounded_rectangle([x-s, y-s*.8, x+s, y+s*.8], 14, fill=(250,160,60), outline=WH, width=4); d.rounded_rectangle([x-s-3, y-s*.8-3, x+s+3, y+s*.8+3], 16, outline=IN, width=3); d.rectangle([x-s*.5, y+s*.1, x+s*.5, y+s*.36], fill=WH); d.rectangle([x-s*.16, y-s*.5, x+s*.16, y+s*.1], fill=WH)
    COL = {'화끈불끈산': (232,92,62), '황혼의 숲': (226,128,40), '겨울잠 설원': (74,146,220), '꾸벅나른숲': (44,150,86), '산들바람언덕': (102,174,48), '텁터비사막': (214,140,44), '바람이 시작하는 곳': (58,172,168), '쌍둥이 산': (128,112,168)}
    for t, ((x, y), z) in LAB.items():
        X, Y_ = x*F, y*F
        if t in BIG: f = jf(44); r = f.getlength(t)/2+30; card([X-r, Y_-32, X+r, Y_+32], 32, COL[t], WH, 5, 7); d.rounded_rectangle([X-r-4, Y_-36, X+r+4, Y_+36], 36, outline=IN, width=4); ctext(d, X, Y_, t, f, WH, stroke_width=3, stroke_fill=tuple(int(v*.55) for v in COL[t]))
        else: f = jf(32); r = (f.getlength(t)+52)/2+14; card([X-r, Y_-25, X+r, Y_+25], 25, (255,255,255,240), IN, 4, 6); ctext(d, X+22, Y_, t, f, IN); icon('town' if t in TOWN else 'isle' if t in ISL else 'fall', X-r+16, Y_, 1.05)
    FT = ((806,412), (1106,448), (1840,262), (536,812), (1294,742), (1868,440), (1790,816), (724,1088)); [icon('fast', x*F, y*F, 1.0) for x, y in FT]; icon('base', 1322*F, 1124*F, 1.0)
    # 커서 (고른 곳: 산들바람언덕)
    X0, Y0, X1, Y1 = 1112*F, 712*F, 1428*F, 862*F
    for wd, c in ((15, IN), (8, YL)):
        for a, e, u, v in ((X0, Y0, 1, 1), (X1, Y0, -1, 1), (X0, Y1, 1, -1), (X1, Y1, -1, -1)): d.line([(a+u*52, e), (a, e), (a, e+v*52)], fill=c, width=wd, joint='curve')
    # 머리띠
    d.polygon([(0, 0), (900, 0), (820, 118), (0, 118)], fill=(30,26,60,90)); d.polygon([(0, 0), (884, 0), (804, 108), (0, 108)], fill=(58,66,150)); d.polygon([(884, 0), (916, 0), (836, 108), (804, 108)], fill=YL); paw(78, 50, 36, WH); ctext(d, 466, 52, '우르시온 타운맵', jf(74), WH, stroke_width=5, stroke_fill=IN)
    # 오른쪽 카드
    B = [3168, 150, 3588, 1010]; card(B, 34, (255,252,240), IN, 6, 10); d.rounded_rectangle([3168, 150, 3588, 246], 34, fill=COL['산들바람언덕'], outline=IN, width=6); d.rectangle([3174, 214, 3582, 246], fill=COL['산들바람언덕']); d.line([(3171, 246), (3585, 246)], fill=IN, width=5); ctext(d, 3378, 198, '산들바람언덕', jf(52), WH, stroke_width=4, stroke_fill=(48,92,28))
    th = clean.crop((int(1110*F), int(630*F), int(1430*F), int(816*F))).resize((372, 216), Image.LANCZOS); mk = Image.new('L', th.size, 0); ImageDraw.Draw(mk).rounded_rectangle([0, 0, 371, 215], 20, fill=255); im.paste(th, (3192, 270), mk); d.rounded_rectangle([3192, 270, 3564, 486], 20, outline=IN, width=5)
    icon('town', 3224, 540, .95); d.text((3262, 520), '새벽녘마을', font=jf(38), fill=IN); icon('fast', 3224, 606, .85); d.text((3262, 586), '빠른 이동 1곳', font=jf(38), fill=IN); d.line([(3194, 654), (3562, 654)], fill=(200,196,214), width=4); d.text((3196, 672), '둘러볼 지역', font=jf(34), fill=(128,120,156))
    for i, t in enumerate([q for q in BIG if q != '산들바람언덕'][:7]): y = 724+i*39; d.ellipse([3200, y+6, 3224, y+30], fill=COL[t], outline=IN, width=3); d.text((3238, y), t, font=jf(32), fill=IN)
    # 왼쪽 범례
    B = [40, 1420, 452, 1930]; card(B, 34, (255,252,240), IN, 6, 10); d.rounded_rectangle([40, 1420, 452, 1502], 34, fill=(58,66,150), outline=IN, width=6); d.rectangle([46, 1474, 446, 1502], fill=(58,66,150)); ctext(d, 246, 1462, '지도 표시', jf(44), WH)
    for i, (k, t) in enumerate((('town', '마을 5'), ('isle', '섬 4'), ('fall', '폭포 2'), ('base', '해양기지 1'), ('fast', '빠른 이동 8'))): y = 1556+i*76; icon(k, 100, y, 1.05); d.text((148, y-24), t, font=jf(42), fill=IN)
    # 이름판과 나침반
    X, Y_ = 1912*F, 1150*F; ctext(d, X+4, Y_+10, '우르시온', jf(180), (30,26,60,110), stroke_width=14, stroke_fill=(30,26,60,110)); ctext(d, X, Y_, '우르시온', jf(180), IN, stroke_width=20, stroke_fill=IN); ctext(d, X, Y_, '우르시온', jf(180), YL, stroke_width=9, stroke_fill=WH); ctext(d, X, Y_, '우르시온', jf(180), (255,178,48))
    X, Y_ = 3466, 1920; d.ellipse([X-62, Y_-62, X+62, Y_+62], fill=(255,252,240), outline=IN, width=6); d.polygon([(X, Y_-48), (X+16, Y_), (X-16, Y_)], fill=(246,92,82)); d.polygon([(X, Y_+48), (X+16, Y_), (X-16, Y_)], fill=(150,150,180)); ctext(d, X, Y_-88, 'N', jf(44), WH, stroke_width=5, stroke_fill=IN)
    im.save(M.OUT/'시안3_타운맵.png')
print('시안', NO, im.size)
