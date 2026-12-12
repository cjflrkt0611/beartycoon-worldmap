import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
H = Path(__file__).resolve().parent; P = H.parents[2]/'Preview/16-0'; F = ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', 17)
d = np.load(H/'길폭_2d.npz'); A, N = d['A'], d['NEW']; x0, z0 = d['origin']
im = Image.new('RGB', (1240, 900), 'white'); dr = ImageDraw.Draw(im)
for i, (x, z) in enumerate([(1151,2849),(1051,2764),(1160,2920),(897,2841),(931,2784),(1065,2989)]):
    c = np.full((50,50,3), (110,150,80), np.uint8); a = A[z-z0-25:z-z0+25, x-x0-25:x-x0+25]; n = N[z-z0-25:z-z0+25, x-x0-25:x-x0+25]; c[a] = (120,120,115); c[n] = (220,90,50)
    px, py = 10+(i%3)*410, 40+(i//3)*435; im.paste(Image.fromarray(c).resize((400,400), 0), (px, py)); dr.text((px, py-24), f'x{x} z{z}  회색=지금 길, 주황=더 까는 칸', fill='black', font=F)
im.save(P/'보정1212b_길폭.png')
from scipy import ndimage as nd
g = np.load(H/'들보정_2d.npz'); im = Image.new('RGB', (1400, 740), 'white'); dr = ImageDraw.Draw(im)
for i, (k, t) in enumerate((('g0','지금 풀 밀도'),('g1','보정 뒤 풀 밀도'))):
    m = nd.uniform_filter(g[k].astype(float), 7); c = np.stack([235-170*m, 235-60*m, 220-190*m], -1).clip(0,255).astype(np.uint8)
    im.paste(Image.fromarray(c).resize((690,690), 0), (5+i*700, 40)); dr.text((10+i*700, 10), t+' (짙을수록 풀 많음)', fill='black', font=F)
im.save(P/'보정1212b_들풀.png')
