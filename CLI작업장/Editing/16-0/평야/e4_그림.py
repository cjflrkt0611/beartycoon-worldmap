# -*- coding: utf-8 -*-
"""16-0 평야 13절 그림: 들마다 위 전후(노랑 = 남긴 트인 들, 분홍 = 눈높이 자리)와 눈높이 전후. 땅·나무 = 판독_1212d(사본) + 칸3. 세계를 열지 않음.
python -I -X utf8 e4_그림.py <들> [--앞 8,7] → 평야_13절_<들>_위_전후.png, _눈높이_전후.png, 자리3_<들>.json"""
import sys, json, argparse, glob
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).resolve().parent; PV = HERE.parents[2]/'Preview'/'16-0'; ap = argparse.ArgumentParser(); ap.add_argument('들'); ap.add_argument('--앞', default=''); ar = ap.parse_args(); F_ = ar.들; NAME = {'2': '사막 북쪽 들', '3': '화산 서쪽·남서쪽 들', '5': '화산 동쪽 들', '6': '화산 북쪽 바닷가 들', '8': '가운데 들 서쪽(옛 8)', '7': '가운데 들 동쪽(옛 7)', '1': '가운데 들 큰 덩이(옛 1a·1b 남은 곳)'}[F_]
FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 22); FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 16)
s = np.load(HERE/f'설계3_{F_}.npz'); BX0, BZ0 = [int(v) for v in s['origin']]; SZ, SX = s['G'].shape; ST = json.load(open(HERE/f'설계3_{F_}_수치.json', encoding='utf8')); PAD = 260
CX0, CZ0, CX1, CZ1 = max(BX0-PAD, 0), max(BZ0-PAD, 0), min(BX0+SX+PAD, 6000), min(BZ0+SZ+PAD, 6000); NZ, NX = CZ1-CZ0, CX1-CX0; w = (slice(CZ0, CZ1), slice(CX0, CX1))
d = np.load(HERE/'판독_1212d.npz'); NM = [str(n) for n in d['names']]; CG, CW, CT, CGB = [d[k][w] for k in ('G', 'W', 'TR', 'GB')]; CG = CG.astype(np.float32); CW = CW.astype(np.float32)
VM = np.load(HERE.parent/'길지우기/구분.npz')['VM'][w] > 0; CWET = (CW > -999) & (CW >= CG); CTH = np.where(CT, CG+6+np.random.default_rng(5).integers(0, 4, CG.shape), CG)
COL = {'stone': (.55, .55, .55), 'gravel': (.58, .55, .52), 'dirt_path': (.6, .5, .33), 'coarse_dirt': (.5, .38, .27), 'sand': (.87, .81, .62), 'sandstone': (.84, .78, .58), 'red_sand': (.75, .42, .18), 'red_sandstone': (.72, .40, .18), 'terracotta': (.60, .38, .28), 'orange_terracotta': (.64, .34, .17), 'brown_terracotta': (.32, .22, .16), 'white_terracotta': (.80, .68, .62), 'red_terracotta': (.56, .25, .19), 'packed_mud': (.56, .43, .32), 'podzol': (.42, .33, .19), 'mud': (.30, .28, .30), 'moss_block': (.35, .48, .20), 'dirt': (.47, .35, .25), 'andesite': (.6, .6, .6), 'tuff': (.45, .46, .43), 'basalt': (.34, .34, .36), 'smooth_basalt': (.29, .29, .32), 'blackstone': (.19, .17, .20), 'granite': (.60, .42, .35), 'calcite': (.86, .87, .85), 'diorite': (.76, .76, .77), 'mossy_cobblestone': (.42, .50, .38), 'snow_block': (.95, .96, .98),
       'oak_leaves': (.22, .42, .17), 'dark_oak_leaves': (.13, .29, .12), 'spruce_leaves': (.19, .32, .22), 'jungle_leaves': (.22, .45, .12), 'sunflower': (.95, .78, .15), 'rose_bush': (.72, .16, .16), 'flowering_azalea': (.62, .42, .62), 'fern': (.32, .52, .22), 'large_fern': (.28, .48, .20)}
savan = np.isin(d['BI'][w], [i for i, n in enumerate(d['bnames']) if 'savanna' in str(n) or 'badlands' in str(n) or 'desert' in str(n)]); del d
H0 = np.where(CT, CTH, CG).astype(np.float32); H0 = np.where(CWET, CW, H0); C0 = np.zeros(H0.shape+(3,), np.float32); C0[:] = (.44, .63, .30); C0[savan] = (.60, .60, .31)
for k, v in COL.items():
    if k in NM: C0[CGB == NM.index(k)] = v
C0[CT] = (.18, .38, .16); C0[CWET] = (.25, .45, .80); H1, C1 = H0.copy(), C0.copy(); TREE = CT.copy()
for f in [t for t in ar.앞.split(',') if t]+[F_]:
    q = np.load(HERE/f'설계3_{f}.npz'); ox, oz = [int(v) for v in q['origin']]; zz, xx = np.nonzero((q['H'] != q['G']) | (q['TB'] != 0)); k = (zz+oz >= CZ0) & (zz+oz < CZ1) & (xx+ox >= CX0) & (xx+ox < CX1); zz, xx = zz[k], xx[k]; H1[zz+oz-CZ0, xx+ox-CX0] = np.maximum(q['H'], q['WL'])[zz, xx]
    c = np.load(HERE/f'칸3_{f}.npz'); pal = np.array([p.split('[')[0].replace('minecraft:', '') for p in c['pal']]); x, y, z, b = c['x'], c['y'].astype(int), c['z'], c['후']; SKIP = np.isin(pal, ['air', 'short_grass', 'short_dry_grass', 'tall_dry_grass', 'bush', 'leaf_litter', 'dead_bush', 'tall_grass', 'firefly_bush', 'grass_block', 'fern', 'large_fern']); k = ~SKIP[b] & (x >= CX0) & (x < CX1) & (z >= CZ0) & (z < CZ1); x, y, z, b = x[k]-CX0, y[k], z[k]-CZ0, b[k]
    top = np.full((NZ, NX), -999); np.maximum.at(top, (z, x), y); m = (y == top[z, x]) & (y >= H1[z, x]); z, x, y, b = z[m], x[m], y[m], b[m]; tall = np.array([n.endswith(('_leaves', '_log', '_wood', '_fence')) for n in pal])
    PC = np.array([COL.get(n, (.35, .27, .18) if n.endswith(('_log', '_wood', '_fence')) else (.25, .45, .80) if n == 'water' else (.40, .55, .28)) for n in pal], np.float32); C1[z, x] = PC[b]; H1[z, x] = np.maximum(H1[z, x], y); TREE[z[tall[b]], x[tall[b]]] = True
def lam(H): gz, gx = np.gradient(H); return np.clip(.85+(-gx*.5+gz*.3)*.12, .45, 1.3)[..., None]
S0, S1 = (H0, np.clip(C0*lam(H0), 0, 1)), (H1, np.clip(C1*lam(H1), 0, 1))
def render(S, ex, ez, yaw, W=900, Hs=430, fov=80, far=700):
    H, CC = S; sky = np.array([.78, .86, .95]); img = np.ones((Hs, W, 3))*sky; yb = np.full(W, Hs); r = np.radians(np.linspace(-fov/2, fov/2, W)); an = np.radians(yaw)+r; hz = Hs*.5; f = (W/2)/np.tan(np.radians(fov/2)); ey = H[ez-CZ0, ex-CX0]+1+1.62
    for ds in np.concatenate([np.arange(1.5, 120, .4), np.arange(120, far, 1.0)]):
        xs, zs = ex+.5+np.cos(an)*ds, ez+.5+np.sin(an)*ds; ib = (xs >= CX0) & (xs < CX1) & (zs >= CZ0) & (zs < CZ1); xi = np.clip((xs-CX0).astype(int), 0, NX-1); zi = np.clip((zs-CZ0).astype(int), 0, NZ-1); sy = np.maximum((hz-(H[zi, xi]+1-ey)*f/(ds*np.cos(r))).astype(int), 0); fog = min(ds/far, 1)*.55
        for i in np.nonzero(ib & (sy < yb))[0]: img[sy[i]:yb[i], i] = CC[zi[i], xi[i]]*(1-fog)+sky*fog; yb[i] = sy[i]
    return Image.fromarray((img*255).astype(np.uint8))
WT, OPEN, oz, ox = s['WT'], s['OPEN'], BZ0-CZ0, BX0-CX0; GL = s['H']-s['ROCK']; T2 = nd.binary_dilation(TREE | (np.abs(H1-nd.median_filter(H1, 3)) > 3), iterations=2)
def pick(cx, cz, far, open_=False):
    """볼거리까지 줄 위에 나무가 없고 땅에 가리지 않는 자리"""
    best = None; cx, cz = cx-BX0, cz-BZ0
    for an in range(0, 360, 6):
        for r_ in range(*far, 3):
            ex, ez = int(cx-np.cos(np.radians(an))*r_), int(cz-np.sin(np.radians(an))*r_)
            if not (3 < ex < SX-4 and 3 < ez < SZ-4) or s['ROCK'][ez, ex] or s['WL'][ez, ex] > -999 or WT[ez, ex] < .3 or T2[ez+oz, ex+ox]: continue
            t_ = np.linspace(0, 1, 60); lx, lz = (ex+(cx-ex)*t_).astype(int), (ez+(cz-ez)*t_).astype(int); eye = GL[ez, ex]+2.6; hid = int((GL[lz, lx] > eye+((s['H'][cz, cx]+1)-eye)*t_).sum()); q_ = int(TREE[lz+oz, lx+ox].sum())*4+hid-0.15*min(int(GL[ez, ex])-int(GL[cz, cx]), 8)-0.02*r_-(2*OPEN[ez, ex])
            if best is None or q_ < best[0]: best = (round(float(q_), 1), int(ex+BX0), int(ez+BZ0), an)
    return best
VIEWS = []
for k, v in ST['볼거리'].items():
    b_ = pick(*v['가운데'], (24, 56)); VIEWS.append((k+' 쪽을 봄', *b_[1:]))
lb, n = nd.label(OPEN); sz = np.bincount(lb.ravel()); sz[0] = 0; e = nd.distance_transform_edt((lb == sz.argmax()) & (s['ROCK'] == 0) & (s['WL'] < -900) & ~TREE[oz:oz+SZ, ox:ox+SX]); ez, ex = np.unravel_index(int(e.argmax()), e.shape); cand = []
for an in range(0, 360, 15): t_ = np.arange(6, 220, 3); lx, lz = (ex+np.cos(np.radians(an))*t_).astype(int), (ez+np.sin(np.radians(an))*t_).astype(int); k = (lx > 0) & (lx < SX) & (lz > 0) & (lz < SZ); cand.append((int(np.minimum(np.cumsum((TREE[oz:oz+SZ, ox:ox+SX] | (s['ROCK'] > 0))[lz[k], lx[k]]), 1).sum())-int((WT[lz[k], lx[k]] > .3).sum()), an))
VIEWS.append(('가장 큰 트인 들에서 멀리 봄', int(ex+BX0), int(ez+BZ0), min(cand)[1]))
sub = (slice(oz, oz+SZ), slice(ox, ox+SX)); A0, A1 = S0[1][sub], S1[1][sub].copy(); e = nd.binary_dilation(OPEN) ^ OPEN; A1[e] = (1, .86, 0)
out = Image.new('RGB', (SX*2+30, SZ+100), 'white'); dr = ImageDraw.Draw(out)
for i, (a, t) in enumerate(((A0, f'지금(사본 12/12 22:22) — {NAME}'), (A1, '설계(노랑 선 = 남긴 트인 들, 분홍 = 눈높이 자리)'))):
    X = 10+i*(SX+10); out.paste(Image.fromarray((a*255).astype(np.uint8)), (X, 40)); dr.text((X, 8), t, fill='darkred' if i else 'black', font=FB)
    for v in range((BX0//100+1)*100, BX0+SX, 100): dr.line([X+v-BX0, 40, X+v-BX0, 50], fill='black'); dr.text((X+v-BX0-16, 50), str(v), fill='black', font=FS)
    for v in range((BZ0//100+1)*100, BZ0+SZ, 100): dr.line([X, 40+v-BZ0, X+10, 40+v-BZ0], fill='black'); dr.text((X+12, 30+v-BZ0), str(v), fill='black', font=FS)
    for j, (_, ex, ez, yw) in enumerate(VIEWS): px, pz = X+ex-BX0, 40+ez-BZ0; a_ = np.radians(yw); dr.ellipse([px-6, pz-6, px+6, pz+6], outline='magenta', width=3); dr.line([px, pz, px+np.cos(a_)*45, pz+np.sin(a_)*45], fill='magenta', width=3); dr.text((px+8, pz-26), str(j+1), fill='magenta', font=FB)
P_, T_ = ST['평야'], ST['트인들']; dr.text((10, SZ+55), f"평야 칸 {P_['평야칸'][0]*100:.0f}% → {P_['평야칸'][1]*100:.0f}% · 트인 들 {T_['비율']*100:.0f}%({T_['덩어리']}덩어리) · 높이 +{ST['땅']['올림최대']}/-{ST['땅']['깎음최대']}", fill='black', font=FB); out.save(PV/f'평야_13절_{F_}_위_전후.png')
eye = Image.new('RGB', (1820, 480*len(VIEWS)), 'white'); dd = ImageDraw.Draw(eye); J = []
for j, (t, ex, ez, yw) in enumerate(VIEWS):
    eye.paste(render(S0, ex, ez, yw), (0, 480*j+45)); eye.paste(render(S1, ex, ez, yw), (920, 480*j+45)); g0, g1 = int(H0[ez-CZ0, ex-CX0]), int(H1[ez-CZ0, ex-CX0]); my = ((yw-90+180) % 360)-180; J.append(dict(본것=t, x=ex, y=g1+1, z=ez, 게임방향=my, tp=f'/tp @s {ex} {g1+1} {ez} {my} 5'))
    dd.text((5, 480*j+10), f'{j+1}. 지금 — {t} (x{ex} z{ez}, 윗면 Y{g0})', fill='black', font=FS); dd.text((925, 480*j+8), f'{j+1}. 설계 (윗면 Y{g1})', fill='darkred', font=FB)
eye.save(PV/f'평야_13절_{F_}_눈높이_전후.png'); json.dump(J, open(HERE/f'자리3_{F_}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1); print('\n'.join(v['tp']+'  '+v['본것'] for v in J))
