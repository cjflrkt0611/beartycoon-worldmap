"""19-0 2차: 펜선 삽화풍 지도 붓. 단위 = 완성 그림 칸(2400×1350), S배로 그려 줄임. 모든 그림은 여기서 새로 그림."""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont
W, H, S = 2400, 1350, 3
def lerp(a, b, t): return (a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t)
def smooth(P, n=6, closed=False):
    if len(P) < 3: return list(P)
    Q = [P[-1]]+list(P)+[P[0], P[1]] if closed else [P[0]]+list(P)+[P[-1]]
    o = []
    for i in range(1, len(Q)-2):
        a, b, c, d = Q[i-1:i+3]
        for k in range(n):
            t = k/n; o.append(tuple(.5*(2*b[j]+(c[j]-a[j])*t+(2*a[j]-5*b[j]+4*c[j]-d[j])*t*t+(3*b[j]-a[j]-3*c[j]+d[j])*t**3) for j in (0, 1)))
    if not closed: o.append(P[-1])
    return o
def at(P, t):
    L = [math.dist(a, b) for a, b in zip(P, P[1:])]; r = max(0, min(1, t))*sum(L)
    for (a, b), l in zip(zip(P, P[1:]), L):
        if r <= l and l > 0: return lerp(a, b, r/l)
        r -= l
    return P[-1]
def mul(c, f): return tuple(max(0, min(255, v*f)) for v in c)
def mixc(a, b, t): return tuple(x*(1-t)+y*t for x, y in zip(a, b))
class Pen:
    def __init__(s, im, ink, colf, seed=1, lw=1.0):
        s.im = im; s.d = ImageDraw.Draw(im); s.ink = ink; s.cf = colf; s.r = random.Random(seed); s.lw = lw
    def c(s, c): return tuple(int(max(0, min(255, v))) for v in s.cf(c))
    def j(s, p, a): return (p[0]+s.r.uniform(-a, a), p[1]+s.r.uniform(-a, a))
    def st(s, P, w=1.4, c=None, taper=1, n=5, jit=0):
        """굵기가 변하는 펜선. taper 1 = 양끝 가늘게, 2 = 끝만 가늘게, 0 = 고르게"""
        if jit: P = [P[0]]+[s.j(p, jit) for p in P[1:-1]]+[P[-1]]
        Q = smooth(P, n); m = len(Q)
        if m < 2: return
        if m == 2: Q = [Q[0], lerp(Q[0], Q[1], .35), lerp(Q[0], Q[1], .7), Q[1]]; m = 4
        A, B = [], []
        for i, (x, y) in enumerate(Q):
            a, b = Q[max(0, i-1)], Q[min(m-1, i+1)]; dx, dy = b[0]-a[0], b[1]-a[1]; l = math.hypot(dx, dy) or 1; t = i/(m-1)
            k = {0: 1, 1: .3+.7*math.sin(math.pi*min(1, max(0, t)))**.6, 2: (1-t)**.6*.85+.15}[taper]*w*s.lw*.5
            A.append(((x-dy/l*k)*S, (y+dx/l*k)*S)); B.append(((x+dy/l*k)*S, (y-dx/l*k)*S))
        s.d.polygon(A+B[::-1], fill=c and s.c(c) or s.ink)
    def fill(s, P, c): s.d.polygon([(x*S, y*S) for x, y in P], fill=s.c(c))
    def poly(s, P, c, w=1.4, sm=0):
        if sm: P = smooth(P, sm, True)
        s.fill(P, c)
        if w: s.st(list(P)+[P[0]], w, taper=0, n=1)
    def disc(s, x, y, r, c, ry=None): ry = ry or r; s.d.ellipse([(x-r)*S, (y-ry)*S, (x+r)*S, (y+ry)*S], fill=s.c(c) if c else s.ink)
    def hatch(s, A, B, n, w=.9, a=0, b=1, lo=.5, hi=.95, c=None):
        """A곡선 → B곡선 쪽으로 빗금 n개"""
        for i in range(n):
            t = a+(b-a)*(i+.5+s.r.uniform(-.3, .3))/n; p, q = at(A, t), at(B, t); e = lerp(p, q, s.r.uniform(lo, hi))
            s.st([p, s.j(lerp(p, e, .5), .6), e], w, c, 2, 3)
# ---------- 자연물 ----------
def tree(p, x, y, s, c, dark=.66, trunk=(112, 82, 48)):
    r = p.r; p.disc(x+3*s, y, 10*s, mul(c, .5), 3*s); p.fill([(x-1.6*s, y), (x-1.2*s, y-8*s), (x+1.4*s, y-8*s), (x+2*s, y)], trunk); p.st([(x-1.8*s, y+.5), (x-1.2*s, y-7*s)], 1.1); p.st([(x+2*s, y+.5), (x+1.3*s, y-7*s)], 1.1)
    L = [(x+a*s+r.uniform(-.8, .8)*s, y+b*s+r.uniform(-.8, .8)*s, q*s*r.uniform(.92, 1.1)) for a, b, q in ((-5.5, -9, 5), (5.5, -9, 5.2), (0, -8.5, 5), (-3.6, -14.5, 5), (4, -14.5, 5), (0, -18, 4.6))]
    for a, b, q in L: p.disc(a, b, q+1.0, None)
    for a, b, q in L: p.disc(a, b, q, mul(c, dark))
    for a, b, q in L: p.disc(a-1.2*s, b-1.3*s, q*.78, c)
    p.disc(x-2.6*s, y-17*s, 2.6*s, mixc(c, (250, 236, 170), .3))
    for k in range(5): a, b = x+(1.5+k*1.7)*s, y-(5.6+k*1.2)*s; p.st([(a, b), (a+1.5*s, b-3.6*s)], .95, taper=2)
    p.st([(x+(4+4.8*math.cos(t))*s, y+(-13.5+4.8*math.sin(t))*s) for t in (2.3, 2.9, 3.5, 4.1)], .9)
def pine(p, x, y, s, c, snow=None):
    p.disc(x+2*s, y, 6*s, mul(c, .55), 2*s); p.st([(x, y+1), (x, y-5*s)], 2, taper=0)
    for k, (w, b, h) in enumerate(((7, 3, 10), (5.6, 9, 10), (4, 15, 10))):
        a = [(x-w*s, y-b*s), (x-w*.4*s, y-(b-1.2)*s), (x, y-(b-.4)*s), (x+w*.45*s, y-(b-1.4)*s), (x+w*s, y-b*s), (x, y-(b+h)*s)]
        p.poly(a, c, 1.1); p.fill([(x+.6*s, y-(b-.4)*s), a[4], a[5]], mul(c, .62))
        if snow: p.fill([a[0], (x-w*.3*s, y-(b+2.4)*s), (x, y-(b+h*.5)*s), a[5]], snow)
def palm(p, x, y, s, c=(118, 138, 62)):
    k = p.r.choice((-1, 1)); p.disc(x, y, 5*s, (150, 120, 66), 1.4*s); T = (x+5*k*s, y-18*s); p.st([(x, y), (x+1*k*s, y-9*s), T], 2.6*s**.5, (96, 66, 36), 0)
    for a in (-200, -165, -125, -80, -40, -5, 25):
        t = math.radians(a); e = (T[0]+11*s*math.cos(t), T[1]+8*s*math.sin(t)+5*s); m = (T[0]+6.5*s*math.cos(t), T[1]+6*s*math.sin(t)-2*s); p.st([T, m, e], 3.2*s**.5, taper=2); p.st([T, m, e], 1.6*s**.5, c, 2)
def deadtree(p, x, y, s):
    p.st([(x, y), (x-s, y-10*s), (x+s, y-20*s)], 2.6*s, taper=2)
    for a, b, e in ((-9, -8, -17), (8, -11, -20), (-6, -14, -23), (5, -16, -25)): p.st([(x, y+b*s), (x+a*.6*s, y+(b-3)*s), (x+a*s, y+e*s)], 1.4*s, taper=2)
def mtn(p, x, y, w, h, c, snow=None, dens=1.0):
    r = p.r; pk = (x+r.uniform(-.08, .08)*w, y-h)
    L = [(x-w, y)]+[(x-w*(1-t)+r.uniform(-.05, .05)*w+pk[0]*0, y-h*t**1.15+r.uniform(-.04, .04)*h) for t in (.2, .4, .58, .76, .9)]+[pk]
    R = [pk]+[(pk[0]+(x+w-pk[0])*t+r.uniform(-.04, .04)*w, y-h*(1-t)**1.1+r.uniform(-.04, .04)*h) for t in (.14, .3, .48, .66, .84)]+[(x+w, y)]
    M = [pk, (pk[0]+.07*w, y-h*.8), (pk[0]-.02*w, y-h*.6), (pk[0]+.14*w, y-h*.36), (pk[0]+.06*w, y-h*.15), (pk[0]+.16*w, y)]
    p.fill(L+M[1:]+[(x-.35*w, y+.05*h)], c); p.fill(M+[(x+.55*w, y+.06*h)]+R[::-1][:-1], mul(c, .70))
    if snow:
        k = 4; p.fill([L[3], L[4], L[5], pk, M[1], M[2], lerp(M[2], L[3], .3), lerp(M[1], L[3], .5), lerp(M[2], L[3], .7)], snow); p.fill([pk, R[1], R[2], R[3], lerp(M[2], R[3], .6), lerp(M[1], R[3], .5), M[2], M[1]], mul(snow, .84))
    n = int(h/4.6*dens); p.hatch(M, R, n, .95, .04, 1, .45, .95)
    for i in range(int(n*.55)):      # 왼쪽 비탈 짧은 선
        t = .1+.8*(i+r.random())/max(1, n*.55); a = at(L, t); e = lerp(a, (M[4][0], y), r.uniform(.15, .42)); p.st([a, s2(a, e, r), e], .8, taper=2)
    for i in range(int(w/4)): a = x+r.uniform(-.9, .95)*w; p.st([(a, y-r.uniform(2, 9)), (a+r.uniform(-1, 3), y+r.uniform(0, 5))], .8, taper=2)
    p.st(L, 2.1, n=3); p.st(R, 2.4, n=3); p.st(M[:5], 1.3, n=3, taper=2)
def s2(a, b, r): m = lerp(a, b, .5); return (m[0]+r.uniform(-1, 1), m[1]+r.uniform(-1, 1))
def rock(p, x, y, s, c=(168, 148, 110)):
    p.poly([(x-7*s, y), (x-6*s, y-5*s), (x-2*s, y-8*s), (x+3*s, y-7*s), (x+7*s, y-3*s), (x+8*s, y)], c, 1.2); p.fill([(x+1*s, y), (x+1.5*s, y-5*s), (x+3*s, y-6.4*s), (x+6.4*s, y-3*s), (x+7.4*s, y-.4)], mul(c, .68)); p.st([(x-2*s, y-8*s), (x+1*s, y-4*s), (x+.5*s, y)], .9)
def tuft(p, x, y, s=1, c=None):
    for a in (-3, -1, 1.2, 3.4): p.st([(x+a*.35*s, y), (x+a*s, y-p.r.uniform(3.5, 6)*s)], .9, c, 2)
def pool(p, pts, c, rip=10, bank=True):
    Q = smooth(pts, 6, True); p.fill(Q, c); xs = [a for a, _ in Q]; ys = [b for _, b in Q]; x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    for _ in range(rip*3):
        a, b = p.r.uniform(x0, x1), p.r.uniform(y0, y1); l = p.r.uniform(5, 13)
        if inside(Q, a-l, b) and inside(Q, a+l, b) and inside(Q, a, b-3): p.st([(a-l, b), (a-l*.3, b-1.1), (a+l*.3, b+.7), (a+l, b)], .8, mul(c, .6))
    if bank: up = [q for q in Q if q[1] < (y0+y1)/2]; p.st(Q+[Q[0]], 1.7, taper=0, n=1)
    return Q
def inside(Q, x, y):
    k = False; j = Q[-1]
    for i in Q:
        if (i[1] > y) != (j[1] > y) and x < (j[0]-i[0])*(y-i[1])/(j[1]-i[1])+i[0]: k = not k
        j = i
    return k
def mesa(p, x, y, rx, h, top, side, ry=.34, flare=1.12, dens=1):
    """y = 밑바닥. 절벽 기둥 + 풀 덮인 윗면. 윗면 가운데 돌려줌"""
    r = p.r; n = 30; ty = y-h; T = []
    for i in range(n): t = 2*math.pi*i/n; k = 1+.06*math.sin(3*t+x)+.04*math.sin(5*t+y)+r.uniform(-.02, .02); T.append((x+rx*k*math.cos(t), ty+rx*ry*k*math.sin(t)))
    fr = T[:n//2+1]; B = [(x+(a-x)*flare+r.uniform(-1.5, 1.5), b+h+r.uniform(-2, 3)) for a, b in fr]; p.fill(fr+B[::-1], side); m = int(len(fr)*.42); p.fill(fr[:m]+B[:m][::-1], mul(side, .7))
    for i in range(int(rx*.75*dens)):
        t = r.random()**1.25; a, b = at(fr, t), at(B, t); u0 = r.choice((0, 0, r.uniform(.1, .6))); u1 = min(1, u0+r.uniform(.25, .8)); p.st([lerp(a, b, u0), p.j(lerp(a, b, (u0+u1)/2), 1.2), lerp(a, b, u1)], r.uniform(.8, 1.5), taper=2)
    for q in (.3, .62): p.st([p.j(lerp(a, b, q), 1) for a, b in list(zip(fr, B))[1:m+3]], .8)
    p.st([fr[0], B[0]], 1.8); p.st([fr[-1], B[-1]], 1.6); p.st(B, 1.1, jit=1); p.poly(T, top, 1.7)
    for i in range(int(rx/7)): t = r.uniform(0, 6.28); q = r.uniform(.2, .8); tuft(p, x+rx*q*math.cos(t), ty+rx*ry*q*math.sin(t)+1, .7)
    p.hatch([(a, b-1.6) for a, b in fr], [(a, b-6) for a, b in fr], int(rx/4), .8, lo=.4, hi=.9); return x, ty
def cloud(p, x, y, s, c, w=1.1, n=5):
    L = [(x+(i-(n-1)/2)*9*s, y-math.sin(math.pi*(i+.5)/n)*7*s+p.r.uniform(-1, 1)*s, (5+4*math.sin(math.pi*(i+.5)/n))*s) for i in range(n)]
    for a, b, q in L: p.disc(a, b, q+w, None)
    for a, b, q in L: p.disc(a, b, q, c)
    for a, b, q in L[1:]: p.st([(a-q*.5, b+q*.1), (a-q*.1, b+q*.45), (a+q*.4, b+q*.3)], .8)
# ---------- 사람 손길 ----------
def house(p, x, y, s, wall=(226, 206, 160), roof=(166, 88, 54), d=1):
    """앞벽 + 옆벽 + 박공지붕. d = 1 오른쪽으로 깊이"""
    X = lambda a, b: (x+a*s*d, y+b*s); p.disc(x+6*s*d, y+.5*s, 16*s, (112, 92, 56), 2.4*s)
    p.poly([X(-8, 0), X(-8, -8), X(-3, -14), X(2, -8), X(2, 0)], wall, 1.2); p.poly([X(2, 0), X(2, -8), X(16, -9), X(16, -1)], mul(wall, .72), 1.2)
    p.poly([X(-3, -15), X(11, -16), X(17.5, -8.4), X(3, -7)], roof if d > 0 else mul(roof, .85), 1.3); p.st([X(-9.6, -6.6), X(-3, -15), X(3.2, -6.8)], 2.2, n=1)
    for k in (.25, .5, .75): p.st([lerp(X(-3, -15), X(11, -16), k), lerp(X(3, -7), X(17.5, -8.4), k)], .8)
    p.fill([X(-4.8, 0), X(-4.8, -5), X(-3, -6.2), X(-1.2, -5), X(-1.2, 0)], (66, 44, 28)); p.fill([X(7, -3.4), X(7, -6), X(10, -6.2), X(10, -3.6)], (66, 44, 28))
def tower(p, x, y, w, h, wall, roof=None, win=2, rh=2.3, broken=False, flag=None):
    r = p.r; t = y-h
    top = [(x-w, t)] if not broken else [(x-w, t+h*.1), (x-w*.5, t-h*.02), (x-w*.2, t+h*.12), (x+w*.3, t+h*.03), (x+w*.6, t+h*.2)]
    P = [(x-w, y)]+top+[(x+w, t+(h*.16 if broken else 0)), (x+w, y)]; p.poly(P, wall, 1.4); p.fill([(x+w*.2, y-.5), (x+w*.2, t+(h*.18 if broken else .6)), (x+w-.6, t+(h*.2 if broken else .6)), (x+w-.6, y-.5)], mul(wall, .68))
    for _ in range(int(h*w/26)): a, b = x+r.uniform(-.85, .5)*w, y-r.uniform(.06, .8)*h; p.st([(a, b), (a+w*.35, b)], .7, taper=0)
    for i in range(win): b = t+h*(.24+.34*i); p.fill([(x-w*.22, b+w*.5), (x-w*.22, b), (x, b-w*.3), (x+w*.22, b), (x+w*.22, b+w*.5)], (58, 40, 30))
    if roof and not broken:
        k = w*1.3; a = (x, t-w*rh); p.poly([(x-k, t+1), (x-k*.42, t-w*rh*.45), a, (x+k*.42, t-w*rh*.45), (x+k, t+1), (x, t+w*.28)], roof, 1.4); p.fill([(x+w*.1, t+w*.2), a, (x+k*.42, t-w*rh*.45), (x+k-.8, t+.8)], mul(roof, .66))
        for q in (-.5, -.1): p.st([a, (x+q*k, t)], .7)
        p.st([a, (a[0], a[1]-w*.7)], 1.1, taper=0)
        if flag: p.poly([(a[0], a[1]-w*.75), (a[0]+w*1.0, a[1]-w*.5), (a[0], a[1]-w*.2)], flag, .8)
def wallseg(p, x0, x1, y, h, c, cren=True):
    p.poly([(x0, y), (x0, y-h), (x1, y-h), (x1, y)], c, 1.3); n = max(2, int((x1-x0)/5))
    if cren:
        for i in range(n): a = x0+(x1-x0)*(i+.2)/n; p.poly([(a, y-h), (a, y-h-2.4), (a+(x1-x0)*.5/n, y-h-2.4), (a+(x1-x0)*.5/n, y-h)], c, .8)
    for _ in range(int((x1-x0)*h/46)): a, b = p.r.uniform(x0+1, x1-5), p.r.uniform(y-h+2, y-1); p.st([(a, b), (a+3.4, b)], .7, taper=0)
def shrine(p, x, y, s, c=(222, 208, 170), roof=(176, 150, 104), n=4):
    X = lambda a, b: (x+a*s, y+b*s); p.disc(x+3*s, y+3*s, 23*s, (104, 92, 60), 4*s); p.poly([X(-20, 4), X(-18, 0), X(18, 0), X(20, 4)], c, 1.2); p.fill([X(-14, 0), X(-14, -15), X(14, -15), X(14, 0)], (84, 64, 44))
    for i in range(n): a = -15+30*i/(n-1); p.poly([X(a-1.9, 0), X(a-1.6, -15), X(a+1.6, -15), X(a+1.9, 0)], c, 1); p.fill([X(a+.4, -.4), X(a+.3, -15), X(a+1.4, -15), X(a+1.5, -.4)], mul(c, .7))
    p.poly([X(-19, -15), X(-19, -18), X(19, -18), X(19, -15)], c, 1.1); p.poly([X(-20, -18), X(0, -28), X(20, -18)], roof, 1.4); p.fill([X(2, -18.5), X(0, -27), X(18.5, -18.5)], mul(roof, .74))
def bridge(p, a, b, sag=8):
    up = [a, (lerp(a, b, .5)[0], lerp(a, b, .5)[1]+sag), b]; U = smooth(up, 10); p.st(U, 3.2, (150, 112, 66), 0, 1); p.st([(x, y+1.6) for x, y in U], .9, taper=0, n=1); p.st([(x, y-4) for x, y in U], .8, taper=0, n=1)
    for q in U[::2]: p.st([q, (q[0], q[1]-4)], .7, taper=0)
def ship(p, x, y, s, sail=(240, 226, 188)):
    X = lambda a, b: (x+a*s, y+b*s); p.poly([X(-18, -5), X(-14, 5), X(13, 5), X(21, -8), X(12, -5)], (138, 92, 54), 1.4); p.st([X(-15, 0), X(0, 1.5), X(16, -2)], .9)
    for m, h in ((-6, -32), (6, -36)): p.st([X(m, -5), X(m, h)], 1.6, taper=0); p.poly([X(m-1, h+3), X(m+9, h+8), X(m+10, h+18), X(m-1, h+25), X(m+3, h+14)], sail, 1.1)
    p.poly([X(6, -36), X(13, -34), X(6, -31.5)], (176, 70, 46), .8)
    for k in (-1, 0, 1): p.st([X(k*17-9, 8), X(k*17-3, 6.4), X(k*17+3, 8.6), X(k*17+9, 7.4)], 1, taper=1)
def tent(p, x, y, s, c):
    p.disc(x+2*s, y, 11*s, (104, 100, 60), 2*s); p.poly([(x-9*s, y), (x, y-13*s), (x+9*s, y)], c, 1.2); p.fill([(x+1*s, y-.4), (x, y-12.4*s), (x+8.2*s, y-.4)], mul(c, .7)); p.fill([(x-3*s, y), (x-.5*s, y-8*s), (x+1*s, y)], (74, 48, 32)); p.st([(x-1.6*s, y-16*s), (x, y-13*s), (x+1.6*s, y-16*s)], 1)
def windmill(p, x, y, s, wall=(224, 204, 160)):
    p.poly([(x-5*s, y), (x-3.4*s, y-17*s), (x+3.4*s, y-17*s), (x+5*s, y)], wall, 1.2); p.fill([(x+1*s, y-.5), (x+.8*s, y-17*s), (x+3*s, y-17*s), (x+4.6*s, y-.5)], mul(wall, .7)); p.poly([(x-4.4*s, y-17*s), (x, y-23*s), (x+4.4*s, y-17*s)], (150, 84, 52), 1.2)
    for a in (20, 110, 200, 290): t = math.radians(a); u, v = math.cos(t), math.sin(t); o = (x, y-17*s); p.poly([(o[0]+3*u*s, o[1]+3*v*s), (o[0]+13*u*s, o[1]+13*v*s), (o[0]+(13*u-3.4*v)*s, o[1]+(13*v+3.4*u)*s), (o[0]+(3*u-3*v)*s, o[1]+(3*v+3*u)*s)], (238, 224, 186), .9)
def mushroom(p, x, y, s, c=(178, 76, 52)):
    p.poly([(x-2*s, y), (x-1.4*s, y-12*s), (x+1.6*s, y-12*s), (x+2.4*s, y)], (226, 208, 166), 1.1); p.poly([(x-10*s, y-10*s), (x-7*s, y-17*s), (x, y-20*s), (x+7*s, y-17*s), (x+10*s, y-10*s), (x, y-8*s)], c, 1.3, 4); p.disc(x-3*s, y-15*s, 1.5*s, (236, 218, 176)); p.disc(x+3*s, y-13.4*s, 1.3*s, (236, 218, 176)); p.hatch([(x+3*s, y-9*s), (x+9*s, y-10*s)], [(x+4*s, y-16*s), (x+7*s, y-16*s)], 4, .7)
def crystal(p, x, y, s, lean, c=(196, 214, 214)):
    t = (x+lean*s, y-34*s); p.poly([(x-6*s, y), (x-7*s+lean*.6*s, y-22*s), t, (x+5*s+lean*.6*s, y-19*s), (x+6*s, y)], c, 1.3); p.fill([(x+1*s, y-.5), (x+lean*.6*s, y-18*s), t, (x+4.6*s+lean*.6*s, y-19*s), (x+5.4*s, y-.5)], mul(c, .74)); p.st([(x+1*s, y), (x+lean*.6*s, y-18*s), t], .9)
def compass(p, x, y, r, a, b, gold=(206, 160, 78)):
    for k, c in ((1.0, gold), (.9, b), (.72, gold), (.64, b)): p.disc(x, y, r*k+1.4, None); p.disc(x, y, r*k, c)
    for i in range(48): t = math.pi*i/24; k = .78 if i % 4 else .74; p.st([(x+r*k*math.cos(t), y+r*k*math.sin(t)), (x+r*.87*math.cos(t), y+r*.87*math.sin(t))], 1.1 if i % 4 else 2, taper=0)
    for off, L, w in ((math.pi/4, .98, .2), (0, 1.42, .24)):
        for i in range(4):
            t = off+i*math.pi/2; tip = (x+r*L*math.cos(t), y+r*L*math.sin(t))
            for g, c in ((-1, a), (1, b)): q = (x+r*w*math.cos(t+g*math.pi/4), y+r*w*math.sin(t+g*math.pi/4)); p.poly([(x, y), q, tip], c, 1.3); (g < 0) and p.hatch([q, tip], [(x, y), tip], 7, .7)
    # 가운데 곰 발바닥
    p.disc(x, y, r*.3+1.4, None); p.disc(x, y, r*.3, gold); q = r*.3
    p.disc(x, y+q*.28, q*.42, None, q*.34)
    for u, v in ((-.5, -.12), (-.18, -.46), (.18, -.46), (.5, -.12)): p.disc(x+u*q, y+v*q, q*.16, None, q*.2)
