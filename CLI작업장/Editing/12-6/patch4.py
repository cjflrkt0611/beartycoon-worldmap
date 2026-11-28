p = 'C:/Users/처리/Desktop/베어타이쿤 월드맵/CLI작업장/Source/12-6_M6_보정설계.py'
s = open(p, encoding='utf8').read()


def rep(a, b):
    global s
    assert a in s, a[:70]
    s = s.replace(a, b, 1)


rep("V = C.Box(M.X0, M.Z0, M.X1, M.Z1, M.Y0, M.Y1, src=True).V",
    "C.SRC = C.ROOT.parent / 'output/월드정본/BearTycoon_W07_건축배치_정본_20261128_0100/dimensions/minecraft/overworld/region'   # 4차: 새 기준\nV = C.Box(M.X0, M.Z0, M.X1, M.Z1, M.Y0, M.Y1, src=True).V")
rep("R0, st0 = M.reach(S0, np.zeros_like(S0), water[V], SEED, BOX)",
    """_gy = (V.shape[0] - 1 - np.argmax(S0[::-1], 0)) + Y0
_zz, _xx = np.mgrid[Z0:M.Z1, X0:M.X1]
_gm = (_xx >= 1760) & (_xx <= 1800) & (_zz < 3804) & (_zz >= 3720) & (_gy == 64) & (_xx % 2 == 0) & (_zz % 2 == 0)
_p = np.stack([_xx[_gm] + .5, np.full(int(_gm.sum()), 65.0), _zz[_gm] + .5], 1)
fpts = np.concatenate([fpts, (_p + [0, 1.5, 0]).astype(np.float32), (_p + [0, 3.0, 0]).astype(np.float32)]); print('북쪽 골 바닥 과녁', int(_gm.sum()) * 2, '점 추가, 과녁 합계', len(fpts))
R0, st0 = M.reach(S0, np.zeros_like(S0), water[V], SEED, BOX)""")
rep("    pm = np.zeros((H, W), bool); pfeet = np.zeros((H, W), np.int32)\n    for x, z, f, k, d in path:",
    """    for i, z in enumerate(range(3792, 3785, -1)):          # 단 폭 2–3칸 섞기(4차)
        if z >= 3788 and rng.random() < 0.5: path.append((1742, z, 234 + i, 'stairs', 'north'))
    for i, x in enumerate(range(1742, 1748)):
        if rng.random() < 0.5: path.append((x, 3786, 241 + i, 'stairs', 'east'))
    pm = np.zeros((H, W), bool); pfeet = np.zeros((H, W), np.int32)
    for x, z, f, k, d in path:""")
rep("    cap_reg = PL | rim | lump\n",
    """    # --- 4차: 낙하 막는 바위 턱. 걷는 칸(마루·계단) 옆 열이 4칸 넘게 낮으면 그 열을 '옆 걷는 칸 중 가장 높은 발 높이 + 2~3'까지 올린다(올라설 수 없게)
    walk = np.full((H, W), -999); walk[PL] = FL + 1; walk[pm] = pfeet[pm]

    def nbmax(a, eight):
        o = np.full(a.shape, -999)
        for dz_ in (-1, 0, 1):
            for dx_ in (-1, 0, 1):
                if (dz_ == 0 and dx_ == 0) or (not eight and dz_ and dx_): continue
                o = np.maximum(o, np.roll(np.roll(a, dz_, 0), dx_, 1))
        return o
    ngd = C.noise((H, W), 1.7, seed * 7 + 11, 1)
    w4, w8 = nbmax(walk, False), nbmax(walk, True)
    guard = (walk == -999) & (w4 > -999) & ~rim & (zz >= 3784) & (zz < 3800) & ((w4 - (Hn + 1)) > 4)
    Hn = np.where(guard, w8 + 1 + (ngd > 0.2), Hn)
    guard_pl = guard & nd.binary_dilation(PL, np.ones((3, 3), bool))
    par = guard & ~guard_pl                               # 계단 옆 턱(바닥까지 채움)
    if par.any():                                         # 밑동 넓히기: 계단 옆 턱 바깥 두 줄을 낮은 덩이로(민벽을 끊음)
        dpar, (pz, px) = nd.distance_transform_edt(~par, return_indices=True)
        hp = Hn[pz, px]
        nb1 = C.noise((H, W), 1.6, seed * 7 + 12, 1); nb1 /= nb1.std()
        free = (walk == -999) & ~guard & ~rim & ~PL & ~lump & (zz >= 3786) & (zz < 3800) & ~apron
        r1 = free & (dpar > 0) & (dpar < 1.5); r2 = free & (dpar >= 1.5) & (dpar < 2.6)
        Hn = np.where(r1, np.maximum(Hn, hp - 3 - np.rint(1.5 * np.clip(nb1, -1, 1) + 1.5).astype(int)), Hn)
        Hn = np.where(r2 & (nb1 > -0.3), np.maximum(Hn, hp - 8 - np.rint(2 * np.clip(nb1, -1, 1) + 2).astype(int)), Hn)
    cap_reg = PL | rim | lump | guard_pl
""")
i = s.index("        ok = np.zeros((H, W), bool)\n        for dz_ in (-1, 0, 1):"); j = s.index("        need = cap_reg & (bot > G + 1) & ~ok")
blk = s[i:j].replace("                if dz_ == 0 and dx_ == 0: continue", "                if (dz_ == 0) == (dx_ == 0): continue          # 4방향(면)으로만 받침을 인정")
s = s[:i] + blk + s[j:]
rep("    return dict(V2=V2, PL=PL, rim=rim, rh=rh, Hn=Hn, path=path, pm=pm, spike=spike, lump=lump, mir=mir, circ=circ, area=area, mat=mat), None",
    "    return dict(V2=V2, PL=PL, rim=rim, rh=rh, Hn=Hn, path=path, pm=pm, pfeet=pfeet, spike=spike, lump=lump, guard=guard, mir=mir, circ=circ, area=area, mat=mat), None")
rep("    eyes = np.stack([Xw + .5, Yf + 1.62, Zw + .5], 1).astype(np.float32)[chk]\n    vis = M.sightcheck(S1, eyes, fpts); visj = M.sightcheck(S1, eyes + np.array([0, 1.25, 0], np.float32), fpts)",
    """    eyes = np.stack([Xw + .5, Yf + 1.62, Zw + .5], 1).astype(np.float32)[chk]
    vis = np.zeros(len(eyes), np.int32); visj = np.zeros(len(eyes), np.int32)
    for ox_, oz_ in ((0, 0), (.45, .45), (.45, -.45), (-.45, .45), (-.45, -.45)):     # 칸 가운데 + 네 귀
        e2 = eyes + np.array([ox_, 0, oz_], np.float32)
        vis += M.sightcheck(S1, e2, fpts); visj += M.sightcheck(S1, e2 + np.array([0, 1.25, 0], np.float32), fpts)""")
rep("    used = (D['V2'][sub] != V[sub]).any(0)\n    return int(ov.sum()), int(ov2.sum()), faces, used",
    """    used = (D['V2'][sub] != V[sub]).any(0)
    faces = 0
    for ax, sh in ((2, 1), (2, -1), (1, 1), (1, -1)):
        ex = A & ~np.roll(A, sh, ax)
        for i in range(1, A.shape[ax] - 1):
            pa = ex[:, :, i] if ax == 2 else ex[:, i, :]
            if pa.sum() < 25: continue
            pn = (new[:, :, i] if ax == 2 else new[:, i, :]) & pa
            full = nd.uniform_filter(pa.astype(np.float32), 5, mode='constant') > 0.999
            cntn = nd.uniform_filter(pn.astype(np.float32), 5, mode='constant') * 25
            faces += int((full & (cntn >= 13)).any())
    walk = np.full((H, W), -999); walk[D['PL']] = FL + 1; walk[D['pm']] = D['pfeet'][D['pm']]
    drops = []
    for a_, b_ in zip(*np.nonzero(walk > -999)):
        f = int(walk[a_, b_])
        for dz_, dx_ in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            a2, b2 = a_ + dz_, b_ + dx_
            col = A[:, a2, b2]
            if col[f - 200] or col[f + 1 - 200]: continue
            below = np.nonzero(col[:f - 200])[0]
            d = f - (int(below.max()) + 200 + 1) if len(below) else 99
            if d > 4: drops.append((int(b_ + EX0), f, int(a_ + EZ0), dz_, dx_, d))
    D['drops'] = drops
    return int(ov.sum()), int(ov2.sum()), faces, used""")
rep("    print('씨앗', seed, '넓이', D['area'], '처마', ov, '2칸↑ 처마', ov2, '5×5 수직면', faces, flush=True)\n    if ov2 or faces: continue",
    "    print('씨앗', seed, '넓이', D['area'], '처마', ov, '2칸↑ 처마', ov2, '5×5 수직면', faces, '4칸 넘는 낙하 변', len(D['drops']), D['drops'][:3], flush=True)\n    if ov2 or faces or D['drops']: continue")
rep("plateau=D['PL'], rim=D['rim'], rim_h=D['rh'],", "plateau=D['PL'], rim=D['rim'], rim_h=D['rh'], guard=D['guard'], pfeet=D['pfeet'], pm=D['pm'],")
open(p, 'w', encoding='utf8').write(s)
print('ok')
