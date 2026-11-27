import sys, collections
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\QA\12-1_독립검토')
from rv import *
from scipy import ndimage as ndi
from PIL import Image
COL = {'grass_block': (106, 160, 70), 'podzol': (122, 86, 48), 'gravel': (140, 136, 134), 'sand': (224, 212, 160), 'water': (50, 90, 190), 'stone': (118, 118, 118), 'dirt': (150, 108, 74), 'coarse_dirt': (110, 80, 55), 'basalt': (70, 70, 78), 'blackstone': (40, 36, 44), 'smooth_basalt': (60, 60, 66), 'andesite': (150, 152, 150), 'sandstone': (210, 200, 150), 'tuff': (100, 105, 98), 'lava': (240, 120, 20), 'mud': (60, 56, 62), 'snow_block': (245, 248, 250), 'snow': (245, 248, 250), 'moss_block': (90, 120, 45), 'clay': (160, 166, 178)}
def run_len(m):
    out = []
    for r in m:
        d = np.diff(np.concatenate([[0], r.astype(np.int8), [0]])); s = np.nonzero(d == 1)[0]; e = np.nonzero(d == -1)[0]; out += list(e-s)
    return np.array(out) if out else np.array([0])
def pct(c, t): return ' '.join('%s %.0f%%' % (q, 100*v/t) for q, v in c.most_common(5))
for k in ('M14N', 'M14W'):
    a, b, (x0, x1, z0, z1, y0, y1) = get(k); N = names()
    ha, ta = ground(a); hb, tb = ground(b)
    print('\n==', k, '지면 높이 바뀐 열', int((ha != hb).sum()))
    nonair = ~tab(AIRF)[b]; ht = b.shape[0]-1-np.argmax(nonair[::-1], 0); topb = np.take_along_axis(b, ht[None], 0)[0]
    W = tab(lambda n: n == 'water')[topb]; lab, n = ndi.label(W); sz = ndi.sum(W, lab, range(1, n+1)); sea = np.isin(lab, 1+np.nonzero(sz >= 3000)[0])
    print(' 표면 물 덩어리', n, '바다(3000칸↑)', int(sea.sum()), '수면 Y', collections.Counter((ht[sea]+y0).tolist()).most_common(3))
    d = ndi.distance_transform_edt(~sea); land = ~W
    chcol = (a != b).any(0); zone = ndi.binary_dilation(chcol, iterations=30)
    na, nb = N[ta], N[tb]
    band = lambda nm: np.isin(nm, ['podzol', 'gravel'])
    for nm, m in (('바다 3–12칸 전체', land & (d >= 3) & (d <= 12)), ('바다 3–12칸·바뀐 자리 30칸 안', land & (d >= 3) & (d <= 12) & zone)):
        print(' ', nm, '칸', int(m.sum()), '띠 재질 전 %.2f%% 후 %.2f%%' % (100*band(na)[m].mean(), 100*band(nb)[m].mean()))
    for lo, hi in ((0, 3), (3, 12), (12, 24), (24, 43), (43, 70), (70, 120)):
        m = land & (d > lo) & (d <= hi) & zone
        ca = collections.Counter(na[m]); cb = collections.Counter(nb[m]); t = max(1, m.sum())
        print('  거리 %d–%d 칸 %d | 전 %s | 후 %s' % (lo, hi, m.sum(), pct(ca, t), pct(cb, t)))
    kept = band(nb) & land & (d <= 43) & zone
    lab, n = ndi.label(kept, np.ones((3, 3))); objs = ndi.find_objects(lab); info = []
    for i, sl in enumerate(objs):
        m = lab[sl] == i+1; zz, xx = np.nonzero(m)
        pts = np.column_stack([xx, zz]).astype(float)
        if len(pts) > 1:
            c = pts-pts.mean(0); u, s, vt = np.linalg.svd(c, full_matrices=False); pr = c@vt[0]; L = pr.max()-pr.min()+1
        else: L = 1
        touched = bool((chcol[sl] & ndi.binary_dilation(m, iterations=2)).any())
        info.append((int(m.sum()), round(float(L)), sl[1].start+x0+int(xx.mean()), sl[0].start+z0+int(zz.mean()), collections.Counter(nb[sl][m]).most_common(2), touched))
    info.sort(reverse=True)
    print(' 남은 띠 덩어리(바다 43칸 안)', n, '| 큰 순 20:')
    for i in info[:20]: print('   ', i)
    print('  길이 60↑', [(i[0], i[1], i[2], i[3], i[5]) for i in info if i[1] >= 60], '| 1–11칸 조각', sum(1 for i in info if i[0] < 12), '(그중 바뀐 자리 닿음', sum(1 for i in info if i[0] < 12 and i[5]), ')')
    ng = (nb == 'grass_block') & (na != 'grass_block'); H = hb.astype(float)
    mx = np.zeros(H.shape)
    for dz in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dz or dx: mx = np.maximum(mx, np.abs(H-np.roll(np.roll(H, dz, 0), dx, 1)))
    print(' 새 잔디 칸', int(ng.sum()), '이웃 8칸 최대 높이차 분포', dict(sorted(collections.Counter(mx[ng].astype(int).tolist()).items())))
    Hs = ndi.uniform_filter(H, 5); gz, gx = np.gradient(Hs); sl5 = np.hypot(gz, gx)
    print('  5칸 평균 경사: ≤0.3 %.1f%%  0.3–0.6 %.1f%%  0.6–1.0 %.1f%%  >1.0 %.1f%% (칸 %d)' % (100*(sl5[ng] <= .3).mean(), 100*((sl5[ng] > .3) & (sl5[ng] <= .6)).mean(), 100*((sl5[ng] > .6) & (sl5[ng] <= 1)).mean(), 100*(sl5[ng] > 1).mean(), int((sl5[ng] > 1).sum())))
    steep = ng & (mx >= 3); zz, xx = np.nonzero(steep); st = max(1, len(zz)//8)
    print('  높이차 3↑ 새 잔디', int(steep.sum()), '예', [(int(x+x0), int(hb[z, x]+y0+1), int(z+z0)) for z, x in zip(zz[::st], xx[::st])][:8])
    print('  새 잔디 높이(Y) 분포', dict(sorted(collections.Counter((hb[ng]+y0).tolist()).items())))
    dirt = tab(lambda n: n == 'dirt')[b]; th = np.zeros(H.shape, int); alive = np.ones(H.shape, bool)
    for q in range(1, 8):
        c = np.take_along_axis(dirt, np.maximum(hb-q, 0)[None], 0)[0] & alive; th += c; alive &= c
    b1 = np.take_along_axis(b, np.maximum(hb-1, 0)[None], 0)[0]
    print('  새 잔디 밑 흙 두께 분포', dict(sorted(collections.Counter(th[ng].tolist()).items())), '| 흙 0칸일 때 바로 밑', collections.Counter(N[b1[ng & (th == 0)]]).most_common(4))
    og = (na == 'grass_block') & zone & land; print('  (비교) 원래 잔디 밑 흙 두께', dict(sorted(collections.Counter(th[og].tolist()).items())))
    up = np.take_along_axis(b, np.minimum(hb+1, b.shape[0]-1)[None], 0)[0]
    print('  새 잔디 위 칸', collections.Counter(N[up[ng]]).most_common(6))
    ns = (nb == 'sand') & (na != 'sand')
    print(' 새 모래 칸', int(ns.sum()), '바다 거리 분포', dict(sorted(collections.Counter(np.ceil(d[ns]).astype(int).tolist()).items())), '높이 Y', dict(sorted(collections.Counter((hb[ns]+y0).tolist()).items())))
    print('  새 모래 밑', collections.Counter(N[b1[ns]]).most_common(5), '위', collections.Counter(N[up[ns]]).most_common(5))
    lab, n = ndi.label(ns, np.ones((3, 3))); L = []
    for i, sl in enumerate(ndi.find_objects(lab)):
        m = lab[sl] == i+1; zz, xx = np.nonzero(m); pts = np.column_stack([xx, zz]).astype(float); c = pts-pts.mean(0)
        if len(pts) > 2:
            u, s, vt = np.linalg.svd(c, full_matrices=False); pr = c@vt[0]; ln = pr.max()-pr.min()+1; wd = m.sum()/ln
        else: ln, wd = len(pts), 1
        L.append((round(float(ln)), int(m.sum()), round(float(wd), 1), sl[1].start+x0+int(xx.mean()), sl[0].start+z0+int(zz.mean())))
    L.sort(reverse=True); print('  새 모래 조각', n, '(길이, 칸, 평균폭, x, z) 큰 순', L[:10], '| 12칸 미만', sum(1 for q in L if q[1] < 12))
    shore = land & (d <= 1.5) & zone; print('  물가 첫 줄 재질 전', collections.Counter(na[shore]).most_common(5), '후', collections.Counter(nb[shore]).most_common(5))
    for nm, m in (('남은 띠 덩어리', kept), ('모래', nb == 'sand'), ('새 잔디', ng)):
        e1 = (m[1:] != m[:-1]) & (chcol[1:] | chcol[:-1]); e2 = ((m[:, 1:] != m[:, :-1]) & (chcol[:, 1:] | chcol[:, :-1])).T
        r1, r2 = run_len(e1), run_len(e2)
        print('  곧은 경계', nm, '동서 최장', int(r1.max()), '16↑', int((r1 >= 16).sum()), '| 남북 최장', int(r2.max()), '16↑', int((r2 >= 16).sum()))
    for nm in ('grass_block', 'sand', 'gravel', 'podzol'):
        m = (nb == nm); lab, n = ndi.label(m); sz = ndi.sum(m, lab, range(1, n+1)); small = np.isin(lab, 1+np.nonzero(sz <= 3)[0]) & zone
        ma = (na == nm); la, n2 = ndi.label(ma); sa = ndi.sum(ma, la, range(1, n2+1)); smalla = np.isin(la, 1+np.nonzero(sa <= 3)[0]) & zone
        print('  1–3칸 조각 칸 수', nm, '전', int(smalla.sum()), '후', int(small.sum()))
    def img(nm):
        im = np.zeros(nm.shape+(3,), np.uint8)+np.array((200, 0, 200), np.uint8)
        for q, c in COL.items(): im[nm == q] = c
        return im
    nat = np.where(W, 'water', na); nbt = np.where(W, 'water', nb)
    A, B = img(nat), img(nbt); sh = np.clip(1+0.06*(hb-np.roll(hb, 1, 0)), .75, 1.25)[..., None]
    A = np.clip(A*sh, 0, 255).astype(np.uint8); B = np.clip(B*sh, 0, 255).astype(np.uint8)
    if k == 'M14N':
        for i, xs in enumerate(range(0, A.shape[1], 450)):
            w = min(450, A.shape[1]-xs)
            Image.fromarray(np.concatenate([A[:, xs:xs+450], np.full((6, w, 3), 255, np.uint8), B[:, xs:xs+450]], 0)).resize((w*2, (2*A.shape[0]+6)*2), Image.NEAREST).save(OUT/f'M14N_위_{i}_x{x0+xs}.png')
    else:
        for i, zs in enumerate(range(0, A.shape[0], 380)):
            h = min(380, A.shape[0]-zs)
            Image.fromarray(np.concatenate([A[zs:zs+380], np.full((h, 6, 3), 255, np.uint8), B[zs:zs+380]], 1)).resize(((2*A.shape[1]+6)*2, h*2), Image.NEAREST).save(OUT/f'M14W_위_{i}_z{z0+zs}.png')
