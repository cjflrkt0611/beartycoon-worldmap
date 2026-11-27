import sys, collections
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\QA\12-1_독립검토')
from rv import *
BX = boxes(); print("설치 상자", len(BX), BX)
ARTP = ('planks', 'bricks', 'stairs', 'slab', '_wall', 'glass', 'door', 'lantern', 'torch', 'wool', 'concrete', 'dirt_path', 'farmland', 'fence', 'iron_bars', 'hay_block', 'campfire', 'polished', 'cut_', 'chiseled', 'carpet', 'banner', 'sign', 'chest', 'barrel', 'bed', 'terracotta', 'rail', 'chain', 'ladder', 'trapdoor', 'button', 'pressure', 'stripped', 'bookshelf', 'crafting', 'furnace', 'anvil', 'cauldron', 'pot', 'candle', 'scaffolding', 'smooth_stone', 'smooth_sand', 'smooth_quartz', 'quartz', 'copper_b', 'iron_block', 'gold_block', 'lapis', 'redstone', 'beacon', 'end_rod', 'head', 'skull', 'bell', 'grindstone', 'loom', 'composter', 'lectern', 'stonecutter')
ART = lambda n: any(p in n for p in ARTP) and n not in ('moss_carpet', 'pale_moss_carpet')
FALL = lambda n: n in ('gravel', 'sand', 'red_sand', 'suspicious_sand', 'suspicious_gravel') or n.endswith('concrete_powder')
for k in BOX:
    a, b, (x0, x1, z0, z1, y0, y1) = get(k); N = names()
    ch = a != b; col = ch.any(0)
    print('\n==', k, '칸', int(ch.sum()), '열', int(col.sum()))
    # 건물 상자 +8
    yy, zz, xx = np.nonzero(ch); X = xx+x0; Z = zz+z0
    inb = np.zeros(len(X), bool); near = []
    for bx in BX:
        ax0, ay0, az0, ax1, ay1, az1 = bx if len(bx) == 6 else (bx+[0]*6)[:6]
        lx, hx = min(ax0, ax1), max(ax0, ax1); lz, hz = min(az0, az1), max(az0, az1)
        inb |= (X >= lx-8) & (X <= hx+8) & (Z >= lz-8) & (Z <= hz+8)
        if lx-8 < x1 and hx+8 >= x0 and lz-8 < z1 and hz+8 >= z0: near.append(bx)
    print(' 건물 상자(+8) 안 변경', int(inb.sum()), '| 이 상자와 겹치는 건물', near)
    tA = tab(ART); tT = tab(TREE); tF = tab(FLUID); tAir = tab(AIRF); tP = tab(PLANT); tFall = tab(FALL)
    artcol = tA[a].any(0); print(' 인공 블록 종류', collections.Counter(N[a[tA[a]]]).most_common(12), '| 인공 열 중 바뀐 열', int((artcol & col).sum()), '| 인공 칸 변경', int((ch & (tA[a] | tA[b])).sum()))
    cob = tab(lambda n: 'cobblestone' in n); print(' 조약돌류 칸 변경', int((ch & (cob[a] | cob[b])).sum()), '조약돌 있는 열 중 바뀐 열', int((cob[a].any(0) & col).sum()))
    treecol = tT[a].any(0); print(' 나무 칸 변경', int((ch & (tT[a] | tT[b])).sum()), '| 나무 있는 열(상자 높이 안) 중 바뀐 열', int((treecol & col).sum()))
    t3 = np.zeros_like(ch)
    for d in (1, 2, 3): t3[:-d] |= tT[a][d:]
    print(' 나무 밑 3칸 변경', int((ch & t3).sum()))
    print(' 물 칸 변경', int((ch & (N[a] == 'water')).sum()), int((ch & (N[b] == 'water')).sum()), '용암 칸 변경(전/후)', int((ch & (N[a] == 'lava')).sum()), int((ch & (N[b] == 'lava')).sum()))
    # 유체 상태(레벨) 변화
    # 뜬 떨어지는 블록
    def below(V): 
        w = np.empty_like(V); w[1:] = V[:-1]; w[0] = V[0]; return w
    def unsup(V): return tFall[V] & (tAir[below(V)] | tF[below(V)] | tP[below(V)])
    fa, fb = unsup(a), unsup(b); new = fb & ~fa
    print(' 밑 빈 떨어지는 블록 전', int(fa.sum()), '후', int(fb.sum()), '새로', int(new.sum()), [(int(x+x0), int(y+y0), int(z+z0)) for y, z, x in np.argwhere(new)[:8]])
    print('   그중 자갈 전/후', int((fa & (N[a] == 'gravel')).sum()), int((fb & (N[b] == 'gravel')).sum()))
    def badplant(V):
        bl = below(V); return tP[V] & (tAir[bl] | tF[bl] | (tP[bl] & (bl != V) & ~np.isin(N[bl], ['large_fern', 'tall_grass', 'tall_dry_grass', 'sugar_cane', 'kelp_plant', 'tall_seagrass', 'peony', 'rose_bush', 'lilac', 'sunflower']))) & ~np.isin(N[V], ['lily_pad', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant', 'vine', 'glow_lichen', 'pale_hanging_moss'])
    pa, pb = badplant(a), badplant(b); new = pb & ~pa
    print(' 받침 없는 덮개 전', int(pa.sum()), '후', int(pb.sum()), '새로', int(new.sum()), [(int(x+x0), int(y+y0), int(z+z0), N[b[y, z, x]], N[b[y-1, z, x]]) for y, z, x in np.argwhere(new)[:8]])
    # 덮개 밑 재질(바뀐 근처)
    near = ch | below(ch) 
    up = np.empty_like(ch); up[:-1] = ch[1:]; up[-1] = False; near = ch | up
    bl = below(b); sel = tP[b] & (ch | below(ch.astype(np.int8)).astype(bool))
    sel[0] = False
    print(' 덮개-밑 재질(바뀐 칸 또는 밑이 바뀐 칸)', collections.Counter(zip(N[b[sel]], N[bl[sel]])).most_common(30))
    # 뜬 고체(밑 공기) 새로
    sol = lambda V: ~(tAir[V] | tF[V] | tP[V])
    oa = sol(a) & tAir[below(a)]; ob = sol(b) & tAir[below(b)]; oa[0] = ob[0] = False
    new = ob & ~oa
    print(' 밑이 공기인 고체 전', int(oa.sum()), '후', int(ob.sum()), '새로', int(new.sum()), collections.Counter(N[b[new]]).most_common(6), [(int(x+x0), int(y+y0), int(z+z0)) for y, z, x in np.argwhere(new)[:8]])
    # 유체가 새로 흐를 자리
    fl = tF[b]; cnt = 0; ex = []
    for ax, sh in ((0, 1), (1, 1), (1, -1), (2, 1), (2, -1)):  # 아래, 옆 4방
        nb_post = np.roll(b, sh, ax); nb_pre = np.roll(a, sh, ax)
        m = fl & tAir[nb_post] & ~(tF[a] & tAir[nb_pre] & (a == b))
        if ax == 0: m[0] = False
        elif ax == 1: m[:, 0 if sh == 1 else -1] = False
        else: m[:, :, 0 if sh == 1 else -1] = False
        cnt += int(m.sum()); ex += [(int(x+x0), int(y+y0), int(z+z0), N[b[y, z, x]]) for y, z, x in np.argwhere(m)[:3]]
    print(' 유체 옆·아래가 새로 공기', cnt, ex[:8])
    adj = np.zeros_like(ch)
    for ax in (0, 1, 2):
        for sh in (1, -1): adj |= np.roll(ch, sh, ax)
    print(' 바뀐 칸에 맞닿은 유체 칸(후)', collections.Counter(N[b[adj & fl & ~ch]]).most_common())
    # 지표 아래 빈칸
    def cav(V):
        h, _ = ground(V); out = np.zeros(h.shape, bool)
        for d in range(1, 7):
            out |= tAir[np.take_along_axis(V, np.maximum(h-d, 0)[None], 0)[0]] & (h-d >= 0)
        return out
    ca, cb = cav(a), cav(b)
    print(' 지표 아래 6칸 안 빈칸 있는 열(바뀐 열만) 전', int((ca & col).sum()), '후', int((cb & col).sum()), '새로', int((cb & ~ca & col).sum()), [(int(x+x0), int(z+z0)) for z, x in np.argwhere(cb & ~ca & col)[:8]])
    # 금지 재질 새로
    for nm in ('coarse_dirt', 'andesite', 'podzol', 'gravel'):
        print('  ', nm, '전', int((N[a] == nm).sum()), '후', int((N[b] == nm).sum()), '| 새 칸', int((ch & (N[b] == nm)).sum()), '없어진 칸', int((ch & (N[a] == nm)).sum()))
    print('   자작', int(tab(lambda n: 'birch' in n)[b].sum()))
