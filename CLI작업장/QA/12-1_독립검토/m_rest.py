import sys, collections
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\QA\12-1_독립검토')
from rv import *
from scipy import ndimage as ndi
which = sys.argv[1:] or ['M2', 'M9', 'M12', 'M15', 'M16', 'M17']
def runs(r):
    d = np.diff(np.concatenate([[0], np.asarray(r).astype(np.int8), [0]])); s = np.nonzero(d == 1)[0]; e = np.nonzero(d == -1)[0]; return s, e-s
def maxdiff4(H):
    m = np.zeros(H.shape)
    for ax in (0, 1):
        for sh in (1, -1):
            d = np.abs(H-np.roll(H, sh, ax))
            if ax == 0: d[0 if sh == 1 else -1] = 0
            else: d[:, 0 if sh == 1 else -1] = 0
            m = np.maximum(m, d)
    return m
if 'M2' in which:
    a, b, (x0, x1, z0, z1, y0, y1) = get('M2'); N = names()
    ha, ta = ground(a); hb, tb = ground(b); ha = ha.astype(float); hb = hb.astype(float)
    bx = (slice(3000-z0, 3151-z0), slice(3600-x0, 3801-x0))
    dh = (hb-ha)
    print('== M2 높이 변화 분포', dict(sorted(collections.Counter(dh[dh != 0].astype(int).tolist()).items())), '올린 열', int((dh > 0).sum()))
    for nm, H in (('전', ha), ('후', hb)):
        md = maxdiff4(H)
        res = []
        for fname, fld in (('64칸 창 평균 경사≤0.3', np.hypot(*np.gradient(ndi.uniform_filter(ha, 64, mode='nearest'))) <= 0.3),
                           ('17칸 창 평균 경사≤0.3', np.hypot(*np.gradient(ndi.uniform_filter(ha, 17, mode='nearest'))) <= 0.3),
                           ('9칸 창 평균 경사≤0.3', np.hypot(*np.gradient(ndi.uniform_filter(ha, 9, mode='nearest'))) <= 0.3),
                           ('상자 전체', np.ones(ha.shape, bool))):
            f = fld[bx]; m = md[bx]
            res.append('%s: 들판 %d칸, 딱 2칸 턱 %.2f%%, 2칸↑ %.2f%%, 3칸↑ %d칸' % (fname, f.sum(), 100*(m[f] == 2).mean() if f.any() else 0, 100*(m[f] >= 2).mean() if f.any() else 0, int((m[f] >= 3).sum())))
        print(' ', nm); [print('    ', r) for r in res]
    # 새 등고선 띠: 1칸 단 선의 길이, 단 사이 폭
    for nm, H in (('전', ha), ('후', hb)):
        fld = (np.hypot(*np.gradient(ndi.uniform_filter(ha, 64, mode='nearest'))) <= 0.3)[bx]; h = H[bx]
        wid = collections.Counter()
        for row in list(h)+list(h.T):
            ch = np.nonzero(np.diff(row) != 0)[0]
            for w in np.diff(ch): wid[min(int(w), 8)] += 1
        t = sum(wid.values()); print('  단 사이 평평한 폭(줄 방향) 분포', nm, {k: '%.1f%%' % (100*v/t) for k, v in sorted(wid.items())})
        edge = maxdiff4(h) >= 1; print('   단 모서리 칸 비율(상자)', '%.1f%%' % (100*edge.mean()))
    # 상자 경계에서 끊김
    for nm, pa, pb in (('x=3800|3801', (slice(3000-z0, 3151-z0), 3800-x0), (slice(3000-z0, 3151-z0), 3801-x0)), ('z=2999|3000', (2999-z0, slice(3600-x0, 3801-x0)), (3000-z0, slice(3600-x0, 3801-x0))), ('z=3150|3151', (3150-z0, slice(3600-x0, 3801-x0)), (3151-z0, slice(3600-x0, 3801-x0))), ('x=3599|3600', (slice(3000-z0, 3151-z0), 3599-x0), (slice(3000-z0, 3151-z0), 3600-x0))):
        da = np.abs(ha[pa]-ha[pb]); db = np.abs(hb[pa]-hb[pb])
        print('  상자 가장자리', nm, '높이차 2↑ 쌍 전', int((da >= 2).sum()), '후', int((db >= 2).sum()), '| 가장자리 줄에서 바뀐 열', int(((ha != hb)[pa]).sum()), int(((ha != hb)[pb]).sum()))
    chg = (ha != hb)
    print('  바뀐 열의 지표 재질 전', collections.Counter(N[ta[chg]]).most_common(6), '후', collections.Counter(N[tb[chg]]).most_common(6))
    # 깎은 열 풀 밑 흙 두께
    dirt = tab(lambda n: n == 'dirt')[b]; hi = hb.astype(int); th = np.zeros(hi.shape, int); alive = np.ones(hi.shape, bool)
    for q in range(1, 8):
        c = np.take_along_axis(dirt, np.maximum(hi-q, 0)[None], 0)[0] & alive; th += c; alive &= c
    print('  깎은 열 풀 밑 흙 두께', dict(sorted(collections.Counter(th[chg & (N[tb] == 'grass_block')].tolist()).items())))
    # 덮개 수 전후
    tp = tab(PLANT); print('  상자 안 덮개 칸 전', int(tp[a][:, bx[0], bx[1]].sum()), '후', int(tp[b][:, bx[0], bx[1]].sum()))
    # 2칸 턱 남은 곳(들판) 긴 줄
    fld = (np.hypot(*np.gradient(ndi.uniform_filter(ha, 64, mode='nearest'))) <= 0.3)
    m2 = (maxdiff4(hb) >= 2) & fld; m2[:3000-z0] = 0; m2[3151-z0:] = 0; m2[:, :3600-x0] = 0; m2[:, 3801-x0:] = 0
    lab, n = ndi.label(m2, np.ones((3, 3))); sz = ndi.sum(m2, lab, range(1, n+1)); o = np.argsort(sz)[::-1][:6]
    print('  남은 2칸↑ 턱 덩어리(들판) 수', n, '큰 순', [(int(sz[i]), int(ndi.center_of_mass(m2, lab, i+1)[1]+x0), int(ndi.center_of_mass(m2, lab, i+1)[0]+z0)) for i in o])
    ma = (maxdiff4(ha) >= 2) & fld; ma[:3000-z0] = 0; ma[3151-z0:] = 0; ma[:, :3600-x0] = 0; ma[:, 3801-x0:] = 0
    la, n2 = ndi.label(ma, np.ones((3, 3))); sa = ndi.sum(ma, la, range(1, n2+1)); print('  (전) 덩어리 수', n2, '큰 순', sorted(sa.astype(int).tolist())[::-1][:6])
    # 들판 밖(가파른 곳)·상자 서쪽 절반은 왜 안 바뀌었나: 바뀐 열 x 분포
    print('  바뀐 열 x 분포(20칸 단위)', dict(sorted(collections.Counter(((np.nonzero(chg)[1]+x0)//20*20).tolist()).items())))
if 'M9' in which:
    a, b, (x0, x1, z0, z1, y0, y1) = get('M9'); N = names()
    ha, ta = ground(a); hb, tb = ground(b)
    ice = tab(lambda n: 'ice' in n)
    blade = np.zeros(ha.shape, bool); blade[336-z0:360-z0, 3644-x0:3724-x0] = True
    print('== M9 상자 최고 지면 Y 전', int(ha.max()+y0), '후', int(hb.max()+y0), '| 얼음 칼날 상자 밖 최고 전', int(ha[~blade].max()+y0), '후', int(hb[~blade].max()+y0), '| Y>240 열(칼날 밖) 전', int((ha[~blade]+y0 > 240).sum()), '후', int((hb[~blade]+y0 > 240).sum()))
    hi = np.where(hb+y0 > 240); print('  후 Y>240 열 범위 x', hi[1].min()+x0, hi[1].max()+x0, 'z', hi[0].min()+z0, hi[0].max()+z0, '지표', collections.Counter(N[tb[hi]]).most_common(4))
    # 덮개 포함 맨 위 블록(눈 층 포함) 최고
    nonair = ~tab(AIRF)[b]; ht = b.shape[0]-1-np.argmax(nonair[::-1], 0)
    print('  눈 층 포함 맨 위 Y(칼날 밖) 후', int(ht[~blade].max()+y0))
    chg = ha != hb; dh = hb-ha
    print('  바뀐 열', int(chg.sum()), 'x', np.nonzero(chg)[1].min()+x0, np.nonzero(chg)[1].max()+x0, 'z', np.nonzero(chg)[0].min()+z0, np.nonzero(chg)[0].max()+z0, '깎은 깊이', dict(sorted(collections.Counter((-dh[chg]).tolist()).items())), '올린 열', int((dh > 0).sum()))
    print('  바뀐 열 얼음 포함', int((ice[a].any(0) & (a != b).any(0)).sum()), '| 높이 안 바뀌고 블록만 바뀐 열', int(((a != b).any(0) & ~chg).sum()))
    zone = ndi.binary_dilation(chg, iterations=1)
    for nm, H in (('전', ha), ('후', hb)):
        best = 0; allsz = []
        for h in np.unique(H[chg]):
            m = (H == h); lab, n = ndi.label(m)
            ids = np.unique(lab[chg & m]); ids = ids[ids > 0]
            sz = ndi.sum(m, lab, ids); allsz += list(sz)
        allsz = np.array(allsz); print('  완전 평면 덩어리(바뀐 열에 닿는 것, 4방 연결, 밖으로 이어진 칸 포함)', nm, '최대', int(allsz.max()), '80↑', int((allsz > 80).sum()), sorted(allsz.astype(int).tolist())[::-1][:8])
        allsz = []
        for h in np.unique(H[chg]):
            m = (H == h) & chg; lab, n = ndi.label(m); allsz += list(ndi.sum(m, lab, range(1, n+1)))
        allsz = np.array(allsz); print('    (바뀐 열 안에서만)', nm, '최대', int(allsz.max()), '80↑', int((allsz > 80).sum()), '16↑', int((allsz > 16).sum()), sorted(allsz.astype(int).tolist())[::-1][:8])
        Hf = H.astype(float); nb4 = np.stack([np.roll(Hf, 1, 0), np.roll(Hf, -1, 0), np.roll(Hf, 1, 1), np.roll(Hf, -1, 1)])
        peak = (Hf > nb4.max(0)) & chg; pit = (Hf < nb4.min(0)) & chg
        print('    1칸 외톨이 돌출', int(peak.sum()), '구멍', int(pit.sum()), '| 이웃 4칸 최대 높이차 분포', dict(sorted(collections.Counter(maxdiff4(Hf)[chg].astype(int).tolist()).items())))
        # 곧은 단 모서리(같은 줄에서 16칸↑ 이어진 단)
        best = 0
        for ax in (0, 1):
            e = (np.diff(Hf, axis=ax) != 0)
            cz = chg[1:] | chg[:-1] if ax == 0 else chg[:, 1:] | chg[:, :-1]
            e &= cz
            for r in (e if ax == 0 else e.T):
                s, l = runs(r); best = max(best, int(l.max()) if len(l) else 0)
        print('    곧은 단 모서리 최장', best)
    print('  바뀐 열 지표 재질 전', collections.Counter(N[ta[chg]]).most_common(6)); print('  바뀐 열 지표 재질 후', collections.Counter(N[tb[chg]]).most_common(6))
    sn = tab(lambda n: n == 'snow'); print('  눈 층 덮인 열(바뀐 열) 전', int((sn[a].any(0) & chg).sum()), '후', int((sn[b].any(0) & chg).sum()))
    # 테두리 연결: 바뀐 열과 안 바뀐 이웃 사이 높이차
    ring = zone & ~chg; Hf = hb.astype(float); Ha = ha.astype(float)
    print('  바깥 테두리 이웃과 높이차 2↑ 쌍 전/후', int(((maxdiff4(Ha) >= 2) & ring).sum()), int(((maxdiff4(Hf) >= 2) & ring).sum()))
    # 동심 고리: 높이별 칸 수와 중심에서 반지름 표준편차/평균
    cz, cx = ndi.center_of_mass(chg)
    for h in sorted(np.unique(hb[chg]))[-5:]:
        m = (hb == h) & chg; zz, xx = np.nonzero(m); r = np.hypot(zz-cz, xx-cx)
        print('    후 Y%d 칸 %d 반지름 평균 %.1f 표준편차/평균 %.2f' % (h+y0, m.sum(), r.mean(), r.std()/max(r.mean(), 1e-6)))
    np.save(SCR/'m9_h.npy', np.stack([ha, hb]))
if 'M12' in which:
    a, b, (x0, x1, z0, z1, y0, y1) = get('M12'); N = names()
    ha, ta = ground(a); hb, tb = ground(b)
    print('== M12 높이 바뀐 열', int((ha != hb).sum()), '물 칸 수 전/후', int(tab(lambda n: n == 'water')[a].sum()), int(tab(lambda n: n == 'water')[b].sum()))
    wa = tab(lambda n: n == 'water')
    for nm, t, V in (('전', ta, a), ('후', tb, b)):
        # 물 덮인 열은 'water' 로
        nonair = ~tab(AIRF)[V]; ht = V.shape[0]-1-np.argmax(nonair[::-1], 0); top = np.take_along_axis(V, ht[None], 0)[0]
        tt = np.where(wa[top], top, t)
        cnt = {z+z0: int((tt[z] != tt[z+1]).sum()) for z in range(3980-z0, 4004-z0)}
        print('  줄 사이 재질 바뀜 칸(z|z+1)', nm, cnt)
        for zc in (3991, 3992):
            oth = [v for z, v in cnt.items() if z not in (3991, 3992) and abs(z-3992) <= 8]
            print('    z=%d|%d: %d, 앞뒤(±8, 3991·3992 제외) 평균 %.1f → %.2f배' % (zc, zc+1, cnt[zc], np.mean(oth), cnt[zc]/np.mean(oth)))
        # 줄 안 재질 바뀜(같은 줄 x 방향)도
        mud = (N[tt] == 'mud'); gr = (N[tt] == 'grass_block')
        best = [];
        for z in range(3980-z0, 4002-z0):
            e = (mud[z] & gr[z+1]) | (gr[z] & mud[z+1]); s, l = runs(e)
            for si, li in zip(s, l):
                if li >= 12: best.append((int(li), int(si+x0), z+z0))
        print('    진흙|잔디 동서로 곧은 경계 12칸↑ (길이, x 시작, z)', sorted(best)[::-1][:12])
        best = []
        for x in range(mud.shape[1]-1):
            e = ((mud[:, x] & gr[:, x+1]) | (gr[:, x] & mud[:, x+1]))[3975-z0:4005-z0]; s, l = runs(e)
            for si, li in zip(s, l):
                if li >= 8: best.append((int(li), x+x0, int(si+3975)))
        print('    남북으로 곧은 경계 8칸↑', sorted(best)[::-1][:8])
    chg = (a != b).any(0)
    for nm in ('mud', 'grass_block'):
        new = (N[tb] == nm) & (N[ta] != nm); lab, n = ndi.label(new, np.ones((3, 3))); sz = ndi.sum(new, lab, range(1, n+1))
        # 조각이 기존 같은 재질에 붙어 있으면 덩어리로 봄
        full = (N[tb] == nm); lf, nf = ndi.label(full); szf = ndi.sum(full, lf, range(1, nf+1)); small = np.isin(lf, 1+np.nonzero(szf < 12)[0]) & ndi.binary_dilation(chg, iterations=2)
        print('  새', nm, '칸', int(new.sum()), '새 칸 조각 수', n, '| 후 12칸 미만 외톨이 덩어리 칸(바뀐 자리 근처)', int(small.sum()), [(int(x+x0), int(z+z0)) for z, x in np.argwhere(small)[:8]])
    # 새 진흙 높이: 수면 대비
    newm = (N[tb] == 'mud') & (N[ta] != 'mud'); print('  새 진흙 지면 Y 분포', dict(sorted(collections.Counter((hb[newm]+y0).tolist()).items())), '| 원래 진흙(z3993–4010) Y 분포', dict(sorted(collections.Counter((ha[3993-z0:4010-z0][N[ta[3993-z0:4010-z0]] == 'mud']+y0).tolist()).items())))
    Hf = hb.astype(float); print('  새 진흙 칸 이웃 최대 높이차', dict(sorted(collections.Counter(maxdiff4(Hf)[newm].astype(int).tolist()).items())))
    b1 = np.take_along_axis(b, np.maximum(hb-1, 0)[None], 0)[0]; print('  새 진흙 밑', collections.Counter(N[b1[newm]]).most_common(4), '새 잔디 밑', collections.Counter(N[b1[(N[tb] == 'grass_block') & (N[ta] != 'grass_block')]]).most_common(4))
    np.savez_compressed(SCR/'m12_top.npz', ta=ta, tb=tb, ha=ha, hb=hb)
if 'M15' in which:
    a, b, (x0, x1, z0, z1, y0, y1) = get('M15'); N = names()
    lv = tab(lambda n: n == 'lava')
    for nm, V in (('전', a), ('후', b)):
        nonair = ~tab(AIRF)[V]; ht = V.shape[0]-1-np.argmax(nonair[::-1], 0); top = np.take_along_axis(V, ht[None], 0)[0]; L = lv[top]
        res = {}
        for z in range(1076-z0, 1116-z0):
            s, l = runs(L[z, 1125-x0:1236-x0]); res[z+z0] = int(l.max()) if len(l) else 0
        print('== M15', nm, '표면 용암 열', int(L.sum()), '| 줄(z)별 동서로 이어진 가장 긴 용암(x1125–1235):', res, '최대', max(res.values()))
        s2 = {}
        for z in range(1076-z0, 1116-z0):
            s, l = runs(L[z]); s2[z+z0] = int(l.max()) if len(l) else 0
        print('   (상자 전체 x%d–%d) 최대' % (x0, x1-1), max(s2.values()), '줄', max(s2, key=s2.get))
        # 수로 방향으로 한 줄(±1칸 흔들림 허용)로 이어진 길이: 세로로 3칸 묶은 띠
        Lz = L[1080-z0:1112-z0]; any3 = ndi.maximum_filter1d(Lz.astype(np.uint8), 3, axis=0).astype(bool)
        m3 = max((int(runs(r)[1].max()) if runs(r)[1].size else 0) for r in any3[:, 1125-x0:1236-x0]); print('   ±1칸 허용 최장', m3)
        # 수로를 가로질러 완전히 막힌 x(그 x 에서 수로 z 범위에 용암 0)
        colhas = L[1080-z0:1112-z0].any(0); print('   용암 없는 x(수로 x1152–1220):', [int(x+x0) for x in np.nonzero(~colhas)[0] if 1152 <= x+x0 <= 1220])
    ch = a != b
    lavcol = lv[a].any(0); print('  바뀐 열 중 전에 용암 없던 열', int(((ch.any(0)) & ~lavcol).sum()))
    # 새 고체가 용암 표면보다 얼마나 높나
    nonair = ~tab(AIRF)[a]; hta = a.shape[0]-1-np.argmax(nonair[::-1], 0); nonair = ~tab(AIRF)[b]; htb = b.shape[0]-1-np.argmax(nonair[::-1], 0)
    cc = ch.any(0); print('  바뀐 열 맨 위 높이 변화', dict(sorted(collections.Counter((htb-hta)[cc].tolist()).items())))
    # 남은 용암 레벨·근원
    li = np.unique(b[lv[b]]); print('  남은 용암 상태', {io.REG.keys[i]: int((b == i).sum()) for i in li})
    # 남은 용암 옆(4방)·아래가 공기인 칸 전/후 (원래부터 있던 것 포함)
    air = tab(AIRF)
    def open_(V):
        m = lv[V]; o = np.zeros_like(m)
        o[1:] |= m[1:] & air[V[:-1]]
        o[:, 1:] |= m[:, 1:] & air[V[:, :-1]]; o[:, :-1] |= m[:, :-1] & air[V[:, 1:]]
        o[:, :, 1:] |= m[:, :, 1:] & air[V[:, :, :-1]]; o[:, :, :-1] |= m[:, :, :-1] & air[V[:, :, 1:]]
        return o
    print('  옆·아래가 공기인 용암 칸 전', int(open_(a).sum()), '후', int(open_(b).sum()), '(후에만)', int((open_(b) & ~open_(a)).sum()))
    fl = tab(lambda n: any(q in n for q in ('log', 'planks', 'leaves', 'wool', 'fence', 'grass', 'fern', 'bush', 'hay', 'wood', 'coal_block', 'bookshelf', 'vine', 'carpet')) and n != 'grass_block')
    near = ndi.binary_dilation(ch, iterations=5); print('  바뀐 칸 5칸 안 불 붙는 블록', int((fl[b] & near).sum()))
    # 다리·섬 모양: 새 고체 표면 xz 덩어리
    newsol = ch.any(0); lab, n = ndi.label(newsol, np.ones((3, 3)))
    for i, sl in enumerate(ndi.find_objects(lab)):
        m = lab[sl] == i+1; print('   새 굳은 덩어리', i+1, '열', int(m.sum()), 'x', sl[1].start+x0, sl[1].stop-1+x0, 'z', sl[0].start+z0, sl[0].stop-1+z0, '맨 위 재질', collections.Counter(N[np.take_along_axis(b, htb[None], 0)[0][sl][m]]).most_common(3))
    # 재질 덩어리: 같은 재질 1칸 반점
    top = np.take_along_axis(b, htb[None], 0)[0]
    for nm in ('basalt', 'smooth_basalt', 'blackstone'):
        m = (N[top] == nm) & newsol; lab, n = ndi.label(m); sz = ndi.sum(m, lab, range(1, n+1)); print('   ', nm, '덩어리', n, '1–2칸짜리', int((sz <= 2).sum()), '중앙값', float(np.median(sz)) if n else 0)
    # basalt 축
    print('   basalt 상태', {io.REG.keys[i]: int(((b == i) & ch).sum()) for i in np.unique(b[ch])})
if 'M16' in which:
    a, b, (x0, x1, z0, z1, y0, y1) = get('M16'); N = names()
    gv = tab(lambda n: n == 'gravel'); air = tab(lambda n: AIRF(n) or PLANT(n) or FLUID(n))
    for nm, V in (('전', a), ('후', b)):
        f = gv[V][1:] & air[V[:-1]];
        # 위에 얹힌 자갈까지
        lab, n = ndi.label(gv[V]);
        print('== M16', nm, '밑이 빈 자갈', int(f.sum()), '자갈 총', int(gv[V].sum()))
    rem = (a != b); print('  지운 칸', int(rem.sum()), '지운 칸 중 전에 자갈 아님', int((rem & ~gv[a]).sum()), '후 공기 아님', int((rem & ~tab(AIRF)[b]).sum()))
    # 지운 자갈이 정말 떠 있었나: 지운 칸 아래로 내려가며 첫 비자갈이 공기인지
    yy, zz, xx = np.nonzero(rem); bad = 0
    for y, z, x in zip(yy, zz, xx):
        q = y-1
        while q >= 0 and gv[a[q, z, x]]: q -= 1
        if not AIRF(N[a[q, z, x]]) and not PLANT(N[a[q, z, x]]): bad += 1
    print('  지운 자갈 중 받쳐져 있던 것(지우면 안 됐던 것)', bad)
    # 지운 자갈 위에 얹혀 있던 것(덮개 등)
    up = np.zeros_like(rem); up[1:] = rem[:-1]; print('  지운 칸 바로 위 후 블록', collections.Counter(N[b[up & ~rem]]).most_common(5))
    # 낙차
    drop = []
    for y, z, x in zip(yy, zz, xx):
        if y > 0 and not rem[y-1, z, x]:
            q = y-1; d = 0
            while q >= 0 and AIRF(N[a[q, z, x]]): q -= 1; d += 1
            drop.append(d)
    print('  지운 덩어리 밑 빈 높이 분포', dict(sorted(collections.Counter(drop).items())))
    # 다른 뜬 블록(자갈 말고) 남았나
    sol = ~tab(lambda n: AIRF(n) or PLANT(n) or FLUID(n) or TREE(n))[b]; fl = sol[1:] & tab(AIRF)[b[:-1]]
    print('  후: 밑이 공기인 고체(나무 제외)', int(fl.sum()), collections.Counter(N[b[1:][fl]]).most_common(6))
if 'M17' in which:
    a, b, (x0, x1, z0, z1, y0, y1) = get('M17'); N = names()
    ha, ta = ground(a); hb, tb = ground(b)
    wa = tab(lambda n: n == 'water')
    print('== M17 높이 바뀐 열', int((ha != hb).sum()))
    res = {}
    for nm, t, V in (('전', ta, a), ('후', tb, b)):
        nonair = ~tab(AIRF)[V]; ht = V.shape[0]-1-np.argmax(nonair[::-1], 0); top = np.take_along_axis(V, ht[None], 0)[0]
        W = wa[top]; S = (N[t] == 'sand') & ~W
        lab, n = ndi.label(W); sz = ndi.sum(W, lab, range(1, n+1)); river = lab == (1+np.argmax(sz))
        d = ndi.distance_transform_edt(~river)
        # 폭 재기 1: 줄(z)마다 상자 x3863–3926 안 모래 칸 수
        w1 = S[1890-z0:2096-z0, 3863-x0:3927-x0].sum(1)
        # 폭 재기 2: 줄마다 강에서 이어진 모래의 가장 먼 거리(강과 연결된 모래 덩어리)
        ls, ns = ndi.label(S | river); conn = (ls == ls[river][0]) & S
        w2 = np.array([d[z, 3863-x0:3927-x0][conn[z, 3863-x0:3927-x0]].max() if conn[z, 3863-x0:3927-x0].any() else 0 for z in range(1890-z0, 2096-z0)])
        def longest(w, tol):
            best = (0, 0); i = 0
            for i in range(len(w)):
                lo = hi = w[i]; j = i
                while j+1 < len(w) and max(hi, w[j+1])-min(lo, w[j+1]) <= tol:
                    j += 1; lo = min(lo, w[j]); hi = max(hi, w[j])
                if j-i+1 > best[0]: best = (j-i+1, i+1890)
            return best
        print('  ', nm, '줄별 모래 칸 수: 최소 %d 최대 %d | 같은 폭 최장 (최대−최소≤4, 곧 ±2): %s, (≤2): %s' % (w1.min(), w1.max(), longest(w1, 4), longest(w1, 2)))
        print('     강에서 잰 모래 끝 거리: 최소 %.0f 최대 %.0f | 최장(≤4): %s (≤2): %s' % (w2.min(), w2.max(), longest(np.round(w2), 4), longest(np.round(w2), 2)))
        print('     10줄마다 폭', [int(v) for v in w1[::10]])
        res[nm] = (S, W, t)
        z0s = [int(z+1890) for z in np.nonzero(w1 == 0)[0]]; print('     모래 0칸 줄', len(z0s), z0s[:3], z0s[-3:] if z0s else '')
    chg = (a != b).any(0)
    for nm in ('sand', 'grass_block', 'gravel'):
        full = (N[tb] == nm); lf, nf = ndi.label(full); szf = ndi.sum(full, lf, range(1, nf+1)); small = np.isin(lf, 1+np.nonzero(szf < 12)[0]) & ndi.binary_dilation(chg, iterations=1)
        print('  후', nm, '12칸 미만 외톨이 덩어리 칸(바뀐 자리)', int(small.sum()), [(int(x+x0), int(z+z0)) for z, x in np.argwhere(small)[:6]])
    ng = (N[tb] == 'grass_block') & (N[ta] != 'grass_block'); b1 = np.take_along_axis(b, np.maximum(hb-1, 0)[None], 0)[0]; b2 = np.take_along_axis(b, np.maximum(hb-2, 0)[None], 0)[0]
    print('  새 잔디', int(ng.sum()), '밑 1칸', collections.Counter(N[b1[ng]]).most_common(4), '밑 2칸', collections.Counter(N[b2[ng]]).most_common(4), '높이 Y', dict(sorted(collections.Counter((hb[ng]+y0).tolist()).items())))
    up = np.take_along_axis(b, np.minimum(hb+1, b.shape[0]-1)[None], 0)[0]; print('  새 잔디 위', collections.Counter(N[up[ng]]).most_common(5), '| 새 모래 위', collections.Counter(N[up[(N[tb] == 'sand') & (N[ta] != 'sand')]]).most_common(5), '| 새 자갈 밑', collections.Counter(N[b1[(N[tb] == 'gravel') & (N[ta] != 'gravel')]]).most_common(3))
    # 곧은 경계
    S = (N[tb] == 'sand'); best = 0
    for e in ((S[1:] != S[:-1]) & (chg[1:] | chg[:-1]), ((S[:, 1:] != S[:, :-1]) & (chg[:, 1:] | chg[:, :-1])).T):
        for r in e:
            s, l = runs(r); best = max(best, int(l.max()) if len(l) else 0)
        print('  모래 경계 곧은 최장', best); best = 0
    np.savez_compressed(SCR/'m17_top.npz', ta=ta, tb=tb, hb=hb)
