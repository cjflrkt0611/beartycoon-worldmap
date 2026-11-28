p = 'C:/Users/처리/Desktop/베어타이쿤 월드맵/CLI작업장/Source/12-6_M6_보정설계.py'
s = open(p, encoding='utf8').read()


def rep(a, b):
    global s
    assert a in s, a[:70]
    s = s.replace(a, b, 1)


# 덧단은 2–3개만
rep("""    for i, z in enumerate(range(3792, 3785, -1)):          # 단 폭 2–3칸 섞기(4차)
        if z >= 3788 and rng.random() < 0.5: path.append((1742, z, 234 + i, 'stairs', 'north'))
    for i, x in enumerate(range(1742, 1748)):
        if rng.random() < 0.5: path.append((x, 3786, 241 + i, 'stairs', 'east'))""",
    """    zsel = int(rng.integers(3789, 3792)); i = 3792 - zsel            # 단 폭 2–3칸 섞기(5차: 덧단 3개 = 북행 1칸 + 동행 이어진 2칸)
    path.append((1742, zsel, 234 + i, 'stairs', 'north'))
    x0e = int(rng.integers(1743, 1746))
    for x in (x0e, x0e + 1): path.append((x, 3786, 241 + (x - 1742), 'stairs', 'east'))""")
# 턱: 마루 가장자리는 1칸짜리 끊긴 턱, 계단 서쪽은 1칸, 나머지 계단 옆은 2–3칸
rep("""    guard = (walk == -999) & (w4 > -999) & ~rim & (zz >= 3784) & (zz < 3800) & ((w4 - (Hn + 1)) > 4)
    Hn = np.where(guard, w8 + 1 + (ngd > 0.2), Hn)
    guard_pl = guard & nd.binary_dilation(PL, np.ones((3, 3), bool))
    par = guard & ~guard_pl                               # 계단 옆 턱(바닥까지 채움)""",
    """    gall = (walk == -999) & (w4 > -999) & ~rim & (zz >= 3784) & (zz < 3800) & ((w4 - (Hn + 1)) > 4)
    stw = np.full((H, W), -999); stw[pm] = pfeet[pm]; stw[PL] = -999
    st4 = nbmax(np.where(pm & (pfeet < 248), pfeet, -999), False)
    gst = gall & (st4 > -999)                             # 계단 구간 옆(걷다 미끄러지지 않게)
    gpl = gall & ~gst                                     # 마루 가장자리만 닿는 자리
    west = gst & (xx <= 1747) & (zz >= 3786)              # 전망을 가리는 서쪽 계단 턱 → 1칸
    tall = gst & ~west
    ncb = C.noise((H, W), 1.4, seed * 7 + 13, 1); ncb /= ncb.std()
    curb = gpl & (ncb > 0.0) & ~EXC                       # 마루 북·서 가장자리: 절반쯤 자리에만 1칸 턱(1–3칸 덩이)
    lb_, n_ = nd.label(curb, structure=np.ones((3, 3)))
    for i_ in range(1, n_ + 1):
        c_ = np.argwhere(lb_ == i_)
        for z_, x_ in c_[3:]: curb[z_, x_] = False
    Hn = np.where(tall, w8 + 1 + (ngd > 0.2), Hn)
    Hn = np.where(west & ~EXC, w8, Hn)                    # 옆 걷는 칸 발 높이와 같은 블록 = 1칸 턱
    Hn = np.where(curb, FL + 1, Hn)
    guard = tall | (west & ~EXC) | curb
    guard_pl = curb
    par = tall                                            # 계단 옆 높은 턱(바닥까지 채움)""")
rep("        Hn = np.where(r2 & (nb1 > -0.3), np.maximum(Hn, hp - 8 - np.rint(2 * np.clip(nb1, -1, 1) + 2).astype(int)), Hn)\n",
    "        if R2: Hn = np.where(r2 & (nb1 > -0.3), np.maximum(Hn, hp - 8 - np.rint(2 * np.clip(nb1, -1, 1) + 2).astype(int)), Hn)\n")
rep("pfeet=pfeet, spike=spike, lump=lump, guard=guard,", "pfeet=pfeet, spike=spike, lump=lump, guard=guard, curb=curb, tall=tall, west=west & ~EXC,")
# 낙하 검사는 계단 구간만
rep("    for a_, b_ in zip(*np.nonzero(walk > -999)):\n        f = int(walk[a_, b_])\n        for dz_, dx_ in ((1, 0), (-1, 0), (0, 1), (0, -1)):\n            a2, b2 = a_ + dz_, b_ + dx_",
    "    for a_, b_ in zip(*np.nonzero((walk > -999) & (walk < FL + 1))):\n        f = int(walk[a_, b_])\n        for dz_, dx_ in ((1, 0), (-1, 0), (0, 1), (0, -1)):\n            a2, b2 = a_ + dz_, b_ + dx_")
# 전망 재기
rep("def shape_checks(D):",
    """def view_open(S1, PL, far=24.0):
    \"\"\"마루 칸마다 눈높이에서 북서 90° 부채꼴(서→북) 수평선 46개 중 far 칸 안에 막히지 않는 비율.\"\"\"
    zs_, xs_ = np.nonzero(PL); out = []
    th = np.radians(np.arange(180, 271, 2)); dxs, dzs = np.cos(th), np.sin(th)
    for a_, b_ in zip(zs_, xs_):
        ex, ey, ez = b_ + EX0 + .5, FL + 1 + 1.62, a_ + EZ0 + .5
        open_ = np.ones(len(th), bool)
        for t in np.arange(0.3, far, 0.25):
            ix = np.floor(ex + dxs * t).astype(int) - X0; iz = np.floor(ez + dzs * t).astype(int) - Z0; iy = int(np.floor(ey)) - Y0
            open_ &= ~S1[iy, iz, ix]
        out.append(open_.mean())
    out = np.array(out)
    c = np.argmin(np.hypot(zs_ - zs_.mean(), xs_ - xs_.mean()))
    return float(out.mean()), float(out[c]), float(out.min())


def shape_checks(D):""")
# 주 고리: EXC·R2 로 다시 짓기
rep("start = int(sys.argv[1]) if len(sys.argv) > 1 else 1",
    "EXC = np.zeros((H, W), bool); R2 = False\nstart = int(sys.argv[1]) if len(sys.argv) > 1 else 1")
i = s.index("for seed in range(start, start + 400):");
new_loop = '''for seed in range(start, start + 400):
    done = False
    for r2 in (False, True):
        R2 = r2; EXC = np.zeros((H, W), bool)
        for attempt in range(8):
            D, why = build(seed)
            if D is None: break
            ov, ov2, faces, used = shape_checks(D)
            D, _ = build(seed, 2, matfix=used)
            ov, ov2, faces, used = shape_checks(D)
            vw = view_open(solid[D['V2']], D['PL'])
            print('씨앗', seed, '밑동 둘째 줄', r2, '시도', attempt, '넓이', D['area'], '처마', ov, '2칸↑ 처마', ov2, '5×5 수직면', faces, '계단 낙하 변', len(D['drops']), '전망(평균/가운데/최소)', [round(v, 2) for v in vw], flush=True)
            if ov2 or faces or D['drops']: break
            o, bad = check(D)
            print('   ', o, bad[:4], flush=True)
            if o['마루닿음'] != o['마루']: break
            if o['보임'] == 0 and o['뛰어보임'] == 0:
                if vw[1] >= 0.6 and vw[0] >= 0.6: done = True
                break
            # 바닥이 보이는 자리가 1칸 턱 꼭대기면 그 턱을 뺀다
            hit = False
            for x_, y_, z_ in bad:
                a_, b_ = z_ - EZ0, x_ - EX0
                if 0 <= a_ < H and 0 <= b_ < W and (D['curb'][a_, b_] or D['west'][a_, b_]): EXC[a_, b_] = True; hit = True
            if not hit: break
        if done: break
    if not done: continue
    ch2 = (D['V2'] != V)
    sub = (slice(200 - Y0, 262 - Y0), slice(EZ0 - Z0, EZ1 - Z0), slice(EX0 - X0, EX1 - X0))
    out_of = int(ch2.sum()) - int(ch2[sub].sum())
    print('바뀐 블록', int(ch2.sum()), '설계 상자 밖', out_of, '뾰족 바위', D['spike'], '난간 높이', collections.Counter(D['rh'][D['rim']].tolist()), '1칸 턱', int(D['curb'].sum()), '서쪽 계단 1칸 턱', int(D['west'].sum()), '계단 옆 높은 턱', int(D['tall'].sum()), '뺀 턱', int(EXC.sum()))
    assert out_of == 0
    np.savez_compressed(ED / 'M6_설계_보정.npz', vol_origin_xyz=np.array([EX0, 200, EZ0]), vol_before=V[sub], vol_after=D['V2'][sub], vol_keys=np.array(io.REG.keys),
                        plateau=D['PL'], rim=D['rim'], rim_h=D['rh'], guard=D['guard'], curb=D['curb'], tall=D['tall'], west=D['west'], pfeet=D['pfeet'], pm=D['pm'],
                        path=np.array([(x, z, f) for x, z, f, k, d in D['path']]), seed=np.array(seed), spike=np.array(D['spike'] or (0, 0)), view=np.array(vw))
    break
'''
s = s[:i] + new_loop
open(p, 'w', encoding='utf8').write(s)
print('ok')
