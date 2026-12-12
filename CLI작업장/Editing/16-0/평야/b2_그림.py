"""16-0 평야 시안 그림(읽기만): 안마다 위에서 본 전/후, 눈높이 전/후(두 자리).
python -I -X utf8 b2_그림.py   → Preview/16-0/평야_시안_<안>_위.png, _눈높이.png, 평야_시안_세안비교.png"""
import json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).resolve().parent; LJ = HERE.parent/'길지우기'
PV = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Preview\16-0')
FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 20); FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 15)
s = np.load(HERE/'시안.npz'); BX0, BZ0 = [int(v) for v in s['origin']]; G0 = s['G']; SZ, SX = G0.shape
ST = json.load(open(HERE/'시안_수치.json', encoding='utf8'))
# 넓은 둘레(눈높이 그림 배경)
CX0, CZ0, CX1, CZ1 = 1300, 2550, 2350, 3550
d = np.load(LJ/'판독.npz'); OX, OZ = [int(v) for v in d['origin']]
sl = (slice(CZ0-OZ, CZ1-OZ), slice(CX0-OX, CX1-OX))
CG = d['G'][sl].astype(float); CW = d['W'][sl].astype(float); CT = d['TR'][sl]; CGB = d['GB'][sl]; NM = [str(n).replace('minecraft:', '') for n in d['names']]; del d
CWET = (CW > -999) & (CW >= CG)
NZ, NX = CG.shape; oz, ox = BZ0-CZ0, BX0-CX0
rng = np.random.default_rng(5)
# 기존 나무: 수관 높이 대략 +7
CTH = np.where(CT, CG+6+rng.integers(0, 4, CG.shape), CG)
def base_col(H, gb, wet, tr):
    C = np.zeros(H.shape+(3,)); C[:] = (0.44, 0.63, 0.30)
    nmc = {'stone': (0.55, 0.55, 0.55), 'andesite': (0.6, 0.6, 0.6), 'gravel': (0.58, 0.55, 0.52), 'dirt_path': (0.6, 0.5, 0.33), 'coarse_dirt': (0.5, 0.38, 0.27),
           'sand': (0.85, 0.8, 0.6), 'mud': (0.3, 0.27, 0.25), 'podzol': (0.42, 0.32, 0.18)}
    for k, c in nmc.items():
        if k in NM: C[gb == NM.index(k)] = c
    C[tr] = (0.18, 0.38, 0.16); C[wet] = (0.25, 0.45, 0.80)
    return C
def shadeC(H, C, wet):
    gz, gx = np.gradient(H); lam = np.clip(0.85+(-gx*0.5+gz*0.3)*0.12, 0.45, 1.3); C = C*lam[..., None]; C[wet] = (0.25, 0.45, 0.80); return np.clip(C, 0, 1)
def scene(k):
    """둘레 판 전체의 높이·색(안 k 얹음)."""
    H = np.where(CT, CTH, CG).astype(float); H = np.where(CWET, CW, H)
    C = base_col(CG, CGB, CWET, CT); wet = CWET.copy()
    if k is None: return H, C, wet
    sub = (slice(oz, oz+SZ), slice(ox, ox+SX))
    if k == 'A':
        HA = s['HA'].astype(float); m = HA != G0
        H[sub] = np.where(m, HA, H[sub]); Cs = C[sub]; Cs[m] = (0.44, 0.63, 0.30); C[sub] = Cs
    if k == 'B':
        HB = s['HB'].astype(float); TB = s['TB']; WL = s['WLB']; m = (HB != G0) | (TB != 0)
        H[sub] = np.where(m, HB, H[sub]); Cs = C[sub]
        pal = {1: (0.44, 0.63, 0.30), 2: (0.52, 0.52, 0.52), 3: (0.62, 0.59, 0.56), 4: (0.47, 0.36, 0.26), 5: (0.30, 0.27, 0.25), 6: (0.40, 0.50, 0.38), 7: (0.62, 0.62, 0.63)}
        for v, c in pal.items(): Cs[TB == v] = c
        Cs[m & (TB == 0)] = (0.44, 0.63, 0.30)
        pw = WL > -999; Hs = H[sub]; Hs[pw] = WL[pw]; H[sub] = Hs; Cs[pw] = (0.22, 0.42, 0.82); C[sub] = Cs
        w = wet[sub]; w[pw] = True; wet[sub] = w
    if k == 'C':
        CAN = s['CAN']; CANH = s['CANH'].astype(float); BU = s['BU']
        Hs = H[sub]; Cs = C[sub]
        bm = BU > 0; Hs[bm] = G0[bm]+BU[bm]; Cs[bm] = (0.26, 0.46, 0.20)
        Hs[CAN] = np.maximum(Hs[CAN], CANH[CAN]); Cs[CAN] = (0.17, 0.36, 0.15)
        H[sub] = Hs; C[sub] = Cs
    return H, C, wet
def render(H, C, ex, ez, eye_h, yaw, ground, W=900, Hs=430, fov=80, far=900):
    sky = np.array([0.78, 0.86, 0.95]); img = np.ones((Hs, W, 3))*sky; ybuf = np.full(W, Hs)
    rel = np.radians(np.linspace(-fov/2, fov/2, W)); ang = np.radians(yaw)+rel; hz = Hs*0.55; f = (W/2)/np.tan(np.radians(fov/2))
    ey = ground[int(ez-CZ0), int(ex-CX0)]+eye_h
    gz, gx = np.gradient(H); lam = np.clip(0.85+(-gx*0.5+gz*0.3)*0.12, 0.5, 1.3); CC = np.clip(C*lam[..., None], 0, 1)
    for dist in np.arange(1.5, far, 0.75):
        xs = ex+np.cos(ang)*dist; zs = ez+np.sin(ang)*dist
        inb = (xs >= CX0) & (xs < CX1) & (zs >= CZ0) & (zs < CZ1)
        xi = np.clip((xs-CX0).astype(int), 0, NX-1); zi = np.clip((zs-CZ0).astype(int), 0, NZ-1)
        h = H[zi, xi]+1; sy = (hz-(h-ey)*f/(dist*np.cos(rel))).astype(int)
        fog = min(dist/far, 1)*0.55
        for i in np.nonzero(inb & (sy < ybuf))[0]:
            top = max(sy[i], 0); img[top:ybuf[i], i] = CC[zi[i], xi[i]]*(1-fog)+sky*fog; ybuf[i] = top
    return Image.fromarray((img*255).astype(np.uint8))
NAME = {'A': 'A 낮은 구릉·골', 'B': 'B 바위 노두·자갈 둔덕·작은 못·마른 개울', 'C': 'C 숲 무리·덤불(참나무·짙은참나무)'}
VIEWS = [('남쪽 높은 들에서 북쪽(낮은 들)을 봄', 1760, 3150, 1.7, -95), ('남동쪽 들에서 북서쪽을 봄', 1900, 3120, 1.7, -140)]
H0, C0, W0 = scene(None)
k_ = 2
def topimg(H, C, wet):
    sub = (slice(oz, oz+SZ), slice(ox, ox+SX)); im = shadeC(H[sub], C[sub], wet[sub])
    return Image.fromarray((im*255).astype(np.uint8)).resize((SX*k_, SZ*k_), Image.NEAREST)
A0 = topimg(H0, C0, W0)
smalls = []
for k in 'ABC':
    H1, C1, W1 = scene(k); A1 = topimg(H1, C1, W1)
    top = Image.new('RGB', (SX*k_*2+30, SZ*k_+90), 'white'); dr = ImageDraw.Draw(top)
    top.paste(A0, (10, 40)); top.paste(A1, (SX*k_+20, 40))
    dr.text((10, 8), f'지금 (x{BX0}–{BX0+SX-1}, z{BZ0}–{BZ0+SZ-1})', fill='black', font=FB); dr.text((SX*k_+20, 8), f'시안 {NAME[k]}', fill='darkred', font=FB)
    for i in (0, 1):
        ox_ = 10+i*(SX*k_+10)
        for x in range((BX0//50+1)*50, BX0+SX, 50): dr.line([ox_+(x-BX0)*k_, 40, ox_+(x-BX0)*k_, 48], fill='black'); dr.text((ox_+(x-BX0)*k_-14, 48), str(x), fill='black', font=FS)
        for z in range((BZ0//50+1)*50, BZ0+SZ, 50): dr.line([ox_, 40+(z-BZ0)*k_, ox_+8, 40+(z-BZ0)*k_], fill='black'); dr.text((ox_+10, 40+(z-BZ0)*k_-9), str(z), fill='black', font=FS)
        for j, (t, ex, ez, eh, yaw) in enumerate(VIEWS):
            px, pz = ox_+(ex-BX0)*k_, 40+(ez-BZ0)*k_; a = np.radians(yaw)
            dr.ellipse([px-7, pz-7, px+7, pz+7], outline='magenta', width=3); dr.line([px, pz, px+np.cos(a)*50, pz+np.sin(a)*50], fill='magenta', width=3); dr.text((px+8, pz-24), str(j+1), fill='magenta', font=FB)
    st = ST[k]; dr.text((10, SZ*k_+50), f"바뀐 열 {st['바뀐열']:,} · 올림 최대 +{st['올림최대']} · 깎음 최대 −{st['깎음최대']} · 64창 높이 표준편차 {st['창64_높이표준편차_중앙'][0]}→{st['창64_높이표준편차_중앙'][1]} · 평야 판정 창 {st['평야판정창비율'][0]*100:.0f}%→{st['평야판정창비율'][1]*100:.0f}% · 분홍 = 눈높이 자리", fill='black', font=FS)
    top.save(PV/f'평야_시안_{k}_위.png'); smalls.append(A1)
    rows = []
    gH = np.where(CWET, CW, CG)
    for j, (t, ex, ez, eh, yaw) in enumerate(VIEWS):
        a = render(H0, C0, ex, ez, eh, yaw, gH); b = render(H1, C1, ex, ez, eh, yaw, gH)
        im = Image.new('RGB', (1820, 480), 'white'); im.paste(a, (0, 45)); im.paste(b, (920, 45)); dd = ImageDraw.Draw(im)
        dd.text((5, 8), f'{j+1}. 지금 — {t} (x{ex} z{ez}, 눈 높이 1.7, 높이 과장 없음)', fill='black', font=FS); dd.text((925, 8), f'{j+1}. 시안 {NAME[k]}', fill='darkred', font=FB); rows.append(im)
    eye = Image.new('RGB', (1820, 480*len(rows)), 'white')
    for i, im in enumerate(rows): eye.paste(im, (0, 480*i))
    eye.save(PV/f'평야_시안_{k}_눈높이.png'); print('그림', k)
cmp_ = Image.new('RGB', (SX*4+50, SZ+50), 'white'); dr = ImageDraw.Draw(cmp_)
for i, (im, t) in enumerate([(A0, '지금')]+[(sm, NAME[k]) for sm, k in zip(smalls, 'ABC')]):
    cmp_.paste(im.resize((SX, SZ)), (10+i*(SX+10), 40)); dr.text((10+i*(SX+10), 10), t[:16], fill='black', font=FS)
cmp_.save(PV/'평야_시안_세안비교.png')
