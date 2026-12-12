from field import *
k = sys.argv[1]; V, B, X0, Z0 = load(k); c = cells(TG[k]); D = np.zeros(V.shape[1:], bool); D[c[:, 2]-Z0, c[:, 0]-X0] = True; R = {}; nm = np.array(N)
KV, KB = kinds(V), kinds(B); hb, hv = ground(B), ground(V); dh = hv-hb; M = dh != 0; np.savez_compressed(HERE/f'c1_{k}.npz', hb=hb, hv=hv, D=D, M=M)
wb, wv = (KB == 5).any(0), (KV == 5).any(0); wat = wb | wv; tb, tv = at(B, hb), at(V, hv)
R['바뀐 열 / 높이 바뀐 열'] = [int(D.sum()), int(M.sum())]; R['높이 변화'] = [int(dh.min()), int(dh.max())]; R['상자 끝에 닿는 바뀐 열'] = [int(D[0].sum()+D[-1].sum()+D[:, 0].sum()+D[:, -1].sum())]
lab, _ = nd.label(np.ones_like(D)); near = nd.binary_dilation(M, iterations=1)
rock = lut(lambda n: n in ('stone', 'andesite', 'tuff', 'mossy_cobblestone', 'cobblestone', 'granite', 'diorite'))
def steps(h, W, t_):
    out = []
    for dz, dx in ((1,0),(0,1)):
        t = np.abs(h-np.roll(h, (-dz,-dx), (0,1))); t[-1] = 0; t[:, -1] = 0; n_ = lambda a: np.roll(a, (-dz,-dx), (0,1)); q = (t > 1) & (M | n_(M)) & ~(W | n_(W)); rk = rock[t_] | n_(rock[t_]); edge = M ^ n_(M)
        out += [(int(z), int(x), int(t[z, x]), bool(rk[z, x]), bool(edge[z, x])) for z, x in np.argwhere(q)]
    return out
for t, h, W, tt in (('전', hb, wb, tb), ('후', hv, wv, tv)):
    s = steps(h, W, tt); lv = [q for q in s if not q[3]]; R[f'한 칸 넘는 턱 {t} 전체/바위 뺀/그 가운데 테두리'] = [len(s), len(lv), sum(q[4] for q in lv)]
    if t == '후': R['바위 아닌 턱 자리'] = [(q[1]+X0, int(h[q[0], q[1]])+Y0, q[0]+Z0, q[2], '테두리' if q[4] else '안') for q in lv[:25]]; R['바위 턱 높이'] = dict(collections.Counter(q[2] for q in s if q[3]))
# 이웃과 만나는 곳: 바뀐 땅 테두리 높이차 전체 분포, 북쪽 끝
a = [];
for dz, dx in ((1,0),(-1,0),(0,1),(0,-1)): n_ = np.roll(M, (-dz,-dx), (0,1)); a.append(np.abs(hv-np.roll(hv, (-dz,-dx), (0,1)))[M & ~n_])
R['테두리 높이 차'] = {int(p): int(q) for p, q in zip(*np.unique(np.concatenate(a), return_counts=True))}
for nm_, Q in (('바뀐 열', D), ('높이 바뀐', M)):
    h_, v_ = runs(Q[:-1] != Q[1:]), runs((Q[:, :-1] != Q[:, 1:]).T); R[nm_+' 경계 곧은 변 상위'] = [[(l, s+X0, r+Z0) for l, r, s in h_[:4]], [(l, r+X0, s+Z0) for l, r, s in v_[:4]]]; R[nm_+' 곧은 16↑ 수'] = [sum(q[0] >= 16 for q in h_), sum(q[0] >= 16 for q in v_)]
g_ = lambda h: (runs((h[:-1] != h[1:]) & (M[:-1] | M[1:])), runs(((h[:, :-1] != h[:, 1:]) & (M[:, :-1] | M[:, 1:])).T)); sb, sv = g_(hb), g_(hv)
R['단 곧은 16↑ 전/후'] = [sum(q[0] >= 16 for q in sb[0]+sb[1]), sum(q[0] >= 16 for q in sv[0]+sv[1])]; R['단 곧은 상위 후'] = [[(l, s+X0, r+Z0) for l, r, s in sv[0][:5]], [(l, r+X0, s+Z0) for l, r, s in sv[1][:5]]]
# 45도 단
def diag(h):
    r = 0
    for f in (h, h[:, ::-1]):
        e = (f[:-1, :-1] != f[1:, 1:])&(M if f is h else M[:, ::-1])[:-1, :-1]
        for q in range(-e.shape[0]+40, e.shape[1]-40): d = np.diagonal(e, q); p = np.diff(np.r_[0, d.astype(int), 0]); s, t = np.nonzero(p == 1)[0], np.nonzero(p == -1)[0]; r = max(r, int((t-s).max()) if len(s) else 0)
    return r
R['대각으로 이어진 단 최대'] = diag(hv)
# 재질·풀
gr = nm[tv] == 'grass_block'; below = nm[at(V, hv-1)]; st = gr & np.isin(below, ['stone','andesite','tuff','granite','diorite']); R['잔디 바로 밑 돌: 바뀐 땅 / 그 밖(둘레 12)'] = [int((st & M).sum()), int((st & ~M & nd.binary_dilation(M, iterations=12)).sum())]; l, n = nd.label(st & nd.binary_dilation(D, iterations=1), np.ones((3,3))); z = np.bincount(l.ravel()); z[0] = 0
R['바뀐 열의 잔디 밑 돌'] = int((st & D).sum()); R['윗면 재질 후'] = dict(collections.Counter(nm[tv[D]].tolist()).most_common(10)); R['윗면 재질 전'] = dict(collections.Counter(nm[tb[D]].tolist()).most_common(8))
PL = np.isin(nm[at(V, hv+1)], PLANT); PB = np.isin(nm[at(B, hb+1)], PLANT); SG = nm[at(V, hv+1)] == 'short_grass'; canopy = lut(lambda n: n.endswith('_leaves'))[V].any(0); open_ = gr & ~canopy
ins, out = nd.distance_transform_edt(M), nd.distance_transform_edt(~M); R['풀 덮개(트인 잔디) 안 거리 0-6,6-12,12-20,20↑'] = [round(float(PL[open_ & (ins > a) & (ins <= b)].mean()), 3) for a, b in ((0,6),(6,12),(12,20),(20,999))]; R['풀 덮개 밖 0-6,6-12,12-20'] = [round(float(PL[open_ & (out > a) & (out <= b)].mean()), 3) for a, b in ((0,6),(6,12),(12,20))]; R['짧은 풀 안 0-6 / 밖 0-6'] = [round(float(SG[open_ & (ins > 0) & (ins <= 6)].mean()), 3), round(float(SG[open_ & (out > 0) & (out <= 6)].mean()), 3)]; R['바뀐 땅 풀 전/후(잔디)'] = [round(float(PB[M & (nm[tb] == 'grass_block')].mean()), 3), round(float(PL[M & gr].mean()), 3)]
zz, xx = np.indices(M.shape); cx, cz = np.argwhere(M).mean(0)[::-1]; an = np.degrees(np.arctan2(zz-cz, xx-cx)) % 360
R['방향별 풀 안6/밖6'] = {d: [round(float(PL[open_ & q & (w > 0) & (w <= 6)].mean()), 2) for w in (ins, out)] for d, q in (('동', (an >= 315) | (an < 45)), ('남', (an >= 45) & (an < 135)), ('서', (an >= 135) & (an < 225)), ('북', (an >= 225) & (an < 315)))}
bare = D & np.isin(nm[tv], ['dirt']) & np.isin(nm[at(V, hv+1)], ['air']); R['드러난 맨 흙'] = [int(bare.sum()), [(int(x+X0), int(hv[z, x]+Y0), int(z+Z0)) for z, x in np.argwhere(bare)[:6]]]
isg = lut(lambda n: n == 'grass_block'); op = (KV == 1) & ~VEG()[V]; opb = (KB == 1) & ~VEG()[B]; bu = np.zeros(V.shape, bool); bu[:-1] = isg[V[:-1]] & op[1:]; bb = np.zeros(V.shape, bool); bb[:-1] = isg[B[:-1]] & opb[1:]; R['묻힌 잔디 새로/전부터'] = [int((bu & ~bb & D).sum()), int((bu & bb & D).sum())]
pl = lut(lambda n: n in PLANT and n not in ('vine','glow_lichen','seagrass','ladder','hanging_roots','torch','wall_torch'))[V]; soil = lut(lambda n: n in ('grass_block','dirt','coarse_dirt','podzol','rooted_dirt','moss_block','mud','farmland','gravel','sand','clay')); fl = np.zeros(V.shape, bool); fl[1:] = pl[1:] & ~soil[V[:-1]] & ~pl[:-1]; fl &= D; R['뜬 풀'] = [int(fl.sum()), dict(collections.Counter(nm[V[y,z,x]]+'/밑 '+nm[V[y-1,z,x]] for y,z,x in np.argwhere(fl)).most_common(6))]
# 물
src = (KV == 5); emp = KV == 0; leak = np.zeros(V.shape, bool)
for dy, dz, dx in ((-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)): leak |= src & np.roll(emp, (-dy,-dz,-dx), (0,1,2))
leak[:, [0,-1]] = False; leak[:, :, [0,-1]] = False; R['물 샐 자리(바뀐 열·둘레)'] = int((leak & nd.binary_dilation(D)).sum()); nw = (src & (KB != 5)).any(0); R['새 물 열'] = int(nw.sum())
def blobs(Q, mn):
    l, n = nd.label(Q, np.ones((3,3))); o = []
    for i, s in enumerate(nd.find_objects(l), 1):
        q = l[s] == i
        if q.sum() < mn: continue
        q = np.pad(q, 1); f = nd.binary_fill_holes(q); e = f & ~nd.binary_erosion(f); p = np.argwhere(e); ce = np.argwhere(f).mean(0); r = np.hypot(*(p-ce).T); per = sum(int((f != np.roll(f, 1, a)).sum()) for a in (0,1)); A_ = f.sum(); cv = np.linalg.eigvalsh(np.cov(np.argwhere(f).T)); o.append(dict(칸=int(q.sum()), 자리=(int(ce[1]+s[1].start-1+X0), int(ce[0]+s[0].start-1+Z0)), 흔들림=round(float(r.std()/r.mean()), 3), 원형도=round(float(4*np.pi*A_/(per*np.pi/4)**2), 3), 길쭉=round(float(np.sqrt(cv[1]/max(cv[0], .1))), 2), 네모채움=round(float(A_/((f.shape[0]-2)*(f.shape[1]-2))), 2)))
    return sorted(o, key=lambda a: -a['칸'])
R['못 모양'] = blobs(nw, 20); rk = rock[tv] & D & ~rock[tb]; R['새 바위 윗면 칸'] = int(rk.sum()); R['바위 덩어리(20↑)'] = blobs(nd.binary_closing(rk, iterations=1), 20); R['바위 재질'] = dict(collections.Counter(nm[tv[rk]].tolist()))
sh = nd.binary_dilation(nw) & ~nw; ys = int(round(np.median((NY-1-np.argmax(src[::-1], 0))[nw]))) if nw.any() else 0; R['물 윗면 / 물가 높이 차 / 깊이'] = [ys+Y0, {int(p): int(q) for p, q in zip(*np.unique((hv-ys)[sh], return_counts=True))}, {int(p): int(q) for p, q in zip(*np.unique((ys-hv)[nw], return_counts=True))}] if nw.any() else None
w3 = wb & ~wv; R['사라진 옛 물 열'] = int(w3.sum()); art = lut(lambda n: n.endswith(('_planks','_stairs','_slab','_bricks','_wall','_door','lantern','_fence')) or n in ('dirt_path','cobblestone','mossy_cobblestone','bricks','stone_bricks')); cc = c[np.isin(c[:, 3], np.nonzero(art)[0])]; R['덮거나 지운 길·건물 블록'] = dict(collections.Counter(nm[cc[:, 3]].tolist())); lw = lut(lambda n: n.endswith(('_log','_wood','_leaves'))); cc = c[lw[c[:, 3]]]; R['지운 옛 나무 블록'] = [len(cc), dict(collections.Counter(nm[cc[:, 3]].tolist()).most_common(5))]
json.dump(R, open(HERE/f'c1_{k}_결과.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
for a, b in R.items(): print(a, ':', b)
