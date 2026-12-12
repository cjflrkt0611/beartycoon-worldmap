# 위에서 본 그림(나무 있음) 전/후 + 땅 음영(나무·풀 걷음) 전/후. 축척 줄임
from fld import *
def shade(h):
    gz, gx = np.gradient(h.astype(float)); s = np.clip(.62-(gx+gz)*.22, 0, 1); lo, hi = np.percentile(h, 1), np.percentile(h, 99); c = np.clip((h-lo)/(hi-lo+1), 0, 1); return (np.clip(np.stack([s*(.6+.5*c), s*(.95-.1*c), s*(.95-.5*c)], -1), 0, 1)*255).astype(np.uint8)
for k in sys.argv[1]:
    V, B, X0, Z0 = load(k); hb, hv, D, M = geo(k); zz, xx = np.nonzero(D); s = slice(max(0, zz.min()-30), zz.max()+30), slice(max(0, xx.min()-30), xx.max()+30); o = (s[1].start+X0, s[0].start+Z0); sv = (slice(None), *s); ed = D ^ nd.binary_erosion(D)
    tp = [Image.fromarray(top(W[sv])[0]) for W in (B, V)]; tp[1].save(PRE/f'검토1212c_{k}_위.png'); sh = [shade(h[s]) for h in (hb, hv)]; Image.fromarray(sh[1]).save(PRE/f'검토1212c_{k}_땅.png')
    e = np.array(tp[1]); e[ed[s]] = (255, 40, 40); L_ = [label(i, f'{NAME[k]} {t} 왼위 x{o[0]} z{o[1]}') for i, t in ((tp[0], '전'), (Image.fromarray(e), '지금(붉은 줄=바꾼 곳 테두리)'), (Image.fromarray(sh[0]), '땅 전'), (Image.fromarray(sh[1]), '땅 지금'))]; g = grid(L_, 2); r = min(1, 2400/max(g.size)); g.resize((int(g.width*r), int(g.height*r)), Image.LANCZOS).save(PRE/f'검토1212c_{k}_전후.png'); print(k, o, g.size, flush=True)
