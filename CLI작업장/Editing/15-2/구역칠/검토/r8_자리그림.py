"""검토에서 걸린 자리 위에서 본 전/후(읽기만) → Preview/15-2/구역칠검토_자리.png"""
import sys
sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).parent
R = np.load(HERE / 'r1_판독.npz'); OX, OZ = [int(v) for v in R['origin']]
E = np.load(HERE / 'r3_뒤.npz'); G1, U1, ZP, B0, B1 = E['G1'], E['U1'], E['ZP'], E['B0'], E['B1']
KEYS = [str(k) for k in R['keys']]; NMA = np.array([k.split('[')[0].split(':')[-1] for k in KEYS]); G0 = NMA[R['gk']]; U0 = NMA[R['u1']]
gy = R['gy'].astype(np.float32)
GC = {'plains': (121, 192, 90), 'sunflower_plains': (121, 192, 90), 'forest': (104, 164, 64), 'flower_forest': (104, 164, 64), 'dark_forest': (80, 122, 50),
      'copper': (164, 138, 76), 'amber': (172, 153, 87), 'maple': (166, 141, 84), 'russet': (141, 132, 77), 'olive': (149, 151, 90), 'old_lakebed': (188, 156, 85),
      'pale_garden': (119, 130, 114), 'meadow': (131, 187, 109), 'windswept_hills': (138, 182, 137), 'taiga': (134, 183, 131), 'river': (121, 192, 90)}
def pic(G, U, B, x0, z0, s):
    sl = (slice(z0 - OZ, z0 - OZ + s), slice(x0 - OX, x0 - OX + s))
    b = np.repeat(np.repeat(B, 4, 0), 4, 1)[sl]
    img = np.zeros((s, s, 3), np.float32)
    for k, c in GC.items(): img[b == k] = c
    img[(b != '') & ~np.isin(b, list(GC))] = (150, 150, 150)
    g = G[sl]; u = U[sl]
    img[~np.isin(g, ['grass_block'])] = (120, 110, 100)
    img[g == 'coarse_dirt'] = (110, 78, 52); img[g == 'gravel'] = (135, 130, 128); img[g == 'dirt_path'] = (150, 125, 70); img[g == 'bone_block'] = (235, 230, 210)
    img[np.isin(u, ['short_dry_grass', 'tall_dry_grass'])] = (220, 195, 120); img[u == 'dead_bush'] = (140, 100, 50)
    img[u == 'pale_moss_carpet'] = (200, 205, 195)
    img[np.isin(u, ['poppy', 'red_tulip'])] = (210, 40, 40); img[np.isin(u, ['dandelion', 'wildflowers'])] = (240, 210, 40); img[u == 'orange_tulip'] = (240, 130, 30); img[u == 'cornflower'] = (70, 90, 220)
    img[R['f_tree'][sl]] = (40, 80, 30); img[R['f_wat'][sl]] = (60, 100, 220)
    sh = np.gradient(gy[sl])[1] * 18; img = np.clip(img + sh[..., None], 0, 255)
    z = ZP[sl]; e = (z != '') & ~nd.binary_erosion(z != '')
    return img, e
SPOTS = [('가 기존 거친 흙 판에 덧붙임 3,675칸(평지)', 2534, 2005), ('가 비탈 거친 흙 606칸 한 덩어리', 2679, 2204), ('가 경계가 개울을 따라 58칸', 2841, 1900),
         ('나 동서로 곧은 흐린 경계 66칸', 1969, 2701), ('다 북쪽: 화산 둘레 바이옴과 맞닿음', 1600, 1985), ('64창 98→73% 떨어진 곳', 2816, 1952)]
S = 160; SC = 2; F = ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', 15)
cv = Image.new('RGB', (len(SPOTS) * (S * SC * 2 + 30), S * SC + 50), (255, 255, 255)); dr = ImageDraw.Draw(cv)
cv = Image.new('RGB', (2 * (S * SC + 10) * 2 + 20, 3 * (S * SC + 46)), (255, 255, 255)); dr = ImageDraw.Draw(cv)
for i, (t, x, z) in enumerate(SPOTS):
    x0, z0 = x - S // 2, z - S // 2
    col, row = i % 2, i // 2
    ox = col * 2 * (S * SC + 10) + col * 20; oy = row * (S * SC + 46)
    dr.text((ox + 4, oy + 2), f'{t}  중심 {x},{z} (위가 북, {S}칸)', fill=(0, 0, 0), font=F)
    for j, (G, U, B, lab) in enumerate(((G0, U0, B0, '전'), (G1, U1, B1, '후'))):
        img, e = pic(G, U, B, x0, z0, S)
        if j == 1: img[e] = (255, 0, 255)
        im = Image.fromarray(img.astype(np.uint8)).resize((S * SC, S * SC), Image.NEAREST)
        cv.paste(im, (ox + j * (S * SC + 10), oy + 24)); dr.text((ox + j * (S * SC + 10) + 4, oy + 26), lab, fill=(255, 255, 255), font=F)
out = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Preview\15-2\구역칠검토_자리.png'); cv.save(out); print(out)
