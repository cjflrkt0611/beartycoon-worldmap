import os, sys, numpy as np
from scipy import ndimage as ndi
from PIL import Image, ImageDraw
D = os.path.dirname(os.path.abspath(__file__))
import importlib.util
spec = importlib.util.spec_from_file_location('v14d', os.path.join(D, 'v14d.py')); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
io = m.io
x0, x1, z0, z1, y0, y1 = 5330, 5410, 2195, 2265, 76, 100
A = m.load(m.SN, x0, x1, z0, z1, y0, y1); Bv = m.load(m.BK, x0, x1, z0, z1, y0, y1)
em, tr, wat, air, col, top = m.tables(np.unique(np.concatenate([np.unique(A), np.unique(Bv)])))
names = np.array(io.REG.names, object)
pas = ~col[A]
lab, n = ndi.label(pas)
pk = lab[85-y0, 2219-z0, 5360-x0]
print('pocket label', pk, 'size', int((lab == pk).sum()) if pk else 0)
s = 6; imgs = []
for y in (82, 83, 84, 86, 88):
    a = A[y-y0]; im = np.zeros(a.shape + (3,), np.uint8)
    im[:] = (110, 110, 110)
    im[pas[y-y0]] = (25, 25, 35)
    im[wat[a]] = (50, 90, 220)
    if pk: im[(lab[y-y0] == pk)] = (230, 60, 200)
    im[(names[a] == 'iron_door')] = (240, 240, 240)
    I = Image.fromarray(im).resize((im.shape[1]*s, im.shape[0]*s), Image.NEAREST)
    ImageDraw.Draw(I).text((3, 3), f'Y{y}', fill=(255, 255, 0)); imgs.append(I)
W = sum(i.width for i in imgs) + 4*len(imgs); H = imgs[0].height
o = Image.new('RGB', (W, H), (0, 0, 0)); x = 0
for i in imgs: o.paste(i, (x, 0)); x += i.width + 4
o.save(os.path.join(D, 'b4_pocket.png'))
# what blocks bound the pocket and what was there before
if pk:
    sel = lab == pk
    print('before blocks in pocket', dict(zip(*np.unique(names[Bv[sel]], return_counts=True))))
    dil = ndi.binary_dilation(sel) & ~sel
    print('wall blocks', dict(sorted(zip(*np.unique(names[A[dil]], return_counts=True)), key=lambda t: -t[1])[:8]))
    # nearest cave space (other passable component) distance
    other = pas & (lab != pk)
    dist = ndi.distance_transform_edt(~other)
    print('pocket to nearest other air: min', float(dist[sel].min()))
    yy, zz, xx = np.nonzero(sel & (dist == dist[sel].min()))
    print('at', [(int(x+x0), int(y+y0), int(z+z0)) for y, z, x in list(zip(yy, zz, xx))[:3]])
