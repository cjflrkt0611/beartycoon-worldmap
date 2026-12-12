# -*- coding: utf-8 -*-
"""16-0 평야 12절 그림: 위 전후 + 트인 들 테두리, 눈높이 전후(자리는 VIEWS). 땅 = 판독 12/11 21:13, 나무 = 칸가상(실제로 놓이는 잎·원목). 세계를 열지 않음.
python -I -X utf8 d7_그림.py 1c|4 [위만]"""
import sys, json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).resolve().parent; LJ = HERE.parent/'길지우기'; PV = HERE.parents[2]/'Preview'/'16-0'; BL_ = sys.argv[1]
FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 22); FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 16)
s = np.load(HERE/f'설계_{BL_}.npz'); G0, H1, TB, WL, OPEN, FL, WT = [s[k] for k in ('G', 'H', 'TB', 'WL', 'OPEN', 'FL', 'WT')]; BX0, BZ0 = [int(v) for v in s['origin']]; SZ, SX = G0.shape
ST = json.load(open(HERE/f'설계_{BL_}_수치.json', encoding='utf8')); c = np.load(HERE/f'칸가상_{BL_}.npz'); pal = np.array([p.split('[')[0].replace('minecraft:', '') for p in c['pal']])
nm = pal[c['후']]; tr = np.char.endswith(nm, '_leaves') | np.char.endswith(nm, '_log') | np.char.endswith(nm, '_wood'); CANH = np.full((SZ, SX), -999); CANK = np.zeros((SZ, SX), np.int8)
x, y, z = c['x'][tr]-BX0, c['y'][tr].astype(int), c['z'][tr]-BZ0; np.maximum.at(CANH, (z, x), y); tp = y == CANH[z, x]; CANK[z[tp], x[tp]] = np.where(np.char.startswith(nm[tr][tp], 'dark'), 2, 1)
PAD = 260; CX0, CZ0, CX1, CZ1 = max(BX0-PAD, 0), BZ0-PAD, BX0+SX+PAD, BZ0+SZ+PAD
d = np.load(LJ/'판독.npz'); OX, OZ = [int(v) for v in d['origin']]; sl = (slice(CZ0-OZ, CZ1-OZ), slice(CX0-OX, CX1-OX))
CG = d['G'][sl].astype(np.float32); CW = d['W'][sl].astype(np.float32); CT = d['TR'][sl]; CGB = d['GB'][sl]; NM = [str(n).replace('minecraft:', '') for n in d['names']]; del d
oz, ox = BZ0-CZ0, BX0-CX0; NZ, NX = CG.shape; sub = (slice(oz, oz+SZ), slice(ox, ox+SX)); CG[sub] = G0
CWET = (CW > -999) & (CW >= CG); CTH = np.where(CT, CG+6+np.random.default_rng(5).integers(0, 4, CG.shape), CG)
COL = {'stone': (.55, .55, .55), 'gravel': (.58, .55, .52), 'dirt_path': (.6, .5, .33), 'coarse_dirt': (.5, .38, .27), 'sand': (.85, .8, .6), 'podzol': (.42, .33, .19), 'mud': (.30, .28, .30), 'moss_block': (.35, .48, .20), 'dirt': (.47, .35, .25), 'andesite': (.6, .6, .6)}
def scene(after):
    H = np.where(CT, CTH, CG).astype(np.float32); H = np.where(CWET, CW, H); C = np.zeros(H.shape+(3,), np.float32); C[:] = (.44, .63, .30)
    for k, v in COL.items():
        if k in NM: C[CGB == NM.index(k)] = v
    C[CT] = (.18, .38, .16); C[CWET] = (.25, .45, .80); wet = CWET.copy()
    if after:
        Hs, Cs, ws = H[sub], C[sub], wet[sub]; m = (H1 != G0) | (TB != 0); Hs[m] = H1[m]
        for v, k in {2: (.52, .52, .52), 3: (.62, .59, .56), 6: (.40, .50, .38), 7: (.62, .62, .63), 8: (.45, .46, .44)}.items(): Cs[TB == v] = k
        for v, k in {1: (.35, .45, .85), 2: (.92, .92, .88), 3: (.80, .84, .85), 4: (.85, .22, .18)}.items(): Cs[FL == v] = k
        p = WL > -999; Hs[p] = WL[p]; Cs[p] = (.22, .42, .82); ws[p] = True; k = CANH > -999; Hs[k] = np.maximum(Hs[k], CANH[k]); Cs[CANK == 1] = (.20, .40, .17); Cs[CANK == 2] = (.13, .29, .12)
    return H, C, wet
def lam(H): gz, gx = np.gradient(H); return np.clip(.85+(-gx*.5+gz*.3)*.12, .45, 1.3)[..., None]
def render(S, ex, ez, yaw, W=900, Hs=430, fov=80, far=700):
    H, C, wet = S; sky = np.array([.78, .86, .95]); img = np.ones((Hs, W, 3))*sky; yb = np.full(W, Hs); r = np.radians(np.linspace(-fov/2, fov/2, W)); an = np.radians(yaw)+r; hz = Hs*.5; f = (W/2)/np.tan(np.radians(fov/2))
    ey = H[ez-CZ0, ex-CX0]+1+1.62; CC = np.clip(C*lam(H), 0, 1)
    for ds in np.concatenate([np.arange(1.5, 120, .4), np.arange(120, far, 1.0)]):
        xs, zs = ex+.5+np.cos(an)*ds, ez+.5+np.sin(an)*ds; ib = (xs >= CX0) & (xs < CX1) & (zs >= CZ0) & (zs < CZ1); xi = np.clip((xs-CX0).astype(int), 0, NX-1); zi = np.clip((zs-CZ0).astype(int), 0, NZ-1)
        sy = np.maximum((hz-(H[zi, xi]+1-ey)*f/(ds*np.cos(r))).astype(int), 0); fog = min(ds/far, 1)*.55
        for i in np.nonzero(ib & (sy < yb))[0]: img[sy[i]:yb[i], i] = CC[zi[i], xi[i]]*(1-fog)+sky*fog; yb[i] = sy[i]
    return Image.fromarray((img*255).astype(np.uint8))
S0, S1 = scene(False), scene(True)
# 자리: 볼거리마다 나무에 안 가리는 자리를 스스로 고름(거리 22–55, 눈에서 볼거리까지 줄 위 나무 0, 트인 들 우선), 셋째는 손으로
MASK = {'꽃우묵지': FL > 0, '표석무리': s['ROCK'] > 0, '못사슬': WL > -999, '바위등': s['ROCK'] > 0}
def pick(k, far):
    cx, cz = ST['볼거리'][k]['가운데']; m = MASK[k]; zz, xx = np.nonzero(m); cx, cz = int(np.median(xx)), int(np.median(zz)) if k != '못사슬' else 0
    if k == '못사슬': cx, cz = ST['볼거리'][k]['가운데'][0]-BX0, ST['볼거리'][k]['가운데'][1]-BZ0
    best = None
    for an in range(0, 360, 6):
        for r_ in range(*far, 3):
            ex, ez = int(cx-np.cos(np.radians(an))*r_), int(cz-np.sin(np.radians(an))*r_)
            if not (3 < ex < SX-4 and 3 < ez < SZ-4) or m[ez, ex] or WT[ez, ex] < .3 or (CANH[ez-2:ez+3, ex-2:ex+3] > -999).any(): continue
            t_ = np.linspace(0, 1, 60); lx, lz = (ex+(cx-ex)*t_).astype(int), (ez+(cz-ez)*t_).astype(int); eye = H1[ez, ex]+2.6
            hid = int((H1[lz, lx]-s['ROCK'][lz, lx] > eye+((H1[cz, cx]+1)-eye)*t_).sum()); q_ = int((CANH[lz, lx] > -999).sum())*4+hid-0.15*min(int(H1[ez, ex])-int(H1[cz, cx]), 8)-0.02*r_
            if best is None or q_ < best[0]: best = (q_, ex+BX0, ez+BZ0, an)
    return best
VIEWS = []
for k, f_ in {'1c': [('꽃우묵지', (20, 40)), ('표석무리', (22, 50))], '4': [('못사슬', (20, 45)), ('바위등', (25, 60))]}[BL_]:
    b_ = pick(k, f_); VIEWS.append((k+' 쪽을 봄', b_[1], b_[2], b_[3])); print(k, b_)
VIEWS.append({'1c': ('남쪽 긴 들에서 북쪽을 봄', 2390, 4150, -90), '4': ('가운데 남쪽 트인 들에서 북쪽을 봄', 900, 3950, -75)}[BL_])
def topimg(S): H, C, w = S; return np.clip(np.where(w[..., None], C, C*lam(H)), 0, 1)[sub]
A0, A1 = topimg(S0), topimg(S1); A2 = A1.copy(); e = nd.binary_dilation(OPEN) ^ OPEN; A2[e] = (1, .86, 0)
out = Image.new('RGB', (SX*2+30, SZ+120), 'white'); dr = ImageDraw.Draw(out)
for i, (a, t) in enumerate(((A0, f'지금(판독 12/11 21:13) — 덩어리 {BL_}'), (A2, '합친 안(노랑 선 = 남긴 트인 들)'))):
    X = 10+i*(SX+10); out.paste(Image.fromarray((a*255).astype(np.uint8)), (X, 40)); dr.text((X, 8), t, fill='darkred' if i else 'black', font=FB)
    for v in range((BX0//100+1)*100, BX0+SX, 100): dr.line([X+v-BX0, 40, X+v-BX0, 50], fill='black'); dr.text((X+v-BX0-16, 50), str(v), fill='black', font=FS)
    for v in range((BZ0//100+1)*100, BZ0+SZ, 100): dr.line([X, 40+v-BZ0, X+10, 40+v-BZ0], fill='black'); dr.text((X+12, 30+v-BZ0), str(v), fill='black', font=FS)
    for j, (_, ex, ez, yw) in enumerate(VIEWS): px, pz = X+ex-BX0, 40+ez-BZ0; a_ = np.radians(yw); dr.ellipse([px-6, pz-6, px+6, pz+6], outline='magenta', width=3); dr.line([px, pz, px+np.cos(a_)*45, pz+np.sin(a_)*45], fill='magenta', width=3); dr.text((px+8, pz-26), str(j+1), fill='magenta', font=FB)
P_, T_ = ST['평야'], ST['트인들']; dr.text((10, SZ+55), f"평야 판정 창 {P_['평야판정창'][0]*100:.0f}% → {P_['평야판정창'][1]*100:.0f}% · 평야 칸 {P_['평야칸'][0]*100:.0f}% → {P_['평야칸'][1]*100:.0f}% · 트인 들 {T_['비율_바꿀곳']*100:.0f}%({T_['덩어리']}덩어리) · 분홍 = 눈높이 자리", fill='black', font=FB)
out.save(PV/f'평야_12절_{BL_}_위_전후.png')
if len(sys.argv) < 3:
    eye = Image.new('RGB', (1820, 480*len(VIEWS)), 'white'); dd = ImageDraw.Draw(eye)
    for j, (t, ex, ez, yw) in enumerate(VIEWS):
        eye.paste(render(S0, ex, ez, yw), (0, 480*j+45)); eye.paste(render(S1, ex, ez, yw), (920, 480*j+45)); g0, g1 = int(S0[0][ez-CZ0, ex-CX0]), int(S1[0][ez-CZ0, ex-CX0])
        dd.text((5, 480*j+10), f'{j+1}. 지금 — {t} (x{ex} z{ez}, 윗면 Y{g0})', fill='black', font=FS); dd.text((925, 480*j+8), f'{j+1}. 합친 안 (윗면 Y{g1})', fill='darkred', font=FB)
    eye.save(PV/f'평야_12절_{BL_}_눈높이_전후.png')
print('그림 끝')
