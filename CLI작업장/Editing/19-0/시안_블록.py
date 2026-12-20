"""시안 1: 완전 마인크래프트 — 블록 모형을 비스듬히 내려다봄"""
from 모형 import *
PAL = dict(sea=(52,104,206), water=(62,124,226), grass=(112,178,70), dry=(150,146,86), autumn=(176,150,62), snow=(244,250,252), sand=(222,208,150), red=(186,92,50), redtop=(212,150,84), stone=(140,140,142), dark=(74,72,80), lava=(240,112,26), ice=(146,190,246), dirt=(134,96,67), leaf=(66,134,48), leafau=(206,104,36), leafel=(48,118,50), leafsp=(58,98,72), leafpk=(240,164,196), log=(102,80,50), plank=(170,134,80), brick=(150,78,62), roofr=(170,62,44), roofd=(58,58,68), roofb=(58,84,140), roofs=(86,150,130), gold=(250,208,62), copper=(206,116,84), bone=(232,226,200), white=(232,230,224), swamp=(96,116,58), mud=(96,78,70), purple=(152,62,170), glow=(255,214,110), black=(24,20,26), fall=(176,214,255), flr=(222,60,48), fly=(250,214,56), flp=(236,130,180), thatch=(196,158,62), adobe=(214,186,140), pyr=(236,184,92), cloud=(250,250,252), rock=(126,122,118), moss=(88,150,56), ash=(104,96,94), green=(80,160,70))
LUT = np.zeros((len(NAMES), 3), np.float32)
for k, v in PAL.items(): LUT[ID[k]] = v
b = Vox(); scene(b); V = b.V; NZ, NY, NX = V.shape; OFF = b.OFF; u = b.u; R = round(H/(u/2))
BI, BF = np.zeros((R, NX), np.uint8), np.zeros((R, NX), np.uint8); BJ, BK = np.zeros((R, NX), np.int32), np.zeros((R, NX), np.int32)
fr = np.ones_like(V, bool); fr[:-1] = V[1:] == 0; tp = np.ones_like(V, bool); tp[:, :-1] = V[:, 1:] == 0
for k in range(NZ):      # 뒤에서 앞으로, 아래에서 위로
    for j in np.flatnonzero(((V[k] > 0) & (fr[k] | tp[k])).any(1)):
        r0 = k-2*(j-OFF+1); row = V[k, j]
        for f, rr, c in ((0, r0, tp[k, j]), (1, r0+1, fr[k, j]), (2, r0+2, fr[k, j])):
            if 0 <= rr < R: c = c & (row > 0); BI[rr, c] = row[c]; BF[rr, c] = f; BJ[rr, c] = j; BK[rr, c] = k
nil = BI == 0; BI[nil] = ID['sea']; BK[nil] = (np.arange(R)[:, None]+np.zeros((R, NX), np.int32))[nil]
# 명암: 왼쪽 앞에서 비치는 해
top = NY-1-np.argmax(V[:, ::-1] > 0, 1); ii = np.broadcast_to(np.arange(NX), (R, NX)); sh = np.zeros((R, NX), bool)
for d in range(1, 22): sh |= top[np.clip(BK+(BF > 0)+d//3, 0, NZ-1), np.clip(ii-d, 0, NX-1)] > BJ+d*.8
ao = np.zeros((R, NX), np.float32)
for dk, di in ((0,-1), (0,1), (-1,0), (1,0), (-1,-1), (-1,1)): ao += (top[np.clip(BK+dk, 0, NZ-1), np.clip(ii+di, 0, NX-1)] > BJ)*(BF == 0)
L = np.where(BF == 0, 1.06, .74)*np.where(sh, .70, 1)*(1-.05*ao); em = np.isin(BI, [ID['lava'], ID['glow'], ID['fall'], ID['cloud']]); L[em] = np.maximum(L[em], 1.0)
L[nil] = 1.06; hq = (BJ < OFF-1) & (np.hypot((ii*u-1350)/44, (np.arange(R)[:, None]*u/2-614)/30) < 1.1); BI[hq] = ID['black']; L[hq] = 1
# 결: 블록마다 6×6 점무늬
rg = np.random.default_rng(3); tex = 1+rg.normal(0, .075, (len(NAMES), 4, 6, 6)).astype(np.float32); tex[ID['snow']] = 1+(tex[ID['snow']]-1)*.3; tex[ID['cloud']] = 1
for n in ('leaf', 'leafau', 'leafel', 'leafsp', 'leafpk'): tex[ID[n]] = np.where(rg.random((4, 6, 6)) < .28, .68, tex[ID[n]]*1.04)
for n in ('plank', 'roofr', 'roofd', 'roofb', 'roofs', 'thatch'): tex[ID[n]][:, ::3] *= .78
for n in ('brick', 'stone', 'pyr', 'copper'): tex[ID[n]][:, ::3] *= .84; tex[ID[n]][:, 1:3, 2] *= .86; tex[ID[n]][:, 4:6, 5] *= .86
for n in ('sea', 'water', 'ice', 'fall'): tex[ID[n]] = 1+(tex[ID[n]]-1)*.45
tex[ID['log']][:, :, ::2] *= .82; tex[ID['red']][:, 2:4] *= 1.14; q = tex[ID['rock']]; q[rg.random(q.shape) < .18] *= .82
T = tex[BI, (ii*7+BK*13+BJ*5) % 4]; P = np.where((BF == 0)[..., None, None], T[:, :, ::2], np.where((BF == 1)[..., None, None], T[:, :, :3], T[:, :, 3:]))
C = LUT[BI][:, :, None, None]*P[..., None]*L[:, :, None, None, None]; dt = LUT[ID['dirt']]
for n in ('grass', 'autumn', 'dry', 'moss', 'swamp'):      # 잔디 블록 옆면: 위 두 줄만 풀, 아래는 흙
    c1, c2 = (BI == ID[n]) & (BF == 1), (BI == ID[n]) & (BF == 2); C[c1, 2] = dt*P[c1, 2][..., None]*L[c1][:, None, None]; C[c2] = dt*P[c2][..., None]*L[c2][:, None, None, None]
im = C.transpose(0, 2, 1, 3, 4).reshape(R*3, NX*6, 3); up = lambda a: np.repeat(np.repeat(a, 6, 0), 12, 1); im = np.repeat(np.repeat(im, 2, 0), 2, 1)      # 블록 칸 = 12×6 화소
# 블록 모서리 선
e = np.zeros((R, NX), bool); e[1:] = (BF[1:] == 0) & (BK[1:] < BK[:-1]-1); e[1:] |= (BF[1:] == 0) & (BF[:-1] == 0) & (BJ[1:] != BJ[:-1]); e &= ~np.roll(nil, 1, 0); big = np.zeros((R, NX), bool); big[:, 1:] = (np.abs(BJ[:, 1:]-BJ[:, :-1]) > 1) | (np.abs(BK[:, 1:]-BK[:, :-1]) > 2)
m = np.ones(im.shape[:2], np.float32); m[:, ::12] = np.where(up(big)[:, ::12], .55, .93); g = np.where(up(BF == 0)[::6], .93, 1); m[::6] *= np.where(up(e)[::6], .62, g); im *= m[..., None]
# 바다: 먼 곳은 짙게, 물가는 옅게
isea = BI == ID['sea']; ds = np.floor(ndi.distance_transform_edt(isea, sampling=(.5, 1))/1.5)*1.5; dc = up(np.clip(ds/22, 0, 1))[..., None]; im = np.where(up(isea)[..., None], im*(1.22-.50*dc)+np.array((10, 40, 20))*(1-dc), im)
cl = np.random.default_rng(12); cm = np.zeros((R, NX), bool)      # 네모 구름
for x, y, n in ((20,26,4), (14,200,3), (334,36,4), (16,346,4), (186,22,4), (322,262,3), (150,388,3)):
    for _ in range(n): w, h = cl.integers(7, 15), cl.integers(6, 12); a, d = x+cl.integers(-9, 9), y+cl.integers(-7, 7); cm[max(0, d):d+h, max(0, a):a+w] = True
cm2 = np.zeros_like(cm); cm2[4:] = cm[:-4]; im = np.where(up(cm)[..., None], im*.14+252*.86, np.where(up(cm2 & ~cm)[..., None], im*.3+214*.7, im))
im = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)); G = im.size[0]/W
# 점 글씨
JU = str(Path(__file__).resolve().parent/'글꼴_주아/Jua-Regular.ttf')
def ptext(t, z, px):      # 낮은 크기 1비트로 찍어 키움
    f = ImageFont.truetype(JU, z); x0, y0, x1, y1 = f.getbbox(t); m = Image.new('1', (x1-x0+2, y1-y0+2), 0); d = ImageDraw.Draw(m); d.fontmode = '1'; d.text((1-x0, 1-y0), t, font=f, fill=1); return m.resize((m.width*px, m.height*px), Image.NEAREST).convert('L')
TX = [(ptext(t, 18 if z > 24 else 16, 4 if z > 24 else 3), x, y, z) for t, ((x, y), z) in LAB.items()]
for q, x, y, z in TX: bg = Image.new('L', (q.width+32, q.height+24), 140); im.paste(Image.new('RGB', bg.size, (16, 14, 20)), (int(x*G-q.width/2)-16, int(y*G-q.height/2)-12), bg)
for q, x, y, z in TX:
    X, Y = int(x*G-q.width/2), int(y*G-q.height/2); im.paste((62, 62, 62), (X+4, Y+4), q); im.paste((255, 236, 120) if z > 24 else (255, 255, 255), (X, Y), q)
q = ptext('우르시온', 26, 10); X, Y = int(1900*G-q.width/2), int(1130*G-q.height/2)
for d in range(20, 0, -1): im.paste((46, 44, 46), (X, Y+d), q)
for a, c in ((-4,0), (4,0), (0,-4), (0,4)): im.paste((20, 18, 20), (X+a, Y+c), q)
n = np.repeat(np.repeat(rg.normal(168, 14, (q.height//8+1, q.width//8+1)), 8, 0), 8, 1)[:q.height, :q.width]*np.linspace(1.22, .86, q.height)[:, None]; im.paste(Image.fromarray(np.stack([np.clip(n, 0, 255)]*3, -1).astype(np.uint8)), (X, Y), q)
# 별똥별: 아이가 크레용으로 그린 낙서 (왼쪽 위 → 오른쪽 아래)
import random
cr = random.Random(8); GW, GH = im.size; gr = np.asarray(Image.fromarray((np.random.default_rng(9).random((GH//3+1, GW//3+1))*255).astype(np.uint8)).resize((GW, GH), Image.BILINEAR), np.float32)/255
def crayon(P, w, c, wob=3.0, gap=.30):      # 삐뚤빼뚤하고 종이결이 비치는 선
    global im
    Q = []
    for (a, e), (g, f) in zip(P, P[1:]): n = max(2, int(math.dist((a, e), (g, f))/max(2.5, w*.24))); Q += [(a+(g-a)*i/n, e+(f-e)*i/n) for i in range(n)]
    Q.append(P[-1]); x0, y0 = int(min(q[0] for q in Q)-w*2-20), int(min(q[1] for q in Q)-w*2-20); x1, y1 = int(max(q[0] for q in Q)+w*2+20), int(max(q[1] for q in Q)+w*2+20); m = Image.new('L', (x1-x0, y1-y0), 0); d = ImageDraw.Draw(m); p1, p2 = cr.uniform(0, 6), cr.uniform(0, 6)
    for i, (a, e) in enumerate(Q): r = w*.5*(1+.22*math.sin(i*.7+p1)+cr.uniform(-.12, .12)); a += wob*math.sin(i*.33+p1)+cr.uniform(-.9, .9)-x0; e += wob*math.cos(i*.27+p2)+cr.uniform(-.9, .9)-y0; d.ellipse([a-r, e-r, a+r, e+r], fill=255)
    g = np.take(np.take(gr, np.arange(y0, y1) % GH, 0), np.arange(x0, x1) % GW, 1); al = np.asarray(m, np.float32)/255*np.clip((g-gap)*5+.30, .10, 1); im.paste(c, (x0, y0), Image.fromarray((al*255).astype(np.uint8)))
def star(x, y, r, tail, face=False, rot=.2):
    ux, uy = .72, .69; nx, ny = -uy, ux
    for k, (o, l, c) in enumerate(((-.78, .62, (255,110,150)), (-.50, .84, (255,92,62)), (-.20, 1.0, (255,158,40)), (.12, .95, (255,226,64)), (.44, .80, (130,226,110)), (.74, .58, (120,214,255)))):      # 무지개 꼬리
        s = (x-ux*r*.5+nx*r*o, y-uy*r*.5+ny*r*o); n = 7; crayon([(s[0]-ux*tail*l*i/n+nx*math.sin(i*1.5+k)*r*.09, s[1]-uy*tail*l*i/n+ny*math.sin(i*1.5+k)*r*.09) for i in range(n+1)], r*.25, c, 2.5)
    P = [(x+r*q*math.cos(rot-1.5708+i*.62832)*cr.uniform(.93, 1.07), y+r*q*math.sin(rot-1.5708+i*.62832)*cr.uniform(.93, 1.07)) for i in range(10) for q in ((1.12 if i % 2 == 0 else .56),)]
    ImageDraw.Draw(im).polygon([(x+(a-x)*.93, y+(e-y)*.93) for a, e in P], fill=(255,238,120)); t = -1.0; Z = []      # 슥슥 색칠
    msk = Image.new('L', im.size, 0); ImageDraw.Draw(msk).polygon(P, fill=255); mp = msk.load(); k = 0
    while t < 1.0:
        L = [(x+(q+t*.35)*r*1.1, y+(t-q*.35)*r*1.1) for q in np.linspace(-1.1, 1.1, 60)]; L = [q for q in L if 0 <= q[0] < GW and 0 <= q[1] < GH and mp[int(q[0]), int(q[1])]]
        if len(L) > 2: crayon([L[0], L[-1]], r*.13, (255,206,40), 1.2, .38)
        t += .17
    for o in (0, r*.05): crayon([(a+cr.uniform(-o, o), e+cr.uniform(-o, o)) for a, e in P]+[P[0], P[1]], max(5, r*.10), (232,96,30), 2.0, .18)
    if face:
        for g in (-1, 1): crayon([(x+g*r*.20, y-r*.13), (x+g*r*.20, y+r*.02)], r*.11, (70,40,30), .5, .05); crayon([(x+g*r*.36, y+r*.14), (x+g*r*.40, y+r*.15)], r*.13, (255,130,130), .5, .1)
        crayon([(x+r*.22*math.cos(q), y+r*.10+r*.19*math.sin(q)) for q in np.linspace(.15, 2.99, 8)], r*.075, (70,40,30), .6, .05)
for x, y, r, tl, f, ro in ((1238,316,32,235,True,.22), (1096,282,21,150,True,-.15), (1330,272,18,135,False,.3), (1012,232,15,95,False,.1), (1176,176,14,90,False,-.2)): star(x*G, y*G, r*G, tl*G, f, ro)
for x, y, r in ((1060,170,7), (1290,180,8), (1236,150,5), (1000,170,5), (1345,205,5)):      # 반짝이
    for t in (0, 1.047, 2.094): crayon([(x*G-r*G*math.cos(t), y*G-r*G*math.sin(t)), (x*G+r*G*math.cos(t), y*G+r*G*math.sin(t))], 6, (255,250,210), .8, .2)
im.resize((3600, 2025), Image.LANCZOS).save(M.OUT/'시안1_마인크래프트_2차.png'); print('시안1 2차', im.size)
