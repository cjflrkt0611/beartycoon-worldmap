# -*- coding: utf-8 -*-
"""35-2 우르시온 월드맵 지도 (마인크래프트 블록 그림, 떨어지는 유성 없음). python -X utf8 지도.py [빠름]
렌더는 19-0/시안_블록.py를 이어받음. 가로 480블록. → output/35-2_월드맵/우르시온_월드맵.png, _이름없음.png"""
from 장면 import *
PAL = dict(sea=(52,104,206), water=(62,124,226), grass=(112,178,70), dry=(150,146,86), autumn=(176,150,62), snow=(244,250,252), sand=(222,208,150), red=(186,92,50), redtop=(212,150,84), stone=(140,140,142), dark=(74,72,80), lava=(240,112,26), ice=(146,190,246), dirt=(134,96,67), leaf=(66,134,48), leafau=(206,104,36), leafel=(48,118,50), leafsp=(58,98,72), leafpk=(240,164,196), log=(102,80,50), plank=(170,134,80), brick=(150,78,62), roofr=(170,62,44), roofd=(58,58,68), roofb=(58,84,140), roofs=(86,150,130), gold=(250,208,62), copper=(206,116,84), bone=(232,226,200), white=(232,230,224), swamp=(96,116,58), mud=(96,78,70), purple=(152,62,170), glow=(255,214,110), black=(24,20,26), fall=(176,214,255), flr=(222,60,48), fly=(250,214,56), flp=(236,130,180), thatch=(196,158,62), adobe=(214,186,140), pyr=(236,184,92), cloud=(250,250,252), rock=(126,122,118), moss=(88,150,56), ash=(104,96,94), green=(80,160,70),
    ashg=(112,106,102), bog=(92,124,106), wool=(238,234,224), brown=(124,82,50), glass=(206,232,236), quartz=(238,232,222), sandst=(226,210,158), andes=(138,140,140), calc=(232,232,226), teal=(66,136,140), roofg=(70,120,80), flame=(255,170,50), darkwood=(74,52,36), cobble=(116,114,112), pave=(166,162,152), slate=(66,66,74))
LUT = np.zeros((len(NAMES), 3), np.float32)
for k, v in PAL.items(): LUT[ID[k]] = v
Vox.OFF, Vox.NY = 13, 78; b = Vox(W/480); OCC = scene(b); V = b.V; NZ, NY, NX = V.shape; OFF = b.OFF; u = b.u; R = round(H/(u/2))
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
L = np.where(BF == 0, 1.06, .74)*np.where(sh, .70, 1)*(1-.05*ao); em = np.isin(BI, [ID['lava'], ID['glow'], ID['fall'], ID['cloud'], ID['flame']]); L[em] = np.maximum(L[em], 1.0)
L[nil] = 1.06
# 결: 블록마다 6×6 점무늬
rg = np.random.default_rng(3); tex = 1+rg.normal(0, .075, (len(NAMES), 4, 6, 6)).astype(np.float32); tex[ID['snow']] = 1+(tex[ID['snow']]-1)*.3; tex[ID['cloud']] = 1
for n in ('leaf', 'leafau', 'leafel', 'leafsp', 'leafpk'): tex[ID[n]] = np.where(rg.random((4, 6, 6)) < .28, .68, tex[ID[n]]*1.04)
for n in ('plank', 'roofr', 'roofd', 'roofb', 'roofs', 'thatch', 'darkwood', 'slate'): tex[ID[n]][:, ::3] *= .78
for n in ('brick', 'stone', 'pyr', 'copper', 'cobble', 'sandst', 'andes', 'quartz'): tex[ID[n]][:, ::3] *= .84; tex[ID[n]][:, 1:3, 2] *= .86; tex[ID[n]][:, 4:6, 5] *= .86
for n in ('sea', 'water', 'ice', 'fall', 'bog', 'teal', 'glass'): tex[ID[n]] = 1+(tex[ID[n]]-1)*.45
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
isea = BI == ID['sea']; ds = np.floor(ndi.distance_transform_edt(isea, sampling=(.5, 1))/1.5)*1.5; dc = up(np.clip(ds/30, 0, 1))[..., None]; im = np.where(up(isea)[..., None], im*(1.22-.50*dc)+np.array((10, 40, 20))*(1-dc), im)
cl = np.random.default_rng(12); cm = np.zeros((R, NX), bool)      # 네모 구름
for x, y, n in ((30,34,5), (22,262,4), (446,40,5), (24,460,5), (250,24,4), (430,350,4), (120,520,4), (456,232,3)):
    for _ in range(n): w, h = cl.integers(9, 20), cl.integers(8, 15); a, d = x+cl.integers(-12, 12), y+cl.integers(-9, 9); cm[max(0, d):d+h, max(0, a):a+w] = True
cm2 = np.zeros_like(cm); cm2[4:] = cm[:-4]; im = np.where(up(cm)[..., None], im*.14+252*.86, np.where(up(cm2 & ~cm)[..., None], im*.3+214*.7, im))
im = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)); G = im.size[0]/W
# 이름표
JU = str(A19/'글꼴_주아/Jua-Regular.ttf'); OUT = Path(__file__).resolve().parents[3]/'output/35-2_월드맵'; OUT.mkdir(exist_ok=True)
im.resize((3600, 2025), Image.LANCZOS).save(OUT/'우르시온_월드맵_이름없음.png')
def ptext(t, z, px): f = ImageFont.truetype(JU, z); x0, y0, x1, y1 = f.getbbox(t); m = Image.new('1', (x1-x0+2, y1-y0+2), 0); d = ImageDraw.Draw(m); d.fontmode = '1'; d.text((1-x0, 1-y0), t, font=f, fill=1); return m.resize((m.width*px, m.height*px), Image.NEAREST).convert('L')
STY = {1: (82, 1, (255, 232, 104), 165, 14), 2: (55, 1, (255, 255, 255), 165, 11), 3: (53, 1, (168, 232, 255), 135, 8)}
TX = []
for t, (x, y), k in LAB: z, px, c, al, pad = STY[k]; q = ptext(t, z, px); TX.append((t, q, int(x*G-q.width/2), int(y*G-q.height/2), c, al, pad))
box = [(t, X-p, Y-p, X+q.width+p, Y+q.height+p) for t, q, X, Y, c, al, p in TX]; bad = [(a[0], b_[0]) for i, a in enumerate(box) for b_ in box[i+1:] if a[1] < b_[3] and b_[1] < a[3] and a[2] < b_[4] and b_[2] < a[4]]; print('이름표', len(box), '겹침', bad)
for t, q, X, Y, c, al, p in TX: im.paste(Image.new('RGB', (q.width+2*p+4, q.height+2*p), (16, 14, 20)), (X-p-2, Y-p), Image.new('L', (q.width+2*p+4, q.height+2*p), al))
for t, q, X, Y, c, al, p in TX: im.paste((40, 38, 40), (X+4, Y+4), q); im.paste(c, (X, Y), q)
q = ptext('우르시온', 26, 14); X, Y = int(1900*G-q.width/2), int(1160*G-q.height/2)
for d in range(26, 0, -1): im.paste((46, 44, 46), (X, Y+d), q)
for a, c in ((-5,0), (5,0), (0,-5), (0,5)): im.paste((20, 18, 20), (X+a, Y+c), q)
n = np.repeat(np.repeat(rg.normal(168, 14, (q.height//11+1, q.width//11+1)), 11, 0), 11, 1)[:q.height, :q.width]*np.linspace(1.22, .86, q.height)[:, None]; im.paste(Image.fromarray(np.stack([np.clip(n, 0, 255)]*3, -1).astype(np.uint8)), (X, Y), q)
im.resize((3600, 2025), Image.LANCZOS).save(OUT/'우르시온_월드맵.png'); im.resize((1600, 900), Image.LANCZOS).save(Path(__file__).resolve().parents[2]/'Preview/35-2/지도_작게.jpg', quality=90); print('끝', im.size)
