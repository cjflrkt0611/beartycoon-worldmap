import sys, collections
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\QA\12-1_독립검토')
from rv import *
from scipy import ndimage as ndi
def longruns(e, lim, x0, z0, vertical):
    out = []
    for i, r in enumerate(e):
        d = np.diff(np.concatenate([[0], r.astype(np.int8), [0]])); s = np.nonzero(d == 1)[0]; l = np.nonzero(d == -1)[0]-s
        for si, li in zip(s, l):
            if li >= lim: out.append((int(li), (i+x0, int(si+z0)) if vertical else (int(si+x0), i+z0)))
    return sorted(out)[::-1]
for k in ('M17', 'M14N', 'M14W', 'M12'):
    a, b, (x0, x1, z0, z1, y0, y1) = get(k); N = names(); ha, ta = ground(a); hb, tb = ground(b); na, nb = N[ta], N[tb]; chg = (a != b).any(0)
    nonair = ~tab(AIRF)[b]; ht = b.shape[0]-1-np.argmax(nonair[::-1], 0); W = tab(lambda n: n == 'water')[np.take_along_axis(b, ht[None], 0)[0]]
    nbw = np.where(W, 'water', nb); naw = np.where(W, 'water', na)
    for tag, t in (('전', naw), ('후', nbw)):
        # 눈에 보이는 재질 경계(물 제외: 땅 재질끼리)
        land = t != 'water'
        e1 = (t[1:] != t[:-1]) & land[1:] & land[:-1] & (chg[1:] | chg[:-1]); e2 = ((t[:, 1:] != t[:, :-1]) & land[:, 1:] & land[:, :-1] & (chg[:, 1:] | chg[:, :-1])).T
        r1 = longruns(e1, 16, x0, z0, False); r2 = longruns(e2, 16, x0, z0, True)
        print(k, tag, '땅 재질 경계 곧은 16칸↑: 동서', len(r1), r1[:6], '| 남북', len(r2), r2[:6])
    if k == 'M17':
        ng = (nb == 'grass_block') & (na != 'grass_block'); H = hb.astype(float); mx = np.zeros(H.shape)
        for ax in (0, 1):
            for sh in (1, -1): mx = np.maximum(mx, H-np.roll(H, sh, ax))
        print('  M17 새 잔디에서 낮은 이웃과 높이차', dict(sorted(collections.Counter(mx[ng].astype(int).tolist()).items())), '(2↑이면 옆면에 사암이 드러남)')
        ex = np.argwhere(ng & (mx >= 2)); print('   예', [(int(x+x0), int(hb[z, x]+y0+1), int(z+z0)) for z, x in ex[::max(1, len(ex)//6)]][:6])
    if k == 'M12':
        ng = (nb == 'grass_block') & (na != 'grass_block'); H = hb.astype(float); mx = np.zeros(H.shape)
        for ax in (0, 1):
            for sh in (1, -1): mx = np.maximum(mx, H-np.roll(H, sh, ax))
        print('  M12 새 잔디(밑이 돌) 낮은 이웃과 높이차', dict(sorted(collections.Counter(mx[ng].astype(int).tolist()).items())))
