from fld import *
for k in sys.argv[1]:
    V, B, X0, Z0 = load(k); c = cells(f'들{k}'); R = {}; nm = np.array(N); D = np.zeros(V.shape[1:], bool); D[c[:, 2]-Z0, c[:, 0]-X0] = True; KL = kl()
    hb, hv = ground(B), ground(V); dh = hv-hb; M = (dh != 0) & D; np.savez_compressed(HERE/f'c1_{k}.npz', hb=hb, hv=hv, D=D, M=M); wat = (KL == 5)[V].any(0) | (KL == 5)[B].any(0); tb, tv = at(B, hb), at(V, hv); nb, nv = nm[tb], nm[tv]; rk = np.isin(nv, ROCKN); rb = np.isin(nb, ROCKN)
    R['바뀐 열·높이 바뀐 열·높이 변화'] = [int(D.sum()), int(M.sum()), int(dh.min()), int(dh.max())]
    st, rs = [], []
    for dz, dx in ((1,0),(0,1)):
        s0, s1 = (slice(0, -1), slice(None)) if dz else (slice(None), slice(0, -1)), (slice(1, None), slice(None)) if dz else (slice(None), slice(1, None)); t = np.abs(hv[s0]-hv[s1]); u = np.abs(hb[s0]-hb[s1]); q = (t > 1) & (t > u) & (M[s0] | M[s1]) & ~(wat[s0] | wat[s1]); r = rk[s0] | rk[s1]
        for z, x in np.argwhere(q): a, b = (z, x), (z+dz, x+dx); e = (int(x+X0), int(max(hv[a], hv[b]))+Y0+1, int(z+Z0), int(hb[a]+Y0), int(hb[b]+Y0), int(hv[a]+Y0), int(hv[b]+Y0), str(nv[a]), str(nv[b])); (rs if r[z, x] else st).append(e)
    R['새 2칸 턱: 바위 아닌 곳'] = [len(st), st[:30]]; R['새 바위 턱 높이별'] = dict(collections.Counter(abs(e[5]-e[6]) for e in rs))
    # 바위 아닌 열 중 바위 4칸 밖 여부, 남은 옛 턱
    for t, h, n_ in (('전', hb, rb), ('후', hv, rk)): R[f'2칸 턱 전부(바위·물 뺌) {t}'] = sum(int(((np.abs(np.diff(h, axis=a)) > 1) & ~(np.delete(n_|wat, -1, a) | np.delete(n_|wat, 0, a)) & (np.delete(D, -1, a) | np.delete(D, 0, a))).sum()) for a in (0, 1))
    # 곧은 단
    L_ = []; cnt = []
    for h in (hb, hv):
        e = [(h[:-1] != h[1:]) & (D[:-1] | D[1:]), ((h[:, :-1] != h[:, 1:]) & (D[:, :-1] | D[:, 1:])).T]; cnt.append(sum(len([q for q in runs(a) if q[0] >= 16]) for a in e)); E_ = e
    e0 = [(hb[:-1] != hb[1:]), (hb[:, :-1] != hb[:, 1:]).T]
    for a, q in enumerate(E_):
        for l, r, s in runs(q):
            if l < 16: break
            if e0[a][r, s:s+l].mean() >= .5: continue
            z, x = (r, s+l//2) if a == 0 else (s+l//2, r); sl = (slice(r, r+2), slice(s, s+l)) if a == 0 else (slice(s, s+l), slice(r, r+2)); L_.append((l, '동서' if a == 0 else '남북', int(x+X0), int(hv[z, x])+Y0+1, int(z+Z0), int(np.abs(np.diff(hv[sl], axis=a)).max()), str(nv[z, x])))
    R['곧은 단 16↑ 전/후, 새로 생긴 것'] = [*cnt, len(L_), sorted(L_, reverse=True)[:12]]
    # 들 경계 곧은 변, 테두리 높이 차
    for t, Q in (('바뀐 열', D), ('높이 바뀐', M)): q = [runs(Q[:-1] != Q[1:]), runs((Q[:, :-1] != Q[:, 1:]).T)]; R[f'{t} 경계 곧은 16↑'] = [[(l, s+X0, r+Z0) for l, r, s in q[0] if l >= 16][:5], [(l, r+X0, s+Z0) for l, r, s in q[1] if l >= 16][:5]]
    a = collections.Counter()
    for ax in (0, 1): m = np.delete(M, -1, ax) ^ np.delete(M, 0, ax); w = np.delete(wat, -1, ax) | np.delete(wat, 0, ax); a.update(np.abs(np.diff(hv, axis=ax))[m & ~w].tolist())
    R['테두리 높이 차'] = {int(p): int(q) for p, q in sorted(a.items())}
    # 재질
    gr = nv == 'grass_block'; un = nm[at(V, hv-1)]; ub = nm[at(B, hb-1)]; S_ = ['stone','andesite','tuff','granite','diorite','basalt','smooth_basalt','blackstone']; s = gr & D & np.isin(un, S_); was = (nb == 'grass_block') & np.isin(ub, S_) & (hb == hv); R['잔디 바로 밑 돌: 높이 바뀐 열 / 안 바뀐 열(전부터) / 안 바뀐 열 새로'] = [int((s & M).sum()), int((s & ~M & was).sum()), int((s & ~M & ~was).sum())]; q = np.argwhere(s & (M | ~was)); R['그 자리'] = [(int(x+X0), int(hv[z, x]+Y0), int(z+Z0), str(un[z, x])) for z, x in q[::max(1, len(q)//6)][:7]]
    R['윗면 전'] = dict(collections.Counter(nb[D].tolist()).most_common(8)); R['윗면 후'] = dict(collections.Counter(nv[D].tolist()).most_common(16))
    a1 = nm[at(V, hv+1)]; bare = D & np.isin(nv, ['dirt','coarse_dirt','rooted_dirt']) & (a1 == 'air'); l, n = nd.label(D & np.isin(nv, ['dirt','coarse_dirt','rooted_dirt']) & ~np.isin(nb, ['dirt','coarse_dirt','rooted_dirt']) & ~lut(lambda n: n.endswith(('_log','_wood','_leaves','_fence')))[at(V, hv+1)]); z_ = np.bincount(l.ravel())[1:]; R['새 맨 흙 열·무리 수·최대'] = [int(z_.sum()) if n else 0, n, int(z_.max()) if n else 0]
    o = ~VEGL() & (KL == 1); isg = lut(lambda n: n == 'grass_block'); bu = isg[V[:-1]] & o[V[1:]]; bb = isg[B[:-1]] & o[B[1:]]; q = bu & ~bb & D; R['새로 묻힌 잔디'] = [int(q.sum()), [(int(x+X0), int(y+Y0), int(z+Z0)) for y, z, x in np.argwhere(q)[:5]]]
    pl = lut(lambda n: (n in PLANT and n not in ('vine','glow_lichen','seagrass','ladder','hanging_roots','cave_vines','cave_vines_plant','torch','wall_torch','spore_blossom')) or n.endswith('carpet'))[V]; so = lut(lambda n: n in ('grass_block','dirt','coarse_dirt','podzol','rooted_dirt','moss_block','mud','farmland','clay','sand','red_sand','muddy_mangrove_roots','gravel','terracotta') or n.endswith('terracotta'))[V]; f = pl[1:] & ~so[:-1] & ~pl[:-1] & D; q = np.argwhere(f); R['뜬·못 설 풀(밑 블록)'] = [len(q), dict(collections.Counter(f'{nm[V[y+1,z,x]]}/{nm[V[y,z,x]]}' for y, z, x in q).most_common(8)), [(int(x+X0), int(y+1+Y0), int(z+Z0)) for y, z, x in q[:4]]]
    del pl, so, f, bu, bb
    # 물
    W, A_ = (KL == 5)[V], (KL == 0)[V]; lk = np.zeros(V.shape, bool); lk[1:] |= W[1:] & A_[:-1]
    for s0, s1 in (((slice(None), slice(1, None)), (slice(None), slice(None, -1))), ((slice(None), slice(None), slice(1, None)), (slice(None), slice(None), slice(None, -1)))): lk[s0] |= W[s0] & A_[s1]; lk[s1] |= W[s1] & A_[s0]
    lk &= nd.binary_dilation(D, iterations=1); wb = (KL == 5)[B]; lb = np.zeros(V.shape, bool); q = np.argwhere(lk & ~(wb & False)); R['물 샐 자리(바뀐 열·둘레 1)'] = [len(q), int((lk & ~wb).sum()), [(int(x+X0), int(y+Y0), int(z+Z0)) for y, z, x in q[:4]]]; nw = (W & ~wb).any(0); R['새 물 열'] = int(nw.sum()); R['못'] = blobs(nw, 6, (X0, Z0))
    if nw.any(): top_ = NY-1-np.argmax(W[::-1], 0); R['수면·물가 차·깊이'] = [dict(collections.Counter((top_[nw]+Y0).tolist())), dict(collections.Counter((hv-int(np.median(top_[nw])))[nd.binary_dilation(nw) & ~nw].tolist())), dict(collections.Counter((top_-hv)[nw].tolist()))]
    nr = rk & D & ~rb; R['새 바위 윗면'] = [int(nr.sum()), dict(collections.Counter(nv[nr].tolist()).most_common(12))]; R['바위 덩어리'] = blobs(nr, 20, (X0, Z0))[:60]
    lw = VEGL(); i0 = c[:, 3]; W_ = lut(lambda n: n.endswith(('_log','_wood','_leaves'))); R['지운 옛 나무 블록'] = int(W_[i0].sum()); art = lut(lambda n: n.endswith(('_planks','_stairs','_slab','_bricks','_wall','_door','lantern')) or n in ('dirt_path','cobblestone','mossy_cobblestone','bricks','stone_bricks')); R['덮은 인공·길'] = dict(collections.Counter(nm[i0[art[i0]]].tolist())); R['자작(새로)'] = int(lut(lambda n: 'birch' in n)[c[:, 4]].sum())
    json.dump(R, open(HERE/f'c1_{k}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str); print('#####', k, NAME[k]); [print(a, ':', str(b)[:1500]) for a, b in R.items()]; sys.stdout.flush(); del V, B, W, A_, wb, lk
