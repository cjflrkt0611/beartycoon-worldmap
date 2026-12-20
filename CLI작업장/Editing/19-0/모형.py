"""19-0 세 시안이 함께 쓰는 입체 모형. 좌표 = 지도 그림 단위(2400×1350), 세로(y)는 깊이를 절반으로 눌러 그린 값.
Hf = 높이밭(시안 2·3), Vox = 블록(시안 1). 자리와 생김새는 서브지도.py(실제 월드맵과 대조한 판)를 따름."""
import sys, math; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from 먹붓 import *
from scipy import ndimage as ndi
import 서브지도 as M
LAB = dict(M.LAB); LAB['텁터비사막'] = ((1822, 886), 25); LAB['매마린마을'] = ((1966, 840), 19); LAB['새벽녘마을'] = ((1388, 678), 22); LAB['황혼의 숲'] = ((1165, 486), 27); SEA = -30
NAMES = 'none sea water grass dry autumn snow sand red redtop stone dark lava ice dirt leaf leafau leafel leafsp leafpk log plank brick roofr roofd roofb roofs gold copper bone white swamp mud purple glow black fall flr fly flp thatch adobe pyr cloud rock moss ash green'.split(); ID = {n: i for i, n in enumerate(NAMES)}
RIV = [(1520,432),(1548,468),(1566,510),(1560,560),(1596,620),(1582,682),(1604,745),(1578,800),(1604,858),(1616,906),(1618,960)]
PL = dict(c=(1868,492,88,86), NW=(1768,442,37,74), NE=(1970,446,38,76), W=(1722,524,50,78), SE=(1970,550,48,78), S=(1868,582,44,76))
MT = ((470,205,590,150,4,38,46,0), (430,258,505,236,3,36,44,0), (700,158,860,205,5,38,46,0), (762,212,905,262,5,38,46,0), (790,262,900,318,3,34,40,0), (395,300,470,285,2,34,40,0), (385,430,420,450,2,28,32,0), (1470,165,1590,112,4,40,52,1), (1640,110,1850,150,6,42,62,1), (1830,190,1990,262,5,42,60,1), (1790,220,1900,268,3,38,48,1), (1860,300,2060,338,5,36,46,1), (1395,195,1400,255,1,30,36,1), (1960,372,2072,392,3,30,36,1), (1830,330,1900,372,2,30,36,1), (930,326,934,400,3,24,30,0), (1400,500,1450,560,2,26,30,0), (900,500,1000,520,3,28,34,0), (1400,820,1470,832,2,24,28,0))


def terrain(F):
    """땅 높이와 재질 (F = 그림 단위당 화소)"""
    w, h = int(W*F), int(H*F); Y, X = np.mgrid[0:h, 0:w].astype(np.float32)/F; r = np.random.default_rng(19)
    def ras(P, wd=0):
        m = Image.new('L', (w, h), 0); d = ImageDraw.Draw(m); Q = [(a*F, b*F) for a, b in P]
        if wd: d.line(Q, fill=255, width=max(1, int(wd*F)), joint='curve')
        else: d.polygon(Q, fill=255)
        return np.asarray(m) > 0
    nz = lambda c, s, o=4: np.asarray(Image.fromarray(noise(c, s, o)).resize((w, h), Image.BILINEAR))
    n1, n2, n3 = nz(150, 3), nz(46, 13), nz(16, 23, 3); wx, wy = (n1-.5)*70+(n2-.5)*34, (nz(150, 9)-.5)*50+(nz(46, 14)-.5)*24
    main = ras(M.rough(M.COAST, 6.5, 4, 11)); isl = [ras(M.rough([(x+a*math.cos(t)*(1+.13*math.sin(3*t+i)), z+b*math.sin(t)*(1+.12*math.cos(2*t+i*2))) for t in [2*math.pi*k/14 for k in range(14)]], 1.6, 20+i, 6)) for i, (x, z, a, b) in enumerate(M.ISLE)]
    isle = np.any(isl, 0); land = main | isle; din = ndi.distance_transform_edt(land).astype(np.float32)/F
    Hh = np.where(land, (n2-.5)*13*np.clip(din/34, 0, 1)*main, SEA).astype(np.float32); m = np.where(land, ID['grass'], ID['sea']).astype(np.uint8)
    E = lambda x, y, a, b, k=1: ((X+wx*k-x)/a)**2+((Y+wy*k-y)/b)**2
    def put(c, n): m[c & land] = ID[n]
    put(E(620, 310, 262, 168) < 1, 'dry'); put(E(1165, 402, 268, 132) < 1, 'autumn'); put(E(1715, 232, 342, 176) < 1, 'snow'); put(E(800, 1085, 205, 130) < 1, 'swamp'); put(E(1850, 850, 250, 118, .7) < 1, 'redtop'); put(E(590, 700, 205, 175) < 1, 'moss')
    put((din < 7+10*(n2-.3)) & (Y < 560) & main & (m != ID['snow']), 'sand')
    def mount(x, y, a, hh, p=1.15, mt=None, cap=None, sq=.5, s=1):
        d = np.hypot((X-x)/a, (Y-y)/(a*sq)); an = np.arctan2((Y-y)*2, X-x); rg = 1+.16*np.sin(an*5+s)+.10*np.sin(an*11+s*2)+(n3-.5)*.5; v = hh*np.clip(1-d*rg**.6, 0, None)**p; up = (v > .5) & (v > Hh) & land; Hh[up] = v[up]
        if mt: m[up & (v > hh*.10)] = ID[mt]
        if cap: m[up & (v > hh*(.42+.5*(n3-.5)))] = ID[cap]
    k = 0
    for x0, y0, x1, y1, n, a, hh, o in MT:
        for i in range(n): t = i/max(1, n-1); k += 1; mount(x0+(x1-x0)*t+r.uniform(-6, 6), y0+(y1-y0)*t+r.uniform(-5, 5)+4, a*1.5*r.uniform(.9, 1.15), hh*1.35*r.uniform(.85, 1.15), 1.1, 'rock', 'snow' if o else ('ash' if x0 < 910 and y0 < 460 else None), s=k)
    # 화산
    mount(615, 392, 186, 228, 1.18, 'ash', 'dark', .33, 3); d = np.hypot((X-615)/34, (Y-392)/12); c = d < 1; Hh[c] = np.minimum(Hh[c], 150-20*(1-d[c])); m[d < .86] = ID['lava']; Hh[d < .86] = 138
    for P, wd in (([(612,418),(606,432),(618,446),(606,462),(600,476),(590,490)], 7), ([(618,446),(634,458),(640,470),(656,486)], 5), ([(606,462),(584,474),(566,488)], 4.5)):
        Q = smooth([(a, 392+(b-404)*.60) for a, b in P], 6); c = ras(Q, wd) & (d > .9) & (Hh > 2); m[c] = ID['lava']; Hh[c] -= 3
    # 쌍둥이 산
    mount(780, 922, 74, 128, 1.05, 'rock', 'snow', .5, 5); mount(868, 924, 82, 150, 1.05, 'rock', 'snow', .5, 8)
    # 고원
    def mes(x, ty, rx, hh, mt, top, s, ry=.36):
        y = ty+hh; an = np.arctan2((Y-y)/ry, X-x); q = np.hypot((X-x)/rx, (Y-y)/(rx*ry))/(1+.06*np.sin(3*an+s)+.05*np.sin(7*an+2*s)+(n3-.5)*.16); c = q < 1; Hh[c] = hh+(n2[c]-.5)*4; m[c] = ID[top]; sk = (q >= 1) & (q < 1.12) & land; Hh[sk] = np.maximum(Hh[sk], hh*.30*(1.12-q[sk])/.12); m[sk] = ID[mt]
    for i, (x, ty, rx, hh) in enumerate(PL.values()): mes(x, ty, rx, hh, 'rock', 'grass', i, .34)
    mes(1270, 752, 146, 38, 'rock', 'grass', 9, .34)
    for a, b, rx, hh in ((-46,-8,28,28), (44,-10,30,32), (-32,20,29,24), (36,20,32,25)): mes(1212+a, 1166+b-hh, rx, hh, 'red', 'grass', a, .34)
    # 고리 벽: 엘프 협곡, 사막 외벽
    def ring(cx, cy, RX, RY, th, hh, gap, mt, top, flo, s):
        an = np.arctan2((Y-cy)/RY, (X-cx)/RX) % 6.2832; j = 1+.035*np.sin(4*an+s)+.03*np.sin(9*an)+(n3-.5)*.05; q = np.hypot((X-cx)/RX, (Y-cy)/RY)/j; ins = q < 1-th/RX; c = (q < 1) & ~ins; gp = (an > gap[0]) & (an < gap[1])
        Hh[ins] = (n2[ins]-.5)*5; w0 = c & ~gp; Hh[w0] = hh+(n3[w0]-.5)*5; m[w0] = ID[top]; e = (q >= 1) & (q < 1.07) & ~gp & land; Hh[e] = np.maximum(Hh[e], hh*.3*(1.07-q[e])/.07); m[e] = ID[mt]
        if flo: m[ins | (c & gp)] = ID[flo]; Hh[c & gp] = 0
    ring(600, 764, 152, 68, 24, 38, (2.86, 3.42), 'rock', 'moss', None, 1); ring(1846, 842, 198, 92, 25, 36, (3.66, 4.08), 'red', 'redtop', 'sand', .6)
    c = np.hypot((X-2006)/26, (Y-846)/11) < 1; Hh[c] = 38; m[c] = ID['redtop']; c = np.hypot((X-2008)/13, (Y-846)/5) < 1; Hh[c] = 12; m[c] = ID['red']
    # 설원 단, 언 협곡, 구멍
    c = np.hypot((X-1708)/112, (Y-284)/26) < 1+(n2-.5)*.3; Hh[c] = 9; m[c] = ID['snow']; V2 = smooth([(1530,196),(1512,232),(1530,268),(1514,302),(1522,334)], 8); c = ras(V2, 34); Hh[c] = -5; m[c] = ID['rock']; c = ras(V2, 19); Hh[c] = -17; m[c] = ID['ice']
    d = np.hypot((X-1350)/38, (Y-614)/17); c = d < 1; Hh[c] = -55; m[c] = ID['dark']; c = (d >= 1) & (d < 1.22); Hh[c] = 6; m[c] = ID['rock']
    Hh[main] *= np.clip((np.hypot((X-1140)/95, (Y-618)/112)-.75)/.5, 0, 1)[main]      # 거인 뼈 자리는 고르게
    # 물
    def wat(P, n='water', dp=-5): c = ras(P) & land; Hh[c] = dp; m[c] = ID[n]
    blob = lambda x, y, a, b, s=0: [(x+a*math.cos(t)*(1+.14*math.sin(3*t+x+s)), y+b*math.sin(t)*(1+.12*math.cos(2*t+y))) for t in [.1571*i for i in range(40)]]
    c = ras(smooth(RIV, 9), 19) & main & (din > 1); Hh[c] = -6; m[c] = ID['water']; wat(smooth([(1472,424),(1490,402),(1516,408),(1544,398),(1570,414),(1560,436),(1532,438),(1520,446),(1492,444)], 6, True), dp=-6)
    for q in ((1165,404,64,20), (1004,434,27,8), (830,338,24,9), (866,328,22,8), (856,352,28,9), (747,806,44,9), (1940,812,20,6), (790,1140,112,27), (914,1056,54,14), (682,1050,42,9), (716,1006,26,8), (846,1006,30,8), (960,1014,20,7), (690,1104,18,6), (870,1152,18,6), (764,1020,22,7), (1411,988,15,4), (1444,994,21,5.5), (1412,1004,22,6), (1688,640,34,7), (948,937,12,3.6)): wat(blob(*q))
    c = np.hypot((X-1694)/9, (Y-602)/3) < 1; Hh[c] = 76; m[c] = ID['water']; P = smooth([(1416,944),(1421,963),(1393,967),(1389,973),(1410,977),(1444,977),(1460,972),(1452,966),(1429,963),(1433,944)], 4, True); wat([(1424+(a-1424)*1.28, 970+(b-970)*1.4) for a, b in P], 'sand', 0); wat(P, dp=-8)
    c = np.hypot((X-790)/60, (Y-1146)/15) < 1; Hh[c] = 12; m[c] = ID['swamp']; c = ras([(1210,1130),(1204,1150),(1216,1168),(1210,1190)], 8) & isl[2]; Hh[c] = -4; m[c] = ID['water']
    for k, n in enumerate(('flp', 'fly', 'purple', 'flr')): c = np.hypot((X-(1400+(k % 2)*52))/23, (Y-(1154+(k//2)*21))/8) < 1; m[c & ((n3 > .5) | (nz(5, 40+k, 2) > .5))] = ID[n]
    return Hh, m, land, main


class Base:
    def gh(s, x, y): return float(s.TH[min(s.TH.shape[0]-1, int(y*s.F)), min(s.TH.shape[1]-1, int(x*s.F))])
    def box(s, x, y, a, b, h0, h1, n, g=None, fl=False): s.f(x, y, a, b, lambda X, Y: np.zeros_like(X)+h1, h0, n, g, fl)
    def cyl(s, x, y, r, h0, h1, n, g=None, fl=False, q=.5): s.f(x, y, r, r*q, lambda X, Y: np.where(((X-x)/r)**2+((Y-y)/(r*q))**2 <= 1.08, h1, -1e4), h0, n, g, fl)
    def cone(s, x, y, r, h0, h1, n, g=None, fl=False): s.f(x, y, r, r*.5, lambda X, Y: np.where(np.hypot((X-x)/r, (Y-y)/(r*.5)) <= 1.05, h0+(h1-h0)*np.clip(1-np.hypot((X-x)/r, (Y-y)/(r*.5)), .02, 1), -1e4), h0, n, g, fl)
    def ball(s, x, y, r, hc, n, g=None, fl=True, sz=1): s.f(x, y, r, r*.5, lambda X, Y: (lambda q: np.where(q <= 1, hc+r*sz*np.sqrt(np.clip(1-q, 0, 1)), -1e4))(((X-x)/r)**2+((Y-y)/(r*.5))**2), hc-r*sz*.75, n, g, fl)
    def gable(s, x, y, a, b, h0, h1, n, g=None, fl=False): s.f(x, y, a, b, lambda X, Y: h0+(h1-h0)*np.clip(1-np.abs(Y-y)/b, .05, 1), h0, n, g, fl)
    def pyr(s, x, y, a, h0, h1, n, g=None, b=None): b = b or a*.5; s.f(x, y, a, b, lambda X, Y: h0+(h1-h0)*np.clip(1-np.maximum(np.abs(X-x)/a, np.abs(Y-y)/b), .02, 1), h0, n, g, False)
    def line(s, P, w, h0, h1, n, g=None, fl=False):
        for (a, b), (c, d) in zip(P, P[1:]):
            k = max(1, int(math.dist((a, b*2), (c, d*2))/(w*.8)))
            for i in range(k+1): s.cyl(a+(c-a)*i/k, b+(d-b)*i/k, w, h0, h1, n, g, fl)


class Hf(Base):
    def __init__(s, F=1.5):
        s.F = F; s.TH, s.TM, s.land, s.main = terrain(F); z = s.TH.shape; s.L = [(s.TH.copy(), np.full(z, -1e3, np.float32), s.TM.copy()), (np.full(z, -1e4, np.float32), np.full(z, -1e4, np.float32), np.zeros(z, np.uint8))]; s.U = s.TM.copy(); s.Us = np.full(z, -1e3, np.float32); s.last = 0      # U·Us = 얹은 지붕 밑의 벽 재질과 그 높이
    def gable(s, x, y, a, b, h0, h1, n, g=None, fl=False): Base.gable(s, x, y, a*.93, b*.80, h0, h1, n, g, fl)
    def ball(s, x, y, r, hc, n, g=None, fl=True, sz=1): q = lambda X, Y: np.sqrt(np.clip(1-((X-x)/r)**2-((Y-y)/(r*.5))**2, 0, 1)); s.f(x, y, r, r*.5, lambda X, Y: np.where(q(X, Y) > 0, hc+r*sz*q(X, Y), -1e4), (lambda X, Y: hc-r*sz*.75*q(X, Y)) if fl else 0, n, g, fl)
    def f(s, x, y, a, b, fn, h0, n, g, fl):
        F = s.F; g = s.gh(x, y) if g is None else g; x0, x1, y0, y1 = int(max(0, (x-a)*F)), int((x+a)*F+1), int(max(0, (y-b)*F)), int((y+b)*F+1); Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float32)/F; v = fn(X, Y)+g; Hh, B, Mt = s.L[1 if fl else 0]; S = np.s_[y0:y1, x0:x1]; up = not callable(h0) and h0 > 0; h0 = h0(X, Y) if callable(h0) else h0
        if Hh[S].shape != v.shape: return
        c = (v > Hh[S]) & (v > -500); nb = np.where(Hh[S] < -500, g+h0, np.minimum(B[S], g+h0))
        if not fl:
            if up: pv = np.where(Hh[S] > g+1, Mt[S], s.last); s.U[S][c] = pv[c]; s.Us[S][c] = g+h0
            else: s.last = ID[n]; s.Us[S][c] = -1e3
        Hh[S][c] = v[c]; Mt[S][c] = ID[n]; B[S][c] = nb[c] if fl else -1e3


class Vox(Base):
    OFF, NY = 10, 60
    def __init__(s, u=W/360):
        s.F = 1; s.u = u; s.nx, s.nz = round(W/u), round(H/(u/2))+24; Hh, m, s.land, s.main = terrain(1); s.V = np.zeros((s.nz, s.NY, s.nx), np.uint8); iy = np.clip(((np.arange(s.nz)+.5)*u/2).astype(int), 0, H-1); ix = np.clip(((np.arange(s.nx)+.5)*u).astype(int), 0, W-1); s.TH = Hh
        a, t = Hh[np.ix_(iy, ix)], m[np.ix_(iy, ix)]; lv = np.round(a/u).astype(int)+s.OFF; under = {'grass': 'dirt', 'autumn': 'dirt', 'dry': 'dirt', 'moss': 'dirt', 'swamp': 'dirt', 'snow': 'rock', 'redtop': 'red', 'sand': 'sand', 'sea': 'sea', 'water': 'stone', 'ice': 'rock', 'lava': 'dark'}; ua = np.arange(256, dtype=np.uint8)
        for k, v in under.items(): ua[ID[k]] = ID[v]
        same = np.isin(ua[t], [ID[q] for q in ('red', 'sea', 'dark', 'rock', 'ash', 'stone', 'sand')])
        for j in range(s.NY): s.V[:, j] = np.where(j == lv-1, t, np.where(j < lv-1, np.where((j >= lv-2) | same, ua[t], ID['rock']), 0))
        s.lv = lv
    def gh(s, x, y): return (s.lv[min(s.nz-1, int(y/(s.u/2))), min(s.nx-1, int(x/s.u))]-s.OFF)*s.u
    def f(s, x, y, a, b, fn, h0, n, g, fl):
        u = s.u; g = s.gh(x, y) if g is None else g; i0, i1 = max(0, math.ceil((x-a)/u-.5)), math.floor((x+a)/u-.5)+1; k0, k1 = max(0, math.ceil((y-b)/(u/2)-.5)), math.floor((y+b)/(u/2)-.5)+1
        if i1 <= i0: i0 = int(x/u); i1 = i0+1
        if k1 <= k0: k0 = int(y/(u/2)); k1 = k0+1
        Y, X = np.mgrid[k0:k1, i0:i1].astype(np.float32); X, Y = (X+.5)*u, (Y+.5)*u/2
        if i1-i0 == 1: X[:] = np.clip(X, x-a*.5, x+a*.5)
        if k1-k0 == 1: Y[:] = np.clip(Y, y-b*.5, y+b*.5)
        v = fn(X, Y); hi = np.round((np.clip(v, -999, 999)+g)/u).astype(int)+s.OFF; lo = round((g+h0)/u)+s.OFF; hi = np.where((v > -500) & (hi <= lo), lo+1, hi); R = s.V[k0:k1, :, i0:i1]
        if R.shape[0] != v.shape[0] or R.shape[2] != v.shape[1]: return
        J = np.arange(s.NY)[None, :, None]; R[(J >= lo) & (J < hi[:, None, :]) & (v[:, None, :] > -500)] = ID[n]


def scene(b, seed=7):
    """건물·나무·뼈 같은 것 올리기 (b = Hf 또는 Vox)"""
    r = random.Random(seed); vx = isinstance(b, Vox); occ = [(x, y, .50*z*len(k)+8, .62*z) for k, ((x, y), z) in LAB.items()]; free = lambda x, y, q=0: all(((x-a)/(c+q))**2+((y-d)/(e+q*.6))**2 > 1 for a, d, c, e in occ)
    def house(x, y, s=1, rf='roofr', wl='adobe'): s *= 1.15 if vx else 1.05; b.box(x, y, 9*s, 4*s, 0, 8*s, wl); b.gable(x, y, 10.5*s, 5*s, 8*s, 16*s, rf); b.box(x-3*s, y+4*s, 1.8*s, .6, 0, 5*s, 'black')
    def tree(x, y, s=1, n='leaf'):
        if vx: b.box(x, y, 3, 1.6, 0, 8*s, 'log'); b.box(x, y, 9.5*s, 4.9*s, 7, 7+10*s, n); b.box(x, y, 4, 2, 7+10*s, 11+14*s, n)
        else: b.cyl(x, y, 1.8*s, 0, 7*s, 'log'); b.ball(x, y, 9*s, 11*s, n, sz=.95); b.ball(x+2*s, y-1, 6*s, 16*s, n, sz=.95)
    def spruce(x, y, s=1, n='leafsp'):
        b.box(x, y, 1.5, 1, 0, 4, 'log')
        if vx: b.box(x, y, 9*s, 4.6*s, 5, 11, n); b.box(x, y, 3.2, 1.7, 11, 11+13*s, n)
        else: b.cone(x, y, 7*s, 3, 26*s, n, fl=True)
    def tower(x, y, w, h, rf='roofd', rh=2.2, wl='stone', g=None):
        g = b.gh(x, y) if g is None else g; b.cyl(x, y, w, 0, h, wl, g); b.cyl(x, y, w*1.15, h-3, h, wl, g)
        if rf: b.cone(x, y, w*1.35, h, h+w*rh*1.3, rf, g)
    def pond_rock(x, y, s=1): b.ball(x, y, 4*s, 1.5*s, 'stone', fl=False, sz=.8)
    def palm(x, y, s=1): b.cyl(x, y, 1.5*s, 0, 16*s, 'log'); b.box(x, y, 8*s, 1.5*s, 15*s, 18*s, 'leaf', fl=True); b.box(x, y, 2*s, 4*s, 15*s, 18*s, 'leaf', fl=True)
    # 황혼: 사당과 별 조각
    b.box(1172, 376, 20, 8, 0, 4, 'stone'); [b.cyl(1172+a, 376+c, 2, 4, 18, 'white') for a in (-14, -5, 5, 14) for c in (-4, 4)]; b.gable(1172, 376, 19, 8, 18, 28, 'stone', fl=True); [b.cone(1165+a, 406+c, 6*q, 0, 34*q, 'ice') for a, c, q in ((4,3,1), (-12,2,.7), (18,4,.6))]
    [b.ball(1004+a, 434, 12, 8, 'flp', 0, False, 1.5) for a in (-6, 6)]; b.cone(1004, 435, 10, 12, 42, 'flp', 0); occ += [(1165,396,76,34), (1004,430,32,16)]
    # 화산
    b.box(744, 418, 15, 6, 0, 22, 'stone', 8); b.box(744, 424.5, 4, .7, 0, 13, 'black', 8); [house(615+a*1.16, 434+c*1.16, .85, 'roofd', 'brick') for a, c in ((-30,16), (-2,12), (20,20), (50,15), (36,30), (2,31), (-44,30))]; b.ball(482, 446, 34, 4, 'rock', fl=False, sz=1.1); b.box(482, 463, 12, .8, 0, 18, 'black', 0); b.box(482, 464, 4, .8, 0, 8, 'lava', 0); occ += [(615,415,180,62), (482,446,44,24), (852,342,52,24), (430,352,40,16)]
    b.ball(424, 352, 15, 2, 'copper', fl=False); [b.line([(424+a*.6, 350+c), (424+a*1.6, 350+c*2)], 1.6, 0, 11, 'copper') for a in (-12, 12) for c in (-3, 3)]
    for x, y, q in ((606,398,20), (624,392,24), (642,386,19), (620,380,19), (636,373,15)): b.ball(x, y, q, 214+(404-y)*1.6, 'cloud', 0, sz=.6)
    # 가운데 들의 옛것들
    x, y = 792, 566; b.box(x, y, 19, 8, 0, 42, 'stone'); b.box(x, y, 20, 8.6, 34, 41, 'gold'); [b.box(x+a, y+6, 3, 1.4, 41, 54, 'gold') for a in (-16, -5, 6, 17)]; [b.box(x+a, y+8.4, 3.6, .6, 22, 28, 'black') for a in (-9, 9)]; b.box(x, y+9, 2.6, 1, 12, 23, 'stone'); b.box(x, y+8.6, 9, .6, 5, 9, 'black'); b.box(x+36, y, 8, 4, 0, 14, 'stone')
    x, y = 912, 606; b.cyl(x, y, 22, 0, 26, 'log'); b.cyl(x, y-1, 16, 26, 27, 'plank'); [b.cone(x+a, y-c, 6, 20, h, 'log') for a, c, h in ((-16,3,44), (-3,8,56), (10,6,46), (18,1,40))]; [b.line([(x, y), (x+a, y+c)], 4, 0, 7, 'log') for a, c in ((-38,4), (40,3), (-16,14), (18,13))]; b.box(x, y+11, 5, .8, 0, 13, 'black')
    x, y = 1010, 686; tower(x-23, y, 10, 46, None); tower(x+23, y, 10, 34, None); b.box(x-46, y, 13, 3, 0, 15, 'stone'); b.box(x+45, y, 12, 3, 0, 11, 'stone'); [pond_rock(x+a, y+7, .8) for a in (-5, 8, 40)]
    x, y = 896, 726; g = b.gh(x, y); b.cyl(x, y, 34, 0, 4, 'stone', g); b.cyl(x, y, 22, 4, 24, 'stone', g); b.ball(x, y, 22, 24, 'roofs', g, False, .95); b.cyl(x, y, 1.5, 40, 56, 'gold', g); b.box(x, y+11, 4, .7, 4, 16, 'black', g)
    occ += [(800,560,56,24), (912,606,44,20), (1010,690,62,16), (896,726,38,20), (1350,614,46,22)]
    # 거인의 뼈: 정본 5차 그대로 — 기어가는 거인. 발끝 북쪽, 손끝 남쪽, 머리뼈 없음(목뼈 마디만 흩어짐), 오른다리 하나·왼다리는 부러진 밑동
    u0 = W/360; bx = lambda i, k, h0=0, h1=1, w=1: b.box((170.5+i+(w-1)/2)*u0, (158.5+k)*u0/2, u0*(w*.5-.02), u0*.24, h0*u0, h1*u0, 'bone', 0)
    def seg(P, w=1, h0=0, h1=1):
        for (i, k), (j, l) in zip(P, P[1:]):
            n = max(abs(j-i), abs(l-k), 1)
            for t in range(n+1): bx(round(i+(j-i)*t/n), round(k+(l-k)*t/n), h0, h1, w)
    seg([(-6,0), (-6,2)]); seg([(-3,0), (-3,2)]); bx(-5, 1, w=2); seg([(-5,2), (-5,4)], 2); seg([(-5,4), (-7,11)]); bx(-8, 12, w=3); bx(-8, 13, w=3); seg([(-7,14), (-3,22)], 2)      # 끌리는 다리
    seg([(3,22), (6,18)], 2); bx(9, 14); bx(8, 15)      # 부러진 밑동과 조각
    for k in (22, 23, 24): bx(-4 if k < 24 else -2, k, w=9 if k < 24 else 5)
    for k in range(19, 47): bx(0, k, 0 if k < 25 or k > 44 else 1, 1 if k < 22 else 2)      # 등뼈
    for k, q in ((29, 5), (33, 6), (37, 7), (41, 6)):
        for g in (-1, 1):
            for i in range(1, q): bx(g*i, k, 1, 2)
            bx(g*q, k, 0, 2); bx(g*q, k+1, 0, 1)
    bx(-5, 45, 0, 2, 11); seg([(-6,45), (-9,50)], 2); seg([(-9,50), (-8,55)]); bx(-10, 56, w=5); [bx(i, 57) for i in (-11, -9, -7, -5)]      # 뻗은 팔
    seg([(5,45), (8,46)], 2, 0, 2); seg([(9,47), (7,51)]); bx(5, 52, w=5); [bx(i, 53) for i in (4, 6, 8, 10)]      # 짚은 팔
    bx(-1, 50, w=2); bx(1, 54); bx(-3, 53)      # 흩어진 목뼈
    occ += [(1140,620,92,108), (1085,728,40,34)]
    # 엘프
    x, y = 600, 748; b.cyl(x, y, 21, 0, 92 if vx else 84, 'log', 0); [b.line([(x, y), (x+a, y+c)], 7, 0, 12, 'log', 0) for a, c in ((-62,10), (66,9), (-30,20), (34,20), (0,22))]; [b.line([(x, y), (x+a, y+c)], 11, 0, 24, 'log', 0) for a, c in ((-26,6), (28,6), (0,12))]; b.box(x, y+18.5, 8, .9, 0, 30, 'black', 0); b.box(x, y+19.2, 2.6, .7, 10, 18, 'glow', 0)
    for a, h, q in ((-84,96,26), (84,96,26), (-54,92,28), (54,92,28), (-22,94,28), (22,94,28), (-66,118,30), (66,118,30), (-36,114,32), (36,114,32), (0,112,34), (-46,142,30), (46,142,30), (-16,144,34), (18,146,34), (0,170,28)):
        if vx: b.box(x+a, y-6+r.uniform(-9, 9), q*.8, q*.5, h-q*.6, h+q*.6, 'leafel', 0, True)
        else: b.ball(x+a, y+14+r.uniform(-9, 9), q, h+10, 'leafel', 0, sz=.86)
    for a, c in ((-92,14), (-76,24), (90,14), (78,23)): b.cyl(x+a, y+c, 2.4, 0, 10, 'white', 0); b.ball(x+a, y+c, 9, 9, 'flr', 0, sz=.7)
    [house(x+a, y+c, .8, 'leafel', 'plank') for a, c in ((-50,33), (44,34), (-6,38))]; b.ball(420, 668, 34, 2, 'dirt', fl=False); b.box(420, 684, 9, .8, 0, 17, 'white', 0); b.box(420, 685, 5.5, .8, 0, 13, 'black', 0)
    x, y = 732, 786; b.f(x, y, 40, 13, lambda A, C: np.where(np.abs(A-x) < 40, 62-((A-x)/40)**4*26-np.clip(C-y, 0, None)*.8, -1e4), 0, 'rock', 0, False); b.box(x, y+14, 15, .9, 0, 42, 'black', 0); b.box(x, y+15, 5.5, 1, 0, 58, 'fall', 0); occ += [(600,766,172,84), (742,790,62,36), (420,664,40,28)]
    # 쌍둥이 산 사이 제단, 벚나무
    x, y = 822, 946; b.box(x, y, 26, 6, 0, 5, 'stone', 0); [b.box(x+a, y, 2.8, 1.6, 5, h, 'stone', 0) for a, h in ((-20,28), (-10,38), (10,35), (20,26))]; x, y = 928, 934; b.cyl(x, y, 3.5, 0, 26, 'log', 0); [b.ball(x+a, y+c, q, h, 'leafpk', 0) for a, c, h, q in ((-24,0,34,15), (24,1,34,15), (0,3,32,16), (-12,-3,48,16), (14,-2,48,16), (0,-3,60,13))]; occ += [(822,930,132,46), (930,930,46,20)]
    # 로비
    X = lambda a, c: (1270+a, 790+c); tower(*X(24, -24), 10, 60, 'roofr')
    for a, c in ((-92,-14), (-70,-28), (-46,-36), (-18,-39), (54,-35), (78,-26), (100,-12), (-104,4), (-80,14), (-54,25), (-26,33), (6,36), (36,32), (64,25), (90,12), (-62,-8), (-40,8), (60,-6), (46,12)): house(*X(a, c), .95, 'roofr' if (a+c) % 3 else 'roofs')
    u, v = X(4, 6); g = b.gh(u, v); b.cyl(u, v, 18, 0, 5, 'stone', g); b.cyl(u, v, 14, 5, 6, 'water', g); b.cyl(u, v, 2.4, 5, 17, 'white', g); b.ball(1440, 742, 34, 0, 'moss', 0, False); b.box(1440, 757, 11, .9, 0, 17, 'black', 0); occ += [(1270,790,158,66), (1440,742,46,24)]
    # 바람 고원
    T = {k: (x, ty+hh) for k, (x, ty, rx, hh) in PL.items()}
    def hut(x, y, s=1): b.cyl(x, y, 7*s, 0, 6*s, 'adobe'); b.cone(x, y, 10*s, 6*s, 15*s, 'thatch')
    for k, L in (('NW', ((-14,-3), (12,-4), (2,4))), ('NE', ((-14,1), (6,-5), (18,0), (2,4))), ('W', ((-22,6), (6,9), (26,-2))), ('SE', ((-16,-5), (4,-7), (-26,4), (8,9))), ('S', ((-22,3), (6,9), (25,2)))): [hut(T[k][0]+a, T[k][1]+c) for a, c in L]
    for k, a, c in (('NW',24,3), ('NE',-26,-3), ('W',-4,-8), ('W',38,5), ('SE',28,-4), ('SE',34,5), ('S',-6,-7), ('S',-34,-2)): tree(T[k][0]+a, T[k][1]+c, .75)
    x, y = T['c']; y -= 2; g = b.gh(x, y); [b.box(x, y, w, d, 0, h, 'stone', g) for w, d, h in ((46,15,6), (34,10.5,12), (22,7.5,18))]; [b.cyl(x, y-1, w, 18, h, 'white' if i % 2 else 'stone', g) for i, (w, h) in enumerate(((16,28), (12.5,37), (9,45), (5.5,52)))]; b.ball(x, y-1, 6, 52, 'gold', g, False)
    for a, c, h in ((-41,4,30), (41,4,32), (-26,11,28), (26,11,30), (-40,-9,36), (40,-9,40), (-24,-12,40), (24,-12,44), (-13,12,24), (13,12,24)): b.box(x+a, y+c, 2, 1.2, 0, h*.6, 'stone', g); b.cone(x+a, y+c, 3.4, h*.6, h, 'stone', g)
    def span(p, q):
        n = max(2, int(math.dist(p, q)/4)); w, d = (5, 2.4) if abs(q[0]-p[0]) < 30 else (4, 4); [b.box(p[0]+(q[0]-p[0])*i/n, p[1]+(q[1]-p[1])*i/n, w, d, 76, 80, 'plank', 0, True) for i in range(n+1)]
    for p, q in (((1792,520), (1822,546)), ((1944,526), (1916,546)), ((1748,528), (1736,588)), ((1758,598), (1792,590)), ((1868,604), (1868,646)), ((1912,600), (1936,616)), ((1904,654), (1930,638))): span(p, q)
    x, y = 1688, 630; b.f(x, y, 50, 14, lambda A, C: np.where(np.abs(A-x) < 50, 86-np.abs((A-x)/50)**2.2*56-np.clip(C-y+4, 0, None)*1.6+4*np.sin(A*.4), -1e4), 0, 'rock', 0, False); b.box(x, y+15, 24, .9, 0, 46, 'black', 0)
    for a, w, h0, h1, o in ((-2,5,32,46,0), (3,8,20,33,.9), (-1,11,9,21,1.8), (1,15,0,10,2.6)): b.box(x+a, y+16+o, w, 1, h0, h1, 'fall', 0)
    occ += [(1868,570,190,132), (1688,610,62,66)]
    # 설원
    x, y = 1664, 286; g = b.gh(x, y); b.box(x-6, y-6, 30, 10, 0, 24, 'dark', g); b.gable(x-6, y-6, 31, 11, 24, 44, 'roofd', g); b.box(x-16, y-7, 9, 4, 33, 41, 'snow', g); b.cyl(x-38, y-6, 10, 0, 24, 'dark', g); b.ball(x-38, y-6, 10, 24, 'snow', g, False, .5); [b.box(x+a, y+6, 1.8, 2, 0, 18, 'stone', g) for a in range(-30, 18, 9)]
    for c, h in ((-12,58), (4,62)): b.box(x+32, y+c, 8, 4, 0, h, 'dark', g); b.pyr(x+32, y+c, 9.5, h, h+26, 'roofd', g, 5)
    b.box(x+32, y+8.4, 4, .7, 34, 42, 'flr', g); b.box(x+32, y+8.4, 3.4, .7, 0, 13, 'black', g)
    x, y = 1762, 281; g = b.gh(x, y); b.cyl(x, y, 46, 0, 7, 'white', g, q=.36); b.cyl(x, y, 28, 7, 7.6, 'purple', g, q=.36); b.cyl(x, y, 24, 7, 8.2, 'white', g, q=.36); g += 7
    for a, c, h in ((-21,-9,66), (1,-12,90), (26,-8,62), (-35,1,66), (36,2,50), (17,9,50), (-18,10,24)): (b.box(x+a, y+c, 4.8, 2.6, 0, h, 'white', g) if vx else (b.cyl(x+a, y+c, 5, 0, h, 'white', g), b.cyl(x+a, y+c, 7, 0, 5, 'stone', g))); h > 30 and b.box(x+a, y+c, 7, 3.6, h, h+4, 'snow', g)
    b.line([(x-35,y+1), (x-21,y-9)], 4, 67, 73, 'white', g, True); b.line([(x+36,y+2), (x+17,y+9)], 4, 51, 57, 'white', g, True)
    for a, c, q in ((1430,224,1.1), (1574,206,1.15), (1640,212,1.15), (1578,256,1.3), (1594,326,1.15), (1472,324,1.2), (1566,350,1.1), (1826,322,1.15)): d = 1 if a % 4 else -1; b.f(a, c, 8*q, 3*q, lambda A, C, a=a, q=q, d=d: 44*q*np.clip(.5+d*(A-a)/(15*q), .12, 1), 0, 'ice', None, False); occ.append((a, c, 13, 8))
    b.ball(1451, 258, 34, 0, 'snow', 0, False, 1.1); b.box(1451, 274, 11, .9, 0, 18, 'black', 0); b.box(1523, 276, 30, 3.2, 0, 5, 'stone', 0, True); [b.box(1523+a, 279, 1.4, .7, 5, 9, 'stone', 0, True) for a in range(-28, 30, 8)]
    b.cyl(1668, 341, 14, 0, 4, 'stone', 0); b.cyl(1668, 341, 8, 4, 5, 'black', 0); occ += [(1708,284,120,32), (1523,262,34,78), (1451,258,42,24), (1668,341,20,10)]
    # 사막
    b.pyr(1848, 846, 60, 0, 80, 'pyr', 0, 25); b.box(1832, 862, 7, 8, 0, 17, 'pyr', 0); b.box(1832, 870.5, 3.6, .7, 0, 11, 'black', 0); [b.box(a, 873, 3, 1.6, 0, 22, 'pyr', 0) for a in (1818, 1856)]
    for a, c, w, h in ((-32,-6,8,13), (-14,-10,7,15), (6,-11,8,12), (24,-8,7,14), (-34,5,7,11), (32,4,8,12), (-20,11,7,10), (20,12,7,11)): b.box(1940+a, 812+c, w*.75, 3, 0, h, 'adobe', 0); b.box(1940+a-1, 815+c, 1.6, .6, 0, 6, 'black', 0)
    [palm(1940+a, 812+c, .8) for a, c in ((-17,0), (17,0), (-7,9), (10,9))]
    for a, c in ((1762,819), (1962,822), (1758,868), (1950,864)): b.line([(a-18,c), (a+17,c)], 1.5, 0, 3, 'bone', 0); [b.line([(a-14+i*6,c-3), (a-14+i*6,c+3)], 1.2, 0, 13-abs(i-2.4)*2, 'bone', 0) for i in range(6)]
    b.cyl(1803, 806, 12, 0, 4, 'stone', 0); b.cyl(1803, 806, 7, 4, 5, 'black', 0); b.box(1732, 851, 12, 4, 0, 11, 'pyr', 0); b.box(1732, 855.5, 5, .7, 0, 7, 'black', 0); occ += [(1846,836,216,112)]
    # 늪
    x, y = 790, 1142
    for a, c, w, h in ((-40,-5,7,54), (40,-5,7,58), (-23,-8,8,68), (23,-8,8,73), (0,-9,11,92), (-12,-4,5,56), (12,-4,5,60), (-51,2,7,36), (51,2,7,36), (-31,-2,5,42), (31,-2,5,46)): tower(x+a, y+c, w, h, 'roofb', 2.7, 'stone', 12)
    b.box(x, y+4, 50, 3, 0, 24, 'stone', 12); b.box(x, y+7.4, 6, .7, 0, 15, 'black', 12); b.box(x, y+2, 5, 1, 52, 62, 'glow', 12)
    for a, c in ((2,-11), (-34,-2), (30,-2), (-4,7)): b.box(914+a, 1056+c, 13, 5, 5, 8, 'plank', -5); b.box(914+a, 1056+c, 8.5, 3.6, 8, 16, 'plank', -5); b.gable(914+a, 1056+c, 10, 4.6, 16, 24, 'thatch', -5)
    for a, c, q in ((678,1046,17), (702,1052,11)): b.cyl(a, c, q, 2, 9, 'copper', -5); [b.box(a+q*1.1*math.cos(t), c+q*.55*math.sin(t), 2.6, 1.6, 2, 9, 'copper', -5) for t in [k*.7854 for k in range(8)]]; b.cyl(a, c, q*.35, 9, 13, 'dark', -5)
    occ += [(790,1132,116,52), (914,1050,62,24), (682,1048,48,18)]+[(x, y, a+8, c+6) for x, y, a, c in ((716,1006,26,8), (846,1006,30,8), (960,1014,20,7), (690,1104,18,6), (870,1152,18,6), (764,1020,22,7))]
    # 섬
    x, y = 1200, 992
    for a, h in ((-30,40), (-2,52), (30,44)): b.cyl(x+a, y-10, 5.5, 0, h, 'brick'); b.cyl(x+a, y-10, 6.5, h-4, h, 'copper', 0); b.ball(x+a+9, y-12, 9, h+12, 'cloud', 0, sz=.6); b.ball(x+a+22, y-15, 12, h+22, 'cloud', 0, sz=.6)
    [house(x+a, y+c, .9, 'roofd', 'brick') for a, c in ((-50,0), (-18,0), (14,-1), (44,0), (-34,15), (4,16), (36,17))]; b.box(x+66, y+6, 5.5, 3, 0, 36, 'brick', 0); b.pyr(x+66, y+6, 7, 36, 50, 'roofd', 0, 3.6); b.box(x+66, y+9.3, 3, .6, 24, 31, 'glow', 0)
    def plant(u, v, s): g = b.gh(u, v); b.box(u, v, 14*s, 5*s, 0, 12*s, 'stone', g); b.gable(u, v, 15*s, 5.5*s, 12*s, 18*s, 'roofd', g); [b.cyl(u+a*s, v-4*s, 2.4*s, 0, 36*s, 'brick', g) for a in (-8, -1, 6)]
    [plant(1212+a, 1166+c, .85) for a, c in ((-48,-7), (42,-9), (-34,21), (34,21))]
    for L in (((1358,980), (1350,994), (1368,996), (1376,1010), (1480,974), (1492,986), (1478,996), (1464,1010), (1486,1004), (1370,972), (1470,960)), ((1364,1162), (1374,1176), (1382,1150), (1428,1136), (1470,1138), (1486,1150), (1496,1166), (1512,1164), (1484,1186), (1410,1189), (1450,1190), (1504,1178)), ((1132,1170), (1296,1170), (1128,1186))): [tree(a, c, .8) for a, c in L]
    # 해양기지
    x, y = 1322, 1084; g = SEA+10
    for a0, a1, c0, c1 in ((-86,-46,-4,4), (46,86,-4,4), (-6,6,-40,-18), (-6,6,20,40)): b.box(x+(a0+a1)/2, y+(c0+c1)/2, (a1-a0)/2, (c1-c0)/2, 4, 8, 'plank', g-4, True)
    b.f(x, y, 52, 24, lambda A, C: np.where(np.abs(A-x)/52+np.abs(C-y)/24 < 1.42, 10, -1e4), 0, 'copper', g, False); b.f(x, y, 49, 22, lambda A, C: np.where(np.abs(A-x)/49+np.abs(C-y)/22 < 1.40, 11, -1e4), 10, 'plank', g, False); [b.cyl(x+52*math.cos(t), y+24*math.sin(t), 6, 0, 13, 'copper', g) for t in [.39+k*.7854 for k in range(8)]]; g += 11
    b.box(x, y, 13, 6.5, 0, 34, 'brick', g); [b.cyl(x+a, y+c, 5, 0, 27, 'brick', g) for a in (-13, 13) for c in (-6, 6)]; [b.cyl(x+a, y+c, 5.5, 27, 31, 'copper', g) for a in (-13, 13) for c in (-6, 6)]; b.box(x, y, 14.5, 7, 34, 37, 'roofd', g); b.box(x, y, 10.5, 5.2, 37, 56, 'brick', g); b.box(x, y, 12.5, 6, 56, 60, 'copper', g); b.box(x, y, 8, 4, 60, 72, 'white', g); b.box(x, y, 10, 5, 72, 75, 'copper', g); b.ball(x, y, 8, 75, 'roofs', g, False); b.box(x, y, 1.6, 1, 80, 108, 'copper', g); [b.box(x, y, w, 1.6, h, h+2.4, 'copper', g) for w, h in ((6,88), (4.5,94), (3,100))]; b.box(x, y+5.6, 4, .6, 43, 51, 'glow', g); b.box(x, y+7, 4, .6, 0, 12, 'black', g)
    for a, c, h in ((28,-6,46), (39,-1,36)): b.cyl(x+a, y+c, 6, 0, h, 'brick', g); b.cyl(x+a, y+c, 7.5, h, h+4, 'copper', g); b.ball(x+a+8, y+c-2, 8, h+16, 'cloud', g, sz=.6)
    [b.cyl(x+a, y+c, 10, 0, 2.5, 'copper', g) for a, c in ((-31,6), (-16,14))]; b.box(x-32, y-8, 8, 4, 0, 9, 'brick', g); b.gable(x-32, y-8, 9, 5, 9, 15, 'roofd', g)
    for x, y, s in ((1640,1085,1.2), (1086,1104,1)): b.f(x, y, 22*s, 6*s, lambda A, C, x=x, y=y, s=s: np.where(((A-x)/(22*s))**2+((C-y)/(6*s))**2 < 1, 10*s+((A-x)/(22*s))**2*6, -1e4), 0, 'log', SEA, False); b.box(x, y, 1.2, .8, 10, 50*s, 'log', SEA); b.box(x+2, y, 11*s, 1.2, 18*s, 42*s, 'white', SEA, True)
    # 나무
    wet = (ID['water'], ID['lava'], ID['ice'], ID['sand'])
    def mat(x, y): return b.V[int(y/(b.u/2)), max(0, b.lv[int(y/(b.u/2)), int(x/b.u)]-1), int(x/b.u)] if vx else b.TM[int(y*b.F), int(x*b.F)]
    def fill(cx, cy, a, c, gap, fn, n=2600):
        P = []
        for _ in range(n):
            t, q = r.uniform(0, 6.283), math.sqrt(r.random()); x, y = cx+a*q*math.cos(t), cy+c*q*math.sin(t)
            if not (20 < x < W-20 and 20 < y < H-20) or not free(x, y, 6): continue
            if all(b.main[int(v*b.F), int(u*b.F)] for u, v in ((x, y), (x, y+8), (x+12, y), (x-12, y))) and abs(b.gh(x, y)) < 14 and mat(x, y) not in wet and all((x-u)**2+((y-v)*1.7)**2 > gap*gap for u, v in P): P.append((x, y))
        for x, y in sorted(P, key=lambda q: q[1]): fn(x, y)
        occ.extend((x, y, 7, 5) for x, y in P)
    g0 = 25 if vx else 18; fill(1165, 402, 242, 118, g0, lambda x, y: tree(x, y, 1.1*r.uniform(.9, 1.15), 'leafau')); fill(584, 676, 178, 160, g0, lambda x, y: tree(x, y, 1.15*r.uniform(.9, 1.15), 'leafel'))
    fill(1690, 300, 350, 130, 30, lambda x, y: spruce(x, y, r.uniform(.8, 1.1)), 900); fill(1870, 560, 210, 150, 34, lambda x, y: tree(x, y, r.uniform(.85, 1.05)), 500)
    for cx, cy, a, c in ((1000,590,44,26), (1060,740,44,34), (990,770,46,30), (1400,600,36,28), (1500,720,30,60), (930,650,30,16), (1080,820,40,24), (1440,470,30,30), (700,870,50,40), (1230,660,40,14), (1080,690,30,14), (960,830,44,30), (1500,600,24,40), (820,650,24,20), (980,880,40,30), (1520,810,36,30), (1420,770,30,30)): fill(cx, cy, a, c, g0+1, lambda x, y: tree(x, y, r.uniform(.9, 1.15)) if r.random() < .75 else spruce(x, y, r.uniform(.85, 1.1), 'leaf'), 90)
    def dead(x, y): b.cyl(x, y, 1.8, 0, 20, 'log'); b.line([(x-8, y), (x+8, y)], 1.4, 14, 17, 'log', fl=True)
    fill(800, 1080, 180, 110, 34, lambda x, y: dead(x, y) if r.random() < .5 else tree(x, y, .7, 'moss'), 500)
    return occ
