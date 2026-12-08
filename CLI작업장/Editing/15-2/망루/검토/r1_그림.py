"""검토 그림(세계 쓰기 0): 다른 카메라 눈높이 전/후 + 위에서 본 높이 음영(전/후, 새 단차 표시).
python -I -X utf8 r1_그림.py [보기...]"""
import sys, math, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source')); sys.path.insert(0, str(WS/'Editing/15-2/검토2/5판'))
import h_read as H, b70_render as R
OUT = Path(__file__).parent; SRC = OUT.parent
F = lambda s: ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', s)
D = np.load(SRC/'설계.npz'); POS, ST = D['pos'], D['st']
CX, CZ = 1962, 2172
PL = ('short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'leaf_litter', 'firefly_bush', 'dandelion', 'poppy', 'cornflower', 'wildflowers', 'oxeye_daisy',
      'azure_bluet', 'allium', 'lily_of_the_valley', 'sunflower', 'short_dry_grass', 'tall_dry_grass', 'sweet_berry_bush', 'dead_bush', 'pink_petals', 'moss_carpet')
def plant_mask(keys): return np.array([k.split('[')[0].split(':')[-1] in PL or 'tulip' in k for k in keys])
# 보이는 관찰점에서 카메라 고르기
V = np.load(OUT/'시선_검토_점.npz'); ox, oz, va = V['ox'], V['oz'], V['a']
def pick(ang, r0, r1):
    a = (np.degrees(np.arctan2(oz-CZ, ox-CX))+360) % 360; r = np.hypot(ox-CX, oz-CZ)
    m = va & (np.abs(((a-ang)+180) % 360-180) < 8) & (r >= r0) & (r <= r1)
    i = np.where(m)[0]; j = i[np.argmin(np.abs(r[i]-(r0+r1)/2))]
    return int(ox[j]), int(oz[j])
VIEWS = {
    '북_황혼숲쪽': (*pick(272, 230, 290), 1962, 155, 2172, '북쪽(황혼 숲 쪽) 약 260칸', 330, 50),
    '남동_로비쪽': (*pick(42, 270, 310), 1962, 155, 2172, '남동쪽(로비 방향) 약 290칸', 360, 50),
    '서북서_비탈끝': (1928, 2147, 1962, 140, 2172, '서북서 비탈 끝 42칸(밑동 비탈 가장자리)', 90, 70),
}
names = sys.argv[1:] or list(VIEWS) + ['위에서']
for nm in names:
    if nm == '위에서': continue
    cx, cz, tx, ty, tz, desc, md, fov = VIEWS[nm]
    dx, dz = tx-cx, tz-cz; hd = math.hypot(dx, dz); ux, uz = dx/hd, dz/hd
    far = (cx+ux*md, cz+uz*md)
    x0, x1 = int(min(cx, tx, far[0]))-60, int(max(cx, tx, far[0]))+60; z0, z1 = int(min(cz, tz, far[1]))-60, int(max(cz, tz, far[1]))+60
    y0, y1 = 60, 200
    A0 = H.read_crop(x0, z0, x1, z1, y0, y1).astype(np.int32)
    KEYS = list(H.keys()); idx = {k: i for i, k in enumerate(KEYS)}
    def kid(s):
        if s not in idx: idx[s] = len(KEYS); KEYS.append(s)
        return idx[s]
    SID = np.array([kid(s) for s in ST], np.int32)
    A1 = A0.copy()
    m = (POS[:, 0] >= x0) & (POS[:, 0] <= x1) & (POS[:, 2] >= z0) & (POS[:, 2] <= z1)
    A1[POS[m, 1]-y0, POS[m, 2]-z0, POS[m, 0]-x0] = SID[m]
    air = np.array([k.split('[')[0].endswith('air') for k in KEYS]); pm = plant_mask(KEYS)
    col = A0[:, cz-z0, cx-x0]; solid = ~air[col] & ~pm[col]
    cy = y0+int(np.nonzero(solid)[0].max())+1+1.62
    pitch = -math.degrees(math.atan2(ty-cy, hd)); yaw = math.degrees(math.atan2(-dx, dz))
    ims = []
    for tag, A in (('전', A0), ('후', A1)):
        B = A.copy(); B[pm[B]] = 0
        im, _ = R.raycast(B, KEYS, (cx+0.5, cy, cz+0.5), yaw, pitch, W=760, H=460, fov=fov, maxd=md, step=0.3, origin=(x0, y0, z0))
        dr = ImageDraw.Draw(im); dr.rectangle((0, 0, 70, 30), fill=(0, 0, 0)); dr.text((8, 2), tag, fill=(255, 255, 255), font=F(20)); ims.append(im)
    cv = Image.new('RGB', (760*2+8, 460+34), (255, 255, 255)); cv.paste(ims[0], (0, 34)); cv.paste(ims[1], (768, 34))
    ImageDraw.Draw(cv).text((6, 6), f'검토 · {desc}  카메라 /tp {cx} {cy:.0f} {cz} → 망루  왼쪽 정본 / 오른쪽 시안2판', fill=(0, 0, 0), font=F(16))
    cv.save(OUT/f'검토_{nm}.png'); print(nm, (cx, round(cy, 1), cz), 'yaw', round(yaw), 'pitch', round(pitch, 1), flush=True)

if '위에서' in names:
    d = np.load(OUT/'후세계.npz'); B1 = d['B']; X0, Y0, Z0 = d['origin'].tolist()
    ALL = json.load(open(OUT/'후세계_키.json', encoding='utf8'))
    A0 = H.read_crop(X0, Z0, X0+B1.shape[2]-1, Z0+B1.shape[1]-1, Y0, Y0+B1.shape[0]-1).astype(np.int32); K0 = list(H.keys())
    def tops(B, keys):
        n = [k.split('[')[0].split(':')[-1] for k in keys]
        sol = np.array([not (a.endswith('air') or a in PL or 'tulip' in a) for a in n])
        S = sol[B]; t = S.shape[0]-1-np.argmax(S[::-1], 0); zz, xx = np.indices(t.shape)
        return t+Y0, np.array(n, object)[B[t, zz, xx]]
    pairs = json.load(open(OUT/'새단차.json'))
    RAD = 30; S = 9
    def col_of(n):
        if n == 'grass_block': return (95, 150, 70)
        if 'leaves' in n: return (50, 110, 45)
        if n.endswith('_log') or 'planks' in n: return (120, 85, 50)
        if 'mossy' in n: return (110, 130, 95)
        if 'tuff' in n: return (100, 105, 95)
        if 'brick' in n or 'chiseled' in n: return (150, 150, 150)
        if 'cobble' in n or n in ('stone', 'andesite'): return (125, 125, 125)
        if n == 'dirt': return (130, 95, 65)
        return (170, 160, 140)
    ims = []
    for tag, (T, Nn) in (('전(정본)', tops(A0, K0)), ('후(시안2판)', tops(B1, ALL))):
        im = Image.new('RGB', ((2*RAD+1)*S, (2*RAD+1)*S+28), (255, 255, 255)); dr = ImageDraw.Draw(im)
        for dz in range(-RAD, RAD+1):
            for dx in range(-RAD, RAD+1):
                x, z = CX+dx-X0, CZ+dz-Z0
                c = col_of(Nn[z, x]); sh = (int(T[z, x])-int(T[z, x-1]))*14+(int(T[z, x])-int(T[z-1, x]))*14
                c = tuple(max(0, min(255, v+sh)) for v in c)
                lv = int(T[z, x])
                if lv % 2 == 0: c = tuple(int(v*0.93) for v in c)
                X, Y = (dx+RAD)*S, (dz+RAD)*S+28; dr.rectangle((X, Y, X+S-1, Y+S-1), fill=c)
        if tag.startswith('후'):
            for p in pairs:
                a = ((p[0]-CX+RAD)*S+S//2, (p[1]-CZ+RAD)*S+28+S//2); b = ((p[2]-CX+RAD)*S+S//2, (p[3]-CZ+RAD)*S+28+S//2)
                dr.line((a, b), fill=(230, 0, 0) if p[4]-p[5] >= 3 else (255, 200, 0), width=3)
        dr.text((4, 4), tag, fill=(0, 0, 0), font=F(16)); ims.append(im)
    cv = Image.new('RGB', (ims[0].width*2+10, ims[0].height+40), (255, 255, 255)); cv.paste(ims[0], (0, 40)); cv.paste(ims[1], (ims[0].width+10, 40))
    ImageDraw.Draw(cv).text((6, 8), '위에서 본 망루 둘레 ±30칸(위가 북, 오른쪽이 동). 음영=높이, 짝수 Y 조금 어둡게. 후 그림 선: 새로 생긴 단차 노랑 2칸·빨강 3칸', fill=(0, 0, 0), font=F(15))
    cv.save(OUT/'검토_위에서.png'); print('위에서 저장')
