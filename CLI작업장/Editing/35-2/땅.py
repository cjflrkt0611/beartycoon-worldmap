# -*- coding: utf-8 -*-
"""35-2 월드맵 지도의 땅. 그림체·블록 틀은 19-0/모형.py(12/21에 고르신 마인크래프트 시안), 땅과 자리는 12/29 정본에 맞춤.
월드 좌표 → 그림 단위: at(wx, wz). 보기 좋게 조금씩 옮긴 자리는 장면.py에 바로 적음."""
import sys; from pathlib import Path
A19 = Path(__file__).resolve().parents[1]/'19-0'; sys.path[:0] = [str(Path(__file__).resolve().parent), str(A19)]
import 모형 as O; from 모형 import *
MORE = 'ashg bog wool brown glass quartz sandst andes calc teal roofg flame darkwood cobble pave slate'.split()
for n in MORE:
    if n not in ID: ID[n] = len(NAMES); NAMES.append(n)
at = lambda wx, wz: (334+(wx-100)*.3048, 65+wz*.2216)
ISLE = [(1182,1030,112,50), (1488,1024,112,56), (1188,1214,114,52), (1496,1206,110,50)]      # 북서, 북동, 남서, 남동
PL = dict(c=(1868,476,102,84), NW=(1745,424,44,76), NE=(1988,426,44,78), W=(1702,514,58,78), SE=(1994,556,56,78), S=(1868,574,50,74))
RIV = [(1452,436), (1470,470), (1476,506), (1500,560), (1532,618), (1526,677), (1508,726), (1536,781), (1526,829), (1556,876), (1580,915)]
ELF, DES, LOB = (590,738,142,64), (1842,858,198,85), (1262,744,182,40)
blob = lambda x, y, a, b, s=0, q=.14: [(x+a*math.cos(t)*(1+q*math.sin(3*t+x+s)), y+b*math.sin(t)*(1+q*.85*math.cos(2*t+y))) for t in [.1571*i for i in range(40)]]


def terrain(F):
    w, h = int(W*F), int(H*F); Y, X = np.mgrid[0:h, 0:w].astype(np.float32)/F; r = np.random.default_rng(19)
    def ras(P, wd=0):
        m = Image.new('L', (w, h), 0); d = ImageDraw.Draw(m); Q = [(a*F, b*F) for a, b in P]
        if wd: d.line(Q, fill=255, width=max(1, int(wd*F)), joint='curve')
        else: d.polygon(Q, fill=255)
        return np.asarray(m) > 0
    nz = lambda c, s, o=4: np.asarray(Image.fromarray(noise(c, s, o)).resize((w, h), Image.BILINEAR))
    n1, n2, n3 = nz(150, 3), nz(46, 13), nz(16, 23, 3); wx, wy = (n1-.5)*70+(n2-.5)*34, (nz(150, 9)-.5)*50+(nz(46, 14)-.5)*24
    main = ras(M.rough(M.COAST, 6.5, 4, 11)); isl = [ras(M.rough(blob(x, z, a, b, i, .10), 1.6, 20+i, 6)) for i, (x, z, a, b) in enumerate(ISLE)]
    isle = np.any(isl, 0); land = main | isle; din = ndi.distance_transform_edt(land).astype(np.float32)/F
    Hh = np.where(land, (n2-.5)*11*np.clip(din/34, 0, 1)*main, SEA).astype(np.float32); m = np.where(land, ID['grass'], ID['sea']).astype(np.uint8)
    E = lambda x, y, a, b, k=1: ((X+wx*k-x)/a)**2+((Y+wy*k-y)/b)**2
    def put(c, n): m[c & land] = ID[n]
    put(E(625, 330, 262, 150) < 1, 'dry'); put(E(622, 440, 218, 100) < 1, 'ashg'); put(E(1165, 402, 276, 136) < 1, 'autumn'); put(E(1130, 560, 130, 60) < 1, 'dry'); put(E(1715, 226, 352, 172) < 1, 'snow'); put(E(795, 1088, 215, 130) < 1, 'swamp'); put(E(1846, 866, 256, 112, .7) < 1, 'redtop'); put(E(585, 700, 210, 180) < 1, 'moss')
    put((din < 7+9*(n2-.3)) & main & (m != ID['snow']) & (m != ID['swamp']) & (n1 > .38), 'sand')
    def mount(x, y, a, hh, p=1.15, mt=None, cap=None, sq=.5, s=1, at_=.10):
        d = np.hypot((X-x)/a, (Y-y)/(a*sq)); an = np.arctan2((Y-y)*2, X-x); rg = 1+.16*np.sin(an*5+s)+.10*np.sin(an*11+s*2)+(n3-.5)*.5; v = hh*np.clip(1-d*rg**.6, 0, None)**p; up = (v > .5) & (v > Hh) & land; Hh[up] = v[up]
        if mt: m[up & (v > hh*at_)] = ID[mt]
        if cap: m[up & (v > hh*(.42+.5*(n3-.5)))] = ID[cap]
    # 눈 언덕: 바위산이 아니라 둥근 언덕이 겹침 (12/29 설원)
    k = 0
    for x, y, a, hh in ((1560,160,74,22), (1660,132,84,26), (1760,150,86,24), (1862,196,82,26), (1950,244,70,20), (1600,208,60,15), (1840,262,80,18), (1690,300,70,12), (1500,268,46,10), (2010,300,54,18), (1905,320,66,14), (1770,206,56,13)): k += 1; mount(x, y, a, hh, .8, None, None, .5, k)
    for x, y, a, hh in ((1720,112,40,26), (1822,160,44,28), (1918,206,42,26), (2024,276,40,26), (1612,122,34,22)): k += 1; mount(x, y, a, hh, 1, 'rock', 'snow', .5, k)
    mount(1478, 204, 66, 34, .72, 'snow', None, .5, 4); mount(1512, 196, 26, 30, 1, 'rock', None, .5, 6)      # 코코아 언덕
    # 노을숲: 호수를 두른 바위 고리
    for i, t in enumerate(np.linspace(math.radians(165), math.radians(385), 13)): k += 1; mount(1170+212*math.cos(t), 398+92*math.sin(t), 40*r.uniform(.85, 1.15), 27*r.uniform(.8, 1.25), 1.0, 'rock', 'autumn' if i % 3 else None, .5, k)
    for x, y, a, hh in ((1286,470,40,20), (1052,430,28,16), (470,232,60,16), (560,196,66,18), (760,196,70,18), (852,244,60,18), (430,330,44,14), (930,520,34,14), (1420,560,36,14), (1010,560,30,12), (1452,850,36,12)): k += 1; mount(x, y, a, hh, 1, 'rock' if a < 45 else None, None, .5, k)
    # 화산
    mount(622, 392, 190, 226, 1.16, 'ash', 'dark', .33, 3); d = np.hypot((X-622)/36, (Y-392)/12.5); c = d < 1; Hh[c] = 170; m[d < .86] = ID['lava']; Hh[d < .86] = 164
    for P, wd in (([(598,398),(572,414),(556,424),(536,436),(520,452),(508,470),(498,492)], 7), ([(648,398),(674,406),(694,424),(706,446),(716,470),(724,496)], 7), ([(536,436),(544,456),(556,482)], 4.5)):
        Q = smooth(P, 6); c = ras(Q, wd) & (d > .9) & (Hh > -4); m[c] = ID['lava']; Hh[c] -= 3
    # 어깨동무 마운틴: 물길을 사이에 둔 두 산
    mount(768, 918, 72, 122, 1.0, 'rock', None, .5, 5); mount(890, 920, 78, 132, 1.0, 'rock', None, .5, 8); c = (np.hypot((X-829)/150, (Y-900)/60) < 1.15) & (m == ID['rock']) & (n3 > .60); m[c] = ID['moss']
    c = np.hypot((X-892)/38, (Y-944)/13) < 1; Hh[c] = 34; m[c] = ID['grass']
    # 고원
    def mes(x, ty, rx, hh, mt, top, s, ry=.36):
        y = ty+hh; an = np.arctan2((Y-y)/ry, X-x); q = np.hypot((X-x)/rx, (Y-y)/(rx*ry))/(1+.06*np.sin(3*an+s)+.05*np.sin(7*an+2*s)+(n3-.5)*.16); c = q < 1; Hh[c] = hh+(n2[c]-.5)*4; m[c] = ID[top]; sk = (q >= 1) & (q < 1.12) & land; Hh[sk] = np.maximum(Hh[sk], hh*.30*(1.12-q[sk])/.12); m[sk] = ID[mt]
    for i, (x, ty, rx, hh) in enumerate(PL.values()): mes(x, ty, rx, hh, 'rock', 'grass', i, .34)
    mes(*LOB, 'rock', 'grass', 9, .38)
    # 고리 벽: 엘프 협곡, 사막 바깥벽
    def ring(cx, cy, RX, RY, th, hh, gap, mt, top, flo, s):
        an = np.arctan2((Y-cy)/RY, (X-cx)/RX) % 6.2832; j = 1+.035*np.sin(4*an+s)+.03*np.sin(9*an)+(n3-.5)*.05; q = np.hypot((X-cx)/RX, (Y-cy)/RY)/j; ins = q < 1-th/RX; c = (q < 1) & ~ins; gp = (an > gap[0]) & (an < gap[1])
        Hh[ins] = (n2[ins]-.5)*5; w0 = c & ~gp; Hh[w0] = hh+(n3[w0]-.5)*5; m[w0] = ID[top]; e = (q >= 1) & (q < 1.07) & ~gp & land; Hh[e] = np.maximum(Hh[e], hh*.3*(1.07-q[e])/.07); m[e] = ID[mt]
        if flo: m[ins | (c & gp)] = ID[flo]; Hh[c & gp] = 0
    ring(*ELF, 22, 36, (2.86, 3.42), 'rock', 'moss', None, 1); ring(*DES, 25, 35, (3.66, 4.08), 'red', 'redtop', 'sand', .6)
    c = np.hypot((X-1524)/20, (Y-196)/1) < 0
    # 언 강
    V2 = smooth([(1546,176), (1536,214), (1556,250), (1544,290), (1548,330)], 8); c = ras(V2, 32) & (m != ID['sea']); Hh[c] = -5; m[c] = ID['rock']; c = ras(V2, 19) & land; Hh[c] = -15; m[c] = ID['ice']
    Hh[main] *= np.clip((np.hypot((X-1140)/80, (Y-618)/96)-.75)/.5, 0, 1)[main]      # 거인 뼈 자리는 고르게
    # 물
    def wat(P, n='water', dp=-5): c = ras(P) & land; Hh[c] = dp; m[c] = ID[n]
    c = ras(smooth(RIV, 9), 34) & main & (din > 1); Hh[c] = np.minimum(Hh[c], 0); m[c] = ID['sand']; c = ras(smooth(RIV, 9), 24) & main & (din > 1); Hh[c] = -6; m[c] = ID['water']; wat(blob(1446, 418, 46, 19, 1), dp=-6)
    c = ras(blob(1174, 402, 70, 25, 2, .10)) & land; Hh[c] = 6; m[c] = ID['stone']; wat(blob(1174, 403, 62, 21, 2, .10), 'teal', -6)
    for P, wd in (([(786,776),(800,810),(816,846),(828,880),(830,920),(828,962),(822,992)], 13), ([(816,846),(760,862),(700,890),(684,924),(700,960),(726,990)], 9)): c = ras(smooth(P, 7), wd) & land & (Hh > -6); Hh[c] = -6; m[c] = ID['water']      # 호수 → 두 산 사이와 서쪽
    wat(blob(786, 764, 48, 17, 3), dp=-6); wat(blob(742, 772, 20, 7, 3), dp=-6)
    for q in ((700,1042,66,22), (952,1034,46,19), (676,1112,54,16), (800,1172,122,26), (850,1100,46,13), (610,1062,22,7), (880,1130,26,8), (640,1000,26,7), (884,1002,30,7), (700,1150,22,7)): wat(blob(*q), 'bog', -5)
    wat(blob(906, 948, 18, 5), dp=34-5)      # 사쿠나 언덕 연못 (선반 위)
    wat(blob(1914, 809, 32, 9), dp=-5)      # 사막 물가
    # 섬
    c = isl[0]; m[c & (n2 > .46)] = ID['dry']; c = isl[1] & ras(blob(1488, 1000, 56, 20, 0, .06)); Hh[c] = SEA; m[c] = ID['sea']; c = isl[1] & ras([(1484, 950), (1484, 1000)], 30); Hh[c] = SEA; m[c] = ID['sea']
    dsea = ndi.distance_transform_edt(m != ID['sea'])/F; c = isle & (dsea < 5) & (dsea > 0) & ~isl[2]; m[c] = ID['sand']; Hh[c] = -8
    for q in ((1440,1044,20,7), (1496,1044,24,7), (1544,1036,17,7)): wat(blob(*q))
    c = isl[2] & (dsea > 4); Hh[c] = 16+(n2[c]-.5)*6; m[c] = ID['redtop']; m[c & (n3 > .52)] = ID['dry']; c = isl[2] & (dsea <= 4); m[c] = ID['red']
    for P in ([(1086,1202),(1126,1210),(1186,1206),(1248,1214),(1296,1206)], [(1154,1166),(1158,1196),(1152,1232),(1158,1264)], [(1226,1170),(1222,1206),(1236,1238),(1232,1264)]): c = ras(smooth(P, 6), 11) & isl[2]; Hh[c] = -8; m[c] = ID['red']
    c = isl[3] & (m == ID['grass'])
    for k, n in enumerate(('flp', 'fly', 'white', 'flr', 'flp', 'purple')): m[c & (np.hypot((X-(1424+(k*61) % 150))/34, (Y-(1184+(k//2)*18))/11) < 1.1) & (nz(6, 40+k, 2) > .50)] = ID[n]
    return Hh, m, land, main


O.terrain = terrain
