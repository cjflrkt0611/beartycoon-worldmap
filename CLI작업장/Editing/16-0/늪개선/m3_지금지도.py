"""16-0 늪 개선안: 지금 정본 늪 진단 지도(읽기만) → Preview/16-0/늪개선_0_지금진단.png"""
import sys, json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\설계시안')
import c0_공통 as C
HERE = Path(__file__).resolve().parent
FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 17); FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 14)
d = np.load(HERE/'판독_늪개선.npz'); M = np.load(HERE/'늪_마스크.npz'); V = json.load(open(HERE/'늪_지금값.json', encoding='utf8'))
X0, Z0, X1, Z1 = [int(v) for v in d['box']]
HG = d['hg'].astype(np.int32); WY = d['wy'].astype(np.int32); WET = WY > HG
SW, SEA, IW, LAND, VIL, CW = M['SW'], M['SEA'], M['IW'], M['LAND'], M['VIL'], M['CW']
# 진단 색: 물(깊이), 땅 높이(수면 위), 나무, 인공, 길
h = np.clip(HG-66, -2, 20).astype(np.float32)
img = np.zeros(HG.shape+(3,), np.float32)
land_c = np.stack([150-h*3, 190-h*4, 110-h*3], -1)          # 낮을수록 밝은 녹, 높을수록 짙음
img[:] = land_c
img[(HG-66 <= 1) & ~WET] = (196, 214, 140)                   # 수면 +1 이하 땅 = 연두(물로 바꾸기 쉬운 땅)
dep = WY-HG
img[WET] = np.stack([60-dep*8, 120-dep*12, 215-dep*5], -1)[WET]
img[SEA] = (40, 70, 160)
img[d['tree']] = (25, 85, 30)
img[d['art']] = (150, 150, 150)
img[d['path']] = (180, 120, 60)
img[VIL] = (220, 60, 200)
sh = C.shade_rgb(np.clip(img, 0, 255).astype(np.uint8), d['vy']).astype(np.float32)
sh[~SW & ~SEA] = sh[~SW & ~SEA]*0.45+255*0.55                # 늪 밖 흐리게
sh[CW & SW] = (255, 140, 0)
a, b, c, e = 1090, 3970, 2410, 5170; k = 0.62
im = Image.fromarray(np.clip(sh[b-Z0:e-Z0, a-X0:c-X0], 0, 255).astype(np.uint8)).resize((int((c-a)*k), int((e-b)*k)), Image.LANCZOS)
pad = 40; can = Image.new('RGB', (im.size[0]+pad+10, im.size[1]+pad+200), 'white'); can.paste(im, (pad, pad)); dr = ImageDraw.Draw(can)
P = lambda x, z: (pad+(x-a)*k, pad+(z-b)*k)
for x in range(1100, c, 100):
    if x % 200 == 0: dr.text((P(x, b)[0]-14, 14), str(x), fill='black', font=FS); dr.line([P(x, b), P(x, b+12)], fill='black')
for z in range(4000, e, 100):
    if z % 200 == 0: dr.text((0, P(a, z)[1]-8), str(z), fill='black', font=FS); dr.line([P(a, z), P(a+12, z)], fill='black')
# 늪 범위 테두리
edge = SW & ~nd.binary_erosion(SW, iterations=2)
ez, ex = np.nonzero(edge[b-Z0:e-Z0, a-X0:c-X0])
for z_, x_ in zip(ez[::7], ex[::7]): dr.point(P(x_+a, z_+b), fill='black')
# 밋밋 타일
for (tx, tz) in V['타일64']['밋밋타일_자리']:
    dr.rectangle([*P(tx, tz), *P(tx+64, tz+64)], outline=(230, 30, 30), width=2)
# 곧은 물가
for s in V['곧은물가_16칸이상']:
    if s['방향'] == '남북': dr.line([P(s['x'], s['z'][0]), P(s['x'], s['z'][1])], fill=(255, 255, 0), width=4)
    else: dr.line([P(s['x'][0], s['z']), P(s['x'][1], s['z'])], fill=(255, 255, 0), width=4)
# 띠 상자
for (aa, bb, cc, ee), t in (((1900, 4850, 2400, 5150), '남쪽 밋밋 띠'), ((2300, 4150, 2400, 4500), '동쪽 띠')):
    dr.rectangle([*P(aa, bb), *P(cc, ee)], outline=(120, 0, 0), width=2); dr.text((P(aa, bb)[0]+4, P(aa, bb)[1]+2), t, fill=(120, 0, 0), font=FB)
dr.text(P(1760, 4700), '학원', fill='black', font=FB); dr.text(P(1960, 4110), '장대 마을', fill=(150, 0, 140), font=FB)
dr.text(P(1520, 4240), '서·가운데 큰 물', fill='white', font=FB); dr.text(P(2080, 4080), '동쪽 큰 물', fill='white', font=FB); dr.text(P(1930, 4700), '학원 남동 물', fill='white', font=FB)
y0 = im.size[1]+pad+8
L1 = f"지금 정본(판독 {V['판독']}). 늪 범위 = 늪 바이옴(바다 뺌) {V['늪범위_칸']:,}칸. 물:땅 {V['물대땅']} (설정집 [제안] 45:55), 물 깊이 2가 {V['물깊이_비율']['2']*100:.0f}%, 큰 물 3개가 물의 {V['물덩어리']['큰_3개가_차지']*100:.0f}%."
L2 = f"나무 {V['나무덮임_늪범위']*100:.2f}%, 땅 덮개(풀·고사리 등) {V['땅_덮개비율(풀·꽃 등 있음)']*100:.0f}%, 수련잎 0. 땅 윗면 잔디 {V['땅윗면_재질']['grass_block']*100:.0f}%·진흙 {V['땅윗면_재질']['mud']*100:.0f}%."
L3 = '색: 파랑 = 물(짙을수록 깊음), 연두 = 수면+1 이하 땅(얕게 파면 물), 초록 = 땅(짙을수록 높음), 짙은 초록 = 나무, 회색 = 인공, 갈색 = 흙길, 분홍 = 장대 마을,'
L4 = '주황 = 양쪽이 물인 좁은 둑(폭 5↓), 노랑 선 = 곧은 물가 16칸↑, 빨강 네모 = 밋밋 64칸 타일(높낮이 3↓·나무 5%↓·물 15%↓), 점선 = 늪 범위.'
import textwrap
LL = [l for t in (L1, L2, L3, L4) for l in textwrap.wrap(t, int(can.size[0]/13.5))]
for i, t in enumerate(LL): dr.text((pad, y0+i*22), t, fill='black', font=FS)
can.save(C.PV/'늪개선_0_지금진단.png'); print(can.size)
