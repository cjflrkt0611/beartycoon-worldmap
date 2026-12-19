"""19-0 2차 시안: 분위기 중심 삽화 지도. 실제 방위·이웃 관계만 지키고 비율은 풀었음.
python -I -X utf8 삽화지도.py 1 [2 3 4 5] → output/19-0_지도시안/2차_<n>.png"""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from 그림붓 import *
from scipy import ndimage as ndi
OUT = Path(__file__).resolve().parents[3]/'output/19-0_지도시안'
def noise(cell, seed, octv=4, h=H, w=W):
    r = np.random.default_rng(seed); o = np.zeros((h, w), np.float32); a = 1; t = 0
    for k in range(octv):
        c = max(2, int(cell/2**k)); g = r.random((h//c+3, w//c+3)).astype(np.float32); im = Image.fromarray(g).resize((g.shape[1]*c, g.shape[0]*c), Image.BICUBIC); o += a*np.asarray(im)[:h, :w]; t += a; a *= .5
    return o/t
# 화풍별 값: 종이, 잉크, 채도, 색 세기, 큰 그림 배율, 나무 간격, 이름표
ST = {
 1: dict(paper=(226, 176, 100), ink=(52, 34, 18), sat=.74, wash=.74, K=1.0, gap=1.0, bg=(52, 38, 30), lab='plain', edge=1),
 2: dict(paper=(228, 200, 146), ink=(58, 36, 20), sat=.16, wash=.42, K=1.0, gap=1.0, bg=(58, 46, 38), lab='plain'),
 3: dict(paper=(236, 200, 134), ink=(48, 32, 22), sat=1.35, wash=.92, K=1.0, gap=1.0, bg=(46, 34, 30), lab='tag', sea=1),
 4: dict(paper=(168, 122, 70), ink=(30, 20, 14), sat=.85, wash=.85, K=1.0, gap=1.0, bg=(20, 16, 18), lab='gold', dim=.74),
 5: dict(paper=(230, 186, 114), ink=(52, 34, 20), sat=.98, wash=.82, K=1.3, gap=1.3, bg=(62, 34, 26), lab='ribbon', frame=True)}
COAST = [(470,300),(540,215),(660,175),(800,180),(900,225),(950,285),(1060,310),(1180,318),(1290,300),(1375,250),(1420,180),(1530,150),(1650,135),(1760,150),(1870,200),(1960,270),(2000,360),(1985,450),(2010,540),(1990,640),(2005,740),(1975,860),(1900,930),(1780,955),(1660,945),(1560,900),(1480,865),(1360,852),(1220,850),(1110,865),(1060,925),(1035,1010),(1000,1105),(935,1180),(850,1200),(765,1165),(700,1085),(645,985),(590,890),(530,800),(490,700),(470,590),(455,470),(450,380)]
ISLE = [(1215,975,84,42),(1415,968,84,42),(1225,1128,92,46),(1440,1122,84,44)]
REG = dict(volcano=(680,330,230,170,(186,112,70)), twilight=(1185,405,200,120,(206,140,62)), tundra=(1640,240,300,130,(222,218,198)), wind=(1830,490,190,135,(158,170,92)), desert=(1815,800,230,160,(226,182,96)), elf=(615,660,170,160,(106,130,66)),
           lobby=(1280,740,210,120,(176,178,90)), twin=(860,860,110,70,(172,160,108)), swamp=(865,1060,180,130,(122,138,96)))
NAMES = dict(world='우르시아', lobby='새벽의 대지', volcano='잠들지 않는 산', twilight='해가 머무는 숲', tundra='겨울잠 설원', wind='바람이 쉬어 가는 고원', elf='천 년을 기다린 숲', desert='별을 묻은 사막', twin='서로를 지키는 산', swamp='달이 잠긴 늪', sea='알로렌 제도')
LPOS = dict(volcano=(690,458), twilight=(1185,505), tundra=(1610,338), wind=(1826,634), elf=(648,806), lobby=(1275,824), desert=(1800,912), twin=(862,922), swamp=(870,1150), sea=(1328,1222))

def rough(P, amp, seed, n=8):
    Q = smooth(P, n, True); r = np.random.default_rng(seed); k = len(Q); v = ndi.gaussian_filter1d(r.normal(0, 1, (k, 2)), 1.4, axis=0, mode='wrap')*amp*1.9; return [(a+q[0], b+q[1]) for (a, b), q in zip(Q, v)]
def draw(no):
    s = ST[no]; K = s['K']; paper = np.array(s['paper'], np.float32); dim = s.get('dim', 1)
    def cf(c):
        g = c[0]*.35+c[1]*.5+c[2]*.15; pg = sum(s['paper'])/3; o = [g+(v-g)*s['sat'] for v in c]
        if no == 2: o = [g/205*q for q in s['paper']]          # 거의 한 색
        return [v*dim for v in o]
    coast = rough(COAST, 6.5, 4, 11); isl = [rough([(x+a*math.cos(t)*(1+.13*math.sin(3*t+i)), z+b*math.sin(t)*(1+.12*math.cos(2*t+i*2))) for t in [2*math.pi*k/14 for k in range(14)]], 1.6, 20+i, 6) for i, (x, z, a, b) in enumerate(ISLE)]
    m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m); d.polygon(coast, fill=255); m2 = m.copy(); d2 = ImageDraw.Draw(m2)
    for q in isl: d2.polygon(q, fill=255)
    main = np.asarray(m) > 0; land = np.asarray(m2) > 0; dout = ndi.distance_transform_edt(~land); din = ndi.distance_transform_edt(land); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # 바탕 물감
    n1 = noise(150, 3); n2 = noise(150, 9); n3 = noise(26, 5, 3); X, Y = xx+(n1-.5)*150, yy+(n2-.5)*150
    w0 = np.full((H, W), .10, np.float32); col = np.array((176, 172, 92), np.float32)*w0[..., None]
    for x, y, a, b, c in REG.values(): g = np.exp(-(((X-x)/a)**2+((Y-y)/b)**2)**1.6*1.1); col += g[..., None]*np.array(c, np.float32); w0 += g
    col /= w0[..., None]; col[land & ~main] = (184, 176, 98); col = np.stack(cf([col[..., i] for i in range(3)]), -1); P0 = paper*dim if dim != 1 else paper; P0 = paper
    al = s['wash']*(.80+.4*(n3-.5)+.35*(n1-.5)); al = np.clip(al, 0, 1)*np.clip(din/7, .75, 1)*land
    bleed = np.exp(-(dout/(20+46*n2))**1.5)*.42*(~land); sea = np.stack(cf((122, 146, 124)), -1) if no != 2 else np.array(cf((150, 140, 120)))
    bay = np.exp(-(((xx-1320)/250)**2+((yy-1010)/170)**2)**2)*.5*(~land); sa = np.clip(np.maximum(bleed, bay*(.7+.6*n3)), 0, .6)
    if s.get('sea'): sa = np.maximum(sa, (.30+.16*n1)*(~land))
    img = P0*(1-al[..., None])+col*al[..., None]; img = img*(1-sa[..., None])+sea*sa[..., None]
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).resize((W*S, H*S), Image.BICUBIC); p = Pen(im, s['ink'], cf, no*7+1); r = p.r
    # 바다 잔물결
    for _ in range(900):
        a, b = r.uniform(420, 2060), r.uniform(130, 1240); q = dout[int(b), int(a)]
        if 12 < q < 46 or (1070 < a < 1600 and 900 < b < 1210 and q > 12 and r.random() < .6): l = r.uniform(6, 13); p.st([(a-l, b), (a-l*.3, b-1.6), (a+l*.3, b+1), (a+l, b-.3)], .9, mul(sea[0, 0] if sea.ndim == 3 else sea, .66) if 0 else (92, 104, 84))
    # 남쪽·동쪽 절벽
    def cliff(Q, h, c):
        n = len(Q); B = []
        for i in range(n): a, b = Q[i-1], Q[(i+1) % n]; l = math.dist(a, b) or 1; ny = -(b[0]-a[0])/l; nx = (b[1]-a[1])/l; B.append(max(0, ny+.35*max(0, nx)+.08)*h)
        B = ndi.gaussian_filter1d(np.array(B), 1.6, mode='wrap')+np.array([r.uniform(-2, 2) for _ in B])
        for i in range(n):
            j = (i+1) % n; a, b = Q[i], Q[j]
            if max(B[i], B[j]) < 4: continue
            a2, b2 = (a[0], a[1]+max(0, B[i])), (b[0], b[1]+max(0, B[j])); p.fill([a, b, b2, a2], mul(c, .78+.16*math.sin(i*.9)+(.1 if b[1] > a[1] else 0))); p.st([a2, b2], 1.3, taper=0)
            for _ in range(max(1, int(math.dist(a, b)/3.4))): t = r.random(); u, v = lerp(a, b, t), lerp(a2, b2, t); e = r.uniform(.35, 1); p.st([u, p.j(lerp(u, v, e*.5), 1), lerp(u, v, e)], r.uniform(.8, 1.7), taper=2)
    cliff(coast, 44, (172, 138, 96))
    for i in range(len(coast)):      # 북·서 해안은 끊어진 선으로 종이에 스며들게
        if not s.get('edge') or math.sin(i*.23)+math.sin(i*.61) > -.5 or coast[i][1] > 700: p.st([coast[i-1], coast[i]], 2.2, taper=0)
    for q in isl: cliff(q, 20, (190, 160, 110)); p.st(q+[q[0]], 1.9, taper=0, n=1)
    # 강·호수
    wat = (112, 142, 130)
    RV = [(1500,385),(1538,440),(1545,500),(1582,560),(1566,630),(1592,700),(1562,770),(1588,835),(1600,906)]; V = smooth(RV, 8)
    for i, q in enumerate(V): p.disc(*q, 7.5+i*.12+1.5, None)
    for i, q in enumerate(V): p.disc(*q, 7.5+i*.12, wat)
    for k in range(60): i = r.randrange(len(V)-4); a = r.uniform(-4, 4); p.st([(q[0]+a, q[1]) for q in V[i:i+4]], .8, mul(wat, .6))
    for k in range(7): p.st([(1592+k*3, 906), (1591+k*3.2, 925), (1590+k*3.4, 944)], 1.6, (214, 222, 206), 0)
    pool(p, [(1458,374),(1474,352),(1500,360),(1526,346),(1556,366),(1548,390),(1520,392),(1508,408),(1478,398)], wat, 8)
    pool(p, [(756,700),(764,676),(790,684),(812,670),(828,694),(812,710),(818,730),(786,726),(766,738)], wat, 8)
    ST1 = smooth([(800,730),(815,760),(806,790),(830,815)], 6); p.st(ST1, 7, taper=0, n=1); p.st(ST1, 4.6, wat, 0, 1)
    keep = [(1500,378,62,34), (787,704,48,40)]+[(x, y, 40, 40) for x, y in RV]; J = []; add = lambda y, f: J.append((y, f))
    free = lambda x, y, q=0: all(((x-a)/(c+q))**2+((y-b)/(e+q))**2 > 1 for a, b, c, e in keep)
    inl = lambda x, y, q=10: 0 <= x < W and 0 <= y < H and main[int(y), int(x)] and din[int(y), int(x)] > q
    for k, (x, y) in LPOS.items():
        if k != 'sea': keep.append((x, y, 12*len(NAMES[k])+8, 24))
    # ---- 잠들지 않는 산 (화산) ----
    vx, vy, v = 690, 408, K*1.1; keep.append((vx, vy-60, 165*v, 92*v)); keep.append((vx, vy+10, 130*v, 46))
    def volcano():
        X = lambda a, b: (vx+a*v, vy+b*v); c = (164, 122, 88)
        L = [X(-150,0), X(-122,-22), X(-104,-30), X(-84,-66), X(-68,-76), X(-54,-116), X(-42,-128), X(-30,-168)]; R = [X(30,-170), X(40,-132), X(54,-120), X(64,-80), X(84,-68), X(104,-32), X(124,-24), X(152,0)]
        M = [X(6,-160), X(16,-128), X(6,-100), X(22,-66), X(14,-36), X(30,0)]
        p.fill(L+[X(-8,-160)]+M, c); p.fill(M[::-1]+R, mul(c, .66)); p.hatch(M, R, 46, 1.1, 0, 1, .5, .97)
        for i in range(44): t = .05+.9*r.random(); a = at(L, t); e = lerp(a, at(M, 1-t*.8), r.uniform(.12, .5)); p.st([a, p.j(lerp(a, e, .5), 2), e], 1, taper=2)
        for q in (.3, .55, .78): a, b = at(L, 1-q), at(M, q); p.st([a, p.j(lerp(a, b, .3), 4), p.j(lerp(a, b, .7), 4), b], 1.3, jit=2); a, b = at(M, q), at(R, q); p.st([a, p.j(lerp(a, b, .5), 4), b], 1.2)
        p.st(L, 2.5, n=3); p.st(R, 2.8, n=3); lv = (226, 104, 38)
        p.poly([X(-31,-168), X(-16,-176), X(8,-178), X(31,-170), X(16,-160), X(-12,-158)], (96, 46, 30), 1.6, 3); p.poly([X(-18,-168), X(0,-171), X(18,-168), X(4,-163)], lv, 0, 3)
        for Q, w in (([(-4,-162), (-10,-138), (2,-112), (-12,-84), (-4,-58), (-24,-26), (-18,2)], 9), ([(2,-112), (16,-92), (10,-66), (34,-38), (44,-4)], 6.5), ([(-12,-84), (-36,-62), (-46,-34), (-72,-8)], 5)):
            Q = smooth([X(*q) for q in Q], 6); p.st(Q, (w+3)*v, taper=2, n=1); p.st(Q, w*v, lv, 2, 1); p.st(Q, w*.4*v, (250, 188, 84), 2, 1)
        for a, b, q in ((0,-196,1.2), (20,-214,1.5), (-14,-224,1.2)): cloud(p, *X(a, b), q*v*1.1, (150, 124, 102), n=4)
        for i in range(46): a = r.uniform(-140, 146); p.st([X(a, -r.uniform(2, 12)), X(a+r.uniform(-2, 2), r.uniform(1, 7))], 1.1, taper=2)
        for a, b in ((-140,5), (-112,6), (-84,8), (84,7), (126,4)): rock(p, *X(a, b), r.uniform(.8, 1.3)*v, (150, 112, 84))
        for a, b in ((-96,-8), (-58,-28), (72,-20), (100,-6)): rock(p, *X(a, b), 1.5*v, (150, 112, 84))
        for a, b in ((-64,16), (-30,24), (12,20), (48,24)): house(p, *X(a, b), 1.05*v, (206, 178, 136), (112, 62, 44))
        Q = pool(p, [X(92,10), X(112,2), X(140,8), X(136,24), X(106,28)], (138, 168, 156), 4)
        for a in (102, 118, 132): p.st([X(a, 8), X(a-4, 0), X(a+4, -9), X(a, -18)], 1.5, (236, 226, 200), 1)
    add(vy+20, volcano)
    for x, y, w, h in ((505,300,30,40),(545,262,34,50),(590,235,32,44),(835,236,34,48),(880,276,32,44),(850,318,30,40),(512,352,28,38),(500,410,26,34),(905,330,24,32),(520,268,32,44),(488,330,28,38),(572,208,32,44),(612,212,32,42),(815,206,32,42),(862,246,32,46),(905,290,28,40),(936,312,26,34),(560,300,28,36),(840,284,30,42),(482,372,26,34),(520,384,28,36),(876,352,28,36),(925,366,24,30),(498,448,24,30)):
        if vx-125*v < x < vx+125*v and y > 225: continue
        keep.append((x, y-10, w*.8, 18)); add(y, lambda x=x, y=y, w=w, h=h: mtn(p, x, y, w*1.3, h*1.3, (178, 134, 96)))
    # ---- 해가 머무는 숲 ----
    keep.append((1190, 405, 72*K, 42*K))
    def twi():
        x, y = 1190, 418; X = lambda a, b: (x+a*K, y+b*K)
        pool(p, [X(-56,0), X(-34,-18), X(8,-21), X(50,-10), X(56,7), X(24,20), X(-28,19)], (116, 140, 138), 12)
        p.hatch([X(-56,0), X(-34,-18), X(8,-21), X(50,-10)], [X(-64,-10), X(-38,-31), X(10,-34), X(58,-20)], 26, 1.1)
        crystal(p, *X(2, 5), .95*K, 5, (226, 178, 92)); crystal(p, *X(-9, 6), .55*K, -7, (226, 178, 92)); p.st([X(-22,7), X(0,9), X(22,7)], 1.2)
        shrine(p, *X(6, -27), .9*K, (224, 204, 160), (178, 110, 62))
    add(425, twi)
    # ---- 겨울잠 설원 ----
    keep += [(1655, 235, 104*K, 62*K), (1462, 258, 46, 52)]
    def castle():
        x, y = 1655, 282; X = lambda a, b: (x+a*K, y+b*K); w, f = (206, 206, 192), (112, 138, 150)
        p.poly([X(-92,8), X(-78,-8), X(-40,-15), X(30,-16), X(76,-9), X(94,8), X(50,17), X(-40,18)], (212, 210, 194), 1.2, 4); p.hatch([X(94,8), X(50,17), X(-40,18), X(-92,8)], [X(92,20), X(50,30), X(-40,31), X(-88,19)], 30, 1)
        for a, b, tw, th, br in ((-48,-10,7,44,1), (-24,-14,7,58,0), (26,-14,7,62,0), (50,-10,7,46,1), (0,-16,11,84,0)): tower(p, *X(a, b), tw*K, th*K, w, f, 3 if th > 70 else 2, 2.6, br, (150, 70, 60) if th > 80 else None)
        wallseg(p, x-70*K, x+70*K, y+4*K, 20*K, w); tower(p, *X(-70, 6), 8*K, 36*K, w, f, 1, 2.2, True); tower(p, *X(70, 6), 8*K, 40*K, w, f, 1, 2.2)
        p.fill([X(-8,4), X(-8,-8), X(0,-15), X(8,-8), X(8,4)], (52, 40, 36))
    add(290, castle)
    def ice():
        for a, b, q, l in ((-24,-4,1.0,-8), (20,-6,1.1,9), (-4,2,1.3,-3), (32,8,.7,8), (-34,8,.7,-9), (10,12,.8,5)): crystal(p, 1462+a, 278+b, q*.95*min(K, 1.12), l)
    add(285, ice)
    sn = (236, 232, 214)
    for x, y, w, h in ((1440,205,34,46),(1490,182,38,58),(1545,172,36,52),(1600,160,36,46),(1705,165,36,48),(1760,180,40,60),(1812,205,40,62),(1858,235,40,58),(1905,272,38,56),(1950,318,34,50),(1800,262,36,48),(1850,296,36,48),(1905,338,34,44),(1775,312,28,34),(1548,222,30,38),(1412,232,32,42),(1466,214,32,44),(1518,206,34,46),(1572,188,32,44),(1735,205,34,48),(1785,232,36,52),(1830,268,36,50),(1880,306,34,46),(1930,352,34,46),(1968,372,30,42),(1655,172,34,46),(1408,268,28,34),(1870,352,30,38),(1535,256,28,34),(1800,300,32,42)):
        if free(x, y-8, -12): keep.append((x, y-8, w*.45, 13)); add(y, lambda x=x, y=y, w=w, h=h: mtn(p, x, y, w*1.15, h*1.18, (184, 174, 148), sn))
    # ---- 바람 고원 ----
    keep.append((1832, 480, 158, 125))
    def wind():
        g, c = (164, 176, 92), (188, 158, 114); k = min(K, 1.12); T = {}
        for n, x, y, rx, h in (('a',1745,448,33,62), ('b',1925,452,35,66), ('c',1835,520,64,104), ('d',1728,572,36,60), ('e',1938,578,36,62), ('f',1836,602,28,40)):
            if n in 'cdef': pass
            T[n] = mesa(p, x, y, rx*k, h*k, g, c); cloud(p, x-rx*.7, y+9, .8, (232, 216, 176), n=4); cloud(p, x+rx*.8, y+11, .7, (232, 216, 176), n=3)
        cx, cy = T['c'];
        for n, q in (('a', (-.82, -.3)), ('b', (.82, -.3)), ('d', (-.85, .35)), ('e', (.85, .35))): x, y = T[n]; sg = 1 if x < cx else -1; bridge(p, (cx+q[0]*64*k, cy+q[1]*20*k), (x+sg*30*k*.9, y+(4 if n in 'ab' else -4)), 7)
        shrine(p, cx, cy-5, .95*k, (226, 212, 172), (116, 138, 122)); tent(p, cx-42*k, cy+9, .8, (206, 150, 84)); tent(p, cx+42*k, cy+8, .8, (186, 98, 66)); windmill(p, *T['a'], 1.05); windmill(p, *T['e'], 1.1); tent(p, T['b'][0]-9, T['b'][1]+3, .85, (206, 150, 84)); tent(p, T['b'][0]+10, T['b'][1]+5, .75, (112, 140, 122)); house(p, T['d'][0]-5, T['d'][1]+4, .85); tent(p, *T['f'], .8, (186, 98, 66))
        for i in range(6): p.st([(cx-7+i*2.6, cy+21*k), (cx-8+i*2.8, cy+50*k), (cx-9+i*3.2, cy+96*k)], 1.7, (212, 222, 208), 0)      # 폭포
    add(560, wind)
    # ---- 천 년을 기다린 숲 ----
    keep.append((615, 668, 92*K, 70*K))
    def elf():
        x, y = 615, 735; X = lambda a, b: (x+a*K, y+b*K); bk = (142, 104, 64); lf = (116, 142, 66)
        p.disc(x, y-4*K, 84*K, (190, 188, 104), 22*K)
        B = [X(-58,6), X(-34,-4), X(-22,-24), X(-20,-52), X(-30,-74), X(30,-74), X(20,-52), X(22,-24), X(36,-4), X(60,7), X(34,4), X(26,13), X(12,3), X(0,12), X(-12,3), X(-28,12), X(-32,3)]; p.poly(B, bk, 2, 3); p.fill([X(6,0), X(8,-30), X(6,-72), X(28,-74), X(19,-52), X(21,-24), X(34,-3), X(20,2)], mul(bk, .68))
        for i in range(22): a = r.uniform(-17, 18); p.st([X(a*1.2, -70), X(a*.95+r.uniform(-2, 2), -40), X(a*1.15, -16), X(a*1.9, 2)], r.uniform(.8, 1.5), taper=1)
        p.fill([X(-8,2), X(-9,-14), X(0,-24), X(9,-14), X(8,2)], (54, 36, 24)); p.disc(*X(0,-7), 3.4*K, (244, 206, 112))
        C = [(-62,-84,25), (62,-84,25), (-38,-72,23), (38,-72,23), (0,-76,27), (-48,-108,28), (48,-108,28), (-18,-112,30), (20,-114,30), (-26,-134,25), (28,-136,25), (0,-146,23)]
        for a, b, q in C: p.disc(*X(a, b), q*K+1.8, None, q*.82*K+1.8)
        for a, b, q in C: p.disc(*X(a, b), q*K, mul(lf, .62), q*.82*K)
        for a, b, q in C: p.disc(*X(a-4, b-4), q*.8*K, lf, q*.62*K)
        for a, b, q in C: p.disc(*X(a-9, b-9), q*.38*K, mixc(lf, (240, 222, 130), .35), q*.26*K)
        for _ in range(130):
            a, b, q = r.choice(C); t = r.uniform(-.5, 2.3); u, w = a+q*.72*math.cos(t), b+q*.58*math.sin(t); p.st([X(u-4, w), X(u, w+3), X(u+4, w-.6)], 1.1)
        for a, b, q in ((-74,8,1.5), (-60,17,1.0), (74,6,1.6), (60,17,1.05)): mushroom(p, *X(a, b), q*K)
        for a, b, d in ((-40,22,1), (34,22,-1)): house(p, *X(a, b), .9*K, (214, 192, 140), (104, 122, 62), d)
    add(745, elf)
    # ---- 새벽의 대지 (로비 고원) ----
    keep.append((1280, 712, 150*K, 92*K))
    def lobby():
        x, y = 1280, 768; k = min(K, 1.2); cx, cy = mesa(p, x, y, 138*k, 40*k, (190, 188, 98), (182, 148, 102), .42, 1.05, 1.1); X = lambda a, b: (cx+a*k, cy+b*k)
        rf = (172, 84, 50); L = [(-84,-14,1), (-56,-30,1), (-24,-38,1), (60,-28,-1), (88,-10,-1), (-96,10,1), (-60,20,1), (-26,36,1), (40,36,-1), (70,20,-1)]
        tower(p, *X(20,-30), 8*k, 48*k, (224, 206, 162), rf, 2, 2.4, False, (206, 160, 70))
        for a, b, d in sorted(L, key=lambda q: q[1]):
            if b > 12 and b < 25: pass
            house(p, *X(a, b), 1.2*k, roof=rf if (a+b) % 3 else (184, 120, 62), d=d)
        fx, fy = X(2, 8); p.disc(fx, fy, 19*k+1.5, None, 8*k+1.5); p.disc(fx, fy, 19*k, (214, 198, 156), 8*k); p.disc(fx, fy-1, 15*k, wat, 5.6*k); p.poly([(fx-2.5*k, fy), (fx-1.8*k, fy-14*k), (fx+1.8*k, fy-14*k), (fx+2.5*k, fy)], (222, 206, 164), 1)
        for a in (-9, -5, 5, 9): p.st([(fx, fy-15*k), (fx+a*.6*k, fy-20*k), (fx+a*k, fy-3*k)], 1.3, (226, 232, 214), 1)
        for a, b in ((-112,-8), (112,4), (-2,-46), (104,-22), (10,46)): tree(p, *X(a, b), .85*k, (134, 150, 70))
        for i in range(5): a, b = X(80+i*6, 34-i*3); p.st([(a, b), (a+11, b+6)], 1, (120, 104, 46))
    add(800, lobby)
    # ---- 별을 묻은 사막 ----
    keep += [(1800, 800, 98*K, 66*K), (1690, 850, 34, 22), (1925, 845, 42, 30)]
    def desert():
        x, y = 1800, 852; X = lambda a, b: (x+a*K, y+b*K); c = (232, 194, 112); A, B, C, D = X(-92,-10), X(0,-112), X(34,12), X(94,-14)
        p.disc(x+20*K, y+4*K, 104*K, (186, 142, 76), 15*K); p.fill([A, B, C], c); p.fill([C, B, D], mul(c, .66)); n = 11
        for i in range(1, n):
            t = i/n; a, b, d = lerp(B, A, t), lerp(B, C, t), lerp(B, D, t); p.st([a, b, d], 1.1, taper=0, n=1)
            for j in range(i): u = lerp(a, b, (j+.5*(i % 2))/i); p.st([u, (u[0]+.3, u[1]+9*K)], .7, taper=0); u = lerp(b, d, (j+.5*(i % 2))/i); p.st([u, (u[0], u[1]+8*K)], .8, taper=0)
        p.hatch([B, D], [B, C], 30, .9, .1, 1, .4, .85); p.st([A, B, D], 2.4, taper=0, n=1); p.st([B, C], 1.8, taper=0, n=1); p.st([A, C, D], 1.6, taper=0, n=1)
        p.poly([X(-34,2), X(-34,-18), X(-24,-26), X(-13,-20), X(-13,7)], (212, 172, 96), 1.4); p.fill([X(-29,3), X(-29,-12), X(-23.5,-18), X(-18,-13), X(-18,5)], (50, 34, 26))
        for a in (-48, 8): tower(p, *X(a, 14), 3.6*K, 32*K, (216, 178, 104), (216, 178, 104), 0, 1.6)
        p.disc(*X(0,-112), 5*K, (250, 226, 140))
    add(868, desert)
    def oasis():
        pool(p, [(1902,846),(1922,836),(1950,842),(1946,856),(1916,860)], wat, 4)
        for a, b, q in ((1900,840,1.1), (1932,834,1.2), (1955,842,1.0), (1905,862,1.15), (1944,864,1.0)): palm(p, a, b, q)
    add(862, oasis)
    def bones():
        x, y = 1690, 862; b = (236, 222, 180)
        for i in range(6): a = x-26+i*10; h = 24-abs(i-2)*3; Q = [(a, y), (a-3, y-h*.7), (a+5, y-h)]; p.st(Q, 4.4, taper=2); p.st(Q, 2.4, b, 2)
        p.poly([(x+34,y+1), (x+33,y-11), (x+43,y-16), (x+54,y-9), (x+57,y), (x+46,y+3)], b, 1.3, 3); p.disc(x+45, y-7, 2.6, None)
    add(862, bones)
    for x, y, rx, h in ((1660,690,24,34),(1755,704,20,24),(1915,700,28,40),(1960,735,24,38),(1968,790,20,30),(1650,745,18,26)):
        if free(x, y-8, 6): keep.append((x, y-12, rx+4, h*.7)); add(y, lambda x=x, y=y, rx=rx, h=h: mesa(p, x, y, rx, h, (214, 160, 94), (196, 126, 76), .3, 1.15, 1.3))
    for _ in range(90):
        x, y = r.uniform(1625, 1990), r.uniform(700, 935)
        if free(x, y, 6) and inl(x, y, 16): keep.append((x, y, 17, 9)); add(y-20, lambda x=x, y=y: (p.st([(x-19, y+3), (x-7, y-5), (x+2, y-4), (x+18, y+3)], 1.4), p.hatch([(x-5, y-5), (x+14, y+1)], [(x+2, y+5), (x+16, y+6)], 5, .8)))
    # ---- 서로를 지키는 산 ----
    keep += [(860, 850, 92*K, 48*K)]
    def twin():
        k = min(K, 1.2); c = (178, 154, 114)
        mtn(p, 766, 886, 34*k, 46*k, c); mtn(p, 950, 886, 36*k, 50*k, c); mtn(p, 816, 890, 60*k, 138*k, c, sn); mtn(p, 906, 890, 62*k, 150*k, c, sn)
        for a, b in ((-68,-6), (-52,-20), (-40,-2), (-14,-8), (12,-10), (34,-4), (56,-22), (72,-6), (-24,-30), (24,-34)): tree(p, 860+a*k, 890+b*k, .72*k, (218, 148, 138), .78)
        x, y = 860, 893; p.poly([(x-25, y+5), (x-21, y-2), (x+21, y-2), (x+25, y+5)], (206, 190, 152), 1.2); p.poly([(x-16, y-2), (x-13, y-8), (x+13, y-8), (x+16, y-2)], (206, 190, 152), 1.2)
        for a, h in ((-19,-22), (-8,-32), (8,-30), (19,-20)): p.poly([(x+a-3, y-6), (x+a-2.4, y+h), (x+a+1, y+h-3), (x+a+2.8, y+h+1), (x+a+3, y-6)], (206, 190, 152), 1.2); p.fill([(x+a+.6, y-6.4), (x+a+.8, y+h-1), (x+a+2.4, y+h+2), (x+a+2.6, y-6.4)], (146, 130, 100))
    add(896, twin)
    # ---- 달이 잠긴 늪 ----
    keep.append((865, 1045, 92*K, 62*K))
    def academy():
        x, y = 862, 1092; k = min(K, 1.12)*.98; X = lambda a, b: (x+a*k, y+b*k); w, f = (186, 180, 150), (74, 92, 112)
        pool(p, [X(-120,2), X(-84,-26), X(-20,-34), X(60,-32), X(112,-12), X(122,10), X(70,30), X(-30,33), X(-96,22)], (92, 118, 112), 34)
        mesa(p, x, y+6*k, 62*k, 17*k, (138, 146, 92), (138, 118, 88), .27, 1.06, 1.3)
        for a, b, tw, th in ((-40,-14,6,44), (40,-14,6,48), (-22,-18,7,66), (22,-18,7,72), (0,-20,10,94)): tower(p, *X(a, b), tw*k, th*k, w, f, 3 if th > 60 else 2, 3.4, False, (206, 160, 70) if th > 90 else None)
        wallseg(p, x-52*k, x+52*k, y-5*k, 17*k, w); p.disc(*X(0,-50), 6.4*k, None); p.disc(*X(0,-50), 5*k, (236, 214, 140)); p.fill([X(-6,-5), X(-6,-13), X(0,-19), X(6,-13), X(6,-5)], (44, 34, 30))
        for a in (-52, 52): tower(p, *X(a, -2), 6.5*k, 30*k, w, f, 1, 3)
        mx, my = X(86, 6); p.disc(mx, my, 13*k, (240, 226, 168), 6*k); p.disc(mx+5*k, my-1.4*k, 10*k, (92, 118, 112), 4.8*k)          # 물에 잠긴 초승달
        for q in (-5, 3, 8): p.st([(mx-19*k, my+q), (mx, my+q+1), (mx+17*k, my+q)], .9, (62, 84, 80))
    add(1104, academy)
    for x, y, a, b in ((745,1030,32,12),(965,1010,34,13),(800,965,36,11),(930,955,28,10),(770,1122,30,10),(968,1088,26,10),(720,980,24,9)):
        if free(x, y, -4): keep.append((x, y, a+4, b+4)); add(y-14, lambda x=x, y=y, a=a, b=b: pool(p, [(x+a*math.cos(t)*(1+.25*math.sin(3*t+x)), y+b*math.sin(t)*(1+.2*math.cos(2*t+y))) for t in [2*math.pi*i/10 for i in range(10)]], (100, 124, 112), 5))
    # ---- 알로렌 제도 ----
    def isles():
        q = 1.0 if K == 1 else 1.18
        x, y = 1215, 975
        for a, b in ((-58,0), (-44,16), (54,10), (-20,24), (-66,-8)): palm(p, x+a, y+b, 1.05)
        for a, b, c in ((-30,-10,(84,128,132)), (0,-16,(184,108,60)), (28,-8,(84,128,132)), (-12,8,(184,108,60)), (22,14,(84,128,132))): house(p, x+a, y+b, 1.0*q, roof=c)
        x, y = 1415, 968; mtn(p, x-18, y+4, 38*q, 56*q, (158, 156, 98)); mtn(p, x+20, y+6, 32*q, 42*q, (158, 156, 98))
        for i in range(4): p.st([(x-8+i*2.4, y-26), (x-8+i*2.6, y+6)], 1.6, (214, 224, 208), 0)
        pool(p, [(x-26,y+10), (x-4,y+4), (x+22,y+9), (x+18,y+20), (x-14,y+21)], wat, 4)
        for a, b in ((-60,6), (-48,18), (50,14), (62,2), (36,22)): palm(p, x+a, y+b, 1.05)
        x, y = 1225, 1128
        for a, h in ((-34,34), (-8,44), (30,36)): tower(p, x+a, y-6, 5, h*q, (182, 116, 78), None, 1); cloud(p, x+a+7, y-12-h*q, .75, (222, 206, 172), n=3); cloud(p, x+a+18, y-22-h*q, .95, (222, 206, 172), n=3)
        for a, b, c in ((-56,4,(96,96,100)), (-22,0,(150,90,58)), (10,-2,(96,96,100)), (42,4,(150,90,58)), (-38,20,(96,96,100)), (0,18,(150,90,58)), (28,22,(96,96,100))): house(p, x+a, y+b, 1.08*q, (206, 168, 124), c)
        gx, gy = x+68, y-4
        for i in range(10): t = math.pi*i/5; p.st([(gx, gy), (gx+10*math.cos(t), gy+10*math.sin(t))], 3, taper=0)
        p.disc(gx, gy, 8, None); p.disc(gx, gy, 6.6, (190, 130, 70)); p.disc(gx, gy, 2.2, None)
        x, y = 1440, 1122; tower(p, x+34, y-2, 7.5*q, 62*q, (230, 212, 170), (176, 72, 48), 2, 1.7); lx, ly = x+34, y-2-62*q
        for g in (-1, 1): p.fill([(lx, ly+3), (lx+g*58, ly-9), (lx+g*58, ly+12)], (240, 214, 136)) if 0 else [p.st([(lx+g*13, ly+3+k*2), (lx+g*44, ly+3+k*8)], 1.3, (206, 150, 64), 2) for k in (-1, 0, 1)]
        for a, b in ((-46,-2), (-22,-10), (-4,8)): house(p, x+a, y+b, 1.05*q, roof=(84, 128, 132))
        for a, b in ((-62,10), (-30,18), (8,22), (56,14), (-56,-10)): palm(p, x+a, y+b, 1.05)
    ship_at = [(1610, 1040, 1.5), (1105, 1080, 1.1)]
    # ---- 숲·들 채우기 ----
    def fill(cx, cy, a, b, gap, fn, tries=2600, edge=14):
        pts = []
        for _ in range(tries):
            t, q = r.uniform(0, 6.283), math.sqrt(r.random()); x, y = cx+a*q*math.cos(t), cy+b*q*math.sin(t)
            if inl(x, y, edge) and free(x, y, 4) and all((x-u)**2+((y-v)*1.35)**2 > gap*gap for u, v in pts): pts.append((x, y)); add(y, lambda x=x, y=y: fn(x, y))
        keep.extend((x, y, 9, 6) for x, y in pts)
    g = s['gap']; B = 1.12 if K == 1 else 1.3
    fill(1180, 410, 212, 112, 18*g, lambda x, y: tree(p, x, y, B*r.uniform(.9, 1.15), r.choice([(206,122,48), (190,88,42), (218,158,68), (196,104,50)])))
    fill(600, 660, 168, 176, 18.5*g, lambda x, y: tree(p, x, y, B*r.uniform(.95, 1.25), r.choice([(112,134,62), (100,122,56), (128,146,70)])))
    fill(1620, 300, 330, 120, 25*g, lambda x, y: pine(p, x, y, 1.1*r.uniform(.85, 1.15), (120, 134, 108), sn), 700)
    fill(1830, 545, 170, 120, 26*g, lambda x, y: tree(p, x, y, r.uniform(.85, 1.1), (138, 154, 72)), 500)
    fill(860, 1060, 170, 130, 27*g, lambda x, y: deadtree(p, x, y, r.uniform(.8, 1.1)) if r.random() < .4 else (tuft(p, x, y, 1.9, (70, 80, 48)), tuft(p, x+6, y+2, 1.5)), 900)
    for cx, cy, a, b in ((1010,610,50,30), (1080,720,44,34), (980,760,40,30), (1420,590,50,30), (1470,760,36,50), (1010,500,44,20), (1120,810,40,22), (1380,480,40,26), (930,580,30,34), (1480,660,30,22), (700,900,50,50), (1180,590,36,16)): fill(cx, cy, a, b, 18*g, lambda x, y: tree(p, x, y, B*r.uniform(.85, 1.1), r.choice([(134,150,70), (122,138,64)])), 60)
    for x, y, w, h in ((960,395,26,34),(985,425,24,28),(935,430,26,32),(960,462,24,28),(905,470,22,26),(1000,700,24,28),(1130,592,24,26),(1040,580,24,28),(1420,452,24,30),(1390,445,22,24),(1262,600,24,26),(1070,560,26,30),(1105,572,24,26),(1290,585,28,32),(1325,598,22,24),(960,670,24,26),(1440,480,22,26),(1455,815,22,24)):
        if free(x, y-5, 4): keep.append((x, y-6, w, 14)); add(y, lambda x=x, y=y, w=w, h=h: mtn(p, x, y, w*1.2, h*1.2, (176, 166, 102)))
    for _ in range(260):      # 들판의 낮은 언덕선
        x, y = r.uniform(520, 1980), r.uniform(330, 1120)
        if inl(x, y, 24) and free(x, y, 16): keep.append((x, y, 20, 8)); q = r.uniform(.8, 1.5); add(y-40, lambda x=x, y=y, q=q: (p.st([(x-17*q, y+3), (x-6*q, y-4*q), (x+5*q, y-4*q), (x+17*q, y+3)], 1.1, (112, 96, 50)), p.hatch([(x+2*q, y-4*q), (x+15*q, y+2)], [(x+6*q, y+4), (x+17*q, y+6)], 5, .75, c=(112, 96, 50))))
    for _ in range(900):
        x, y = r.uniform(500, 1990), r.uniform(200, 1150)
        if inl(x, y, 12) and free(x, y, 3): add(y-30, (lambda x=x, y=y: rock(p, x, y, r.uniform(.6, 1))) if r.random() < .12 else (lambda x=x, y=y: tuft(p, x, y, r.uniform(.8, 1.2), (96, 84, 44))))
    for _, f in sorted(J, key=lambda q: q[0]): f()
    isles(); [ship(p, *q) for q in ship_at]; compass(p, 452, 1090, 66, (126, 78, 42), (226, 190, 120))
    # ---- 글자 ----
    gf = lambda z, k=2: ImageFont.truetype('C:/Windows/Fonts/batang.ttc', int(z*S), index=k); raw = lambda c: tuple(int(v) for v in c); dd = p.d; ink = s['ink']; lab = s['lab']
    def word(x, y, t, z, fill, halo, hw): dd.text((x*S, y*S), t, font=gf(z), fill=raw(fill), anchor='mm', stroke_width=int(hw*S), stroke_fill=raw(halo)); dd.text((x*S, y*S), t, font=gf(z), fill=raw(fill), anchor='mm', stroke_width=int(.35*S), stroke_fill=raw(fill))
    cf0 = p.cf; p.cf = lambda c: c
    for k, (x, y) in LPOS.items():
        t = NAMES[k]; z = 25 if lab != 'ribbon' else 24; w = gf(z).getlength(t)/S/2
        if lab in ('tag', 'ribbon'):
            c = (244, 226, 180); h = 17
            if lab == 'ribbon':
                for q in (-1, 1): p.poly([(x+q*(w+4), y-h+7), (x+q*(w+32), y-h+7), (x+q*(w+22), y+5), (x+q*(w+32), y+h+7), (x+q*(w+4), y+h+7)], mul(c, .78), 1.3)
            p.poly([(x-w-13, y-h), (x+w+13, y-h), (x+w+13, y+h), (x-w-13, y+h)], c, 1.6); dd.text((x*S, y*S), t, font=gf(z), fill=raw(ink), anchor='mm', stroke_width=1, stroke_fill=raw(ink))
        elif lab == 'gold': word(x, y, t, 26, (250, 214, 130), (34, 22, 14), 3.2)
        else: word(x, y, t, 26, (50, 28, 14), mixc(s['paper'], (255, 240, 205), .45), 3)
    x, y = 1840, 1105; big = (250, 214, 130) if lab == 'gold' else (64, 32, 16); halo = (34, 22, 14) if lab == 'gold' else mixc(s['paper'], (255, 240, 205), .3)
    word(x, y, NAMES['world'], 92, big, halo, 3)
    for q in (-1, 1): p.st([(x+q*8, y+64), (x+q*70, y+58), (x+q*130, y+66), (x+q*178, y+58), (x+q*166, y+50)], 3, big)
    p.poly([(x, y+57), (x+7, y+64), (x, y+71), (x-7, y+64)], big, 0)
    if s.get('frame'):
        for k, w in ((0, 5), (9, 1.6)): a, b, c, e = 262+k, 2138-k, 52+k, 1298-k; p.st([(a,c), (b,c), (b,e), (a,e), (a,c)], w, (110, 58, 32), 0, 1)
        for a, b in ((262,52), (2138,52), (262,1298), (2138,1298)): p.disc(a, b, 17, None); p.disc(a, b, 15, (190, 138, 66)); p.disc(a, b+3, 5.4, None, 4.4); [p.disc(a+u, b+v, 2, None) for u, v in ((-6,-2), (-2.2,-6), (2.2,-6), (6,-2))]
    # ---- 종이 질감·찢긴 옆·바탕 ----
    out = np.asarray(im.resize((W, H), Image.LANCZOS), np.float32); rg = np.random.default_rng(no)
    big_n = noise(420, 31+no, 5); fib = noise(7, 41, 2); ver = ndi.zoom(np.random.default_rng(5).random((H//40+2, W)).astype(np.float32), (40, 1), order=1)[:H, :W]
    L0, R0 = 222+(noise(60, 51, 4)[:, :1]-.5)*46+(noise(9, 52, 2)[:, :1]-.5)*14, 2178+(noise(60, 53, 4)[:, :1]-.5)*46+(noise(9, 54, 2)[:, :1]-.5)*14; e = np.minimum(xx-L0, R0-xx)
    t = 1+(big_n-.5)*.42+(fib-.5)*.16+(ver-.5)*.05+rg.normal(0, .016, (H, W)); t *= 1-.45*np.exp(-np.clip(e, 0, None)/70)-.20*np.exp(-np.clip(np.minimum(yy, H-yy), 0, None)/60)
    t *= 1.10-.22*(((xx-W/2)/1000)**2+((yy-H/2)/700)**2); warm = np.clip(1-t, 0, .5)[..., None]; out = out*t[..., None]*(1-warm*np.array([0, .25, .55]))
    out *= 1-.5*np.exp(-np.clip(e, 0, None)/4)[..., None]; a = np.clip(e+.5, 0, 1)[..., None]
    lea = noise(16, 61, 3); sh = np.exp(-np.clip(-e, 0, None)/34); bg = np.array(s['bg'], np.float32)*(.72+.55*lea+.2*noise(200, 62))[..., None]*(1-.62*sh)[..., None]; out = out*a+bg*(1-a)
    OUT.mkdir(parents=True, exist_ok=True); Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(OUT/f'2차_{no}.png'); print(no, 'ok', len(J))
if __name__ == '__main__':
    for k in sys.argv[1:]: draw(int(k))
