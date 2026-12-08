"""망루 시안 그림: 눈높이 전/후(같은 카메라) + 층 평면도. 세계 쓰기 0.
python -I -X utf8 m2_그림.py [판번호] [보기이름...]"""
import sys, math, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source')); sys.path.insert(0, str(WS/'Editing/15-2/검토2/5판'))
import h_read as H, b70_render as R
OUT = Path(__file__).parent; PV = WS/'Preview/15-2'
F = lambda s: ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', s)
VER = sys.argv[1] if len(sys.argv) > 1 else '1'
REAL = VER == '정본'          # 정본 모드: 왼쪽 = 쓰기 전 백업(망루_전), 오른쪽 = 지금 정본 그대로(설계 얹지 않음)
BK = WS/'백업/15-2/망루_전/region'
D = np.load(OUT/'설계_4.npz') if REAL else (np.load(OUT/f'설계_{VER}.npz') if (OUT/f'설계_{VER}.npz').exists() else np.load(OUT/'설계.npz')); POS, ST = D['pos'], D['st']
CX, CZ = 1962, 2172
# 이름: (카메라 x, y(None=땅+1.6), z, 목표 x, y, z, 설명, 거리, 화각)
VIEWS = {
    '동쪽들': (2205, None, 2105, 1962, 150, 2172, '동쪽 들(거인 뼈 쪽)에서 약 250칸', 420, 60),
    '남동들': (2160, None, 2330, 1962, 150, 2172, '남동쪽 들에서 약 250칸', 420, 60),
    '북서': (1790, None, 2020, 1962, 150, 2172, '북서쪽에서 약 230칸', 420, 60),
    '남서': (1790, None, 2330, 1962, 150, 2172, '남서쪽에서 약 230칸', 420, 60),
    '먼들_320': (2275, None, 2215, 1962, 152, 2172, '동쪽 들 320칸(보이는 거리 끝)', 420, 50),
    '가까이_동비탈': (2002, None, 2152, 1962, 152, 2172, '무너진 쪽 비탈 40칸(잔해·속)', 140, 70),
    '문앞': (1962, 139, 2200, 1962, 142, 2172, '남쪽 문 앞 28칸', 120, 70),
    '속_무너진틈': (1982, 156, 2166, 1960, 152, 2173, '무너진 틈 바깥 허공에서 속(층·계단)', 80, 75),
}
names = sys.argv[2:] or list(VIEWS)
def kid(s):
    if s not in idx: idx[s] = len(KEYS); KEYS.append(s)
    return idx[s]
PL = ('short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'leaf_litter', 'firefly_bush', 'dandelion', 'poppy', 'cornflower', 'wildflowers', 'oxeye_daisy',
      'azure_bluet', 'allium', 'lily_of_the_valley', 'sunflower', 'short_dry_grass', 'tall_dry_grass', 'sweet_berry_bush', 'dead_bush', 'pink_petals', 'moss_carpet')
def plant_mask(keys): return np.array([k.split('[')[0].split(':')[-1] in PL or 'tulip' in k for k in keys])
for nm in names:
    cx, cy, cz, tx, ty, tz, desc, md, fov = VIEWS[nm]
    dx, dz = tx-cx, tz-cz; hd = math.hypot(dx, dz); ux, uz = dx/hd, dz/hd
    far = (cx+ux*md, cz+uz*md)
    x0, x1 = int(min(cx, tx, far[0]))-70, int(max(cx, tx, far[0]))+70; z0, z1 = int(min(cz, tz, far[1]))-70, int(max(cz, tz, far[1]))+70
    y0, y1 = 60, 200
    if REAL:
        Anow = H.read_crop(x0, z0, x1, z1, y0, y1).astype(np.int32); A0 = Anow.copy(); A1 = Anow
        ix0, iz0, ix1, iz1 = max(x0, 1536), max(z0, 2048), min(x1, 2047), min(z1, 2559)   # 백업은 r.3.4만 있으므로 그 겹침만 백업에서
        if ix0 <= ix1 and iz0 <= iz1:
            A0[:, iz0-z0:iz1-z0+1, ix0-x0:ix1-x0+1] = H.read_crop(ix0, iz0, ix1, iz1, y0, y1, base=BK)
        KEYS = list(H.keys()); idx = {k: i for i, k in enumerate(KEYS)}
    else:
        A0 = H.read_crop(x0, z0, x1, z1, y0, y1).astype(np.int32)
        KEYS = list(H.keys()); idx = {k: i for i, k in enumerate(KEYS)}      # 세계를 읽은 뒤 표를 만든다(번호 섞임 방지)
        SID = np.array([kid(s) for s in ST], np.int32)
        A1 = A0.copy()
        m = (POS[:, 0] >= x0) & (POS[:, 0] <= x1) & (POS[:, 2] >= z0) & (POS[:, 2] <= z1)
        A1[POS[m, 1]-y0, POS[m, 2]-z0, POS[m, 0]-x0] = SID[m]
    air = np.array([k.split('[')[0].endswith('air') for k in KEYS])
    if cy is None:
        col = A0[:, cz-z0, cx-x0]; solid = ~air[col] & ~plant_mask(KEYS)[col]
        cy = y0+int(np.nonzero(solid)[0].max())+1+1.62
    pitch = -math.degrees(math.atan2(ty-cy, hd)); yaw = math.degrees(math.atan2(-dx, dz))
    pm = plant_mask(KEYS); ims = []
    for tag, A in (('전', A0), ('후', A1)):
        B = A.copy(); B[pm[B]] = 0
        im, _ = R.raycast(B, KEYS, (cx+0.5, cy, cz+0.5), yaw, pitch, W=760, H=460, fov=fov, maxd=md, step=0.3, origin=(x0, y0, z0))
        dr = ImageDraw.Draw(im); dr.rectangle((0, 0, 70, 30), fill=(0, 0, 0)); dr.text((8, 2), tag, fill=(255, 255, 255), font=F(20)); ims.append(im)
    cv = Image.new('RGB', (760*2+8, 460+34), (255, 255, 255)); cv.paste(ims[0], (0, 34)); cv.paste(ims[1], (768, 34))
    cap = (f'망루 4판 정본에 씀 · {desc}  카메라 /tp {cx} {cy:.0f} {cz} → 망루  왼쪽 쓰기 전(백업) / 오른쪽 지금 정본(다시 읽음)' if REAL else
           f'망루 시안 {VER}판 · {desc}  카메라 /tp {cx} {cy:.0f} {cz} → 망루  왼쪽 지금(정본) / 오른쪽 시안(세계 쓰기 0)')
    ImageDraw.Draw(cv).text((6, 6), cap, fill=(0, 0, 0), font=F(16))
    cv.save(PV/f'망루_{VER}_{nm}.png'); print(nm, 'yaw', round(yaw), 'pitch', round(pitch, 1), 'cy', round(cy, 1), flush=True)

# ---------- 층 평면도(위에서 본 단면) ----------
if not sys.argv[2:]:
    P = {(int(x), int(y), int(z)): s for (x, y, z), s in zip(POS.tolist(), ST.tolist())}
    LV = [(137, '1층 Y137(문·계단 시작)'), (141, '1→2층 계단 중간 Y141'), (146, '2층 Y146'), (150, '2→3층 계단 Y150'), (155, '3층 Y155'), (160, '사다리 Y160'), (164, '4층 Y164'), (172, '들보 Y172')]
    S = 16; n = 12; cells = []
    def colr(s):
        b = s.split('[')[0].split(':')[-1]
        if b.endswith('air'): return (235, 235, 245)
        if 'stairs' in b: return (200, 140, 60)
        if 'ladder' in b: return (230, 200, 40)
        if 'lantern' in b: return (255, 120, 0)
        if 'planks' in b or 'slab' in b and 'spruce' in b or 'log' in b: return (150, 105, 60)
        if 'slab' in b: return (170, 170, 170)
        return (110, 110, 112)
    imgs = []
    for y, t in LV:
        im = Image.new('RGB', ((2*n+1)*S, (2*n+1)*S+26), (255, 255, 255)); dr = ImageDraw.Draw(im); dr.text((4, 2), t, fill=(0, 0, 0), font=F(15))
        for dx in range(-n, n+1):
            for dz in range(-n, n+1):
                s = P.get((CX+dx, y, CZ+dz))
                c = colr(s) if s else (250, 250, 250)
                X, Y = (dx+n)*S, (dz+n)*S+26; dr.rectangle((X, Y, X+S-1, Y+S-1), fill=c, outline=(225, 225, 225))
                if s and 'stairs' in s:
                    f = s.split('facing=')[1].split(',')[0]; a = {'north': (0, -1), 'south': (0, 1), 'east': (1, 0), 'west': (-1, 0)}[f]
                    dr.line((X+S/2, Y+S/2, X+S/2+a[0]*S*0.4, Y+S/2+a[1]*S*0.4), fill=(0, 0, 0), width=2)
        dr.text(((n)*S+2, 26+(2*n)*S-2), '남', fill=(200, 0, 0), font=F(12)); dr.text(((2*n)*S-4, 26+n*S), '동', fill=(200, 0, 0), font=F(12))
        imgs.append(im)
    W1 = imgs[0].width; Hh = imgs[0].height
    cv = Image.new('RGB', (W1*4+30, Hh*2+50), (255, 255, 255))
    for i, im in enumerate(imgs): cv.paste(im, ((i % 4)*(W1+10), 40+(i//4)*(Hh+10)))
    ImageDraw.Draw(cv).text((6, 6), f'망루 시안 {VER}판 층 평면도(위가 북). 회색 돌·벽, 갈색 나무 바닥, 주황 계단(선=오르는 쪽), 노랑 사다리, 진주황 랜턴, 연보라 빈칸', fill=(0, 0, 0), font=F(16))
    cv.save(PV/f'망루_{VER}_층평면.png'); print('층평면 저장')
