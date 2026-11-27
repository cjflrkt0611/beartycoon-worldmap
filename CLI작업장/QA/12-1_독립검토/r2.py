"""12-1 보정 1차 뒤 재검토(읽기만). 1차 검토 결과(cells.npy, 캐시의 전 상태)를 다시 쓰고 후 상태만 새로 읽는다."""
import sys, collections, struct
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\QA\12-1_독립검토')
from rv import *
import render
from scipy import ndimage as ndi
from PIL import Image
C1 = cells(); N = None
# ---------- A. 전체 비교
allc = []; res = {}; tag = collections.Counter()
for fn in sorted(p.name for p in POST.glob('r.*.mca')):
    a = (PRE/fn).read_bytes(); b = (POST/fn).read_bytes(); same = a == b; na = nb = chg = 0
    for i in range(1024):
        pa = io.payload(a, i); pb = pa if same else io.payload(b, i); na += pa is not None; nb += pb is not None
        if same or pa == pb: continue
        ra = io.parse(pa)[1]; rb = io.parse(pb)[1]; cx = io.gint(rb, 'xPos'); cz = io.gint(rb, 'zPos'); chg += 1
        va = io.chunk_volume(ra); vb = io.chunk_volume(rb); d = np.argwhere(va != vb)
        if len(d): allc.append(np.column_stack([d[:, 2]+cx*16, d[:, 0]-64, d[:, 1]+cz*16, va[va != vb], vb[va != vb]]))
        for k in set(ra) | set(rb):
            if k in ('sections', 'Heightmaps', 'isLightOn'): continue
            if ra.get(k) != rb.get(k): tag['다른 태그 '+k] += 1
        tag['isLightOn=%d' % io.gint(rb, 'isLightOn')] += 1; tag['높이지도 '+','.join(sorted(rb['Heightmaps'][1]))] += 1
        w = np.frombuffer(rb['Heightmaps'][1]['WORLD_SURFACE'][1], '>u8').astype(np.uint64); idx = np.arange(256)
        h = ((w[idx//7] >> ((idx % 7)*9).astype(np.uint64)) & np.uint64(511)).astype(int).reshape(16, 16)
        nonair = ~tab(AIRF)[vb]; real = np.where(nonair.any(0), 384-np.argmax(nonair[::-1], 0), 0)
        if (real != h).any(): tag['WORLD_SURFACE 불일치 청크'] += 1
        for s in rb['sections'][1][1]:
            for k in ('SkyLight', 'BlockLight'):
                if k in s: tag['남은 '+k] += 1
            sa = [q for q in ra['sections'][1][1] if q['Y'] == s['Y']]
            if sa and sa[0].get('biomes') != s.get('biomes'): tag['바이옴 다른 섹션'] += 1
    res[fn] = (na, nb, chg)
C2 = np.concatenate(allc); np.save(OUT/'cells2.npy', C2); N = names()
print('A. 리전', len(res), '청크 1024 아닌 리전', [k for k, v in res.items() if v[0] != 1024 or v[1] != 1024], '바뀐 리전', sum(1 for v in res.values() if v[2]), '바뀐 청크', sum(v[2] for v in res.values()), '바뀐 칸', len(C2))
print('   태그', dict(tag))
it2 = item_of(C2); it1 = item_of(C1)
ORIG = {'M14': [(250, 1600, 80, 570), (70, 330, 600, 1720)], 'M12': [(1290, 2200, 3980, 4000)], 'M17': [(3863, 3927, 1890, 2096)], 'M2': [(3600, 3801, 3000, 3151)], 'M9': [(3700, 3770, 355, 430)], 'M15': [(1152, 1221, 1082, 1110)], 'M16': [(2690, 3171, 2000, 2311)]}
for k in ITEM:
    c = C2[it2 == k]; inb = np.zeros(len(c), bool)
    for (bx0, bx1, bz0, bz1) in ORIG[k]: inb |= (c[:, 0] >= bx0) & (c[:, 0] < bx1) & (c[:, 2] >= bz0) & (c[:, 2] < bz1)
    print('  ', k, '칸', len(c), 'x', c[:, 0].min(), c[:, 0].max(), 'z', c[:, 2].min(), c[:, 2].max(), 'y', c[:, 1].min(), c[:, 1].max(), '| 대상 상자 밖', int((~inb).sum()))
# ---------- 5. M2·M9·M15·M16 그대로인지
K = np.array(io.REG.keys)
def key(c): return set(zip(c[:, 0].tolist(), c[:, 1].tolist(), c[:, 2].tolist(), K[c[:, 3]].tolist(), K[c[:, 4]].tolist()))
for k in ('M2', 'M9', 'M15', 'M16'):
    s1 = key(C1[it1 == k]); s2 = key(C2[it2 == k]); print('5.', k, '1차', len(s1), '지금', len(s2), '같음' if s1 == s2 else '다름 %d' % len(s1 ^ s2))
# ---------- 1. 공통 안전(전체 칸)
ARTP = ('planks', 'bricks', 'stairs', 'slab', '_wall', 'glass', 'door', 'lantern', 'torch', 'wool', 'concrete', 'dirt_path', 'farmland', 'fence', 'iron_bars', 'hay_block', 'campfire', 'polished', 'cut_', 'chiseled', 'chest', 'barrel')
ART = lambda n: any(p in n for p in ARTP)
pn, qn = N[C2[:, 3]], N[C2[:, 4]]
print('1. 전·후에 물', int(((pn == 'water') | (qn == 'water')).sum()), '용암(전)', int((pn == 'lava').sum()), '그중 M15 밖', int(((pn == 'lava') & (it2 != 'M15')).sum()), '용암(후)', int((qn == 'lava').sum()), '나무 칸', int(sum(TREE(x) or TREE(y) for x, y in zip(pn, qn))), '인공 칸', int(sum(ART(x) or ART(y) for x, y in zip(pn, qn))), '자작', int(sum('birch' in y for y in qn)))
BX = boxes(); inb = np.zeros(len(C2), bool)
for bx in BX:
    lx, hx = min(bx[0], bx[3]), max(bx[0], bx[3]); lz, hz = min(bx[2], bx[5]), max(bx[2], bx[5])
    inb |= (C2[:, 0] >= lx-8) & (C2[:, 0] <= hx+8) & (C2[:, 2] >= lz-8) & (C2[:, 2] <= hz+8)
print('   건물 상자(+8) 안 변경', int(inb.sum()))
for k in ('M14', 'M12', 'M17'):
    c = C2[it2 == k]; t = collections.Counter(zip(N[c[:, 3]], N[c[:, 4]])); print('  ', k, '블록 바뀜', [(a_, b_, v) for (a_, b_), v in t.most_common(40)])
# ---------- 상자 읽기(전은 캐시, 후는 새로)
def get2(k):
    x0, x1, z0, z1, y0, y1 = BOX[k]; a = np.load(SCR/f'cache_{k}.npz')['a'].astype(np.int32)
    f = SCR/f'cache2_{k}.npz'
    if f.exists(): b = np.load(f)['b'].astype(np.int32)
    else:
        b = load_box(POST, x0, x1, z0, z1); A = load_box(PRE, x0, x1, z0, z1)
        assert (A[:y0+64] == b[:y0+64]).all() and (A[y1+64:] == b[y1+64:]).all() and (A[y0+64:y1+64] == a).all()
        b = b[y0+64:y1+64]; np.savez_compressed(f, b=b.astype(np.int16))
    return a, b, BOX[k]
def runs(r):
    d = np.diff(np.concatenate([[0], np.asarray(r).astype(np.int8), [0]])); s = np.nonzero(d == 1)[0]; e = np.nonzero(d == -1)[0]; return s, e-s
def longruns(e, lim, x0, z0, vertical):
    out = []
    for i, r in enumerate(e):
        s, l = runs(r)
        for si, li in zip(s, l):
            if li >= lim: out.append((int(li), (i+x0, int(si+z0)) if vertical else (int(si+x0), i+z0)))
    return sorted(out)[::-1]
def below(V):
    w = np.empty_like(V); w[1:] = V[:-1]; w[0] = V[0]; return w
def above(V):
    w = np.empty_like(V); w[:-1] = V[1:]; w[-1] = V[-1]; return w
def common(k, a, b, x0, y0, z0):
    N = names(); tP = tab(PLANT); tAir = tab(AIRF); tF = tab(FLUID); tT = tab(TREE); tA = tab(ART); ch = a != b; col = ch.any(0)
    fall = tab(lambda n: n in ('gravel', 'sand', 'red_sand'))
    fa = fall[a] & (tAir[below(a)] | tF[below(a)] | tP[below(a)]); fb = fall[b] & (tAir[below(b)] | tF[below(b)] | tP[below(b)])
    newp = tP[b] & ch
    bl = below(b)[newp]; ab = above(b)[newp]
    print(' ', k, '공통: 인공 열 중 바뀐 열', int((tA[a].any(0) & col).sum()), '나무 열 중 바뀐 열', int((tT[a].any(0) & col).sum()), '새 밑 빈 모래·자갈', int((fb & ~fa).sum()), '| 새로 놓인 덮개 칸', int(newp.sum()))
    print('     새 덮개 종류', collections.Counter(N[b[newp]]).most_common(12))
    print('     새 덮개 밑', collections.Counter(N[bl]).most_common(6), '위', collections.Counter(N[ab]).most_common(6), '| 덮개가 있던 자리(전)', collections.Counter(N[a[newp]]).most_common(4))
    allp = tP[b] & (ch | below(ch.astype(np.int8)).astype(bool)); allp[0] = False
    bad = allp & ~np.isin(N[below(b)], ['grass_block', 'dirt', 'podzol', 'coarse_dirt', 'mud', 'moss_block', 'large_fern', 'tall_grass', 'tall_dry_grass']) & (N[b] != 'snow')
    print('     바뀐 자리 덮개 중 밑이 흙류 아님', int(bad.sum()), collections.Counter(zip(N[b[bad]], N[below(b)[bad]])).most_common(6), [(int(x+x0), int(y+y0), int(z+z0)) for y, z, x in np.argwhere(bad)[:5]])
    # 유체 옆 새 공기
    cnt = 0
    for ax, sh in ((0, 1), (1, 1), (1, -1), (2, 1), (2, -1)):
        m = tF[b] & tAir[np.roll(b, sh, ax)] & ~(tF[a] & tAir[np.roll(a, sh, ax)]);
        if ax == 0: m[0] = False
        elif ax == 1: m[:, 0 if sh == 1 else -1] = False
        else: m[:, :, 0 if sh == 1 else -1] = False
        cnt += int(m.sum())
    print('     유체 옆·아래 새 공기', cnt, '물 칸 수 전/후', int((N[a] == 'water').sum()) if a.size < 6e6 else '-', int((N[b] == 'water').sum()) if a.size < 6e6 else '-')
def tops(V):
    N = names(); h, t = ground(V); nonair = ~tab(AIRF)[V]; ht = V.shape[0]-1-np.argmax(nonair[::-1], 0); W = tab(lambda n: n == 'water')[np.take_along_axis(V, ht[None], 0)[0]]
    return h, np.where(W, 'water', N[t]), W
def small_pieces(t, zone, mats, x0, z0, h, y0):
    out = {}
    for nm in mats:
        m = t == nm; lab, n = ndi.label(m); sz = ndi.sum(m, lab, range(1, n+1)); small = np.isin(lab, 1+np.nonzero(sz < 12)[0]) & zone
        l2, n2 = ndi.label(small); out[nm] = (n2, [(int(c[1]+x0), int(h[int(c[0]), int(c[1])]+y0+1), int(c[0]+z0), int(s)) for c, s in zip(ndi.center_of_mass(small, l2, range(1, n2+1)), ndi.sum(small, l2, range(1, n2+1)))][:8])
    return out
def cover_stats(b, hb, ng, x0, z0):
    up = np.take_along_axis(b, np.minimum(hb+1, b.shape[0]-1)[None], 0)[0]; pl = tab(PLANT)[up] & ng
    zz, xx = np.nonzero(pl); gz, gx = np.nonzero(ng)
    # 격자: (x mod 4, z mod 4) 칸별 덮개율
    r = np.zeros((4, 4)); c = np.zeros((4, 4)); np.add.at(r, (zz % 4, xx % 4), 1); np.add.at(c, (gz % 4, gx % 4), 1); q = r/np.maximum(c, 1)
    # 덩어리짐: 16×16 창 덮개율의 표준편차 / 이항 분포라면 기대되는 값
    d = ndi.uniform_filter(pl.astype(float), 16); g = ndi.uniform_filter(ng.astype(float), 16); sel = g > 0.8; rate = d[sel]/g[sel]; p = pl.sum()/ng.sum()
    # 가장 가까운 덮개까지 거리 분포(같은 간격이면 한 값에 몰림)
    dist = ndi.distance_transform_edt(~pl);
    nn = []
    for z, x in zip(zz[::7], xx[::7]):
        w = pl[max(0, z-6):z+7, max(0, x-6):x+7].copy(); cz, cx_ = min(z, 6), min(x, 6); w[cz, cx_] = False; q2 = np.argwhere(w)
        if len(q2): nn.append(round(float(np.hypot(q2[:, 0]-cz, q2[:, 1]-cx_).min()), 1))
    cn = collections.Counter(nn); tot = sum(cn.values())
    # 줄·열 직선: 한 줄에 덮개가 16칸 이상 이어진 곳
    lr = max([int(runs(r_)[1].max()) if runs(r_)[1].size else 0 for r_ in pl]+[0]); lc = max([int(runs(r_)[1].max()) if runs(r_)[1].size else 0 for r_ in pl.T]+[0])
    return dict(덮개율='%.2f%%' % (100*p), 칸=int(ng.sum()), 격자4x4_최소최대='%.1f%%–%.1f%%' % (100*q.min(), 100*q.max()), 창16_표준편차='%.3f (무작위면 %.3f)' % (rate.std(), np.sqrt(p*(1-p)/256)), 창16_덮개율_10·50·90분위='%.0f%% %.0f%% %.0f%%' % tuple(100*np.percentile(rate, [10, 50, 90])), 가까운이웃거리={k_: '%.0f%%' % (100*v/tot) for k_, v in sorted(cn.items())[:6]}, 한줄로_이어진_최장=(lr, lc), 종류=collections.Counter(names()[up[pl]]).most_common(8))
which = sys.argv[1:] or ['M14N', 'M14W', 'M12', 'M17']
for k in which:
    a, b, (x0, x1, z0, z1, y0, y1) = get2(k); N = names()
    print('\n==', k, '바뀐 칸', int((a != b).sum())); common(k, a, b, x0, y0, z0)
    ha, na, Wa = tops(a); hb, nb, Wb = tops(b); chg = (a != b).any(0)
    print('  높이 바뀐 열', int((ha != hb).sum()), '표면 물 바뀐 열', int((Wa != Wb).sum()))
    b1 = np.take_along_axis(b, np.maximum(hb-1, 0)[None], 0)[0]; b2 = np.take_along_axis(b, np.maximum(hb-2, 0)[None], 0)[0]
    ng = (nb == 'grass_block') & (na != 'grass_block')
    print('  새 잔디', int(ng.sum()), '바로 밑', collections.Counter(N[b1[ng]]).most_common(4), '둘째 밑', collections.Counter(N[b2[ng]]).most_common(4))
    land = nb != 'water'
    e1 = (nb[1:] != nb[:-1]) & land[1:] & land[:-1] & (chg[1:] | chg[:-1]); e2 = ((nb[:, 1:] != nb[:, :-1]) & land[:, 1:] & land[:, :-1] & (chg[:, 1:] | chg[:, :-1])).T
    print('  땅 재질 경계 곧은 16칸↑(바뀐 자리): 동서', longruns(e1, 16, x0, z0, False)[:8], '| 남북', longruns(e2, 16, x0, z0, True)[:8])
    S = nb == 'sand'; G = nb == 'grass_block'
    s1 = ((S[1:] & G[:-1]) | (G[1:] & S[:-1])); s2 = ((S[:, 1:] & G[:, :-1]) | (G[:, 1:] & S[:, :-1])).T
    print('  모래|잔디 경계 곧은 16칸↑(전 구역): 동서', longruns(s1, 16, x0, z0, False)[:8], '| 남북', longruns(s2, 16, x0, z0, True)[:8], '| 13–15칸', len(longruns(s1, 13, x0, z0, False))+len(longruns(s2, 13, x0, z0, True)))
    if k.startswith('M14'):
        zone = ndi.binary_dilation(chg, iterations=30)
        lab, n = ndi.label(Wb); sz = ndi.sum(Wb, lab, range(1, n+1)); sea = np.isin(lab, 1+np.nonzero(sz >= 3000)[0]); d = ndi.distance_transform_edt(~sea)
        band = np.isin(nb, ['podzol', 'gravel']); banda = np.isin(na, ['podzol', 'gravel']); m = land & (d >= 3) & (d <= 12)
        print('  띠 비율(바다 3–12칸) 전 %.2f%% 후 %.2f%%' % (100*banda[m].mean(), 100*band[m].mean()))
        kept = band & land & (d <= 46) & zone; lab, n = ndi.label(kept, np.ones((3, 3))); info = []
        for i, sl in enumerate(ndi.find_objects(lab)):
            mm = lab[sl] == i+1; zz, xx = np.nonzero(mm); pts = np.column_stack([xx, zz]).astype(float); c = pts-pts.mean(0)
            L = 1 if len(pts) < 2 else float(np.ptp(c@np.linalg.svd(c, full_matrices=False)[2][0]))+1
            info.append((int(mm.sum()), round(L), sl[1].start+x0+int(xx.mean()), sl[0].start+z0+int(zz.mean())))
        print('  남은 띠 덩어리(칸, 길이, x, z)', sorted(info)[::-1])
        print('  12칸 미만 조각(4방 연결, 원래 재질 포함)', small_pieces(nb, zone, ('grass_block', 'podzol', 'gravel', 'sand'), x0, z0, hb, y0))
        print('  새 잔디 덮개', cover_stats(b, hb, ng, x0, z0))
        upa = np.take_along_axis(b, np.minimum(hb+1, b.shape[0]-1)[None], 0)[0]; og = (na == 'grass_block') & ndi.binary_dilation(chg, iterations=40)
        print('  (비교) 둘레 원래 잔디 덮개 %.2f%%' % (100*tab(PLANT)[upa][og].mean()), '| 물가 8칸 안 새 잔디 덮개 %.2f%%, 안쪽 %.2f%%' % (100*tab(PLANT)[upa][ng & (d <= 8)].mean(), 100*tab(PLANT)[upa][ng & (d > 8)].mean()))
        # 안쪽 경계에서 끊김: 새 잔디 가운데 원래 잔디에서 6칸 안 / 원래 잔디 가운데 새 잔디에서 6칸 안
        ogm = (na == 'grass_block'); nd = ndi.distance_transform_edt(~ogm); od = ndi.distance_transform_edt(~ng)
        print('  경계 양쪽 6칸 덮개: 새 잔디 쪽 %.1f%% | 원래 잔디 쪽 %.1f%%' % (100*tab(PLANT)[upa][ng & (nd <= 6)].mean(), 100*tab(PLANT)[upa][ogm & (od <= 6)].mean()))
        ns = S & (na != 'sand'); lab, n = ndi.label(ns, np.ones((3, 3))); L = []
        for i, sl in enumerate(ndi.find_objects(lab)):
            mm = lab[sl] == i+1; zz, xx = np.nonzero(mm); pts = np.column_stack([xx, zz]).astype(float); c = pts-pts.mean(0)
            L.append((round(1 if len(pts) < 3 else float(np.ptp(c@np.linalg.svd(c, full_matrices=False)[2][0]))+1), int(mm.sum())))
        print('  새 모래', int(ns.sum()), '조각', n, '길이 큰 순', sorted(L)[::-1][:6], '12칸 미만', sum(1 for q in L if q[1] < 12), '| 새 모래 밑', collections.Counter(N[b1[ns]]).most_common(3))
        H = hb.astype(float); mx = np.zeros(H.shape)
        for ax in (0, 1):
            for sh in (1, -1): mx = np.maximum(mx, np.abs(H-np.roll(H, sh, ax)))
        print('  새 잔디 이웃 높이차', dict(sorted(collections.Counter(mx[ng].astype(int).tolist()).items())), '| 새로 깐 회백토·자갈 칸', int((band & ~banda).sum()), collections.Counter(nb[band & ~banda]).most_common(2))
    if k == 'M12':
        zone = ndi.binary_dilation(chg, iterations=2)
        print('  12칸 미만 조각', small_pieces(nb, zone, ('mud', 'grass_block'), x0, z0, hb, y0))
        newm = (nb == 'mud') & (na != 'mud'); print('  새 진흙', int(newm.sum()), 'Y 분포', dict(sorted(collections.Counter((hb[newm]+y0).tolist()).items())), 'Y70↑', int((newm & (hb+y0 >= 70)).sum()))
        cnt = {z+z0: int((nb[z] != nb[z+1]).sum()) for z in range(3980-z0, 4004-z0)}; oth = [v for z, v in cnt.items() if z not in (3991, 3992) and abs(z-3992) <= 8]
        print('  z3991|3992 재질 바뀜', cnt[3991], 'z3992|3993', cnt[3992], '앞뒤 평균 %.1f → %.2f배 / %.2f배' % (np.mean(oth), cnt[3991]/np.mean(oth), cnt[3992]/np.mean(oth)))
        mud = nb == 'mud'; gr = nb == 'grass_block'; best = 0; bn = 0
        for z in range(3978-z0, 4004-z0):
            s, l = runs((mud[z] & gr[z+1]) | (gr[z] & mud[z+1])); best = max(best, int(l.max()) if len(l) else 0)
        for x in range(mud.shape[1]-1):
            s, l = runs(((mud[:, x] & gr[:, x+1]) | (gr[:, x] & mud[:, x+1]))[3975-z0:4005-z0]); bn = max(bn, int(l.max()) if len(l) else 0)
        print('  진흙|잔디 곧은 경계 최장 동서', best, '남북', bn)
    if k == 'M17':
        w1 = (S & ~Wb)[1890-z0:2096-z0, 3863-x0:3927-x0].sum(1)
        def longest(w, tol):
            best = (0, 0)
            for i in range(len(w)):
                lo = hi = w[i]; j = i
                while j+1 < len(w) and max(hi, w[j+1])-min(lo, w[j+1]) <= tol:
                    j += 1; lo = min(lo, w[j]); hi = max(hi, w[j])
                if j-i+1 > best[0]: best = (j-i+1, i+1890)
            return best
        print('  같은 폭 최장(최대−최소≤4)', longest(w1, 4), '모래 0칸 줄', int((w1 == 0).sum()), '10줄마다 폭', [int(v) for v in w1[::10]])
        print('  12칸 미만 조각', small_pieces(nb, ndi.binary_dilation(chg, iterations=1), ('sand', 'grass_block', 'gravel'), x0, z0, hb, y0))
        print('  새 잔디 덮개', cover_stats(b, hb, ng, x0, z0))
        up = np.take_along_axis(b, np.minimum(hb+1, b.shape[0]-1)[None], 0)[0]; print('  (비교) 원래 잔디 덮개 %.2f%%' % (100*tab(PLANT)[up][na == 'grass_block'].mean()), '| 모래 위 덮개', collections.Counter(N[up[S]]).most_common(4))
    # 그림 한 장
    V1 = {'M14N': ((862, 206), (836, 186)), 'M14W': ((152, 1305), (140, 1255)), 'M12': ((2069, 3996), (2069, 3984)), 'M17': ((3902, 1992), (3890, 1930))}[k]
    wl = tab(lambda n: AIRF(n) or PLANT(n)); (ex, ez), (lx, lz) = V1
    gy = lambda x, z: max(int(np.nonzero(~wl[v[:, z-z0, x-x0]])[0].max()) for v in (a, b))+y0+1
    ey = gy(ex, ez)+1.7; ly = gy(lx, lz)+0.5
    ia = render.eye_img(a, (x0, y0, z0), (ex+.5, ey, ez+.5), (lx+.5, ly, lz+.5), maxd=110); ib = render.eye_img(b, (x0, y0, z0), (ex+.5, ey, ez+.5), (lx+.5, ly, lz+.5), maxd=110)
    render.label(ia, 'pre  eye %d,%.0f,%d -> %d,%d' % (ex, ey, ez, lx, lz)); render.label(ib, 'post (fix 1)')
    o = Image.new('RGB', (ia.width*2+6, ia.height), (255, 255, 255)); o.paste(ia, (0, 0)); o.paste(ib, (ia.width+6, 0)); o.save(OUT/f'재검토_{k}_눈높이.png')
    if k.startswith('M14'):
        # 덮개 분포 위에서: 새 잔디 흰색 바탕에 덮개 검은 점(일부 구간)
        up = np.take_along_axis(b, np.minimum(hb+1, b.shape[0]-1)[None], 0)[0]; pl = tab(PLANT)[up]
        im = np.zeros(nb.shape+(3,), np.uint8)+np.array((60, 60, 60), np.uint8); im[nb == 'water'] = (50, 90, 190); im[nb == 'grass_block'] = (150, 200, 120); im[ng] = (215, 240, 190); im[nb == 'sand'] = (230, 215, 150); im[np.isin(nb, ['podzol'])] = (122, 86, 48); im[nb == 'gravel'] = (140, 136, 134); im[pl] = (20, 60, 20)
        cr = im[80:330, 520:900] if k == 'M14N' else im[640:1000, :260]
        Image.fromarray(cr).resize((cr.shape[1]*3, cr.shape[0]*3), Image.NEAREST).save(OUT/f'재검토_{k}_덮개분포_위.png')
