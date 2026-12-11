# 판독.npz로 바이옴 지도·지면 블록 지도·물 무리 지도를 그린다 (읽기만)
import sys, json, collections
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\화산')
import hc
D = np.load(hc.HERE/'판독.npz'); T = json.load(open(hc.HERE/'판독_표.json', encoding='utf8'))
keys = T['keys']; bnames = T['bio']
X0, Z0 = [int(v) for v in D['origin']]
HG, GB, BIO, WN, WTOP, LN, HS, TOPB = D['HG'], D['GB'], D['BIO'], D['WN'], D['WTOP'], D['LN'], D['HS'], D['TOPB']
SZ, SX = HG.shape
FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 14)
def kname(i): return keys[i].split('[')[0].replace('minecraft:', '') if i >= 0 else '-'
gbn = np.array([kname(i) for i in range(len(keys))] + ['-'])
GBN = gbn[GB]
# 바이옴 지도
BC = {'minecraft:ocean': (40, 70, 160), 'minecraft:windswept_hills': (120, 140, 120), 'minecraft:forest': (60, 130, 50), 'minecraft:plains': (140, 190, 90),
      'minecraft:pale_garden': (150, 150, 150), 'minecraft:snowy_slopes': (235, 235, 245), 'minecraft:meadow': (110, 200, 110), 'minecraft:taiga': (60, 100, 80),
      'beartycoon:olive': (150, 140, 60), 'beartycoon:amber': (220, 150, 40), 'beartycoon:maple': (200, 60, 40), 'beartycoon:copper': (190, 110, 60),
      'beartycoon:russet': (160, 70, 50), 'minecraft:dark_forest': (30, 80, 30)}
img = np.zeros((SZ, SX, 3), np.uint8)
for i, n in enumerate(bnames):
    img[BIO == i] = BC.get(n, (255, 0, 255))
cnt = collections.Counter(BIO.ravel().tolist())
print('바이옴 칸', {bnames[k]: v for k, v in cnt.items() if k >= 0})
im = Image.fromarray(img)
def grid(im, sc=1.0):
    d = ImageDraw.Draw(im)
    for g in range(0, 2200, 100):
        if X0 <= g < X0+SX:
            X = (g-X0)*sc; d.line([(X, 0), (X, im.size[1])], fill=(0, 0, 0) if g % 500 else (255, 255, 0), width=1)
            if g % 200 == 0: d.text((X+2, 2), str(g), fill=(255, 255, 255), font=FS)
        if Z0 <= g < Z0+SZ:
            Y = (g-Z0)*sc; d.line([(0, Y), (im.size[0], Y)], fill=(0, 0, 0) if g % 500 else (255, 255, 0), width=1)
            if g % 200 == 0: d.text((2, Y+2), str(g), fill=(255, 255, 255), font=FS)
    return d
sc = 0.5
im = im.resize((int(SX*sc), int(SZ*sc)), Image.NEAREST); d = grid(im, sc)
y = 30
for n, c in BC.items():
    d.rectangle([10, y, 24, y+12], fill=c); d.text((28, y-3), n.split(':')[1], fill=(255, 255, 255), font=FS); y += 16
im.save(hc.HERE/'_바이옴.png')
# 지면 블록 지도
MC = {'stone': (125, 125, 125), 'deepslate': (80, 80, 85), 'smooth_basalt': (70, 70, 78), 'basalt': (90, 90, 95), 'blackstone': (40, 36, 40),
      'dirt': (130, 95, 60), 'grass_block': (100, 160, 70), 'sand': (220, 210, 160), 'sandstone': (215, 200, 150), 'sulfur': (230, 220, 60),
      'gravel': (150, 140, 135), 'tuff': (110, 115, 100), 'podzol': (100, 70, 40), 'coarse_dirt': (120, 85, 55), 'andesite': (140, 140, 140),
      'magma_block': (200, 90, 20), 'snow_block': (250, 250, 250), 'calcite': (230, 230, 225), 'red_terracotta': (150, 70, 50), 'terracotta': (160, 100, 75),
      'moss_block': (80, 120, 40), 'obsidian': (20, 10, 30), 'bedrock': (0, 0, 0)}
img = np.full((SZ, SX, 3), (255, 0, 255), np.uint8)
for n, c in MC.items(): img[GBN == n] = c
# 음영
gz, gx = np.gradient(HG.astype(float)); lam = np.clip(1+(-gx*0.5+gz*0.3)*0.06, 0.5, 1.4)
img = np.clip(img*lam[..., None], 0, 255).astype(np.uint8)
lava = LN > 0; img[lava] = (255, 110, 0)
wat = WN > 0; img[wat] = (40, 110, 230)
im = Image.fromarray(img).resize((int(SX*sc), int(SZ*sc)), Image.NEAREST); grid(im, sc); im.save(hc.HERE/'_지면.png')
c2 = collections.Counter(GBN.ravel().tolist()); print('지면 블록', c2.most_common(40))
