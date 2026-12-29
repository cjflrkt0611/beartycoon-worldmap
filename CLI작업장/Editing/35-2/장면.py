# -*- coding: utf-8 -*-
"""35-2 지도에 올리는 것: 마을 10곳, 체크하신 구조물 25가지(돌다리는 이름 없이), 나무. 체크 안 하신 것은 그리지 않음."""
from 땅 import *
# 이름표: (글, 가운데 자리, 갈래)  1 지역 · 2 마을 · 3 구조물
LAB = [('불끈불끈 마운틴',(446,436),1), ('바스락노을숲',(1172,482),1), ('겨울잠설원',(1762,322),1), ('꾸벅나른숲',(446,612),1), ('산들바람언덕',(1262,846),1), ('텁터비사막',(1842,962),1), ('둥실구름고원',(1868,533),1), ('어깨동무 마운틴',(768,966),1), ('그믐달 늪지대',(792,1250),1), ('드르렁들판',(1330,626),1),
 ('녹슨파도섬',(1182,1100),1), ('참방대는물가',(1488,1100),1), ('울긋불긋협곡',(1188,1290),1), ('살랑꽃 화원',(1496,1274),1),
 ('모락모락마을',(622,470),2), ('재투성이마을',(622,538),2), ('소곤잎새마을',(818,722),2), ('새벽녘마을',(1262,778),2), ('매마린마을',(1962,866),2), ('휘파람마을',(1994,604),2), ('그믐달마을',(858,1058),2), ('잠긴종마을',(696,1062),2), ('삐거덕마을',(1182,1058),2), ('뭉게굴뚝단지',(1188,1248),2),
 ('옛 용암의 신전',(782,432),3), ('별이 잠든 호수',(1174,434),3), ('꽃봉오리 샘',(1030,398),3), ('눈꽃고리 성소',(1784,268),3), ('쌍탑 교회',(1654,280),3), ('코코아 언덕',(1478,226),3), ('하늘제단',(1868,492),3), ('유성의 폭포',(1640,638),3), ('유성의 폭포',(2010,672),3), ('하얀접시 못',(1866,712),3),
 ('거인의 뼈',(1226,584),3), ('쓰러진 왕의 거상',(790,626),3), ('이 빠진 성벽',(996,668),3), ('꾸벅할배나무',(590,784),3), ('깊은숨폭포',(728,806),3), ('황금사장 무덤',(1796,920),3), ('야자나무 쉼터',(1914,768),3), ('사쿠나 언덕',(944,976),3),
 ('카리아 루아리아',(794,1206),3), ('달맞이문',(672,1145),3), ('마법 사탑',(590,1034),3), ('달조각 나루',(966,1064),3), ('유리방울 온실',(930,1128),3), ('바다 정거장',(1336,1156),3), ('따그닥 마구간',(1138,806),3)]


def scene(b, seed=7):
    r = random.Random(seed); occ = []
    keep = lambda x, y, a, c: occ.append((x, y, a, c))
    free = lambda x, y: all(((x-a)/c)**2+((y-d)/e)**2 > 1 for a, d, c, e in occ)
    u = b.u
    def cut(x, y0, y1, a, h0, h1):      # 굴 파기
        i0, i1, k0, k1 = int((x-a)/u), int((x+a)/u)+1, int(y0/(u/2)), int(y1/(u/2)); b.V[k0:k1, round(h0/u)+b.OFF:round(h1/u)+b.OFF, i0:i1] = 0
    def house(x, y, s=1, rf='roofr', wl='adobe', g=None): b.box(x, y, 9*s, 4.4*s, 0, 9*s, wl, g); b.gable(x, y, 11*s, 5.6*s, 9*s, 19*s, rf, g if g is not None else b.gh(x, y)); b.box(x-2*s, y+4.6*s, 2, .6, 0, 6, 'black', g)
    def tree(x, y, s=1, n='leaf'): b.box(x, y, 2.4, 1.3, 0, 9*s, 'log'); b.box(x, y, 9*s, 4.6*s, 8, 8+9*s, n); b.box(x+r.choice((-2,0,2)), y, 5*s, 2.6*s, 8+9*s, 13+13*s, n)
    def spruce(x, y, s=1, n='leafsp'): b.box(x, y, 2.4, 1.2, 0, 5, 'log'); b.box(x, y, 8*s, 4*s, 5, 10, n); b.box(x, y, 5.4*s, 2.8*s, 10, 17*s, n); b.box(x, y, 2.4, 1.2, 17*s, 26*s, n)
    def tower(x, y, w, h, rf='roofd', rh=2.2, wl='stone', g=None):
        g = b.gh(x, y) if g is None else g; b.cyl(x, y, w, 0, h, wl, g); b.cyl(x, y, w*1.2, h-5, h, wl, g)
        if rf: b.cone(x, y, w*1.35, h, h+w*rh*1.3, rf, g)
    def palm(x, y, s=1): b.box(x, y, 1.6, .9, 0, 15*s, 'log'); b.box(x, y, 8*s, 1.5, 15*s, 18*s, 'leaf'); b.box(x, y, 2, 4*s, 15*s, 18*s, 'leaf'); b.box(x-7*s, y, 1.6, 1, 10*s, 15*s, 'leaf'); b.box(x+7*s, y, 1.6, 1, 10*s, 15*s, 'leaf')
    def boat(x, y, s=1, g=-5): b.box(x, y, 9*s, 2.6*s, 0, 5, 'darkwood', g); b.box(x, y, 5*s, 2*s, 5, 10, 'wool', g)
    # ── 불끈불끈 마운틴
    for x, y, q, h, n in ((620,392,15,206,'andes'), (634,390,18,226,'pave'), (650,388,17,246,'pave'), (672,386,20,262,'cloud'), (698,384,17,274,'cloud'), (720,382,12,284,'cloud')): b.ball(x, y, q, h, n, 0, sz=.7)
    for P in ([(598,398),(572,414),(556,424),(536,436),(520,452),(508,470),(498,492)], [(648,398),(674,406),(694,424),(706,446),(716,470),(724,496)]): [b.box(p, q, 5, 2.6, -26, 1, 'lava') for p, q in smooth(P, 10)]
    x, y = 622, 447; cut(x, 398, 462, 62, 5, 40); cut(x, 398, 462, 50, 40, 52); cut(x, 398, 462, 34, 52, 62); b.box(x, 429, 62, 31, 0, 5, 'ash', 0); b.box(x, 399, 60, 1.3, 5, 60, 'dark', 0); b.box(x, 401, 10, 1.4, 5, 34, 'brick', 0); b.box(x, 403, 6, 1, 5, 22, 'flame', 0)      # 모락모락마을: 산속 굴집
    for a, c in ((-44,-18), (-26,-26), (28,-26), (46,-18), (-48,2), (-22,-4), (24,-4), (48,2)): b.box(x+a, y+c, 8, 4, 5, 15, 'redtop', 0); b.box(x+a, y+c, 9.5, 5, 15, 20, 'slate', 0); b.box(x+a, y+c+4.4, 2.2, .6, 5, 12, 'glow', 0)
    b.box(x, y-6, 11, 4, 5, 7, 'water', 0); keep(x, 440, 70, 34)
    x, y = 762, 404; g = 52; b.box(x, y+1, 50, 18, -52, 0, 'ashg', g); b.box(x-20, y-3, 15, 7, 0, 5, 'pave', g); [b.box(x-20+a, y-3+c, 2, 1.2, 5, 25, 'pave', g) for a in (-12,-4,4,12) for c in (-5,5)]; b.box(x-25, y-3, 10, 7, 25, 30, 'pave', g); b.gable(x-26, y-3, 9, 6, 30, 40, 'andes', g)      # 옛 용암의 신전
    for a, h in ((10,34), (30,26)): b.box(x+a, y, 5.4, 3, 0, h, 'pave', g); b.box(x+a, y, 6.6, 3.6, h-5, h, 'andes', g)
    b.box(x+20, y, 6, 2, 18, 23, 'pave', g); b.box(x+20, y+2.4, 4, .8, 0, 5, 'flame', g); [b.box(x-34+i*12, y+12, 2.4, 1.2, 0, 12, 'andes', g) for i in range(6)]; b.box(x-16, y+12, 21, 1.4, 12, 16, 'andes', g); b.box(x+22, y+12, 6, 1.4, 12, 16, 'andes', g); keep(x, y+8, 60, 30)
    for i, (a, c) in enumerate(((-88,-2), (-62,10), (-34,2), (-8,12), (20,3), (46,13), (74,4), (98,-6), (-18,-8), (56,-8))): house(622+a, 500+c, 1.05, 'slate' if i % 3 else 'brown', 'pave')      # 재투성이마을
    b.box(700, 498, 4, 2, 0, 24, 'cobble', 0); keep(622, 520, 150, 44)
    # ── 드르렁들판
    x, y = 790, 594; b.cyl(x, y, 26, 0, 10, 'stone', 0, q=.62); b.cyl(x, y+3, 21, 10, 15, 'stone', 0, q=.60); T = lambda a, c, w, d, n, h=15: b.box(x+a, y+c, w, d, h-5, h, n, 0); [T(a, -1, 4, 1.5, 'black') for a in (-9, 9)]; [T(a, -4.5, 6, 1.3, 'cobble', 20) for a in (-9, 9)]; T(0, 2, 2.4, 4.5, 'cobble', 20); T(0, 8.5, 8, 1.3, 'black'); T(-15, 9, 4, 2, 'moss'); T(13, 11, 5, 1.6, 'moss'); T(-4, 12, 5, 1.4, 'moss')      # 하늘 보고 누운 왕의 돌머리
    [b.box(x+a, y-15+abs(a)*.16, 3, 1.7, 0, 26-abs(a)*.25, 'andes', 0) for a in (-22,-13,-4,4,13,22)]; b.box(x+44, y+3, 6, 3.4, 0, 24, 'cobble', 0); b.box(x+44, y+3, 7.4, 4, 19, 24, 'moss', 0); b.box(x+58, y+7, 7, 3, 0, 9, 'cobble', 0); keep(x+14, y+4, 66, 32)
    x, y = 996, 634; [(b.box(x+a, y, 11, 5.4, 0, h, 'cobble', 0), b.box(x+a, y, 12.4, 6, h-5, h, 'stone', 0), b.box(x+a, y, 9, 4.4, h, h+2.6, 'plank', 0)) for a, h in ((-21,44), (21,33))]; b.box(x, y, 11, 2.4, 22, 29, 'cobble', 0); [b.box(x+a, y, 3.6, 2.4, 0, h, 'stone', 0) for a, h in ((-38,24), (-45,17), (-53,20), (-61,9), (-74,6), (38,18), (45,22), (52,10), (60,13), (74,5))]; keep(x, y+6, 88, 28)      # 이 빠진 성벽
    bx = lambda i, k, h0=0, h1=1, w=1: b.box((227.5+i+(w-1)/2)*u, (218.5+k)*u/2, u*(w*.5-.02), u*.24, h0*u, h1*u, 'bone', 0)      # 거인의 뼈: 정본 모양(12/21 판 그대로)
    def seg(P, w=1, h0=0, h1=1):
        for (i, k), (j, l) in zip(P, P[1:]):
            n = max(abs(j-i), abs(l-k), 1)
            for t in range(n+1): bx(round(i+(j-i)*t/n), round(k+(l-k)*t/n), h0, h1, w)
    seg([(-6,0), (-6,2)]); seg([(-3,0), (-3,2)]); bx(-5, 1, w=2); seg([(-5,2), (-5,4)], 2); seg([(-5,4), (-7,11)]); bx(-8, 12, w=3); bx(-8, 13, w=3); seg([(-7,14), (-3,22)], 2); seg([(3,22), (6,18)], 2); bx(9, 14); bx(8, 15)
    for k in (22, 23, 24): bx(-4 if k < 24 else -2, k, w=9 if k < 24 else 5)
    for k in range(19, 47): bx(0, k, 0 if k < 25 or k > 44 else 1, 1 if k < 22 else 2)
    for k, q in ((29,5), (33,6), (37,7), (41,6)):
        for g in (-1, 1):
            for i in range(1, q): bx(g*i, k, 1, 2)
            bx(g*q, k, 0, 2); bx(g*q, k+1, 0, 1)
    bx(-5, 45, 0, 2, 11); seg([(-6,45), (-9,50)], 2); seg([(-9,50), (-8,55)]); bx(-10, 56, w=5); [bx(i, 57) for i in (-11,-9,-7,-5)]; seg([(5,45), (8,46)], 2, 0, 2); seg([(9,47), (7,51)]); bx(5, 52, w=5); [bx(i, 53) for i in (4,6,8,10)]; bx(-1, 50, w=2); bx(1, 54); bx(-3, 53); keep(1140, 622, 74, 92)
    b.box(1529, 677, 34, 3.6, 5, 9, 'stone', 0); [b.box(1529, 677+c, 34, .8, 9, 13, 'cobble', 0) for c in (-3.6, 3.6)]; [b.box(1529+a, 677+c, 3, 1.6, -5, 18, 'cobble', 0) for a in (-10, 10) for c in (-4.6, 4.6)]; keep(1529, 677, 52, 20)      # 강 위 긴 돌다리
    # ── 바스락노을숲
    x, y = 1174, 403; b.box(x+10, y-1, 9, 3, 0, 5, 'ice', -10); b.box(x+4, y+2, 4, 2, 0, 5, 'ice', -10); [b.ball(x+a, y+c, q, 0, 'dark', -6, False, 1.1) for a, c, q in ((-34,8,8), (-22,12,5), (-44,4,5))]; keep(x, y, 86, 36)
    for x, y in ((1030,372), (1206,342), (1050,466)):      # 꽃봉오리 샘 세 곳: 테라코타 꽃잎이 샘을 감쌈
        for k in range(8): t = k*.7854+.39; up = math.sin(t) < .2; b.box(x+21*math.cos(t), y+10.5*math.sin(t), 6, 3, 0, 24 if up else 9, 'flr' if k % 2 else 'flame', 0); b.box(x+27*math.cos(t), y+13.5*math.sin(t), 4, 2, 0, 34 if up else 6, 'redtop' if k % 2 else 'flr', 0)
        b.cyl(x, y, 18, 0, 6, 'water', 0); b.box(x, y, 2.4, 1.3, 6, 16, 'ice', 0); keep(x, y+4, 46, 30)
    # ── 꾸벅나른숲
    x, y = 590, 722; b.cyl(x, y, 21, 0, 92, 'log', 0); [b.line([(x, y), (x+a, y+c)], 7, 0, 12, 'log', 0) for a, c in ((-58,10), (62,9), (-30,20), (34,20), (0,22))]; [b.line([(x, y), (x+a, y+c)], 11, 0, 24, 'log', 0) for a, c in ((-26,6), (28,6), (0,12))]
    for a, h, q in ((-92,84,20), (92,84,20), (-70,80,24), (70,80,24), (-44,78,25), (44,78,25), (-18,80,24), (18,80,24), (-80,100,22), (80,100,22), (-54,100,26), (54,100,26), (-26,100,26), (26,100,26), (0,104,26), (-60,118,22), (60,118,22), (-32,122,26), (32,122,26), (0,124,27), (-16,138,22), (18,139,22), (-24,82,24), (24,82,24), (0,92,26)):
        c = r.uniform(-14, 6) if h not in (82, 92) else 16; b.ball(x+a, y-4+c, q, h, 'leafel' if r.random() < .2 else 'leaf', 0, sz=.8)
    [b.line([(x+a*.3, y+13), (x+a, y+16)], 3, h, h+6, 'log', 0) for a, h in ((-60,84), (58,88), (-34,104), (40,112))]; keep(ELF[0], ELF[1]+4, 156, 78)
    x, y = 728, 752; b.f(x, y, 34, 13, lambda A, C: np.where(np.abs(A-x) < 34, 66-((A-x)/34)**4*24-np.clip(C-y, 0, None)*.8, -1e4), 0, 'rock', 0, False); b.box(x+2, y+13.6, 10, 1, 0, 60, 'fall', 0); b.box(x+2, y+4, 10, 11, 58, 62, 'water', 0); [b.box(x+a, y+17, 5, 2, 0, 5, 'cloud', -5) for a in (-8, 3, 12)]; [b.box(x+a, y-2, 7, 4, 58, 70, 'leafel', 0) for a in (-22, 24)]; keep(x, y+10, 46, 34)      # 깊은숨폭포
    for a, c, q in ((784,700,1), (842,704,.9), (872,718,1)): b.cyl(a, c, 11*q, 0, 13*q, 'log', 0); b.cyl(a, c, 14*q, 13*q, 18*q, 'leafel', 0); b.cyl(a, c, 8*q, 18*q, 24*q, 'leafel', 0); b.box(a, c+5.6*q, 2.4, .7, 0, 8, 'glow', 0)      # 소곤잎새마을: 그루터기·버섯·이끼 집
    for a, c, q in ((760,690,1), (814,692,1.2), (858,692,.9), (896,706,.9)): b.box(a, c, 4*q, 2.2*q, 0, 13*q, 'white', 0); b.cyl(a, c, 13*q, 13*q, 18*q, 'flr', 0); b.cyl(a, c, 9*q, 18*q, 22*q, 'flr', 0); b.box(a-5, c, 1.6, 1, 18*q, 23*q, 'white', 0)
    [(b.ball(a, c, 12, 0, 'moss', 0, False, 1.1), b.box(a, c+6.4, 2.4, .7, 0, 8, 'black', 0)) for a, c in ((828,712), (800,714))]; keep(826, 706, 88, 28)
    # ── 어깨동무 마운틴: 사쿠나 언덕
    x, y = 884, 940; b.box(x, y, 3.4, 1.8, 0, 26, 'log', 34); [b.ball(x+a, y+c, q, h, 'leafpk', 34) for a, c, h, q in ((-20,0,30,15), (20,1,30,15), (0,3,28,16), (-10,-3,42,16), (12,-2,42,16), (0,-3,52,13))]; keep(829, 926, 154, 46)
    # ── 산들바람언덕
    X = lambda a, c: (1262+a, 784+c-6)
    for a, c, rf in ((-60,-18,'slate'), (-30,-26,'cobble'), (6,-29,'slate'), (42,-24,'cobble'), (70,-14,'slate'), (-78,-4,'cobble'), (84,3,'slate')): house(*X(a, c), 1.05, rf, 'plank')
    x, y = X(24, -40); g = b.gh(x, y); b.box(x, y, 6, 3, 0, 30, 'stone', g); b.pyr(x, y, 8, 30, 50, 'slate', g, 4)      # 언덕 위 예배당 탑(마을의 일부)
    for i, (a, c) in enumerate(((-52,2), (-30,8), (-6,11), (20,10), (46,5), (-40,-9), (-14,-13), (20,-13), (46,-10), (66,-2))):      # 장터 천막
        x, y = X(a, c); g = b.gh(x, y); [b.box(x+q, y+w, 1.2, .7, 0, 9, 'log', g) for q in (-7, 7) for w in (-3, 3)]; [b.box(x-6+j*5, y, 2.4, 4.4, 9, 13+(5 if 0 < j < 3 else 0), 'wool' if j % 2 else ('flr' if i % 3 == 0 else 'brown' if i % 3 == 1 else 'roofs'), g) for j in range(4)]
    b.cyl(*X(2, -2), 13, 0, 2.6, 'pave'); keep(1262, 782, 112, 46)
    x, y = 1138, 776; g = b.gh(x, y); [b.box(x+a, y-8, 1.4, 9, 0, 6, 'log', g) for a in (-24, 24)]; b.box(x, y-17, 25, .8, 0, 6, 'log', g); b.box(x, y+4, 20, 5.4, 0, 10, 'wool', g); [b.gable(x-17.5+j*5, y+4, 2.4, 7, 10, 26, 'wool' if j % 2 else 'brown', g) for j in range(8)]; b.box(x, y+3, 3.6, 2, 24, 40, 'wool', g); b.box(x+4, y+5, 3.6, 2, 32, 38, 'wool', g); b.box(x-3, y+3, 1.4, 2.2, 30, 41, 'brown', g); b.box(x, y+9.6, 4, .7, 0, 8, 'black', g); keep(x, y, 46, 26)      # 따그닥 마구간: 말 머리 얹은 천막
    # ── 둥실구름고원
    T = {k: (x, ty+hh) for k, (x, ty, rx, hh) in PL.items()}
    def yurt(x, y, s=1): b.cyl(x, y, 11*s, 0, 10*s, 'wool'); b.cyl(x, y, 7*s, 10*s, 15*s, 'wool'); b.box(x, y, 2.4, 1.3, 15*s, 20*s, 'brown'); b.box(x, y+5.6*s, 2.2, .7, 0, 8, 'brown')
    for k, L in (('NW', ((-20,-3), (14,-6), (2,6), (26,4))), ('NE', ((-22,2), (4,-7), (24,-1), (2,6))), ('W', ((-32,2), (-6,-8), (22,-6), (8,8), (34,6))), ('SE', ((-26,-6), (2,-10), (28,-5), (-14,5), (16,5))), ('S', ((-28,0), (0,-7), (26,-1)))): [yurt(T[k][0]+a, T[k][1]+c) for a, c in L]
    for k, a, c in (('NW',-34,4), ('NE',34,6), ('W',-44,-6), ('W',46,-4), ('SE',42,4), ('SE',-44,4), ('S',12,6), ('c',-84,4), ('c',82,8), ('c',-74,-14), ('c',74,-14), ('c',-60,18)): tree(T[k][0]+a, T[k][1]+c, .75)
    x, y = T['c']; y -= 4; g = b.gh(x, y); b.box(x, y, 54, 20, 0, 5, 'andes', g); b.box(x, y, 47, 17, 5, 10, 'pave', g); b.box(x, y+22, 8, 6, 0, 5, 'stone', g); [b.cyl(x, y-1, w, h0, h, n, g) for w, h0, h, n in ((22,10,16,'stone'), (16,16,24,'andes'), (10,24,34,'stone'), (5,34,48,'quartz'))]; b.box(x, y-1, 2.4, 1.3, 48, 56, 'gold', g)      # 하늘제단
    for a, c, h in ((-44,-13,36), (-26,-15,44), (26,-15,42), (44,-13,34), (-47,0,26), (47,0,28), (-42,12,22), (-26,13,15), (26,13,15), (42,12,24)): b.box(x+a, y+c, 4.4, 2.4, 10, h, 'stone' if a % 4 else 'andes', g); b.box(x+a, y+c, 2.4, 1.3, h, h+6, 'stone', g)
    keep(1868, 560, 196, 136)
    for x, y, w in ((1640,612,40), (1996,646,44)):      # 유성의 폭포 두 곳: 벼랑 밑 폭포 굴
        b.f(x, y, w, 14, lambda A, C: np.where(np.abs(A-x) < w, 74-np.abs((A-x)/w)**2.4*44-np.clip(C-y+4, 0, None)*1.5+4*np.sin(A*.4), -1e4), 0, 'rock', 0, False); b.box(x, y+14.6, 17, .9, 0, 38, 'black', 0); b.box(x, y+14.8, 11, .9, 38, 44, 'black', 0)
        [b.box(x+a, y+15.4+o, q, 1, h0, h1, 'fall', 0) for a, q, h0, h1, o in ((-2,4,26,42,0), (2,7,14,28,1), (-1,10,0,14,2))]; b.box(x, y+20, 15, 2.4, 0, 3, 'water', -2); [b.box(x+a, y+17, 2.4, 1.3, 0, 7, 'ice', 0) for a in (-20, 20)]; keep(x, y+12, 54, 32)
    for x, y, a, c, h in ((1846,678,24,8,16), (1888,676,26,8,16), (1862,686,34,9,11), (1826,690,20,7,8), (1906,688,22,7,8), (1850,695,24,7,5), (1882,696,24,7,5), (1866,701,18,5,3)): b.f(x, y, a, c, lambda A, C: np.where(((A-x)/a)**2+((C-y)/c)**2 < 1, h, -1e4), 0, 'calc', 0, False); b.f(x, y, a-4.4, c-2.2, lambda A, C: np.where(((A-x)/(a-4.4))**2+((C-y)/(c-2.2))**2 < 1, h, -1e4), h-5, 'water', 0, False)      # 하얀접시 못
    b.box(1868, 667, 4, 1.2, 0, 72, 'fall', 0); keep(1866, 690, 62, 30)
    # ── 겨울잠설원
    x, y = 1650, 252; g = b.gh(x, y); b.box(x, y, 34, 8, 0, 30, 'slate', g); b.gable(x, y, 34, 9, 30, 50, 'snow', g); b.cyl(x-34, y, 14, 0, 26, 'slate', g); b.cyl(x-34, y, 12, 26, 32, 'snow', g); [b.box(x-30+i*12, y+10, 1.8, 2, 0, 22, 'stone', g) for i in range(6)]; [b.box(x-24+i*12, y+8.6, 2.2, .7, 10, 24, 'ice', g) for i in range(5)]      # 쌍탑 교회
    for e, c, h in ((36,-5,66), (58,5,66)): b.box(x+e, y+c, 8, 4.4, 0, h, 'stone', g); b.pyr(x+e, y+c, 9.4, h, h+26, 'slate', g, 5); b.box(x+e, y+c+4.6, 2.4, .7, h-20, h-6, 'black', g)
    b.pyr(x-4, y, 5, 48, 78, 'slate', g, 2.6); keep(x+8, y+6, 84, 42)
    x, y = 1784, 226; g = b.gh(x, y); b.cyl(x, y, 54, 0, 5, 'andes', g, q=.40); b.cyl(x, y, 45, 5, 6, 'ice', g, q=.40); b.cyl(x, y, 39, 5, 6, 'snow', g, q=.40); b.cyl(x, y, 24, 5, 6, 'ice', g, q=.40); b.cyl(x, y, 18, 5, 6, 'pave', g, q=.40)      # 눈꽃고리 성소: 거대한 기둥이 둥글게
    for t, h in ((-.4,62), (.45,40), (1.25,30), (2.0,24), (2.75,46), (3.6,70), (4.35,92), (5.15,78)): a, c = 42*math.cos(t), 16*math.sin(t); b.box(x+a, y+c, 7, 3.6, 5, h, 'andes', g); b.box(x+a, y+c, 8.6, 4.4, 5, 10, 'stone', g); b.box(x+a, y+c, 8.6, 4.4, h-5, h, 'snow', g)
    keep(x, y+4, 88, 50)
    for a, c, s in ((-26,2,1), (2,-6,1.3), (28,3,1), (-6,8,1), (-44,-6,.9)):      # 코코아 언덕 산장 다섯
        x, y = 1478+a, 202+c; g = b.gh(x, y); b.box(x, y, 9*s, 4.4*s, -8, 9*s, 'darkwood', g); b.gable(x, y, 11*s, 5.6*s, 9*s, 20*s, 'snow', g); b.box(x+6*s, y, 1.6, 1, 9*s, 24*s, 'cobble', g); b.box(x-2, y+4.8*s, 2.2, .6, 0, 7, 'glow', g)
    b.ball(1492, 190, 7, 72, 'cloud', 0, sz=.6); b.ball(1500, 186, 9, 84, 'cloud', 0, sz=.6); keep(1478, 208, 74, 30)
    # ── 텁터비사막
    x, y = 1796, 876; b.box(x, y, 62, 31, 0, 10, 'sandst', 0); b.box(x, y, 58, 29, 10, 11, 'pave', 0); b.box(x, y, 52, 26, 10, 11, 'water', 0); [b.box(x+a, y+c, 7, 3.6, 0, 16, 'sandst', 0) for a in (-55, 55) for c in (-27, 27)]; [b.pyr(x+a, y+c, 7, 16, 27, 'gold', 0, 3.6) for a in (-55, 55) for c in (-27, 27)]      # 황금사장 무덤
    for w, h0, h in ((44,0,21), (37,21,31), (30,31,41)): b.box(x, y, w, w*.5, h0, h, 'pyr', 0); b.box(x, y, w, w*.5, h-3, h, 'sandst', 0)
    b.pyr(x, y, 24, 41, 72, 'pyr', 0, 12); b.pyr(x, y, 9, 60, 78, 'gold', 0, 4.6)
    for i in range(8): b.box(x, y+30-i*2.5, 7, 1.4, 0, 6+i*5, 'quartz', 0)
    [b.box(x+a, y+32, 4, 2, 0, 24, 'sandst', 0) for a in (-12, 12)]; [b.box(x+a, y+32, 5, 2.4, 24, 28, 'gold', 0) for a in (-12, 12)]; keep(x, y, 84, 48)
    for t in range(13): t = t*.483; palm(1914+38*math.cos(t), 809+12*math.sin(t), .85 if math.sin(t) < .5 else .65)      # 야자나무 쉼터
    for a, c, w, h, n in ((-18,-7,8,14,'adobe'), (2,-9,9,18,'sandst'), (22,-6,8,13,'adobe'), (-30,2,8,12,'sandst'), (-8,3,9,14,'adobe'), (14,4,8,17,'adobe'), (32,4,7,12,'sandst')): X0, Y0 = 1966+a, 838+c; b.box(X0, Y0, w, 4, 0, h, n, 0); b.box(X0, Y0, w*.55, 2.2, h, h+4, 'copper' if a % 4 else 'sandst', 0); b.box(X0-1, Y0+4.4, 2, .6, 0, 7, 'black', 0)
    keep(1846, 850, 216, 112)
    # ── 그믐달 늪지대
    x, y = 794, 1158; b.f(x, y, 74, 26, lambda A, C: 30*np.clip(1.25-np.hypot((A-x)/74, (C-y)/26), 0, .8)/.8+3*np.sin(A*.5), 0, 'rock', -5, False); g = 20      # 카리아 루아리아
    for a, c, w, h, rh in ((-40,-6,6,40,2.6), (40,-6,6,37,2.6), (-20,-9,7,56,2.6), (22,-9,7,50,2.6), (1,-11,10,72,2.8), (-54,2,5,24,2.4), (56,2,5,26,2.4), (-30,2,5,32,2.5), (31,2,5,30,2.5)): tower(x+a, y+c, w, h, 'roofb', rh, 'stone', g)
    b.box(x, y+4, 44, 3.4, 0, 22, 'stone', g); [b.gable(x+a, y+4, 13, 4.6, 22, 32, 'roofb', g) for a in (-26, 26)]; b.box(x, y+7.8, 6, .7, 0, 16, 'black', g); [b.box(x+a, y+7.8, 2.2, .7, 8, 15, 'glow', g) for a in (-32,-20,20,32)]; b.box(x+1, y-5.6, 3, .8, 46, 58, 'glow', g)
    b.box(x-92, y+6, 26, 2.4, 16, 21, 'stone', -5); [b.box(x-114+i*11, y+6, 2.4, 1.6, 0, 16, 'cobble', -5) for i in range(5)]; keep(x, y-4, 122, 50)
    x, y = 672, 1120; [b.box(x+17*math.cos(t), y, 3.4, 1.6, 20+17*math.sin(t)-3, 20+17*math.sin(t)+3, 'quartz', -5) for t in np.arange(0, 6.28, .16)]; b.cyl(x, y, 24, 0, 5, 'stone', -5, q=.42); [b.box(x+a, y+c, 2.4, 1.4, 0, h, 'cobble', -5) for a, c, h in ((-30,4,9), (28,6,7), (-20,9,6), (14,10,5))]; keep(x, y, 44, 34)      # 달맞이문
    x, y = 598, 1012; [b.cyl(x+i*2.3, y, 9.5-i*.12, i*5, i*5+5, 'cobble' if i % 3 else 'stone', 0) for i in range(9)]; b.cyl(x+23, y, 12, 45, 50, 'stone', 0); b.cone(x+27, y, 13, 50, 76, 'roofs', 0); b.box(x+14, y+5, 2.2, .7, 26, 33, 'glow', 0); b.box(x, y+5.4, 2.4, .7, 0, 9, 'black', 0); [b.box(x+a, y+c, 4, 2, 0, 5, 'cobble', 0) for a, c in ((-18,3), (30,7), (42,2))]; keep(x+10, y, 40, 24)      # 마법 사탑
    for a, c, h, tl in ((-40,-4,12,0), (-22,8,9,1), (34,-5,12,0), (18,9,8,1), (44,6,9,0), (-48,6,7,1)): x, y = 700+a, 1034+c; b.gable(x, y, 11, 5, 0, h+5, 'darkwood' if tl else 'slate', -5); b.box(x+7, y, 1.6, 1, 0, h+7, 'cobble', -5)      # 잠긴종마을: 물에 잠긴 지붕과 종탑
    x, y = 700, 1030; b.box(x, y, 7, 3.6, 0, 22, 'cobble', -5); [b.box(x+a, y+c, 1.4, .9, 22, 33, 'cobble', -5) for a in (-5.4, 5.4) for c in (-2.4, 2.4)]; b.box(x, y, 3, 1.6, 24, 31, 'gold', -5); b.pyr(x, y, 9, 33, 47, 'slate', -5, 4.6); keep(700, 1038, 78, 38)
    for a, c in ((-30,-2), (-8,-10), (16,-4), (-14,8), (10,10)):      # 그믐달마을: 장대 위 집
        x, y = 860+a, 1032+c; [b.box(x+p, y+q, 1.2, .8, 0, 16, 'log', 0) for p in (-7, 7) for q in (-3, 3)]; b.box(x, y, 10, 4.6, 15, 18, 'plank', 0); b.box(x, y, 7.6, 3.6, 18, 27, 'plank', 0); b.gable(x, y, 10, 5, 27, 37, 'thatch', 0); b.box(x, y+3.8, 1.8, .6, 19, 25, 'glow', 0)
    keep(860, 1032, 52, 32)
    x, y = 964, 1036; [b.box(x+30*math.cos(t), y+14*math.sin(t), 3.4, 1.8, 3, 7, 'plank', -5) for t in np.arange(1.75, 4.55, .07)]; b.box(x-42, y, 13, 1.6, 3, 7, 'plank', -5); [boat(x+a, y+c, .8) for a, c in ((-8,-6), (12,-2), (-6,7))]; [b.box(x+30*math.cos(t), y+14*math.sin(t), 1.2, .7, 7, 14, 'glow', -5) for t in (1.8, 3.14, 4.5)]; keep(x-8, y, 50, 24)      # 달조각 나루
    x, y = 930, 1098; b.cyl(x, y, 21, 0, 5, 'quartz', 0); b.ball(x, y, 19, 6, 'glass', 0, False, 1.35); [b.box(x+a, y+q, 1.2, .8, 6, 6+h, 'roofs', 0) for a, q, h in ((-10,8.4,14), (0,9.6,16), (10,8.4,14))]; b.box(x+4, y-1, 6, 3, 26, 34, 'leaf', 0); b.box(x-9, y+4, 4, 2, 18, 24, 'leafel', 0); b.box(x, y+10, 3, .8, 0, 8, 'black', 0); keep(x, y, 34, 26)      # 유리방울 온실
    # ── 네 섬
    x, y, _, _ = ISLE[0]
    for i, (a, c) in enumerate(((-70,-8), (-40,-20), (-8,-16), (28,-24), (62,-12), (-52,8), (-20,6), (16,2), (48,8), (76,4))): house(x+a, y+c, 1, ('roofd', 'copper', 'roofs')[i % 3], 'brick' if i % 2 else 'plank')      # 삐거덕마을
    [(b.box(x+a, y+c, 2.4, 1.3, 0, 40, 'copper'), b.box(x+a, y+c, 4, 2, 35, 40, 'brick'), b.ball(x+a+8, y+c-2, 7, 50, 'cloud', None, sz=.6)) for a, c in ((-26,-24), (44,-20))]
    keep(x, y-4, 92, 30)
    x, y, _, _ = ISLE[2]
    def plant(p, q, s=1): g = b.gh(p, q); b.box(p, q, 15*s, 5.6*s, 0, 14*s, 'brick', g); b.gable(p, q, 16.5*s, 6.6*s, 14*s, 22*s, 'slate', g); [(b.box(p+a*s, q-5*s, 2.6*s, 1.5*s, 0, 44*s, 'brick', g), b.box(p+a*s, q-5*s, 3.4*s, 1.9*s, 39*s, 44*s, 'copper', g), b.ball(p+a*s+6, q-7*s, 7*s, 54*s, 'cloud', g, sz=.6), b.ball(p+a*s+15, q-9*s, 9*s, 64*s, 'cloud', g, sz=.6)) for a in (-9, 1, 11)]; [b.box(p+a*s, q+5.8*s, 2, .6, 4, 10, 'glow', g) for a in (-9, 0, 9)]
    [plant(x+a, y+c, s) for a, c, s in ((-66,-16,.95), (4,-20,1.1), (70,-14,.95), (-68,16,.85), (6,16,.85), (72,18,.85))]      # 뭉게굴뚝단지
    x, y = 1336, 1112; g = SEA+10      # 바다 정거장
    for a0, a1, c0, c1 in ((-76,-44,-3,3), (44,76,-3,3), (-5,5,-34,-18), (-5,5,18,34)): b.box(x+(a0+a1)/2, y+(c0+c1)/2, (a1-a0)/2, (c1-c0)/2, 4, 9, 'plank', g-4)
    b.f(x, y, 48, 22, lambda A, C: np.where(np.abs(A-x)/48+np.abs(C-y)/22 < 1.42, 10, -1e4), 0, 'copper', g, False); b.f(x, y, 45, 20, lambda A, C: np.where(np.abs(A-x)/45+np.abs(C-y)/20 < 1.40, 10, -1e4), 5, 'plank', g, False); [b.cyl(x+48*math.cos(t), y+22*math.sin(t), 5, 0, 15, 'copper', g) for t in [.39+k*.7854 for k in range(8)]]; g += 10
    b.box(x, y, 12, 6, 0, 36, 'slate', g); b.box(x, y, 14, 7, 32, 36, 'copper', g); b.box(x, y, 9, 4.6, 36, 60, 'slate', g); b.box(x, y, 11, 5.4, 58, 62, 'copper', g); b.box(x, y, 6, 3, 62, 78, 'slate', g); b.box(x, y, 3, 1.6, 78, 90, 'roofs', g); b.box(x, y, 1.3, .8, 90, 106, 'copper', g); [b.box(x+a, y+6.4, 1.6, .6, h, h+6, 'glow', g) for a in (-6, 0, 6) for h in (10, 22)]; b.box(x, y+5, 1.8, .6, 44, 52, 'glow', g)
    [(b.cyl(x+a, y+c, 7, 0, h, 'brick', g), b.cyl(x+a, y+c, 8.4, h-4, h, 'copper', g)) for a, c, h in ((26,-6,34), (38,1,26))]; [b.cyl(x+a, y+c, 10, 0, 6, 'quartz', g) for a, c in ((-28,6), (-13,13))]; b.box(x-29, y-7, 9, 4, 0, 11, 'brick', g); b.gable(x-29, y-7, 10, 5, 11, 18, 'slate', g)
    for x, y, s in ((1690,1052,1.1), (1048,1140,1)): b.f(x, y, 22*s, 6*s, lambda A, C: np.where(((A-x)/(22*s))**2+((C-y)/(6*s))**2 < 1, 10*s+((A-x)/(22*s))**2*6, -1e4), 0, 'log', SEA, False); b.box(x, y, 1.3, .8, 10, 50*s, 'log', SEA); b.box(x+2, y, 11*s, 1.2, 18*s, 42*s, 'wool', SEA)
    # ── 나무
    wet = [ID[n] for n in ('water', 'lava', 'ice', 'sand', 'bog', 'teal', 'sea', 'red')]
    def mat(x, y): k, i = int(y/(u/2)), int(x/u); return b.V[k, max(0, b.lv[k, i]-1), i]
    def fill(cx, cy, a, c, gap, fn, n=2600, hi=26, isle=False):
        P = []
        for _ in range(n):
            t, q = r.uniform(0, 6.283), math.sqrt(r.random()); x, y = cx+a*q*math.cos(t), cy+c*q*math.sin(t)
            if not (20 < x < W-20 and 20 < y < H-20) or not free(x, y): continue
            if all((b.land if isle else b.main)[int(v), int(p)] for p, v in ((x, y), (x, y+8), (x+12, y), (x-12, y))) and -12 < b.gh(x, y) < hi and mat(x, y) not in wet and all((x-p)**2+((y-v)*1.7)**2 > gap*gap for p, v in P): P.append((x, y))
        for x, y in sorted(P, key=lambda q: q[1]): fn(x, y)
        occ.extend((x, y, 7, 5) for x, y in P)
    g0 = 21; fill(1165, 402, 258, 124, g0, lambda x, y: tree(x, y, 1.0*r.uniform(.85, 1.12), 'leafau'), 3200, 34); fill(570, 672, 196, 164, g0, lambda x, y: tree(x, y, 1.05*r.uniform(.85, 1.15), 'leafel'), 3400)
    fill(1700, 236, 372, 150, 27, lambda x, y: spruce(x, y, r.uniform(.75, 1.05)), 1300, 24); fill(1850, 590, 240, 130, 30, lambda x, y: tree(x, y, r.uniform(.8, 1.0)), 700)
    fill(450, 300, 130, 110, 34, lambda x, y: tree(x, y, .8), 300); fill(840, 270, 90, 90, 34, lambda x, y: tree(x, y, .8), 260)
    for cx, cy, a, c in ((960,570,50,24), (1060,740,44,34), (980,760,60,40), (1400,560,50,40), (1470,740,34,60), (900,620,30,24), (1060,830,50,24), (1440,500,30,30), (930,860,50,36), (980,880,40,30), (1480,830,30,30), (1340,560,40,24), (640,870,60,40), (1010,700,60,20)): fill(cx, cy, a, c, g0+3, lambda x, y: tree(x, y, r.uniform(.8, 1.08)) if r.random() < .75 else spruce(x, y, r.uniform(.8, 1.05), 'leaf'), 90)
    fill(1262, 790, 168, 58, 25, lambda x, y: tree(x, y, .8), 420, 60); fill(790, 1085, 200, 125, 27, lambda x, y: tree(x, y, .8, 'moss' if r.random() < .6 else 'leafel'), 800)
    for (x, y, a, c), n, gp in zip(ISLE, ('leaf',)*4, (20, 24, 34, 26)):
        if x > 1300 or y < 1100: fill(x, y, a*.92, c*.86, gp, lambda p, q: (tree if y < 1100 or r.random() < .7 else lambda *z: tree(z[0], z[1], z[2], 'leafpk'))(p, q, .78), 420, 26, True)
    return occ
