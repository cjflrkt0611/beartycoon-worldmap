from fld import *
from c4s import shade
import gc
L_ = []
for k, P in (('3', [(183,1458),(284,1764),(228,1851)]), ('1', [(1993,3389),(2385,2893),(2442,2743)]), ('2', [(4586,2620),(5734,2650),(4344,2351)]), ('5', [(1649,839),(1653,995),(1682,1005)])):
    V, _, X0, Z0 = load(k, False); hb, hv, D, M = geo(k)
    for x, z in P: s = slice(max(0,z-Z0-40), z-Z0+40), slice(max(0,x-X0-40), x-X0+40); im = Image.fromarray(shade(hv[s])).resize((400, 400), 0); d = ImageDraw.Draw(im); d.ellipse([190, 190, 210, 210], outline=(255, 0, 0), width=2); L_.append(label(im, f'{NAME[k]} 곧은 단 x{x} z{z}'))
    del V; gc.collect()
grid(L_, 4).save(PRE/'검토1212c_곧은단.png')
