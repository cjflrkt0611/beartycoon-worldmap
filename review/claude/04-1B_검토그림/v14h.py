import os, sys, numpy as np
from PIL import Image, ImageDraw
D = os.path.dirname(os.path.abspath(__file__))
import importlib.util
spec = importlib.util.spec_from_file_location('v14d', os.path.join(D, 'v14d.py')); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
io = m.io
x0, x1, z0, z1 = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); tag = sys.argv[5]
def hmap(src):
    V = m.load(src, x0, x1, z0, z1, 60, 250)
    em, tr, wat, air, col, top = m.tables(np.unique(V))
    names = np.array(io.REG.names, object)
    ground = col[V] & np.vectorize(lambda n: not ('leaves' in n or n.endswith('_log') or 'fence' in n or 'slab' in n or 'stairs' in n or n.startswith('spruce_planks') or 'planks' in n), otypes=[bool])(names[V])
    H = np.where(ground.any(0), 249 - np.argmax(ground[::-1], 0), 60)
    return H.astype(float)
Ha, Hb = hmap(m.BK), hmap(m.SN)
def shade(H):
    gx, gz = np.gradient(H, axis=1), np.gradient(H, axis=0)
    s = np.clip(0.55 + 0.12*(-gx - gz), 0.1, 1.0)
    base = np.clip((H - 60) / 180, 0, 1)
    rgb = np.stack([90 + 120*base, 110 + 100*base, 90 + 80*base], -1) * s[..., None]
    return Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))
a, b = shade(Ha), shade(Hb); sc = 2
a = a.resize((a.width*sc, a.height*sc), Image.NEAREST); b = b.resize((b.width*sc, b.height*sc), Image.NEAREST)
o = Image.new('RGB', (a.width, a.height*2+6), (255, 0, 255)); o.paste(a, (0, 0)); o.paste(b, (0, a.height+6))
dr = ImageDraw.Draw(o); dr.text((4, 4), f'before X{x0}-{x1} Z{z0}-{z1}', fill=(255, 255, 0)); dr.text((4, a.height+10), 'after 04-1B', fill=(255, 255, 0))
o.save(os.path.join(D, f'b4_hill_{tag}.png'))
