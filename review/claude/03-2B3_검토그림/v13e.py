import os, sys, pickle, numpy as np
from PIL import Image, ImageDraw
D = os.path.dirname(os.path.abspath(__file__))
sys.argv += []
exec(open(os.path.join(D, 'v13d.py'), encoding='utf-8').read().split('unk = set()')[0].split("out = pickle")[0])
G = pickle.load(open(os.path.join(D, 'b3_grids.pkl'), 'rb')); Ha = np.load(os.path.join(D, 'b3_grids.npz'))['Ha']
X0, Z0 = 2048, 1536
exec('BC = ' + open(os.path.join(D, 'v13d.py'), encoding='utf-8').read().split('BC = ')[1].split('\nunk')[0])
GC = {'sand': (235, 220, 160), 'red_sand': (200, 110, 50), 'terracotta': (160, 90, 60), 'gravel': (130, 125, 120), 'coarse_dirt': (120, 90, 60), 'stone': (125, 125, 125), 'andesite': (140, 138, 136), 'dirt_path': (150, 125, 70), 'water': (60, 90, 200), 'podzol': (110, 80, 40), 'dirt': (130, 95, 65), 'sandstone': (220, 205, 150)}
def tile(x0, x1, z0, z1, s, name):
    out = []
    for k in 'ab':
        bio, grd, top = G['b'+k], G['g'+k], G['t'+k]
        sl = np.s_[z0-Z0:z1-Z0, x0-X0:x1-X0]
        b, g, t, h = bio[sl], grd[sl], top[sl], Ha[sl].astype(float)
        rgb = np.zeros(b.shape + (3,), float)
        for i in range(b.shape[0]):
            for j in range(b.shape[1]):
                c = GC.get(g[i, j]) or BC.get(b[i, j], (255, 0, 255))
                tt = t[i, j]
                if 'leaves' in tt: c = tuple(0.55*np.array(BC.get(b[i, j], (90, 150, 70))) + 0.45*np.array((20, 60, 20)))
                elif 'cactus' in tt: c = (20, 110, 30)
                elif 'dry' in tt or 'dead_bush' in tt: c = (190, 160, 70)
                rgb[i, j] = c
        sh = np.clip(1 + 0.06*(-np.gradient(h, axis=1) - np.gradient(h, axis=0)), 0.6, 1.3)
        out.append(Image.fromarray(np.clip(rgb*sh[..., None], 0, 255).astype(np.uint8)).resize(((x1-x0)*s, (z1-z0)*s), Image.NEAREST))
    w, hh = out[0].size; o = Image.new('RGB', (w, hh*2+6), (255, 0, 255)); o.paste(out[0], (0, 0)); o.paste(out[1], (0, hh+6))
    ImageDraw.Draw(o).text((4, 4), f'{name} before X{x0}-{x1} Z{z0}-{z1}', fill=(255, 255, 255)); ImageDraw.Draw(o).text((4, hh+10), 'after', fill=(255, 255, 255))
    o.save(os.path.join(D, f'b3t_{name}.png'))
T = {'TL': (2560, 3200, 1900, 2500, 1), 'W8N': (4100, 4900, 2450, 2850, 1), 'W8E': (5550, 5950, 2600, 3400, 1), 'W6': (3700, 4300, 2700, 3300, 1), 'W8F': (4150, 4750, 1950, 2400, 1)}
for k in sys.argv[1:]: tile(*T[k], k)
