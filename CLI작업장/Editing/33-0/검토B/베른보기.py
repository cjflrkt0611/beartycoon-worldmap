"""베른협곡섬: 남은 기둥(골짜기 바닥에서 홀로 솟은 바위), 길·물가 걷기 전/후, 없앤 자리 바닥 재질·흉터"""
import os, sys; os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, '검토B')
from 자동 import *
bx = (2860, 3390, 4840, 5330, -45, 110); V, A, ch, _, _ = two('베른기둥', *bx); O = (bx[0], bx[4], bx[2]); h, ha = hmap(V, O), hmap(A, O); print('높이', h.min(), h.max(), '바뀐 열', int(ch.any(0).sum()))
def pillars(H):
    """둘레 9칸 고리 중 75%가 자기보다 5칸↑ 낮은 작은 덩이"""
    med = ND.percentile_filter(H, 30, size=25); up = (H-med >= 5); l, n = ND.label(up); z = np.bincount(l.ravel()); o = []
    for i in np.nonzero((z >= 4) & (z <= 260))[0]:
        if i == 0: continue
        q = l == i; r = ND.binary_dilation(q, iterations=4) & ~ND.binary_dilation(q, iterations=2); lo = np.median(H[q])-H[r]
        if (lo >= 4).mean() >= .75: c = np.argwhere(q).mean(0); o.append((int(z[i]), int(H[q].max()-np.median(H[r])), (int(c[1]+O[0]), int(H[q].max()), int(c[0]+O[2]))))
    return sorted(o, key=lambda t: -t[0]*t[1])
p0, p1 = pillars(ha), pillars(h); print('외딴 기둥 전', len(p0), '후', len(p1)); [print('  남음: 넓이', *p) for p in p1[:20]]
# 길: 길 재질 열 위 막힘
nm = LN(V); path = nm.isin(['dirt_path', 'gravel', 'cobblestone', 'stone_bricks', 'polished_andesite', 'packed_mud', 'mud_bricks', 'smooth_sandstone', 'cut_sandstone', 'polished_blackstone_bricks']) ; top = np.take_along_axis(nm.nm[V], (h-O[1])[None], 0)[0]; print('윗면 재질', cnt(top, 16)); print('바뀐 열 윗면', cnt(top[ch.any(0)], 14)); print('인공 종류', cnt(nm[TT['art'][V]], 16))
# 걷기: 가장 큰 평지에서 시작
cl = lambda W: np.where(LN(W) == 'cave_air', AIR, W); R = {}
s = None
for i, j in ((5100, 3080), (5050, 3000), (5120, 3150), (5000, 3100)):
    y = h[i-O[2], j-O[0]]-O[1]+1
    if TT['air'][V[y, i-O[2], j-O[0]]] or TT['plant'][V[y, i-O[2], j-O[0]]]: s = (int(y), i-O[2], j-O[0]); break
for n, W in (('전', A), ('후', V)):
    y = int(hmap(W, O)[s[1], s[2]]-O[1]+1); D, S = walk(cl(W), (y, s[1], s[2])); R[n] = (D >= 0).any(0); print('걷기', n, '시작', P3((y, s[1], s[2]), O), '걷는 열', int(R[n].sum()), '설 수 있는 열', int(S.any(0).sum()))
lost = R['전'] & ~R['후']; l, k = ND.label(ND.binary_dilation(lost, iterations=1)); l = l*lost; z = np.bincount(l.ravel()); [print('  전에 걷고 지금 못 가는', int(z[i]), (int(np.argwhere(l == i)[:, 1].mean()+O[0]), int(np.argwhere(l == i)[:, 0].mean()+O[2]))) for i in np.argsort(-z[1:])[:6]+1 if z[i] >= 8]
# 없앤 자리 바닥: 새 구덩이·턱
e = np.zeros(h.shape, int)
for ax in (0, 1): d = np.abs(np.diff(h, axis=ax)); d0 = np.abs(np.diff(ha, axis=ax)); w = (d >= 3) & (d0 < 3); (e[:-1] if ax == 0 else e[:, :-1])[...] += w
l, k = ND.label(ND.binary_dilation(e > 0, iterations=2)); l = l*(e > 0); z = np.bincount(l.ravel()); print('새 턱(3칸↑)', int(e.sum()), [(int(z[i]), (int(np.argwhere(l == i)[0][1]+O[0]), int(np.argwhere(l == i)[0][0]+O[2]))) for i in np.argsort(-z[1:])[:10]+1] if k else [])
im = np.clip(128+(np.roll(h, 1, 0)-h)*14+(np.roll(h, 1, 1)-h)*14, 40, 230).astype(np.uint8); im = np.stack([im]*3, -1); w = TT['fluid'][V].any(0); im[w] = im[w]//2+np.array([20, 50, 120], np.uint8); q = ch.any(0); im[q] = im[q]//2+np.array([0, 90, 0], np.uint8); im[TT['art'][V].any(0)] = [230, 200, 80]
I = Image.fromarray(im).resize((im.shape[1]*3, im.shape[0]*3), 0); d_ = ImageDraw.Draw(I)
for x in range(2900, 3390, 50): d_.text(((x-O[0])*3, 2), str(x), fill=(255, 255, 0)); d_.line([((x-O[0])*3, 0), ((x-O[0])*3, I.height)], fill=(90, 90, 40))
for z_ in range(4850, 5330, 50): d_.text((2, (z_-O[2])*3), str(z_), fill=(255, 255, 0)); d_.line([(0, (z_-O[2])*3), (I.width, (z_-O[2])*3)], fill=(90, 90, 40))
for p in p1: x, _, z_ = p[2]; d_.ellipse([(x-O[0])*3-18, (z_-O[2])*3-18, (x-O[0])*3+18, (z_-O[2])*3+18], outline=(255, 60, 60), width=3)
I.save('../../Preview/33-0/_검토B_베른위.png')
