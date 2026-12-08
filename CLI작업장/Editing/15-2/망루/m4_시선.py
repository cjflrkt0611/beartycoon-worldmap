"""망루 시선 계산(세계 쓰기 0): 망루 둘레 320칸 안 들에서 망루 윗부분(Y150↑)이 보이는 땅 비율.
정본을 직접 읽어 땅 높이(나무 뺌)와 윗면 높이(나무 포함)를 만든다. 눈높이 = 서는 칸 + 1.62.
python -I -X utf8 m4_시선.py [판번호]
결과: 시선_<판>.json, Preview/15-2/망루_<판>_시선.png"""
import sys, json, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source')); sys.path.insert(0, str(WS/'Editing/15-2/검토2/5판'))
import h_read as H
OUT = Path(__file__).parent; PV = WS/'Preview/15-2'; VER = sys.argv[1] if len(sys.argv) > 1 else '1'
F = lambda s: ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', s)
CX, CZ, RAD = 1962, 2172, 320
X0, Z0, X1, Z1 = CX-RAD-8, CZ-RAD-8, CX+RAD+8, CZ+RAD+8
cache = OUT/'높이_시선.npz'
if cache.exists():
    d = np.load(cache); HG, HT, WAT = d['HG'], d['HT'], d['WAT']
else:
    HG = np.zeros((Z1-Z0+1, X1-X0+1), np.int16); HT = HG.copy(); WAT = np.zeros(HG.shape, bool)
    PL = {'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'leaf_litter', 'firefly_bush', 'dandelion', 'poppy', 'cornflower', 'wildflowers', 'oxeye_daisy',
          'azure_bluet', 'allium', 'lily_of_the_valley', 'sunflower', 'short_dry_grass', 'tall_dry_grass', 'sweet_berry_bush', 'dead_bush', 'pink_petals', 'moss_carpet', 'snow'}
    y0 = 40
    for tz in range(Z0, Z1+1, 128):
        for tx in range(X0, X1+1, 128):
            ex, ez = min(tx+127, X1), min(tz+127, Z1)
            A = H.read_crop(tx, tz, ex, ez, y0, 230)
            K = [k.split('[')[0].split(':')[-1] for k in H.keys()]
            air = np.array([k.endswith('air') or k in PL or 'tulip' in k for k in K])
            tree = np.array([('leaves' in k or k.endswith('_log') or k.endswith('_wood') or 'fence' in k or 'vine' in k) for k in K])
            wat = np.array([k in ('water', 'lava', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant', 'ice') for k in K])
            s = ~air[A]; g = s & ~tree[A]
            top = np.where(s.any(0), s.shape[0]-1-np.argmax(s[::-1], 0), 0)+y0
            gr = np.where(g.any(0), g.shape[0]-1-np.argmax(g[::-1], 0), 0)+y0
            zz, xx = np.indices(gr.shape)
            HG[tz-Z0:ez-Z0+1, tx-X0:ex-X0+1] = gr; HT[tz-Z0:ez-Z0+1, tx-X0:ex-X0+1] = top
            WAT[tz-Z0:ez-Z0+1, tx-X0:ex-X0+1] = wat[A[gr-y0, zz, xx]]
            print('타일', tx, tz, flush=True)
    np.savez_compressed(cache, HG=HG, HT=HT, WAT=WAT)
# 망루 칸을 높이에 얹음
D = np.load(OUT/f'설계_{VER}.npz') if (OUT/f'설계_{VER}.npz').exists() else np.load(OUT/'설계.npz'); POS, ST = D['pos'], D['st']
solid = np.array([not s.endswith('air') and 'lantern' not in s and 'ladder' not in s for s in ST])
TOPP = {}
for (x, y, z), ok in zip(POS.tolist(), solid):
    if ok and math.hypot(x-CX, z-CZ) <= 9: TOPP[(x, z)] = max(TOPP.get((x, z), 0), y)
HG2, HT2 = HG.copy(), HT.copy()
for (x, z), y in TOPP.items():
    HG2[z-Z0, x-X0] = max(HG2[z-Z0, x-X0], y); HT2[z-Z0, x-X0] = max(HT2[z-Z0, x-X0], y)
# 목표점: 벽 윗면 Y150↑ 칸(바깥 테) 중 24점 + 언덕 꼭대기(전)
ring = sorted([(x, z, y) for (x, z), y in TOPP.items() if y >= 150 and math.hypot(x-CX, z-CZ) >= 6.5], key=lambda t: math.atan2(t[1]-CZ, t[0]-CX))
tg_after = ring[::max(1, len(ring)//24)]
tg_before = [(1959, 2173, 136)]
# 관찰점: 320칸 안, 4칸 간격, 물 아님
zz, xx = np.mgrid[Z0:Z1+1:4, X0:X1+1:4]
rr = np.hypot(xx-CX, zz-CZ)
obs = (rr <= RAD) & (rr >= 20) & ~WAT[zz-Z0, xx-X0]
ox, oz = xx[obs], zz[obs]
def vis(Hmap, targets, lift):
    eye = Hmap[oz-Z0, ox-X0].astype(np.float32)+1+1.62 if lift is None else None
    eye = HG[oz-Z0, ox-X0].astype(np.float32)+1+1.62
    seen = np.zeros(ox.shape, bool)
    for (tx, tz, ty) in targets:
        dx, dz = tx-ox, tz-oz; L = np.hypot(dx, dz); n = int(L.max())+1
        ok = ~seen
        ty1 = ty+0.9
        for i in range(1, n):
            t = i/np.maximum(L, 1)
            act = ok & (t < 1) & (L*(1-t) > 1.5)
            if not act.any(): continue
            px = np.round(ox+dx*t).astype(np.int32); pz = np.round(oz+dz*t).astype(np.int32)
            hy = Hmap[pz-Z0, px-X0]+1
            ly = eye+(ty1-eye)*t
            ok = ok & ~(act & (hy > ly))
        seen |= ok
    return seen
res = {}
for nm, Hm in (('땅만', (HG, HG2)), ('나무포함', (HT, HT2))):
    b = vis(Hm[0], tg_before, None); a = vis(Hm[1], tg_after, None)
    res[nm] = dict(관찰점=int(ox.size), 전_언덕꼭대기보임=round(float(b.mean()), 3), 후_망루윗부분보임=round(float(a.mean()), 3))
    if nm == '나무포함': A_n, B_n = a, b
    else: A_g, B_g = a, b
# 거리 띠별(나무 포함)
bands = {}
for lo, hi in ((20, 80), (80, 160), (160, 240), (240, 320)):
    m = (np.hypot(ox-CX, oz-CZ) >= lo) & (np.hypot(ox-CX, oz-CZ) < hi)
    bands[f'{lo}-{hi}'] = dict(전=round(float(B_n[m].mean()), 3), 후=round(float(A_n[m].mean()), 3), 점=int(m.sum()))
res['거리띠_나무포함'] = bands; res['목표점수'] = len(tg_after); res['망루최고'] = max(TOPP.values())
json.dump(res, open(OUT/f'시선_{VER}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False))
# 그림: 왼쪽 전, 오른쪽 후(나무 포함). 초록=보임, 회색=안 보임, 파랑=물
S = 1
def panel(seen, title):
    W = (X1-X0)//4+1; Hh = (Z1-Z0)//4+1
    im = Image.new('RGB', (W, Hh), (255, 255, 255)); px = im.load()
    sh = HG[::4, ::4]
    for (x, z, s) in zip(ox, oz, seen):
        c = (60, 170, 70) if s else (150, 150, 150); px[(x-X0)//4, (z-Z0)//4] = c
    for i in range(Hh):
        for j in range(W):
            if WAT[i*4, j*4] and px[j, i] == (255, 255, 255): px[j, i] = (90, 140, 220)
    im = im.resize((W*3, Hh*3), Image.NEAREST); dr = ImageDraw.Draw(im)
    c = ((CX-X0)//4*3, (CZ-Z0)//4*3); dr.ellipse((c[0]-6, c[1]-6, c[0]+6, c[1]+6), fill=(200, 30, 30))
    dr.rectangle((0, 0, im.width, 26), fill=(255, 255, 255)); dr.text((6, 3), title, fill=(0, 0, 0), font=F(16))
    return im
p1 = panel(B_n, f'전: 언덕 꼭대기 보임 {res["나무포함"]["전_언덕꼭대기보임"]*100:.0f}%')
p2 = panel(A_n, f'후: 망루 윗부분 보임 {res["나무포함"]["후_망루윗부분보임"]*100:.0f}%')
cv = Image.new('RGB', (p1.width*2+10, p1.height+40), (255, 255, 255)); cv.paste(p1, (0, 40)); cv.paste(p2, (p1.width+10, 40))
ImageDraw.Draw(cv).text((6, 8), f'망루 시안 {VER}판 시선: 망루 둘레 320칸(빨강 점=망루), 초록=눈높이에서 보임, 회색=안 보임, 파랑=물. 나무 포함, 위가 북', fill=(0, 0, 0), font=F(16))
cv.save(PV/f'망루_{VER}_시선.png'); print('그림 저장')
