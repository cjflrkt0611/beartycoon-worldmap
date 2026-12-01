"""13-1 시안 ①: 바람 중앙 고원 위 신전 구역 배치도(위에서 본 그림). 정본 높이(CLI작업장/Editing/13-0/H.npy, 읽기만)를 바탕으로.
- 중앙 고원 = 지면 240↑ 가장 큰 덩어리(속 낮은 칸은 메워 한 고원으로 봄)
- 신전 구역 = 고원 윤곽을 안쪽으로 줄여 넓이가 고원의 약 65%가 되는 굽은 테두리(마추픽추처럼 지형을 따라 도는 석축 계단밭 테두리)
- 가운데 큰 계단 피라미드(마야) + 둘레 물가(해자·반사 연못) + 동서남북 둑길, 사방 작은 신전, 서쪽(다리 착지) 들머리 광장, 계단밭·마을 띠
실행: python -I layout.py → out/배치도.png, out/배치.json
"""
import json, os
import numpy as np
from scipy import ndimage as ndi
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
H = np.load(os.path.join(ROOT, 'CLI작업장', 'Editing', '13-0', 'H.npy'))
X0, Z0 = 4200, 1000
lab, n = ndi.label(H >= 240)
big = 1 + int(np.argmax(ndi.sum(np.ones_like(H), lab, range(1, n + 1))))
P = ndi.binary_fill_holes(lab == big)
area = int(P.sum())
# 65% 되는 안쪽 테두리
dist = ndi.distance_transform_edt(P)
r = 0
while (dist > r).sum() > 0.65 * area:
    r += 1
Q = dist > r
# 가운데: 안쪽 거리 최대 근처(무게중심과 거리장 섞어)
zs, xs = np.nonzero(Q)
cz, cx = int(np.average(zs, weights=dist[Q] ** 2)), int(np.average(xs, weights=dist[Q] ** 2))
PYR = 130            # 큰 피라미드 밑변
MOAT_IN, MOAT_OUT = PYR // 2 + 10, PYR // 2 + 26   # 물가 띠(피라미드 둘레 10칸 광장 + 16칸 폭 물)
im = Image.new('RGB', H.shape[::-1], (30, 38, 40))
a = np.clip((H - 150) / 100, 0, 1)
base = np.stack([a * 120 + 40, a * 120 + 50, a * 90 + 40], -1).astype(np.uint8)
base[P] = [150, 150, 130]
base[Q] = [196, 192, 170]
im = Image.fromarray(base)
d = ImageDraw.Draw(im)
try:
    f = ImageFont.truetype('malgun.ttf', 16); f2 = ImageFont.truetype('malgun.ttf', 13)
except OSError:
    f = f2 = ImageFont.load_default()
# 계단밭 띠: 고원 테두리~신전 구역 사이를 3단으로
for k, col in ((r * 2 // 3, (120, 150, 90)), (r // 3, (140, 165, 100))):
    edge = (dist > k) & ~(dist > k + 2)
    base2 = np.array(im); base2[edge] = col; im = Image.fromarray(base2); d = ImageDraw.Draw(im)
# 물가 고리 + 둑길
yy, xx = np.mgrid[0:H.shape[0], 0:H.shape[1]]
cheb = np.maximum(abs(xx - cx), abs(yy - cz))
moat = (cheb >= MOAT_IN) & (cheb <= MOAT_OUT) & Q
cause = ((abs(xx - cx) <= 4) | (abs(yy - cz) <= 4)) & moat
img = np.array(im); img[moat] = [70, 130, 200]; img[cause] = [210, 205, 185]
plaza = (cheb < MOAT_IN) & (cheb > PYR // 2); img[plaza] = [225, 220, 200]
pyr = cheb <= PYR // 2
for t in range(9):                                   # 9단 피라미드(단마다 색 조금씩)
    s = PYR // 2 - t * 6
    m = cheb <= s
    img[m] = [170 + t * 6, 165 + t * 6, 150 + t * 5]
img[(abs(xx - cx) <= 6) & (yy > cz) & (yy <= cz + PYR // 2)] = [235, 230, 210]   # 남쪽 큰 계단
im = Image.fromarray(img); d = ImageDraw.Draw(im)
# 사방 작은 신전·광장·구기장·마을
pts = {}
for name, (dx, dz) in {'북 신전': (0, -1), '남 신전': (0, 1), '동 신전(해 뜨는 쪽, 바람신 둥근 신전)': (1, 0), '서 들머리 광장': (-1, 0)}.items():
    px, pz = cx + dx * (MOAT_OUT + 45), cz + dz * (MOAT_OUT + 45)
    if 0 <= pz < H.shape[0] and 0 <= px < H.shape[1] and Q[pz, px]:
        d.rectangle([px - 18, pz - 18, px + 18, pz + 18], fill=(205, 190, 160), outline=(90, 70, 50))
        d.text((px - 18, pz + 20), name, fill=(255, 255, 255), font=f2)
        pts[name] = (px + X0, pz + Z0)
d.rectangle([cx - 25 - 130, cz + 60, cx - 25 - 100, cz + 110], fill=(200, 185, 150), outline=(90, 70, 50))
d.text((cx - 175, cz + 112), '구기장', fill=(255, 255, 255), font=f2)
d.text((cx - 60, cz - 8), '큰 피라미드(밑변 130)', fill=(40, 30, 20), font=f2)
# 격자·제목
for x in range(4200, 6000, 200):
    d.line([(x - X0, 0), (x - X0, H.shape[0])], fill=(0, 0, 0)); d.text((x - X0 + 2, 2), str(x), fill=(255, 255, 255), font=f2)
for z in range(1000, 2800, 200):
    d.line([(0, z - Z0), (H.shape[1], z - Z0)], fill=(0, 0, 0)); d.text((2, z - Z0 + 2), str(z), fill=(255, 255, 255), font=f2)
im = im.crop((450, 450, 1300, 1100))
im = im.resize((im.width * 2, im.height * 2), Image.NEAREST)
d = ImageDraw.Draw(im)
d.rectangle([0, 0, im.width, 30], fill=(20, 20, 20))
d.text((8, 6), f'바람 중앙 고원 신전 구역 시안 — 고원 넓이 {area:,}칸, 신전 구역(밝은 미색) {int(Q.sum()):,}칸 = {Q.sum() / area * 100:.0f}%, 테두리 안으로 {r}칸', fill=(255, 255, 255), font=f)
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
im.save(os.path.join(HERE, 'out', '배치도.png'))
info = dict(고원넓이=area, 구역넓이=int(Q.sum()), 비율=round(Q.sum() / area, 3), 테두리_들임=r, 중심=(cx + X0, cz + Z0),
            피라미드밑변=PYR, 물가=(MOAT_IN, MOAT_OUT), 지점=pts,
            고원상자=(int(np.nonzero(P)[1].min() + X0), int(np.nonzero(P)[1].max() + X0), int(np.nonzero(P)[0].min() + Z0), int(np.nonzero(P)[0].max() + Z0)))
json.dump(info, open(os.path.join(HERE, 'out', '배치.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(info)
