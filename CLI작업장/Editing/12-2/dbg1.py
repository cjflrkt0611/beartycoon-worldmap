import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c12 import *
from scipy import ndimage as nd
d = read_box('M1', 4500, 1100, 5600, 1800); M = np.load(ED/'M1_중간.npz'); G = d['ground']
rgb = surf_rgb(d['names'], d['gname'], d['above'], d['biomes'], d['biome'])
a = top_rgb(G, rgb, d['fluid'], d['lava']); b = a.copy()
b[(M['dm0'] >= 1.5) & M['fieldA']] = (255, 120, 0); b[M['sel']] = b[M['sel']]//2+np.array([0, 60, 120], np.uint8)
gs = nd.gaussian_filter(G.astype(np.float32), 8); p, q = np.gradient(gs); s8 = np.hypot(p, q)
c = np.uint8(np.clip(s8/0.6, 0, 1)*255); c = np.dstack([c, c, c]); c[~M['fieldA']] = c[~M['fieldA']]//2+np.array([60, 0, 0], np.uint8)
im = vstack([ticks(Image.fromarray(a), 4500, 1100, 1), ticks(Image.fromarray(b), 4500, 1100, 1), ticks(Image.fromarray(c), 4500, 1100, 1)])
im.save(ED/'dbg_M1.png')
for z in (1440, 1350, 1550):
    r = G[z-1100, 300:900]; print(z, 'x4800..5400 step 4:', ' '.join(str(v) for v in r[::4]))
