"""툰드라 던전 새 자리 후보 그림(읽기만)."""
import json, gzip, sys, numpy as np; from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
E0 = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(E0/'검토_1212')); from walk import io, L
SC = Path(r'C:\Users\처리\AppData\Local\Temp\claude\s\471763884332\scratchpad'); d = np.load(SC/'새_툰드라.npz'); H, T, WAT = d['H'], d['T'], d['WAT']; n = d['N']
X0, Z0 = 3584, 256; nm = n[T]
col = np.full(H.shape+(3,), 150.0)
for k, c in (('snow', (240, 244, 250)), ('grass', (110, 150, 80)), ('podzol', (120, 95, 60)), ('dirt', (130, 100, 70)), ('stone', (140, 140, 140)), ('andesite', (150, 150, 150)), ('ice', (160, 200, 240)), ('gravel', (135, 130, 125)), ('spruce', (60, 90, 60))):
    m = np.char.find(nm.astype(str), k) >= 0; col[m] = c
col[WAT] = (60, 110, 200); sh = np.clip((H-60)/120, 0, 1)[..., None]; gx = np.gradient(H.astype(float), axis=1)[..., None]
img = np.clip(col*(0.7+0.45*sh) - gx*6, 0, 255).astype(np.uint8); S = 1
im = Image.fromarray(img[::2, ::2]).resize((H.shape[1]//2*2//2*1, H.shape[0]//2*1)); im = Image.fromarray(img).resize((H.shape[1]//2, H.shape[0]//2)); dr = ImageDraw.Draw(im)
f = ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf', 18); fs = ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', 13)
P = lambda x, z: ((x-X0)/2, (z-Z0)/2)
_, root = io.parse(gzip.decompress((L.AW/'data/bt_place/command_storage.dat').read_bytes()))
for e in root['data'][1]['contents'][1]['s'][1]['log'][1][1]:
    if 'box' in e:
        g = [io.gint(e['box'][1], k) for k in ('x1','z1','x2','z2')]; a, b = P(min(g[0], g[2]), min(g[1], g[3])); c, dd = P(max(g[0], g[2]), max(g[1], g[3]))
        if c > 0 and dd > 0 and a < im.width and b < im.height: dr.rectangle([a, b, c, dd], outline=(200, 40, 40), width=2); dr.text((a, b-15), e['label'][1] if 'label' in e else '', font=fs, fill=(150, 20, 20))
pick = json.load(open(Path(__file__).parent/'툰드라자리.json', encoding='utf8'))
CH = {'가': pick[0], '나': pick[1], '다': pick[4], '라': pick[3]}
for k, p in CH.items():
    a, b = P(p[1]-40, p[2]-40); c, dd = P(p[1]+40, p[2]+40); dr.rectangle([a, b, c, dd], outline=(255, 200, 0), width=4); dr.text((a+4, b+2), k, font=f, fill=(0, 0, 0), stroke_width=3, stroke_fill=(255, 200, 0))
a, b = P(4507, 896); c, dd = P(4549, 937); dr.rectangle([a, b, c, dd], outline=(0, 0, 0), width=3); dr.text((a, dd+2), '지금 3호', font=f, fill=(0, 0, 0), stroke_width=2, stroke_fill=(255, 255, 255))
dr.text((8, 6), f'툰드라 x{X0}–{X0+1280} z{Z0}–{Z0+1024} (위=북, 한 점=2블록)  노란 네모 = 던전 후보 80x80  빨간 네모 = 지은 건물', font=f, fill=(0, 0, 0), stroke_width=3, stroke_fill=(255, 255, 255))
im.save(E0.parent.parent/'Preview/16-0/던전새_3_툰드라후보.png'); print({k: p[:4]+[p[5], p[6]] for k, p in CH.items()})
