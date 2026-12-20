"""19-0 3차: 가는 펜선 + 갈색 번짐 명암 + 바탕 물감만. 사물에는 색을 거의 넣지 않음.
층 셋(먹선·명암·옅은 물감)을 따로 그리고 끝에 양피지에 얹는다. 단위 = 2400×1350, S배로 그림. 모든 그림은 여기서 새로 그림."""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, S = 2400, 1350, 3
def lerp(a, b, t): return (a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t)
def smooth(P, n=6, closed=False):
    P = list(P)
    if len(P) < 3: return P
    Q = [P[-1]]+P+[P[0], P[1]] if closed else [P[0]]+P+[P[-1]]; o = []
    for i in range(1, len(Q)-2):
        a, b, c, d = Q[i-1:i+3]
        for k in range(n): t = k/n; o.append(tuple(.5*(2*b[j]+(c[j]-a[j])*t+(2*a[j]-5*b[j]+4*c[j]-d[j])*t*t+(3*b[j]-a[j]-3*c[j]+d[j])*t**3) for j in (0, 1)))
    if not closed: o.append(P[-1])
    return o
def at(P, t):
    L = [math.dist(a, b) for a, b in zip(P, P[1:])]; r = max(0, min(1, t))*sum(L)
    for a, b, l in zip(P, P[1:], L):
        if r <= l and l > 0: return lerp(a, b, r/l)
        r -= l
    return P[-1]
def inside(Q, x, y):
    k = False; j = Q[-1]
    for i in Q:
        if (i[1] > y) != (j[1] > y) and x < (j[0]-i[0])*(y-i[1])/(j[1]-i[1])+i[0]: k = not k
        j = i
    return k
def noise(cell, seed, octv=4, h=H, w=W):
    r = np.random.default_rng(seed); o = np.zeros((h, w), np.float32); a = 1; t = 0
    for k in range(octv):
        c = max(2, int(cell/2**k)); g = r.random((h//c+4, w//c+4)).astype(np.float32); o += a*np.asarray(Image.fromarray(g).resize((g.shape[1]*c, g.shape[0]*c), Image.BICUBIC))[:h, :w]; t += a; a *= .5
    return o/t
class Ink:
    def __init__(s, seed=1):
        z = (W*S, H*S); s.I, s.D, s.A = (Image.new('L', z, 0) for _ in range(3)); s.T = Image.new('RGB', z, 0)
        s.di, s.dd, s.da, s.dt = (ImageDraw.Draw(q) for q in (s.I, s.D, s.A, s.T)); s.r = random.Random(seed); s.n = noise(9*S, 77, 3, 600, 600)
    def j(s, p, a): return (p[0]+s.r.uniform(-a, a), p[1]+s.r.uniform(-a, a))
    def px(s, P): return [(x*S, y*S) for x, y in P]
    def body(s, P, tint=None, a=.5, sh=None):
        """앞 물체가 뒤를 가림: 먹선·명암 지우고, 옅은 물감과 명암(sh(X,Y) 0–1)을 놓음"""
        Q = s.px(P); s.di.polygon(Q, fill=0); s.da.polygon(Q, fill=int(255*a) if tint else 0)
        if tint: s.dt.polygon(Q, fill=tuple(int(v) for v in tint))
        if sh is None: s.dd.polygon(Q, fill=0)
        elif isinstance(sh, (int, float)): s.dd.polygon(Q, fill=int(255*sh))
        else: s.grad(P, sh)
    def grad(s, P, fn, add=False):
        Q = s.px(P); x0, y0 = int(min(q[0] for q in Q)), int(min(q[1] for q in Q)); x1, y1 = int(max(q[0] for q in Q))+2, int(max(q[1] for q in Q))+2; w, h = x1-x0, y1-y0
        m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).polygon([(a-x0, b-y0) for a, b in Q], fill=255); Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float32)/S
        nz = np.take(np.take(s.n, np.arange(y0, y1) % 600, 0), np.arange(x0, x1) % 600, 1); v = np.clip(fn(X, Y)*(.55+.9*nz), 0, 1)*255
        if add: v = np.maximum(v, np.asarray(s.D.crop((x0, y0, x1, y1))))
        s.D.paste(Image.fromarray(v.astype(np.uint8)), (x0, y0), m)
    def tint(s, P, c, a=.5): Q = s.px(P); s.da.polygon(Q, fill=int(255*a)); s.dt.polygon(Q, fill=tuple(int(v) for v in c))
    def smudge(s, x, y, rx, ry, v=.4): s.grad([(x+1.6*rx*math.cos(t*.3142), y+1.6*ry*math.sin(t*.3142)) for t in range(20)], lambda X, Y: v*np.exp(-((X-x)/rx)**2-((Y-y)/ry)**2)*1.1, True)
    def rib(s, P, w, taper=1, n=5):
        Q = smooth(P, n); m = len(Q)
        if m == 2: Q = [lerp(Q[0], Q[1], t) for t in (0, .33, .67, 1)]; m = 4
        A, B = [], []; f = s.r.uniform(0, 6)
        for i, (x, y) in enumerate(Q):
            a, b = Q[max(0, i-1)], Q[min(m-1, i+1)]; dx, dy = b[0]-a[0], b[1]-a[1]; l = math.hypot(dx, dy) or 1; t = i/(m-1)
            k = {0: 1, 1: .28+.72*math.sin(math.pi*t)**.6, 2: (1-t)**.6*.85+.15, 3: t**.6*.85+.15}[taper]*w*.5*(1+.16*math.sin(i*1.7+f) if taper else 1); A.append((x-dy/l*k, y+dx/l*k)); B.append((x+dy/l*k, y-dx/l*k))
        return A+B[::-1]
    def st(s, P, w=1.0, v=1.0, taper=1, n=5, jit=0):
        if jit: P = [P[0]]+[s.j(p, jit) for p in P[1:-1]]+[P[-1]]
        if len(P) > 1: s.di.polygon(s.px(s.rib(P, w*(.86 if w < 3 else 1), taper, n)), fill=int(255*v))
    def tube(s, P, w, tint=None, a=.5, lw=1.0, sh=None, n=6, taper=0):
        """속이 빈 굵은 줄(뼈·강·다리)"""
        s.st(P, w+2*lw, 1, taper, n); s.body(s.rib(P, w, taper, n), tint, a, sh)
    def poly(s, P, w=1.0, tint=None, a=.5, sh=None, sm=0, v=1.0):
        if sm: P = smooth(P, sm, True)
        s.body(P, tint, a, sh); w and s.line(list(P)+[P[0]], w, v)
    def line(s, P, w=1.0, v=1.0): s.st(P, w, v, 0, 1)
    def blk(s, P, v=.92): s.di.polygon(s.px(P), fill=int(255*v))
    def disc(s, x, y, rx, ry=None, v=.92): ry = ry or rx; s.di.ellipse([(x-rx)*S, (y-ry)*S, (x+rx)*S, (y+ry)*S], fill=int(255*v))
    def oval(s, x, y, rx, ry, w=1, tint=None, a=.5, sh=None, wob=0): s.poly([(x+rx*math.cos(t*.2618)*(1+wob*math.sin(t*1.9+x)), y+ry*math.sin(t*.2618)*(1+wob*math.cos(t*1.3+y))) for t in range(24)], w, tint, a, sh)
    def hatch(s, A, B, n, w=.6, v=.7, lo=.4, hi=.95, a=0, b=1):
        for i in range(n): t = a+(b-a)*(i+.5+s.r.uniform(-.35, .35))/n; p, q = at(A, t), at(B, t); e = lerp(p, q, s.r.uniform(lo, hi)); s.st([p, s.j(lerp(p, e, .5), .5), e], w, v, 2, 3)
    def rippl(s, x, y, l, v=.55): s.st([(x-l, y), (x-l*.3, y-1), (x+l*.3, y+.7), (x+l, y)], .7, v)
# ---------------- 네모 판(6차) ----------------
BLOCK = [False]
def step(P, g, closed=False):
    """선을 g 칸 격자의 계단으로"""
    Q = []
    for x, y in P:
        c = (round(x/g)*g, round(y/g)*g)
        if not Q or c != Q[-1]:
            if Q and c[0] != Q[-1][0] and c[1] != Q[-1][1]: Q.append((c[0], Q[-1][1]))
            Q.append(c)
    return Q
def cube(p, x, y, w, h, tint, a=.5, dark=.2, lw=1.05):
    """앞·옆·윗면이 보이는 블록. x = 가운데, y = 밑, w = 반너비"""
    l, m, q, d = x-w, x+w*.42, x+w, w*.42; t = y-h; lt = tuple(min(255, v*1.16+10) for v in tint) if tint else None
    p.poly([(l,y), (l,t), (m,t), (m,y)], lw, tint, a, dark); p.poly([(m,y), (m,t), (q,t-d), (q,y-d)], lw, tint, a, min(.85, dark+.42)); p.poly([(l,t), (l+w*.58,t-d), (q,t-d), (m,t)], lw, lt, a, dark*.15)
    for _ in range(int(w*h/22)): u, v, e = p.r.uniform(l+1, m-3), p.r.uniform(t+1.5, y-2), p.r.uniform(1.6, 3); p.line([(u, v), (u+e, v), (u+e, v+e*.7)], .5, .5)
# ---------------- 자연물 ----------------
def ridges(p, cx, top, base, w0, w1, n, amp=5, sh=.6, pw=1.15, sc=1.0):
    """바위 능선 줄기: 구불구불한 등줄기마다 오른쪽이 그늘"""
    r = p.r; O = list(range(n)); r.shuffle(O)
    for k in O:
        t = (k+.5+r.uniform(-.3, .3))/n*2-1; q0 = r.choice((.02, r.uniform(.05, .5))); q1 = r.uniform(max(.55, q0+.25), 1.0); m = max(4, int((q1-q0)*9)); G = []; dr = 0
        for i in range(m+1): q = q0+(q1-q0)*i/m; dr = dr*.6+r.uniform(-amp, amp); G.append((cx+t*(w0+(w1-w0)*q**pw)+dr*(.35+q), top+(base-top)*q))
        wd = lambda y: (w0+(w1-w0)*((y-top)/(base-top))**pw)/n*1.5; E = [(x+wd(y), y+wd(y)*.45) for x, y in G]; ym = G[-1][1]; y0 = G[0][1]
        p.grad(G+E[::-1], lambda X, Y: sh*np.clip(1.15-.75*(Y-y0)/max(8, ym-y0), .15, 1), True); p.st(G, r.uniform(1.1, 1.9)*sc, .95, 2, 5)
        for i in range(int((ym-y0)/3.2)): u = at(G, r.uniform(0, .9)); v = r.uniform(.35, 1.0)*wd(u[1]); p.st([u, (u[0]+v*.5, u[1]+v*.28), (u[0]+v, u[1]+v*.75)], .6*sc, .72, 2)
        if r.random() < .7: u = at(G, r.uniform(.3, .7)); g = r.choice((-1, 1)); p.st([u, p.j((u[0]+g*9, u[1]+7), 1.5), p.j((u[0]+g*15, u[1]+20), 2)], 1.0*sc, .85, 2)
def crag(p, f, hs, wmin=16, wmax=34, tint=(150, 120, 92), a=.34, feet=True, lip=True):
    """둥글게 튀어나온 바위 덩이가 겹친 벼랑. f = 윗선(왼→오), hs(t) = 그 자리 깊이"""
    r = p.r; L = sum(math.dist(u, v) for u, v in zip(f, f[1:])); C = []; s = 0
    while s < L: d = r.uniform(wmin, wmax); C.append((s/L, min(1, (s+d)/L))); s += d
    r.shuffle(C); C.sort(key=lambda c: round(hs((c[0]+c[1])/2)/18+r.uniform(-.6, .6)), reverse=True)
    for t0, t1 in C:
        h = hs((t0+t1)/2)*r.uniform(.90, 1.10)
        u, v = at(f, t0), at(f, t1); w = max(6, abs(v[0]-u[0])); h *= max(.30, min(1, 1.25*w/(math.dist(u, v)+.1)))      # 가파른 옆 해안은 얕게
        if h < 5: continue
        m = at(f, (t0+t1)/2); k = [r.uniform(-.12, .12) for _ in range(8)]
        A = [u, (u[0]-w*(.08+k[0]), u[1]+h*.24), (u[0]+w*k[1], u[1]+h*.50), (u[0]-w*(.10+k[2]), u[1]+h*.76), (u[0]+w*(.02+k[3]*.5), u[1]+h*.98)]
        B = [v, (v[0]+w*(.10+k[4]), v[1]+h*.22), (v[0]+w*k[5], v[1]+h*.46), (v[0]+w*(.12+k[6]), v[1]+h*.72), (v[0]-w*(.04+k[7]*.5), v[1]+h*.94)]; A, B = smooth(A, 5), smooth(B, 5); bot = [A[-1], ((A[-1][0]+B[-1][0])/2, max(A[-1][1], B[-1][1])+min(h*.07, 5)), B[-1]]; P = [u, m, v]+B[1:]+smooth(bot, 6)[::-1]+A[::-1]      # 둥근 밑선까지 칠함
        p.body(P, tint, a, lambda X, Y: np.clip(.04+.85*np.clip((X-u[0]-w*.35)/(w*.75), 0, 1)**1.3+.42*np.clip(1-(Y-m[1])/(h*.22), 0, 1)+.28*np.clip((Y-m[1]-h*.62)/(h*.4), 0, 1), 0, .92))
        n = max(3, int(w/4.2))
        for i in range(n):      # 덩이 굴곡을 따라 휘는 결
            q = (i+r.uniform(.2, .8))/n; s0 = r.uniform(0, .55); s1 = min(1, s0+r.uniform(.22, .5)); bow = math.sin(math.pi*q)*w*.10; G = [lerp(at(A, z), at(B, z), q+r.uniform(-.03, .03)) for z in (s0, (s0+s1)/2, s1)]; G[1] = (G[1][0]+bow*r.uniform(-.6, 1), G[1][1]); p.st(G, r.uniform(.6, 1.15), .85, 2)
        for i in range(int(h/15)+1):    # 덩이를 가르는 휜 금
            z = r.uniform(.15, .9); c, e = at(A, z), at(B, min(1, z+r.uniform(-.06, .12))); g0 = r.uniform(0, .4); g1 = r.uniform(g0+.25, 1); Q = [lerp(c, e, g0), lerp(c, e, (g0+g1)/2), lerp(c, e, g1)]; Q[1] = (Q[1][0], Q[1][1]+h*r.uniform(.02, .07)); p.st(Q, 1.0, .9, 2); p.hatch(smooth(Q, 4), [(x+1.5, y+h*.10+2) for x, y in smooth(Q, 4)], int(w/4)+2, .55, .75)
        p.st(A, 1.25, .95, 2); p.st(B, 2.0, 1, 1); p.st(bot, 1.1, .8)
        if feet and r.random() < .6: rock(p, lerp(A[-1], B[-1], r.random())[0], max(A[-1][1], B[-1][1])+3, r.uniform(.4, .85))
    if lip: p.st(f, 1.5, 1, 0, 1); p.hatch(f, [(x+.6, y+5) for x, y in f], int(L/3.2), .6, .8, .3, 1)
def crust(p, P, s, base=None, tint=None, a=.3, lw=.95, dens=1.0):
    """면을 작은 바위 덩이로 채움(위→아래로 겹침)"""
    r = p.r; xs, ys = [q[0] for q in P], [q[1] for q in P]; y = min(ys)+s*.7; base = base or (lambda X, Y: .15+0*X)
    while y < max(ys)+s*.3:
        x = min(xs)+r.uniform(0, s)
        while x < max(xs):
            w, h = s*r.uniform(.6, 1.15), s*r.uniform(.6, 1.05); E = smooth([(x-w*.62, y+h*.42), (x-w*.56, y-h*r.uniform(.0, .2)), (x-w*r.uniform(.15, .35), y-h*r.uniform(.42, .6)), (x+w*r.uniform(.1, .3), y-h*r.uniform(.4, .58)), (x+w*.55, y-h*r.uniform(0, .2)), (x+w*.62, y+h*.45)], 4)
            if r.random() < dens and all(inside(P, *q) for q in E[::3]):
                p.body(E, tint, a, lambda X, Y: np.clip(base(X, Y)+.50*np.clip((X-x)/(w*.6), 0, 1)+.34*np.clip((Y-y)/(h*.5), 0, 1)-.08, 0, .95)); p.st(E, lw, .92, 0, 1); p.st(E[len(E)//2:], lw*1.5, .95, 1, 1); p.hatch([(x+w*.1, y-h*.3), (x+w*.5, y)], [(x+w*.1, y+h*.3), (x+w*.5, y+h*.4)], max(2, int(w/4)), .55, .75)
            x += w*r.uniform(.85, 1.15)
        y += s*.52
def mtn(p, x, y, w, h, dark=1.0, snow=False, v=1.0):
    r = p.r; k = [r.uniform(-.06, .06) for _ in range(8)]; px = x+k[0]*w; bk = BLOCK[0]
    L = [(x-w*1.12, y+h*.05), (x-(.80+k[1])*w, y-h*.20), (x-(.48+k[2])*w, y-h*(.56+k[3])), (x-(.22+k[1])*w, y-h*.86)]; R = [(px, y-h), (px+.17*w, y-h*.90), (x+(.44+k[4])*w, y-h*(.60+k[5])), (x+(.74+k[6])*w, y-h*.26), (x+w*1.12, y+h*.04)]; P = smooth(L+R, 6); P = step(P, 8 if h > 100 else 5) if bk else P; y0 = y-h; big = h > 100
    rg = [(px, y0), (px-.05*w, y0+.16*h), (px+.05*w, y0+.34*h), (px-.07*w, y0+.52*h), (px+.02*w, y0+.72*h)]     # 가운데 등줄기
    def sh(X, Y):
        q = np.clip((Y-y0)/h, 0, 1.1); u = (X-px)/w; rise = np.clip((q-.05)/.10, 0, 1); fall = np.clip((.98-q)/.55, 0, 1)**.75; half = .10+.62*q; body = np.clip(1.08-(np.abs(u-.04)/half)**1.7, 0, 1); lit = 1-.85*np.exp(-((u+.10+.20*q)/(.045+.05*q))**2)
        return .80*dark*body*rise*fall*lit*(.72 if snow else 1)*(.6 if big else 1)
    p.body(P, None, 0, sh)
    if snow:
        A, B = at(P, .30), at(P, .70); n = 7; Z = [(lerp(A, B, i/n)[0], lerp(A, B, i/n)[1]+(h*.10 if i % 2 else -h*.04)+r.uniform(-2, 2)) for i in range(1, n)]; T = [q for q in P if q[1] < min(A[1], B[1])]; p.tint([A]+T+[B]+Z[::-1], (236, 230, 206), .62)
    if big: ridges(p, px, y0+5, y, 2, w*.92, 10, 4, .7, 1.0)
    for i in range(int(h*(1.0 if big else 2.1))):       # 비탈을 따라 흐르는 잔 펜선: 왼쪽은 왼쪽 아래로, 오른쪽은 오른쪽 아래로
        q = r.uniform(.09, .80); c = r.uniform(-.62, .74)*(q+.04); g = 1 if c > -.06 else -1; e = px+c*w; f = y0+q*h; l = w*r.uniform(.06, .17)
        if inside(P, e+g*l, f+l*.8): p.st([(e, f), (e+g*l*.45, f+l*.30), (e+g*l, f+l*.80)], r.uniform(.55, .85), .82*(1-.55*q)*v, 2)
    p.st(rg, 1.25, .95*v, 2); p.st([rg[1], (px-.16*w, y0+.34*h), (px-.22*w, y0+.50*h), (px-.36*w, y0+.66*h)], .85, .85*v, 2); p.st([rg[2], (px+.20*w, y0+.46*h), (px+.24*w, y0+.62*h)], .85, .85*v, 2)
    for i in range(int(w/5)): e = x+r.uniform(-.95, .9)*w; f = y+h*r.uniform(-.10, .05); p.st([(e, f), (e+w*.07, f-h*.015), (e+w*.13, f+h*.01)], .55, .5*v, 2)
    if bk: p.line(P, 1.5, .95*v); p.line(P[len(P)//2:], 2.1, v); return
    p.st(L+[R[0]], 1.35, .92*v, 3); p.st([P[len(P)*3//8]]+R, 2.5, v, 2, 7)
def dome(p, x, y, s, tint=None, a=.3, dark=1.0):
    """우산 꼴 둥근 나무"""
    if BLOCK[0]:
        s *= p.r.uniform(.88, 1.14); p.smudge(x+3*s, y+.4*s, 10*s, 2.8*s, .6); p.poly([(x-2.2*s,y), (x-2.2*s,y-5*s), (x+1.2*s,y-5*s), (x+1.2*s,y)], .9, (120,88,58), .6, .35); c = tint or (112,124,60)
        cube(p, x, y-4*s, 8.6*s, 7.4*s, c, min(.8, a+.25), .30); cube(p, x+.4*s, y-11.4*s, 5*s, 4.4*s, c, min(.8, a+.25), .16); return
    r = p.r; s *= r.uniform(.84, 1.2); dark *= .86; w = 10*s; h = 14*s*r.uniform(.9, 1.12); b = y-4.2*s; tl = r.uniform(-.12, .12); p.smudge(x+3*s, y+.4*s, 10*s, 2.8*s, .7); warm = tint and tint[0] > tint[1]+30
    for q in (-1.3, 1.4): p.st([(x+q*1.7*s, y+.8*s), (x+q*.8*s, b-1*s)], .9, 1, 0)
    p.st([(x+.6*s, y), (x+.4*s, b)], 1.5*s, .85, 0)
    T = smooth([(x-w*.94, b+.4*s), (x-w*1.02, b-h*.26), (x-w*.70, b-h*.66), (x+w*tl, b-h), (x+w*.64, b-h*.72), (x+w*1.0, b-h*.30), (x+w*.96, b+.2*s)], 5); B = [(x+w*(.96-1.9*i/8), b+(.4 if i % 2 else 2.3)*s) for i in range(9)]; P = T+B
    p.body(P, tint, a*(.72 if warm else .42), lambda X, Y: dark*np.clip(.02+1.05*np.clip((Y-(b-h*.74))/(h*.80), 0, 1)**1.1+.46*np.clip((X-x+w*.1)/w, 0, 1)**1.4-.26*np.clip((x-X)/w, 0, 1), 0, .97))
    for i in range(int(20*s)): q = r.uniform(-.86, .92); g = b-h*r.uniform(.0, .52)*(1-abs(q)*.3); p.st([(x+q*w, g), (x+q*w*.95, g-h*.08), (x+q*w*.84, g-h*.17)], .62, .85, 2)
    for i in range(5): q = r.uniform(-.5, .6); g = b-h*r.uniform(.5, .82)*(1-abs(q)*.3); p.st([(x+q*w-1.5*s, g+.8*s), (x+q*w, g-.3*s), (x+q*w+1.6*s, g+.9*s)], .5, .5)
    p.st(T, .95, .95, 0, 1); p.st(B, 1.15, .95, 0, 1); p.st(T[len(T)//2:], 1.7, 1, 1, 1)
def cyp(p, x, y, s, tint=None, a=.3, snow=False):
    """잎 꼴 뾰족 나무"""
    if BLOCK[0]:
        p.smudge(x+2*s, y, 6*s, 1.8*s, .5); p.poly([(x-1.2*s,y), (x-1.2*s,y-3*s), (x+.8*s,y-3*s), (x+.8*s,y)], .8, (110,82,56), .6, .4); c = (236,236,226) if snow else (tint or (100,116,62))
        for w, h, o in ((5.6,4.6,2.4), (4.2,4.6,7.2), (2.7,4.6,12)): cube(p, x, y-o*s, w*s, h*s, c, .6, .26, .9)
        return
    w, h = 4.6*s, 19*s; p.smudge(x+2*s, y, 5*s, 1.6*s, .5); P = smooth([(x-w*.5, y-1), (x-w, y-h*.34), (x-w*.5, y-h*.74), (x, y-h), (x+w*.5, y-h*.74), (x+w, y-h*.34), (x+w*.5, y-1)], 4)
    p.body(P, (236, 232, 214) if snow else tint, .6 if snow else a, lambda X, Y: np.clip(.18+.8*np.clip((X-x+w*.25)/w, 0, 1)+.25*np.clip((Y-y+h*.5)/h, 0, 1), 0, .85))
    for i in range(int(5*s)): b = y-h*p.r.uniform(.08, .8); p.st([(x+p.r.uniform(-.4, .7)*w, b), (x+p.r.uniform(-.2, .8)*w, b-h*.1)], .55, .65, 2)
    p.line(P, 1.0, .95); p.line([(x, y-1), (x, y+1.6*s)], 1.2)
def palm(p, x, y, s):
    k = p.r.choice((-1, 1)); T = (x+5*k*s, y-18*s); p.smudge(x, y, 5*s, 1.5*s, .4); p.tube([(x, y), (x+k*s, y-9*s), T], 1.1*s, None, .5, .7)
    for a in (-200, -165, -125, -80, -40, -5, 25): t = math.radians(a); e = (T[0]+11*s*math.cos(t), T[1]+8*s*math.sin(t)+5*s); m = (T[0]+6.5*s*math.cos(t), T[1]+6*s*math.sin(t)-2*s); p.st([T, m, e], 2.5*s**.5, .85, 2); [p.st([lerp(T, m, .9), (lerp(T, m, .9)[0]+q, lerp(T, m, .9)[1]+3*s)], .6, .8, 2) for q in (-1, 1)]
def snag(p, x, y, s):
    p.st([(x, y), (x-s, y-10*s), (x+s, y-20*s)], 2.2*s, .95, 2)
    for a, b, e in ((-9, -8, -17), (8, -11, -20), (-6, -14, -23), (5, -16, -25)): p.st([(x, y+b*s), (x+a*.6*s, y+(b-3)*s), (x+a*s, y+e*s)], 1.1*s, .9, 2)
def rock(p, x, y, s):
    if BLOCK[0]: cube(p, x, y, 5.6*s, 5*s, (178,164,138), .35, .2, 1.0); return
    r = p.r; P = smooth([(x-7*s, y), (x-6.4*s, y-4.6*s), (x-2.4*s, y-7.6*s), (x+3*s, y-7*s), (x+7*s, y-3.6*s), (x+8*s, y)], 4); p.smudge(x+3*s, y, 9*s, 2*s, .4); p.body(P, None, 0, lambda X, Y: np.clip((X-x)/(7*s)+.25, 0, 1)*.75); p.line(P, 1.1); p.st([(x-2*s, y-7*s), (x+.6*s, y-4*s), (x, y-.6*s)], .7, .8)
    for i in range(3): a = x+r.uniform(1, 6)*s; p.st([(a, y-4*s), (a+1*s, y-.8*s)], .55, .65, 2)
def tuft(p, x, y, s=1, v=.6):
    for a in (-3, -1, 1.2, 3.4): p.st([(x+a*.35*s, y), (x+a*s, y-p.r.uniform(3, 5.4)*s)], .65, v, 2)
def dune(p, x, y, s):
    p.grad([(x-4*s, y-5*s), (x+6*s, y-6*s), (x+20*s, y+3*s), (x+6*s, y+6*s)], lambda X, Y: .42*np.exp(-((X-x-6*s)/(9*s))**2-((Y-y)/(5*s))**2), True); p.st([(x-18*s, y+2.5*s), (x-8*s, y-2*s), (x, y-6*s), (x+7*s, y-3*s), (x+19*s, y+2*s)], 1.1, .85)
    for i in range(6): a = x+(1+i*2.6)*s; p.st([(a, y-(5.4-i*.8)*s), (a-1.6*s, y+.5*s), (a+1*s, y+(3.4)*s)], .55, .6, 2)
def water(p, pts, tint=(104, 132, 112), a=.78, rip=12, bank=True, sm=6, deep=True):
    Q = smooth(pts, sm, True) if sm else pts; Q = step(Q+[Q[0]], 4) if BLOCK[0] else Q; xs, ys = [q[0] for q in Q], [q[1] for q in Q]; x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys); r = p.r; t = tuple(v*.80 for v in tint) if deep else tint; p.__dict__.setdefault('wtint', set()).add(tuple(int(v) for v in t)); p.body(Q, t, a, lambda X, Y: .46*np.clip(1-(Y-y0)/(y1-y0)*2.2, 0, 1)+.16)
    for _ in range(int((x1-x0)*(y1-y0)/(7.5 if deep else 40))):
        u, v, l = r.uniform(x0, x1), r.uniform(y0, y1), r.uniform(1.6, 4.4)
        if inside(Q, u-l, v) and inside(Q, u+l, v): p.st([(u-l, v+.4), (u, v-.5), (u+l, v+.4)], r.uniform(.6, 1.0), r.uniform(.45, .85), 1, 2)
    if bank: p.line(Q+[Q[0]], 1.5); up = [q for q in Q if q[1] < y0+(y1-y0)*.45]; up.sort(); p.hatch(up, [(u, v+6) for u, v in up], int((x1-x0)/2.6), .7, .85)
    return Q
def mesa(p, x, y, rx, h, ry=.34, flare=1.12, dens=1.0, tint=None, a=.4, rk=(150, 120, 92), ra=.34):
    """바위 덩이 벼랑에 얹힌 고원. y = 밑. (가운데 x, 윗면 y) 돌려줌"""
    r = p.r; ty = y-h; n = 48; T = []; am = min(.10, 6/rx+.02); f0 = r.uniform(0, 6)
    for i in range(n): t = 2*math.pi*i/n; k = 1+am*math.sin(3*t+f0)+am*.7*math.sin(7*t+f0*2)+r.uniform(-am, am)*.5; T.append((x+rx*k*math.cos(t), ty+rx*ry*k*math.sin(t)))
    f = T[:n//2+1][::-1]; T = step(T+[T[0]], 5) if BLOCK[0] else T; f = step(f, 5) if BLOCK[0] else f; p.smudge(x+rx*.2, y+rx*ry*.7, rx*1.2, rx*ry*.8, .65); B = [(x+(q[0]-x)*1.02, q[1]+h*.8) for q in f]; p.body(f+B[::-1], (150, 122, 92), .34, .55)
    crag(p, f, lambda t: h*(.80+.22*math.sin(math.pi*t)), max(9, rx*.22), max(15, rx*.46), rk, ra, lip=False); p.body(T, tint, a*.7, lambda X, Y: .30*np.clip((X-x)/rx, 0, 1)*np.clip((Y-ty)/(rx*ry), 0, 1)); p.st(T+[T[0]], 1.35, 1, 0, 1); p.hatch(f, [(q[0], q[1]+5) for q in f], int(rx/1.7), .65, .85, .3, 1); p.hatch(f, [(q[0], q[1]-4) for q in f], int(rx/2.6), .55, .65)
    for i in range(int(rx/6)): t = r.uniform(0, 6.28); q = r.uniform(.2, .8); tuft(p, x+rx*q*math.cos(t), ty+rx*ry*q*math.sin(t), .6)
    for i in range(int(rx/9)): t = r.uniform(.1, .9); e = at(f, t); rock(p, e[0], e[1]+h*(.86+.2*math.sin(math.pi*t))+r.uniform(0, 5), r.uniform(.4, .9))
    return x, ty
def cloud(p, x, y, s, n=5, v=.8):
    if BLOCK[0]:
        for a, c, w, h in ((-9, 0, 9, 6), (6, 1, 11, 7), (-1, -5, 9, 6)): cube(p, x+a*s, y+c*s, w*s, h*s, (240,236,222), .7, .1, .9)
        return
    L = [(x+(i-(n-1)/2)*8*s, y-math.sin(math.pi*(i+.5)/n)*7*s, (5+4*math.sin(math.pi*(i+.5)/n))*s) for i in range(n)]
    for a, b, q in L: p.disc(a, b, q+.8, v=v)
    for a, b, q in L: p.body([(a+q*math.cos(t*.3927), b+q*math.sin(t*.3927)) for t in range(16)], (232, 214, 168), .45, lambda X, Y: np.clip((Y-b)/(q*1.6)+.1, 0, 1)*.45)
    for a, b, q in L[1:]: p.st([(a-q*.5, b+q*.1), (a-q*.1, b+q*.45), (a+q*.4, b+q*.3)], .6, .6)
# ---------------- 사람 손길 ----------------
ST, RF = (206, 190, 146), (150, 96, 62)
def house(p, x, y, s, d=1, roof=RF, ra=.42):
    X = lambda a, b: (x+a*s*d, y+b*s); p.smudge(x+8*s*d, y, 13*s, 2.6*s, .5); p.poly([X(-8, 0), X(-8, -7.5), X(-3, -13.5), X(2, -7.5), X(2, 0)], .95, ST, .35, .08); p.poly([X(2, 0), X(2, -8), X(16, -9), X(16, -1)], .95, ST, .35, .5)
    q = [X(-3, -14.5), X(11, -15.5), X(17.5, -8.2), X(3, -6.8)]; p.poly(q, 1.05, roof, ra, .3); p.st([X(-9.4, -6.4), X(-3, -14.5), X(3.2, -6.6)], 1.5, 1, 0, 1)
    for k in range(1, 7): p.line([lerp(q[0], q[1], k/7), lerp(q[3], q[2], k/7)], .55, .7)
    for k in (.35, .68): p.line([lerp(q[0], q[3], k), lerp(q[1], q[2], k)], .5, .55)
    p.blk([X(-4.6, 0), X(-4.6, -4.6), X(-3, -5.8), X(-1.4, -4.6), X(-1.4, 0)]); p.blk([X(6, -3), X(6, -5.6), X(8.4, -5.8), X(8.4, -3.2)]); p.blk([X(11.4, -3.2), X(11.4, -5.8), X(13.6, -6), X(13.6, -3.4)]); p.line([X(-7, -7.4), X(1, -7.4)], .55, .7)
def tower(p, x, y, w, h, win=2, rh=2.3, broken=False, flag=False, roof=RF, ra=.4):
    r = p.r; t = y-h; top = [(x-w, t)] if not broken else [(x-w, t+h*.1), (x-w*.5, t-h*.02), (x-w*.2, t+h*.12), (x+w*.3, t+h*.03), (x+w*.6, t+h*.2)]
    P = [(x-w, y)]+top+[(x+w, t+(h*.16 if broken else 0)), (x+w, y)]; p.poly(P, 1.05, ST, .35, lambda X, Y: np.clip((X-x)/w*.55+.22, 0, .85)); b = y
    while b > t+h*(.22 if broken else .04)+2:
        b -= max(2.2, w*.42); a = x-w+r.uniform(0, w*.4)
        while a < x+w-1.5: l = w*r.uniform(.3, .5); r.random() < .62 and p.line([(a, b), (min(x+w, a+l), b)], .5, .6); a += l+w*.16
    for i in range(win): b = t+h*(.2+.3*i)+w*.3; p.blk([(x-w*.22, b+w*.5), (x-w*.22, b), (x, b-w*.32), (x+w*.22, b), (x+w*.22, b+w*.5)])
    if not broken:
        p.poly([(x-w*1.16, t+w*.3), (x-w*1.16, t-w*.12), (x+w*1.16, t-w*.12), (x+w*1.16, t+w*.3)], .85, ST, .35, .2)
        if rh:
            k = w*1.28; a = (x, t-w*rh); Q = [(x-k, t), (x-k*.4, t-w*rh*.46), a, (x+k*.4, t-w*rh*.46), (x+k, t), (x, t+w*.22)]; p.poly(Q, 1.05, roof, ra, lambda X, Y: np.clip((X-x)/k+.35, 0, .9)*.85)
            for q in (-.55, -.2, .15, .5): p.st([a, (x+q*k*.4, t-w*rh*.46), (x+q*k, t)], .55, .7, 0)
            p.line([a, (a[0], a[1]-w*.7)], .9)
            if flag: p.poly([(a[0], a[1]-w*1.2), (a[0]+w*1.5, a[1]-w*.9), (a[0], a[1]-w*.35)], .8, (150, 70, 50), .5); p.line([a, (a[0], a[1]-w*1.2)], .9)
def wall(p, x0, x1, y, h, y2=None):
    y2 = y if y2 is None else y2; P = [(x0, y), (x0, y-h), (x1, y2-h), (x1, y2)]; p.poly(P, 1, ST, .35, .24); n = max(3, int(abs(x1-x0)/4.4))
    for i in range(n): u, v = lerp(P[1], P[2], (i+.15)/n), lerp(P[1], P[2], (i+.65)/n); p.poly([u, (u[0], u[1]-2.4), (v[0], v[1]-2.4), v], .75, ST, .35, .15)
    for i in range(int(abs(x1-x0)*h/22)): t = p.r.random(); q = p.r.uniform(.08, .95); a = lerp(lerp(P[0], P[3], t), lerp(P[1], P[2], t), q); p.line([a, (a[0]+2.8, a[1])], .5, .6)
def shrine(p, x, y, s, n=5, roof=RF, ra=.3):
    X = lambda a, b: (x+a*s, y+b*s); p.smudge(x+3*s, y+4*s, 24*s, 4*s, .5)
    for a, b in ((22, 5), (20, 2.5), (18, 0)): p.poly([X(-a, b), X(-a, b-2.5), X(a, b-2.5), X(a, b)], .85, ST, .35, .1)
    p.poly([X(-14.5, -2.5), X(-14.5, -15), X(14.5, -15), X(14.5, -2.5)], .8, None, 0, .85)
    for i in range(n): a = -14+28*i/(n-1); p.poly([X(a-1.7, -2.5), X(a-1.4, -15), X(a+1.4, -15), X(a+1.7, -2.5)], .8, ST, .5, .06); p.line([X(a+.6, -3), X(a+.5, -14.5)], .5, .65)
    p.poly([X(-18.5, -15), X(-18.5, -18), X(18.5, -18), X(18.5, -15)], .9, ST, .35, .12); Q = [X(-20, -18), X(0, -28), X(20, -18)]; p.poly(Q, 1.1, roof, ra, .25); p.hatch([X(1, -27), X(19, -18.4)], [X(1, -18.4), X(15, -18.4)], 14, .55, .75, .7, 1)
def cairn(p, x, y, s, n=4):
    """선돌 무리"""
    for i in range(n): a = x+(i-(n-1)/2)*8*s; h = (15+6*math.sin(i*2.1+x))*s; P = smooth([(a-3*s, y), (a-2.8*s, y-h*.7), (a-.6*s, y-h), (a+2.4*s, y-h*.82), (a+3*s, y)], 4); p.body(P, ST, .3, lambda X, Y: np.clip((X-a)/(3*s)*.5+.3, 0, .85)); p.line(P, 1.05); p.st([(a-1*s, y-h*.6), (a+.6*s, y-h*.35)], .6, .7)
def bridge(p, a, b, sag=7):
    m = lerp(a, b, .5); U = smooth([a, (m[0], m[1]+sag), b], 12); p.st([(x, y+3) for x, y in U], 1, .9, 0, 1); p.body([(x, y) for x, y in U]+[(x, y+2.6) for x, y in U[::-1]], ST, .4, .2)
    for q in U[::2]: p.line([(q[0], q[1]-4), (q[0], q[1]+2.8)], .6, .85)
    for o in (0, -4): p.st([(x, y+o) for x, y in U], .85, .95, 0, 1)
def tent(p, x, y, s, tint=(176, 130, 84)):
    p.smudge(x+2*s, y, 12*s, 2.4*s, .5); P = [(x-9*s, y), (x-4*s, y-7*s), (x, y-13*s), (x+4.6*s, y-7*s), (x+9*s, y)]; p.poly(P, 1.05, tint, .35, lambda X, Y: np.clip((X-x)/(9*s)+.3, 0, .9)*.8); p.blk([(x-2.6*s, y), (x-.3*s, y-7.5*s), (x+1.4*s, y)])
    for a in (-5.5, 3.4, 6): p.st([(x, y-12.6*s), (x+a*.6*s, y-6*s), (x+a*s, y-.2)], .55, .7, 0)
    p.st([(x-1.6*s, y-16*s), (x, y-13*s), (x+1.6*s, y-16*s)], .8, 1, 0, 1)
def mill(p, x, y, s):
    tower(p, x, y, 4.4*s, 17*s, 2, 1.6)
    for a in (20, 110, 200, 290):
        t = math.radians(a); u, v = math.cos(t), math.sin(t); o = (x, y-18*s); G = lambda k, q: (o[0]+(k*u-q*v)*s, o[1]+(k*v+q*u)*s); p.poly([G(3, 0), G(14, 0), G(14, 3.6), G(3, 3)], .8, ST, .5, .05); p.line([o, G(15, 0)], 1)
        for k in (5, 7.5, 10, 12.2): p.line([G(k, 0), G(k, 3.4)], .5, .75)
def shroom(p, x, y, s):
    p.smudge(x+2*s, y, 8*s, 2*s, .5); p.poly([(x-1.8*s, y), (x-1.3*s, y-12*s), (x+1.5*s, y-12*s), (x+2.2*s, y)], .95, ST, .4, .2); P = smooth([(x-10*s, y-10*s), (x-7*s, y-17*s), (x, y-20*s), (x+7*s, y-17*s), (x+10*s, y-10*s), (x, y-8.4*s)], 4, True); p.body(P, (160, 80, 56), .42, lambda X, Y: np.clip((X-x)/(10*s)*.5+(Y-y+15*s)/(12*s)+.15, 0, .85)); p.line(P+[P[0]], 1.1)
    for a, b, q in ((-5.4, -12.6, 1.3), (-1.6, -16.4, 1.7), (3.4, -12.4, 1.0), (6.2, -14.6, 1.2)): p.oval(x+a*s, y+b*s, q*s, q*.8*s, .6, ST, .7)
def blade(p, x, y, s, lean, w=1.0):
    """비스듬히 꽂힌 얼음 칼날"""
    t = (x+lean*s, y-38*s); P = [(x-5*w*s, y), (x-6*w*s+lean*.55*s, y-24*s), t, (x+4.4*w*s+lean*.6*s, y-20*s), (x+5*w*s, y)]; M = [(x+.8*s, y), (x+lean*.58*s, y-19*s), t]; p.smudge(x+3*s, y, 10*s, 2.4*s, .5)
    p.poly(P, 1.15, (206, 216, 208), .6, .04); p.body(M+[P[3], P[4]], (176, 194, 190), .6, .45); p.line([P[4], P[3], t], 1.3); p.st(M, .85, .9, 0, 1)
    for i in range(6): q = p.r.uniform(.08, .8); a = lerp(M[0], M[1], q); p.st([a, (a[0]+3*w*s, a[1]-5*s)], .5, .65, 2); a = lerp(P[0], P[1], q); p.st([a, (a[0]+2.4*w*s, a[1]-4*s)], .5, .5, 2)
def ship(p, x, y, s):
    X = lambda a, b: (x+a*s, y+b*s); p.poly([X(-18, -5), X(-14, 5), X(13, 5), X(21, -8), X(12, -5)], 1.2, (140, 104, 70), .4, .4); [p.st([X(-15+q, -3+q), X(0, -1.2+q), X(16-q, -4+q)], .55, .7) for q in (0, 2.4, 4.6)]
    for m, h in ((-6, -32), (6, -36)):
        p.line([X(m, -5), X(m, h)], 1.2); p.poly([X(m-1, h+3), X(m+9, h+8), X(m+10, h+18), X(m-1, h+25), X(m+3, h+14)], 1, ST, .6, .12); p.st([X(m+3, h+8), X(m+6, h+14), X(m+3, h+21)], .55, .6)
    p.poly([X(6, -38), X(14, -35.5), X(6, -33)], .8, (150, 70, 50), .5); [p.rippl(x+k*17*s, y+8*s, 9*s, .7) for k in (-1, 0, 1)]
def compass(p, x, y, r):
    """곰 발바닥 방위표"""
    p.smudge(x, y, r*1.05, r*1.05, .42)
    for k in (1.0, .93, .72, .66): p.oval(x, y, r*k, r*k, 1.5 if k in (1.0, .72) else .8, (190, 152, 84), .25, .06 if k != .72 else .3)
    for i in range(64): t = math.pi*i/32; k = .76 if i % 4 else .72; p.line([(x+r*k*math.cos(t), y+r*k*math.sin(t)), (x+r*.92*math.cos(t), y+r*.92*math.sin(t))], .6 if i % 4 else 1.4, .85)
    for off, L, w in ((math.pi/4, 1.06, .17), (0, 1.5, .22)):
        for i in range(4):
            t = off+i*math.pi/2; c, z = math.cos(t), math.sin(t); tip = (x+r*L*c, y+r*L*z)
            for g, v in ((-1, .72), (1, .05)): q = (x+r*w*math.cos(t+g*math.pi/4), y+r*w*math.sin(t+g*math.pi/4)); p.poly([(x, y), q, tip], 1.1, (196, 160, 92), .35, v); g < 0 and p.hatch([q, tip], [(x, y), tip], 14, .55, .8)
            if off == 0:      # 끝 장식
                for g in (-1, 1): p.st([(x+r*1.1*c, y+r*1.1*z), (x+r*(1.16*c-g*.16*z), y+r*(1.16*z+g*.16*c)), (x+r*(1.3*c-g*.1*z), y+r*(1.3*z+g*.1*c)), (x+r*1.24*c, y+r*1.24*z)], 1.3)
    p.oval(x, y, r*.34, r*.34, 1.5, (190, 152, 84), .4, .12); p.oval(x, y, r*.29, r*.29, .7, (190, 152, 84), .4, .05); q = r*.3; p.disc(x, y+q*.28, q*.42, q*.34)
    for u, v in ((-.5, -.12), (-.18, -.46), (.18, -.46), (.5, -.12)): p.disc(x+u*q, y+v*q, q*.16, q*.2)
