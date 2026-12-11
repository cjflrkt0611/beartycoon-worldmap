# 화산 지역 경계 정하기 + 물 무리 분류 그림 (읽기만)
# 경계 = 설정집 실측 상자 [256,227,1940,2010] 안에서, 화산·둘레 초지 바이옴(pale_garden·meadow·windswept_hills·snowy_slopes·plains)이 이어진 땅.
#        바다(맵 끝과 이어진 물), 황혼 바이옴(beartycoon:*)·그 앞 타이가·숲(동쪽 W11 전이대), 엘프 쪽 숲·짙은 숲(남쪽 W1 전이대)은 뺀다.
import sys, json, collections
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\화산')
import hc
D = np.load(hc.HERE/'판독.npz'); T = json.load(open(hc.HERE/'판독_표.json', encoding='utf8'))
keys = T['keys']; bnames = T['bio']
X0, Z0 = [int(v) for v in D['origin']]
HG, GB, BIO, WN, LN, ARTN = D['HG'], D['GB'], D['BIO'], D['WN'], D['LN'], D['ARTN']
SZ, SX = HG.shape
lab = np.load(hc.HERE/'물무리_lab.npy'); rows = json.load(open(hc.HERE/'물무리_전체.json', encoding='utf8'))
VOLB = {'minecraft:pale_garden', 'minecraft:meadow', 'minecraft:windswept_hills', 'minecraft:snowy_slopes', 'minecraft:plains'}
isvol = np.array([n in VOLB for n in bnames] + [False])[BIO]
zz, xx = np.mgrid[0:SZ, 0:SX]; X = xx+X0; Z = zz+Z0
inbox = (X >= 256) & (X <= 1940) & (Z >= 227) & (Z <= 2010)
SEA = np.isin(lab, [r['id'] for r in rows if r['가장자리']])
W = lab > 0
# 바이옴 칸을 다듬어(열고 닫기) 점 섞임을 없앤 뒤, 상자 안 가장 큰 덩어리
m = (isvol | (W & ~SEA)) & inbox
m = nd.binary_closing(m, iterations=6) & inbox & ~SEA
m = nd.binary_opening(m, iterations=10)
lb, n = nd.label(m); sizes = nd.sum(m, lb, range(1, n+1)); REG = lb == (np.argmax(sizes)+1)
REG = nd.binary_fill_holes(REG) & ~SEA
np.save(hc.HERE/'화산경계.npy', REG)
print('경계 안 열', int(REG.sum()))
# 무리 분류
HOT = {8: '온천1(북)', 17: '온천2(남동)', 20: '온천3(남서)'}
cls = {}
for r in rows:
    i = r['id']; mm = lab == i
    frac = float((REG & mm).sum()/mm.sum())
    ring = nd.binary_dilation(mm, iterations=6) & ~mm & ~W
    rb = collections.Counter(BIO[ring].tolist()); rbn = {bnames[k] if k >= 0 else '-': round(v/max(ring.sum(), 1), 2) for k, v in rb.most_common(4)}
    r['경계안비율'] = round(frac, 3); r['둘레바이옴'] = rbn
    if r['가장자리']: c = '바다(뺌)'
    elif i in HOT: c = '온천(남김)'
    elif r['테두리'].get('sulfur', 0) >= 0.4: c = '온천 딸림·유황(남김, 애매)'
    elif r['인공열'] > 0: c = '건물 안 물(애매)'
    elif frac < 0.5: c = '경계 밖(남김)'
    else: c = '걷음'
    r['분류'] = c; cls[i] = c
json.dump(rows, open(hc.HERE/'물무리_분류.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
for r in rows:
    print(r['id'], r['분류'], f"({r['cx']},{r['cz']}) 물{r['물칸']} 수면{r['수면최고']} 경계안{r['경계안비율']} {r['둘레바이옴']}")
# 그림: 지면 + 경계선 + 무리 번호
img = np.zeros((SZ, SX, 3), np.uint8)
def kname(i): return keys[i].split('[')[0].replace('minecraft:', '') if i >= 0 else '-'
gbn = np.array([kname(i) for i in range(len(keys))] + ['-']); GBN = gbn[GB]
img[:] = (110, 160, 80)
for n_, c in {'stone': (128, 128, 128), 'smooth_basalt': (80, 80, 88), 'basalt': (95, 95, 100), 'blackstone': (45, 40, 45), 'tuff': (115, 118, 100),
              'gravel': (150, 140, 135), 'sand': (220, 210, 160), 'sulfur': (230, 220, 60), 'magma_block': (200, 90, 20), 'andesite': (140, 140, 140),
              'coarse_dirt': (120, 85, 55), 'podzol': (100, 70, 40), 'dirt': (130, 95, 60)}.items():
    img[GBN == n_] = c
gz, gx = np.gradient(HG.astype(float)); lam = np.clip(1+(-gx*0.5+gz*0.3)*0.05, 0.55, 1.35)
img = np.clip(img*lam[..., None], 0, 255).astype(np.uint8)
img[LN > 0] = (255, 110, 0)
col = {'바다(뺌)': (30, 60, 150), '온천(남김)': (40, 200, 255), '온천 딸림·유황(남김, 애매)': (0, 255, 200), '건물 안 물(애매)': (255, 0, 255), '경계 밖(남김)': (40, 90, 255), '걷음': (255, 0, 0)}
for i, c in cls.items(): img[lab == i] = col[c]
img[~REG & ~SEA] = (img[~REG & ~SEA]*0.55).astype(np.uint8)
edge = REG ^ nd.binary_erosion(REG, iterations=2); img[edge] = (255, 255, 255)
bx = (((X == 256) | (X == 1940)) & (Z >= 227) & (Z <= 2010)) | (((Z == 227) | (Z == 2010)) & (X >= 256) & (X <= 1940)); img[nd.binary_dilation(bx)] = (255, 0, 255)
sc = 0.55
im = Image.fromarray(img).resize((int(SX*sc), int(SZ*sc)), Image.LANCZOS); d = ImageDraw.Draw(im)
FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 13); FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 15)
for g in range(200, 2100, 100):
    if X0 <= g < X0+SX:
        d.line([((g-X0)*sc, 0), ((g-X0)*sc, 8)], fill='black'); d.text(((g-X0)*sc-12, 9), str(g), fill='white', font=FS) if g % 200 == 0 else None
    if Z0 <= g < Z0+SZ:
        d.line([(0, (g-Z0)*sc), (8, (g-Z0)*sc)], fill='black'); d.text((10, (g-Z0)*sc-8), str(g), fill='white', font=FS) if g % 200 == 0 else None
for r in rows:
    if r['가장자리']: continue
    px, pz = (r['cx']-X0)*sc, (r['cz']-Z0)*sc
    d.text((px+6, pz-8), str(r['id']), fill='white', font=FB, stroke_width=2, stroke_fill='black')
yy = im.size[1]-150
for k, c in col.items():
    d.rectangle([12, yy, 26, yy+12], fill=c); d.text((32, yy-3), k, fill='white', font=FB, stroke_width=2, stroke_fill='black'); yy += 18
d.text((12, yy), '흰 선 = 이번에 정한 화산 지역 경계, 자홍 = 설정집 실측 상자, 어둡게 = 경계 밖', fill='white', font=FB, stroke_width=2, stroke_fill='black')
im.save(hc.PV/'화산_경계_물무리.png'); print(im.size)
