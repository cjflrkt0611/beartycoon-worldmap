p = 'C:/Users/처리/Desktop/베어타이쿤 월드맵/CLI작업장/Source/12-6_M6_서봉정상.py'
s = open(p, encoding='utf8').read()


def rep(a, b):
    global s
    assert a in s, a[:70]
    s = s.replace(a, b, 1)


rep("""            if d_ > 4: drops_.append((int(b_ + OX), f_, int(a_ + OZ), d_))
    print('걷는 칸', int((walk_ > -999).sum()), '· 4칸 넘게 떨어지는 변', len(drops_), drops_[:5], '· 가장 큰 낙하', dmax_)
    out['낙하'] = dict(변=len(drops_), 최대=dmax_)
    gd_ = DZ['guard']; print('낙하 막는 바위 턱 칸', int(gd_.sum()))""",
    """            if d_ > 4: drops_.append((int(b_ + OX), f_, int(a_ + OZ), d_))
    st_ = [d for d in drops_ if d[1] < 248]; pl_d = [d for d in drops_ if d[1] >= 248]
    print('걷는 칸', int((walk_ > -999).sum()), '· 계단 구간에서 4칸 넘게 떨어지는 변', len(st_), st_[:5], '· 마루 가장자리에서 4칸 넘게 떨어지는 변(허용)', len(pl_d), '가장 큰', max([d[3] for d in pl_d] + [0]))
    out['낙하'] = dict(계단변=len(st_), 마루변=len(pl_d), 마루최대=max([d[3] for d in pl_d] + [0]))
    if 'curb' in DZ.files:
        print('턱: 마루 가장자리 1칸', int(DZ['curb'].sum()), '· 계단 서쪽 1칸', int(DZ['west'].sum()), '· 계단 옆 높은(2–3칸)', int(DZ['tall'].sum()))
        out['턱'] = dict(마루1칸=int(DZ['curb'].sum()), 계단서쪽1칸=int(DZ['west'].sum()), 계단옆높은=int(DZ['tall'].sum()))
    # 전망: 마루 칸마다 눈높이 수평선(북서 90°, 2° 간격 46개)이 24칸 안에 막히지 않는 비율
    PLv = DZ['plateau']; zs_v, xs_v = np.nonzero(PLv); th_ = np.radians(np.arange(180, 271, 2)); vals_ = []
    Bv = C.Box(OX - 30, OZ - 30, OX + NX + 30, OZ + NZ + 30, OY, OY + NY); Sv = kd_[Bv.V] >= 4
    for a_, b_ in zip(zs_v, xs_v):
        ex_, ey_, ez_ = b_ + OX + .5, 248 + 1.62, a_ + OZ + .5; op_ = np.ones(len(th_), bool)
        for t_ in np.arange(0.3, 24.0, 0.25):
            ix_ = np.floor(ex_ + np.cos(th_) * t_).astype(int) - (OX - 30); iz_ = np.floor(ez_ + np.sin(th_) * t_).astype(int) - (OZ - 30)
            op_ &= ~Sv[int(ey_) - OY, iz_, ix_]
        vals_.append(op_.mean())
    vals_ = np.array(vals_); c_ = int(np.argmin(np.hypot(zs_v - zs_v.mean(), xs_v - xs_v.mean())))
    print('전망(북서 90° 수평선이 24칸 안에 안 막히는 비율): 마루 평균', round(float(vals_.mean()), 2), '가운데 칸', round(float(vals_[c_]), 2), '최소', round(float(vals_.min()), 2), '· 60%↑인 마루 칸', int((vals_ >= 0.6).sum()), '/', len(vals_))
    out['전망'] = dict(평균=round(float(vals_.mean()), 2), 가운데=round(float(vals_[c_]), 2), 최소=round(float(vals_.min()), 2), 칸60=int((vals_ >= 0.6).sum()))""")
rep("((1748.5, 249.62, 3787.5), (1740, 247, 3787), '계단 끝에서 서쪽(낙하 막는 턱)')",
    "((1748.5, 249.62, 3787.5), (1740, 247, 3787), '계단 끝에서 서쪽'), ((1748.5, 249.62, 3791.5), (1748.5, 248, 3760), '마루에서 북쪽'), ((1748.5, 249.62, 3791.5), (1715, 248, 3791.5), '마루에서 서쪽'), ((1748.5, 249.62, 3791.5), (1722, 248, 3765), '마루에서 북서쪽')")
open(p, 'w', encoding='utf8').write(s)
print('ok')
