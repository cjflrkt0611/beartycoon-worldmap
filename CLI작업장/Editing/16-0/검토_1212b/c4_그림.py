from field import *
k = sys.argv[1]; V, B, X0, Z0 = load(k); d = np.load(HERE/f'c1_{k}.npz'); hb, hv = d['hb'], d['hv']
drop = lut(lambda n: n.endswith(('_leaves','_log','_wood','vine')) or n in PLANT)
def sz(im): return Image.fromarray(im)
for t, dr in (('위', None), ('땅', drop)):
    grid([label(sz(top(B, dr)[0]), f'{k} 전 {t} x{X0} z{Z0}'), label(sz(top(V, dr)[0]), f'{k} 지금 {t}')], 2).save(PRE/f'검토1212b_{k}_{t}.png')
def shade(h): gz, gx = np.gradient(nd.gaussian_filter(h.astype(float), .6)); s = np.clip(.6-(gx+gz)*.55, 0, 1); c = np.clip((h+Y0-58)/26, 0, 1); return (np.stack([s*(.55+.45*c), s*.9, s*(.95-.5*c)], -1)*255).astype(np.uint8)
grid([label(sz(shade(hb)), f'{k} 높이 전'), label(sz(shade(hv)), f'{k} 높이 지금')], 2).save(PRE/f'검토1212b_{k}_높이.png')
pl = lut(lambda n: n in PLANT); f = lambda W, h: (nd.uniform_filter(pl[at(W, h+1)].astype(float), 9)*255).astype(np.uint8); grid([label(sz(f(W, h)).convert('RGB'), t) for W, h, t in ((B, hb, '풀 밀도 전'), (V, hv, '풀 밀도 지금'))], 2).save(PRE/f'검토1212b_{k}_풀밀도.png')
