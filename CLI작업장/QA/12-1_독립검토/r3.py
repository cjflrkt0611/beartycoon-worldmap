import sys, collections
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\QA\12-1_독립검토')
from rv import *
from scipy import ndimage as ndi
prime(); k = 'M14N'; x0, x1, z0, z1, y0, y1 = BOX[k]
a = np.load(SCR/f'cache_{k}.npz')['a'].astype(np.int32); b = np.load(SCR/f'cache2_{k}.npz')['b'].astype(np.int32); N = names()
def tops(V):
    h, t = ground(V); nonair = ~tab(AIRF)[V]; ht = V.shape[0]-1-np.argmax(nonair[::-1], 0); W = tab(lambda n: n == 'water')[np.take_along_axis(V, ht[None], 0)[0]]
    return h, np.where(W, 'water', N[t]), W
ha, na, Wa = tops(a); hb, nb, Wb = tops(b); chg = (a != b).any(0); zone = ndi.binary_dilation(chg, iterations=30)
lab, n = ndi.label(Wb); sz = ndi.sum(Wb, lab, range(1, n+1)); sea = np.isin(lab, 1+np.nonzero(sz >= 3000)[0]); d = ndi.distance_transform_edt(~sea)
for nm in ('podzol', 'grass_block'):
    for tag, t in (('전', na), ('후', nb)):
        m = t == nm; lab, n = ndi.label(m); sz = ndi.sum(m, lab, range(1, n+1)); small = np.isin(lab, 1+np.nonzero(sz < 12)[0]) & zone
        zz, xx = np.nonzero(small)
        print(nm, tag, '12칸 미만 조각 칸', int(small.sum()), '| x', (xx.min()+x0, xx.max()+x0) if len(xx) else '', 'z', (zz.min()+z0, zz.max()+z0) if len(zz) else '', '| 바다 거리 최소·중앙', (round(float(d[small].min())), round(float(np.median(d[small])))) if len(xx) else '', '| 그 칸이 바뀐 열', int((small & chg).sum()), '| 바뀐 열에 4방으로 닿음', int((small & ndi.binary_dilation(chg)).sum()))
sl = (slice(438-z0, 468-z0), slice(494-x0, 524-x0))
sym = {'grass_block': '.', 'podzol': 'P', 'gravel': 'g', 'sand': 's', 'water': '~', 'stone': '#', 'coarse_dirt': 'c'}
print('후 지표 x494–523 z438–467 (대문자=이번에 바뀐 열은 * 표시 줄 아래)')
for z in range(438-z0, 468-z0): print(''.join(sym.get(nb[z, x], '?') for x in range(494-x0, 524-x0)), ' ', ''.join('*' if chg[z, x] else ' ' for x in range(494-x0, 524-x0)), ' ', ''.join(sym.get(na[z, x], '?') for x in range(494-x0, 524-x0)))
print('x269|270 z533–569: 후', [(nb[z-z0, 269-x0][:2], nb[z-z0, 270-x0][:2]) for z in range(533, 570, 6)], '전', [(na[z-z0, 269-x0][:2], na[z-z0, 270-x0][:2]) for z in range(533, 570, 6)], '바뀐 열', int(chg[533-z0:570-z0, 266-x0:274-x0].sum()))
