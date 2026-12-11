"""16-0 설계시안 4번: 바람 고원 밑 남는 땅 판독(읽기만). 판독_바람.npz → 바람밑_재기.json + 그림 설계시안_바람밑_남는땅.png"""
import sys, json, collections
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\설계시안')
import c0_공통 as C
FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 18); FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 14)
d = np.load(C.HERE/'판독_바람.npz'); X0, Z0, X1, Z1 = [int(v) for v in d['box']]
HG = d['hg'].astype(np.float32); N = d['names']; TOPN = N[d['top']]
WET = d['wy'] > d['hg']; ART = d['art']; PATH = d['path']; TREE = d['tree']
SZ, SX = HG.shape; zz, xx = np.mgrid[0:SZ, 0:SX]; WX = xx+X0; WZ = zz+Z0
PLAT = nd.binary_opening(HG >= 175, iterations=3)
lab, n = nd.label(PLAT); sizes = nd.sum(PLAT, lab, range(1, n+1))
PLAT = np.isin(lab, 1+np.nonzero(sizes > 20000)[0])
# 고원 벼랑 밑 띠: 고원에서 120칸 안, 땅 Y<140
dP = nd.distance_transform_edt(~PLAT)
SNOW = np.isin(TOPN, ['snow_block', 'powder_snow']) | np.char.startswith(TOPN.astype(str), 'snow')
SAND = np.isin(TOPN, ['sand', 'red_sand', 'sandstone', 'terracotta', 'red_terracotta', 'orange_terracotta', 'brown_terracotta', 'yellow_terracotta', 'white_terracotta', 'light_gray_terracotta'])
gz, gx = np.gradient(nd.uniform_filter(HG, 5)); SL = np.hypot(gx, gz)
LOW = (HG < 140) & ~WET & ~PLAT
# 고원 그늘(벼랑 북쪽 80칸, 해가 남쪽에서 비춤): 남쪽 80칸 안에 고원이 있는 칸
SHADE = np.zeros_like(LOW)
for k in range(5, 85, 5): SHADE[:-k] |= PLAT[k:]
SHADE &= LOW
ZONES = {
    '가. 고원 사이 남쪽 골(서·중앙·남 고원 사이)': (4600, 1980, 4900, 2420),
    '나. 고원 남쪽 들 띠(고원~사막 외벽)': (4350, 2300, 5800, 2640),
    '다. 동쪽 해안 띠(북동·남동 고원~바다)': (5540, 1300, 5860, 2350),
    '라. 북쪽 고원 사이(북서·중앙·북동, 툰드라 가)': (4790, 1250, 5310, 1540),
    '마. 서쪽 고원 밑(서 고원~본류 길)': (4120, 1650, 4330, 2200),
}
res = {}
for nm, (a, b, c, e) in ZONES.items():
    m = (WX >= a) & (WX < c) & (WZ >= b) & (WZ < e)
    lo = m & LOW
    res[nm] = dict(상자=[a, b, c, e], 낮은땅칸=int(lo.sum()), 땅높이_중앙=int(np.median(HG[lo])) if lo.any() else None,
                   높낮이_5_95=[int(np.percentile(HG[lo], 5)), int(np.percentile(HG[lo], 95))] if lo.any() else None,
                   완만비율=round(float((SL[lo] < 0.3).mean()), 2) if lo.any() else None,
                   고원그늘비율=round(float(SHADE[lo].mean()), 2) if lo.any() else None,
                   고원까지_중앙=int(np.median(dP[lo])) if lo.any() else None,
                   눈=round(float(SNOW[lo].mean()), 2) if lo.any() else None, 모래악지=round(float(SAND[lo].mean()), 2) if lo.any() else None,
                   물=round(float((m & WET).mean()), 3), 인공칸=int((m & ART).sum()), 흙길칸=int((m & PATH).sum()), 나무=round(float(TREE[m].mean()), 3),
                   윗면=collections.Counter(TOPN[lo].tolist()).most_common(4))
# 고원 사이 틈 너비(고원 둘 사이 가장 좁은 곳)
print(json.dumps(res, ensure_ascii=False, indent=1))
json.dump(res, open(C.HERE/'바람밑_재기.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
# ---------------- 그림
k = 0.5
base = C.shade_rgb(d['rgb'], d['vy']).astype(np.float32)
ov = base.copy()
ov[LOW & SHADE] = ov[LOW & SHADE]*0.55+np.array([60, 60, 160])*0.45
ov[PLAT] = ov[PLAT]*0.6+np.array([230, 200, 120])*0.4
im = Image.fromarray(ov.astype(np.uint8)).resize((int(SX*k), int(SZ*k)), Image.LANCZOS)
pad = 36; can = Image.new('RGB', (im.size[0]+pad, im.size[1]+pad+70), 'white'); can.paste(im, (pad, pad)); dr = ImageDraw.Draw(can)
def P(x, z): return (pad+(x-X0)*k, pad+(z-Z0)*k)
for x in range(4000, X1, 250): dr.text((P(x, Z0)[0]-14, 10), str(x), fill='black', font=FS)
for z in range(1250, Z1, 250): dr.text((0, P(X0, z)[1]-8), str(z), fill='black', font=FS)
cols = [(230, 40, 40), (240, 140, 0), (20, 140, 220), (140, 60, 200), (30, 150, 60)]
for (nm, (a, b, c, e)), cc in zip(ZONES.items(), cols):
    dr.rectangle([*P(a, b), *P(c, e)], outline=cc, width=3); dr.text((P(a, b)[0]+4, P(a, b)[1]+2), nm.split('(')[0], fill=cc, font=FB)
for nm, x, z in [('유성의 폭포 동굴①', 4353, 1957), ('기계(소재)', 5630, 1838), ('거석 고리', 4250, 2512), ('쉼터 정자', 4208, 2076)]:
    a_, b_ = P(x, z); dr.ellipse([a_-5, b_-5, a_+5, b_+5], fill='white', outline='black'); dr.text((a_+7, b_-8), nm, fill='black', font=FS)
dr.text((pad, im.size[1]+pad+6), '노랑 칠 = 고원 윗면(Y175↑, 오르는 길 새로 내지 않음), 파랑 칠 = 고원 벼랑 북쪽 그늘(남쪽 80칸 안에 고원), 상자 = 남는 땅 후보 가–마', fill='black', font=FS)
dr.text((pad, im.size[1]+pad+28), '흰 점: 기존 것. 진입은 유성의 폭포 동굴 2곳뿐(확정), 이 그림의 후보는 모두 고원 밑 땅에서만 쓰는 곳', fill='black', font=FS)
can.save(C.PV/'설계시안_바람밑_남는땅.png'); print('그림')
