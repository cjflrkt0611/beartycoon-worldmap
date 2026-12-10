import numpy as np, sys
from PIL import Image, ImageDraw
s = np.load(r'..\엘프\설계.npz'); G = s['G'].astype(float); N = s['NEW'].astype(float); P = s['PROT']; X0, Z0 = s['origin']
def rel(H, sl):
    h = H[sl]; gz, gx = np.gradient(h); hs = np.clip(0.75+(-gx-gz)*0.12, 0.2, 1.3)
    c = np.dstack([hs*0.5, hs*0.62, hs*0.42]); q = np.floor(h/4); e = (q != np.roll(q, 1, 0)) | (q != np.roll(q, 1, 1)); c[e] *= 0.6
    st = np.zeros(h.shape, bool)
    for ax in (0, 1): st |= np.abs(np.diff(h, axis=ax, append=h[-1:] if ax == 0 else h[:, -1:])) >= 2
    c[P[sl]] = c[P[sl]]*0.5+np.array([0.5, 0.2, 0.2])*0.5
    return Image.fromarray((np.clip(c, 0, 1)*255).astype(np.uint8)).resize((h.shape[1]*3, h.shape[0]*3), Image.NEAREST)
ims = []
for x, z in [(633, 2666), (1310, 3141), (1188, 2534)]:
    sl = (slice(z-90-Z0, z+90-Z0), slice(x-90-X0, x+90-X0))
    a, b = rel(G, sl), rel(N, sl); can = Image.new('RGB', (a.width*2+8, a.height+20), 'white'); can.paste(a, (0, 20)); can.paste(b, (a.width+8, 20))
    ImageDraw.Draw(can).text((4, 2), f'({x},{z}) before / after, contour 4, red tint = protected', fill='black'); ims.append(can)
out = Image.new('RGB', (ims[0].width, sum(i.height for i in ims)), 'white'); y = 0
for i in ims: out.paste(i, (0, y)); y += i.height
out.save('검토_2판_확대.png')
