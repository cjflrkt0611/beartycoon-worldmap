p = 'C:/Users/처리/Desktop/베어타이쿤 월드맵/CLI작업장/Source/12-9_M10_검사.py'
s = open(p, encoding='utf8').read()


def rep(a, b):
    global s
    assert a in s, a[:60]
    s = s.replace(a, b, 1)


rep("    st = collections.Counter(); regs = {}; pairs = collections.Counter(); newbio = collections.Counter(); afterkeys = collections.Counter()",
    "    st = collections.Counter(); regs = {}; pairs = collections.Counter(); newbio = collections.Counter(); afterkeys = collections.Counter()\n    DEC = np.load(ED / '결정.npz'); deccol = (DEC['top'] > 0) | (DEC['cover'] > 0); G84 = A.load_map(ED / '기준지도2.npz')['g'] >= 84")
rep("                rs['설계가 바꾸는 열 밖 블록'] += int((~inb).sum()) + int((~D['changed'][wz[inb] - OZ, wx[inb] - OX]).sum())\n                rs['M15 상자 안 블록'] += int(((wx >= A.M15[0]) & (wx < A.M15[1]) & (wz >= A.M15[2]) & (wz < A.M15[3])).sum())",
    "                m15 = (wx >= A.M15[0]) & (wx < A.M15[1]) & (wz >= A.M15[2]) & (wz < A.M15[3])\n                rs['결정한 열 밖 블록(M15 상자 제외)'] += int((~inb & ~m15).sum()) + int((~deccol[wz[inb] - OZ, wx[inb] - OX] & ~m15[inb]).sum())\n                rs['M15 상자 안 블록(M15 몫)'] += int(m15.sum())\n                rs['지면 Y84 이상 열에서 바뀐 블록'] += int(G84[wz[inb] - OZ, wx[inb] - OX].sum())\n                d_m10 = d.copy(); d_m10[ys[m15], zs[m15], xs[m15]] = False")
rep("                rs['물·용암 칸 변경'] += int((d & (k0 == 1)).sum()); rs['새 유체'] += int((d & (k1 == 1)).sum())",
    "                rs['물·용암 칸 변경(M15 상자 밖)'] += int((d_m10 & (k0 == 1)).sum()); rs['용암 칸 변경(M15 상자 안)'] += int((d & ~d_m10 & (k0 == 1)).sum()); rs['새 유체'] += int((d & (k1 == 1)).sum())")
rep("                rs['지면 높이 바뀐 열'] += int((g0 != g1).sum())", "                rs['지면 높이 바뀐 열(M15 암반 포함)'] += int((g0 != g1).sum())")
rep("                rs['새 고체 밑 공기'] += int((d & (k1 >= 4) & ba & ~((k0 >= 4))).sum())",
    "                rs['새 고체 밑 공기'] += int((d & (k1 >= 4) & ba & ~((k0 >= 4))).sum())\n                t3 = np.zeros_like(d)\n                for dy_ in (1, 2, 3): t3[:-dy_] |= (k0[dy_:] == 3)\n                rs['나무 밑 3칸 안 변경'] += int((d & t3).sum())")
rep("                    if not (OX <= wx < OX + W and OZ <= wz < OZ + H) or not (D['biome_changed'][(wz - OZ) // 4, (wx - OX) // 4]): rs['바이옴: 설계 칸 밖'] += 1",
    "                    if not (OX <= wx < OX + W and OZ <= wz < OZ + H) or not (DEC['bfinal'][(wz - OZ) // 4, (wx - OX) // 4]): rs['바이옴: 결정한 칸 밖'] += 1")
rep("    if not (ED / '후지도.npz').exists(): A.scan_world(Dir(), ED / '후지도.npz')\n    M0 = A.load_map(ED / '기준지도.npz'); M1 = A.load_map(ED / '후지도.npz')",
    "    A.scan_world(Dir(), ED / '후지도2.npz')\n    M0 = A.load_map(ED / '기준지도2.npz'); M1 = A.load_map(ED / '후지도2.npz')")
rep("    sa = A.DN[D['surf_after']]\n    ap = Dc['apply']\n    res = {}\n    res['설계 일치'] = dict(적용칸=int(ap.sum()), 일치=int((g1n[ap] == sa[ap]).sum()), 적용안한_설계칸=int((D['changed'] & ~ap).sum()), 설계밖에서_지표바뀐칸=int(((g0n != g1n) & ~D['changed']).sum()), 높이바뀐열=int((M0['g'] != M1['g']).sum()))",
    "    sa = Dc['surf']\n    ap = Dc['apply']\n    zz_, xx_ = np.mgrid[OZ:OZ + H, OX:OX + W]; inM = (xx_ >= A.M15[0]) & (xx_ < A.M15[1]) & (zz_ >= A.M15[2]) & (zz_ < A.M15[3])\n    res = {}\n    res['결정 일치'] = dict(통계=dict(Dc['st']), 적용칸=int(ap.sum()), 일치=int((g1n[ap] == sa[ap]).sum()), 결정밖에서_지표바뀐칸_M15상자제외=int(((g0n != g1n) & ~ap & ~inM).sum()), 높이바뀐열_M15상자제외=int(((M0['g'] != M1['g']) & ~inM).sum()), Y84이상_지표바뀐열=int(((g0n != g1n) & (M0['g'] >= 84)).sum()), Y84이상_덮개바뀐열=int(((M0['up'] != M1['up']) & (M0['g'] >= 84)).sum()))")
rep("    print(res['설계 일치'])", "    print(res['결정 일치'])")
rep("    res['곧은 16칸↑ 경계(개수, 최장)'] = dict(새잔디=c12.straight_runs(newg, 16), 새응회암=c12.straight_runs(newt, 16), 바이옴바뀐칸_4x4=c12.straight_runs(bch, 8)); print(res['곧은 16칸↑ 경계(개수, 최장)'])",
    "    Gm = (g1n == 'grass_block') & ~M1['wet']; Rm = np.isin(g1n, A.ROCK + ['tuff']) & ~M1['wet']\n    se = A.straight_edges(Gm, Rm, nd.binary_dilation(g0n != g1n, iterations=1))\n    res['곧은 16칸↑ 잔디|바위 경계(바뀐 칸 옆)'] = [((r_ + OX, a_ + OZ) if T_ else (a_ + OX, r_ + OZ)) + (b_ - a_, '남북' if T_ else '동서') for T_, r_, a_, b_ in se]; print('곧은 16칸↑ 잔디|바위 경계', res['곧은 16칸↑ 잔디|바위 경계(바뀐 칸 옆)'])\n    res['곧은 16칸↑ 경계(개수, 최장)'] = dict(새응회암=c12.straight_runs(newt, 16), 바이옴바뀐칸_4x4=c12.straight_runs(bch, 8)); print(res['곧은 16칸↑ 경계(개수, 최장)'])")
rep("    res['덮개'] = dict(새잔디_창백한정원=round(100 * float(cov[newg & (bA == 'pale_garden')].mean()), 2), 새잔디_초원그밖=round(100 * float(cov[newg & (bA != 'pale_garden')].mean()), 2),",
    "    og = (g0n == 'grass_block') & (g1n == 'grass_block') & ~M0['wet']; cov0 = kind[M0['up']] == 2\n    edge_new = newg & nd.binary_dilation(og, iterations=6); edge_old = og & nd.binary_dilation(newg, iterations=6)\n    res['덮개 경계 6칸(새 잔디 / 맞닿은 원래 잔디)'] = {b_: [round(100 * float(cov[edge_new & (bA == b_)].mean()), 1), round(100 * float(cov0[edge_old & (bA == b_)].mean()), 1)] for b_ in ('pale_garden', 'windswept_hills', 'meadow')}; print(res['덮개 경계 6칸(새 잔디 / 맞닿은 원래 잔디)'])\n    bmask = bA == 'meadow'; bl = nd.binary_dilation(bmask, iterations=8) & nd.binary_dilation(bA == 'pale_garden', iterations=8)\n    res['초원|정원 경계 8칸 새 잔디 덮개(초원 쪽 / 정원 쪽)'] = [round(100 * float(cov[newg & bl & bmask].mean()), 1), round(100 * float(cov[newg & bl & (bA == 'pale_garden')].mean()), 1)]; print(res['초원|정원 경계 8칸 새 잔디 덮개(초원 쪽 / 정원 쪽)'])\n    res['덮개'] = dict(새잔디_창백한정원=round(100 * float(cov[newg & (bA == 'pale_garden')].mean()), 2), 새잔디_초원그밖=round(100 * float(cov[newg & (bA != 'pale_garden')].mean()), 2),")
rep("    tps.append(tp(560, 1000, '창백한 정원이 남은 곳'))",
    "    tps.append(tp(560, 1000, '창백한 정원이 남은 곳')); tps.append(tp(690, 1090, 'Y84 이상 되돌린 곳')); tps.append(tp(955, 441, '눈 밑(되돌림)')); tps.append(tp(1887, 1879, '반점 정리한 곳')); tps.append(tp(424, 1700, '굽힌 자갈 선')); tps.append(tp(296, 1000, '서쪽 테두리 띠'))")
rep("    M0 = A.load_map(ED / '기준지도.npz'); M1 = A.load_map(ED / '후지도.npz')\n    names = np.array(io.REG.names); kind = A.kinds()\n    bn = np.array([A.short(n) for n in io.BIO.names] + ['?'])\n    GRASS",
    "    M0 = A.load_map(ED / '기준지도2.npz'); M1 = A.load_map(ED / '후지도2.npz')\n    names = np.array(io.REG.names); kind = A.kinds()\n    bn = np.array([A.short(n) for n in io.BIO.names] + ['?'])\n    GRASS")
rep("for (x, z, yaw_to) in ((1100, 1700, (1100, 1500)), (560, 1000, (700, 1000)), (1180, 1955, (1180, 1800)), (1150, 1640, (1250, 1560))):",
    "for (x, z, yaw_to) in ((1100, 1700, (1100, 1500)), (560, 1000, (700, 1000)), (1180, 1955, (1180, 1800)), (1150, 1640, (1250, 1560)), (640, 1090, (760, 1090)), (263, 1180, (300, 1100))):")
open(p, 'w', encoding='utf8').write(s)
print('ok')
