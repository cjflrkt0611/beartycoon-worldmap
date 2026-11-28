p = 'C:/Users/처리/Desktop/베어타이쿤 월드맵/CLI작업장/Source/12-6_M6_서봉정상.py'
s = open(p, encoding='utf8').read()


def rep(a, b):
    global s
    assert a in s, a[:70]
    s = s.replace(a, b, 1)


rep("C.DST = C.ROOT / '월드/정본작업본_12-6/region'",
    "C.SRC = C.ROOT.parent / 'output/월드정본/BearTycoon_W07_건축배치_정본_20261128_0100/dimensions/minecraft/overworld/region'   # 4차부터 새 기준\nC.DST = C.ROOT / '월드/정본작업본_12-6/region'")
rep("print('처마(밑이 빈 새 고체)', int(ov_.sum()), '· 2칸 이상 내민 처마', int((ov_ & ~nbl_).sum()))",
    """nb4_ = np.zeros_like(A_)
for ax_, sh_ in ((1, 1), (1, -1), (2, 1), (2, -1)): nb4_ |= np.roll(A_, sh_, ax_)
nb4l_ = np.zeros_like(A_); nb4l_[1:] = nb4_[:-1]
print('처마(밑이 빈 새 고체)', int(ov_.sum()), '· 2칸 이상 내민 처마', int((ov_ & ~nbl_).sum()), '· 대각으로만 받쳐진 처마(밑 층 4방 이웃이 모두 빔)', int((ov_ & ~nb4l_).sum()))
out['대각처마'] = int((ov_ & ~nb4l_).sum())
# 5×5 민면(새 블록이 절반 넘게 낀 드러난 수직면)
faces_ = []
for ax_, sh_, nm_ in ((2, 1, '동'), (2, -1, '서'), (1, 1, '남'), (1, -1, '북')):
    ex_ = A_ & ~np.roll(A_, -sh_, ax_)
    for i_ in range(1, A_.shape[ax_] - 1):
        pa_ = ex_[:, :, i_] if ax_ == 2 else ex_[:, i_, :]
        if pa_.sum() < 25: continue
        pn_ = (new_[:, :, i_] if ax_ == 2 else new_[:, i_, :]) & pa_
        full_ = nd.uniform_filter(pa_.astype(np.float32), 5, mode='constant') > 0.999
        cn_ = nd.uniform_filter(pn_.astype(np.float32), 5, mode='constant') * 25
        if (full_ & (cn_ >= 13)).any(): faces_.append((nm_, int(i_ + (OX if ax_ == 2 else OZ))))
print('5×5 민면(새 블록 13칸↑ 낀 것)', len(faces_), faces_)
out['민면5x5'] = faces_
# 낙하: 걷는 칸(마루·계단)에서 4방 이웃으로 4칸 넘게 떨어지는 변
if 'pfeet' in DZ.files:
    walk_ = np.full(DZ['plateau'].shape, -999); walk_[DZ['plateau']] = 248; walk_[DZ['pm']] = DZ['pfeet'][DZ['pm']]
    drops_ = []; dmax_ = 0
    for a_, b_ in zip(*np.nonzero(walk_ > -999)):
        f_ = int(walk_[a_, b_])
        for dz_, dx_ in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            col_ = A_[:, a_ + dz_, b_ + dx_]
            if col_[f_ - OY] or col_[f_ + 1 - OY]: continue
            bl_ = np.nonzero(col_[:f_ - OY])[0]; d_ = f_ - (int(bl_.max()) + OY + 1) if len(bl_) else 99
            dmax_ = max(dmax_, d_)
            if d_ > 4: drops_.append((int(b_ + OX), f_, int(a_ + OZ), d_))
    print('걷는 칸', int((walk_ > -999).sum()), '· 4칸 넘게 떨어지는 변', len(drops_), drops_[:5], '· 가장 큰 낙하', dmax_)
    out['낙하'] = dict(변=len(drops_), 최대=dmax_)
    gd_ = DZ['guard']; print('낙하 막는 바위 턱 칸', int(gd_.sum()))""")
rep("fpts, nfloor = M.floor_points(V0, nm); print('보스 바닥 칸', nfloor, '검사 점', len(fpts))",
    """fpts, nfloor = M.floor_points(V0, nm)
_S0 = solid[V0]; _gy = (V0.shape[0] - 1 - np.argmax(_S0[::-1], 0)) + M.Y0
_zz, _xx = np.mgrid[M.Z0:M.Z1, M.X0:M.X1]
_gm = (_xx >= 1760) & (_xx <= 1800) & (_zz < 3804) & (_zz >= 3720) & (_gy == 64) & (_xx % 2 == 0) & (_zz % 2 == 0)
_p = np.stack([_xx[_gm] + .5, np.full(int(_gm.sum()), 65.0), _zz[_gm] + .5], 1)
fpts = np.concatenate([fpts, (_p + [0, 1.5, 0]).astype(np.float32), (_p + [0, 3.0, 0]).astype(np.float32)])
print('보스 바닥 칸', nfloor, '+ 북쪽 골 바닥', int(_gm.sum()), '열 · 검사 점', len(fpts))""")
rep("    vis[chk] = M.sightcheck(S1, eyes[chk], fpts); visj[chk] = M.sightcheck(S1, eyes[chk] + np.array([0, 1.25, 0], np.float32), fpts)",
    """    for ox_, oz_ in ((0, 0), (.45, .45), (.45, -.45), (-.45, .45), (-.45, -.45)):       # 칸 가운데 + 네 귀
        e2_ = eyes[chk] + np.array([ox_, 0, oz_], np.float32)
        vis[chk] += M.sightcheck(S1, e2_, fpts); visj[chk] += M.sightcheck(S1, e2_ + np.array([0, 1.25, 0], np.float32), fpts)""")
rep("((1697.5, 222, 3802.5), (1748, 244, 3792), '서쪽 멀리(50칸) 아래에서 본 실루엣')",
    "((1748.5, 249.62, 3787.5), (1740, 247, 3787), '계단 끝에서 서쪽(낙하 막는 턱)'), ((1740.5, 235.62, 3794.5), (1746, 240, 3786), '입구에서 동쪽 계단 밑 벽'), ((1697.5, 222, 3802.5), (1748, 244, 3792), '서쪽 멀리(50칸) 아래에서 본 실루엣')")
open(p, 'w', encoding='utf8').write(s)
print('ok')
