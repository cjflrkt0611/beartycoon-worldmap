# 화산 안 지금 길(흙길 등)·건물 자리 지도 (읽기만)
import sys, json, collections
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\화산')
import hc
D = np.load(hc.HERE/'판독.npz'); T = json.load(open(hc.HERE/'판독_표.json', encoding='utf8'))
keys = T['keys']; X0, Z0 = [int(v) for v in D['origin']]
HG, HS, TOPB, GB, LN = D['HG'], D['HS'], D['TOPB'], D['GB'], D['LN']
SZ, SX = HG.shape
def kname(i): return keys[i].split('[')[0].replace('minecraft:', '') if i >= 0 else '-'
nmv = np.array([kname(i) for i in range(len(keys))] + ['-'])
TN = nmv[TOPB]
REG = np.load(hc.HERE/'화산경계.npy')
c = collections.Counter(TN[REG].tolist())
print('경계 안 맨 위 블록', c.most_common(40))
path = TN == 'dirt_path'
lab, n = nd.label(path, structure=np.ones((3, 3)))
sz = nd.sum(path, lab, range(1, n+1))
print('흙길 칸(경계 안)', int((path & REG).sum()), '무리', n)
for i in np.argsort(-sz)[:25]:
    zz, xx = np.nonzero(lab == i+1)
    print(f'  무리 {i+1}: {int(sz[i])}칸 x{xx.min()+X0}-{xx.max()+X0} z{zz.min()+Z0}-{zz.max()+Z0} 경계안 {int(REG[zz, xx].sum())}')
# 설치 기록(화산)
B = []
for line in open(hc.WS/'Editing/15-1/설치기록_목록.txt', encoding='utf8'):
    p = line.split()
    if len(p) < 9: continue
    x0, z0, x1, z1, y0, y1 = map(int, p[-6:])
    if x0 < 2000 and z0 < 2100: B.append((' '.join(p[1:-7]), p[-7], x0, z0, x1, z1, y0, y1))
json.dump(B, open(hc.HERE/'건물_화산.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
# 그림: 마을·중턱·정상 둘레 (x 780–1320, z 1120–1720), 2px/칸
x0, z0, x1, z1 = 780, 1120, 1320, 1720
sub = (slice(z0-Z0, z1-Z0), slice(x0-X0, x1-X0))
rgb = np.array([hc.color_of(n) for n in nmv], np.float32)[TOPB[sub]]
h = HS[sub].astype(float); gz, gx = np.gradient(h); lam = np.clip(1+(-gx*0.5+gz*0.3)*0.05, 0.5, 1.4)
rgb = np.clip(rgb*lam[..., None], 0, 255)
rgb[LN[sub] > 0] = (255, 110, 0)
rgb[TN[sub] == 'dirt_path'] = (255, 230, 0)
k = 2
im = Image.fromarray(rgb.astype(np.uint8)).resize(((x1-x0)*k, (z1-z0)*k), Image.NEAREST); d = ImageDraw.Draw(im)
FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 13)
for nm_, b, a0, b0, a1, b1, y0, y1 in B:
    if a1 < x0 or a0 > x1 or b1 < z0 or b0 > z1: continue
    d.rectangle([(a0-x0)*k, (b0-z0)*k, (a1-x0)*k, (b1-z0)*k], outline=(255, 0, 255), width=2)
    d.text(((a0-x0)*k+2, (b0-z0)*k-15), f'{nm_} Y{y0}', fill='white', font=FS, stroke_width=2, stroke_fill='black')
for g in range(800, 1320, 50):
    d.line([((g-x0)*k, 0), ((g-x0)*k, 6)], fill='white'); d.text(((g-x0)*k-12, 8), str(g), fill='white', font=FS, stroke_width=2, stroke_fill='black') if g % 100 == 0 else None
for g in range(1150, 1720, 50):
    d.line([(0, (g-z0)*k), (6, (g-z0)*k)], fill='white'); d.text((8, (g-z0)*k-8), str(g), fill='white', font=FS, stroke_width=2, stroke_fill='black') if g % 100 == 0 else None
im.save(hc.HERE/'_길현황_마을.png'); print(im.size)
# 높이 등고선 그림(같은 범위)
hh = HG[sub].astype(float)
cont = np.zeros(hh.shape, bool)
for lv in range(60, 310, 10): cont |= (hh >= lv) & (np.roll(hh, 1, 0) < lv) | (hh >= lv) & (np.roll(hh, 1, 1) < lv)
im2 = Image.fromarray(((np.clip((hh-55)/250, 0, 1)*200+40)[..., None]*np.ones(3)).astype(np.uint8)); a = np.array(im2); a[cont] = (255, 0, 0); a[TN[sub] == 'dirt_path'] = (255, 230, 0); a[LN[sub] > 0] = (255, 120, 0)
Image.fromarray(a).resize(((x1-x0)*k, (z1-z0)*k), Image.NEAREST).save(hc.HERE/'_높이_마을.png')
