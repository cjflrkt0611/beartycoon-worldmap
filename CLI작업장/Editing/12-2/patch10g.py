s = open('M10b.py', encoding='utf8').read()
s = s.replace("'작은안': dict(rimkeep=0.40, bay=340, cape=160,", "'작은안': dict(rimkeep=0.40, bay=250, cape=130,")
s = s.replace("bay = core & pale & (din < bayw) & flatlow & ~lavaq", "bay = core & pale & (din < bayw) & flatlow")
s = s.replace("    bad = (B2 != B) & ~np.isin(B2,", """    # 새 경계가 가로·세로로 7칸(28블록) 넘게 곧으면 5칸마다 3칸×2칸씩 엇갈리게 끊는다
    PG = ID['pale_garden']
    for _ in range(4):
        nfix = 0
        for ax in (0, 1):
            Bv = B2 if ax == 0 else B2.T; Bo = B if ax == 0 else B.T; fl = flatlow if ax == 0 else flatlow.T; lk = locked if ax == 0 else locked.T
            m = Bv == PG
            for sg in (True, False):
                ee = (m[1:] != m[:-1]) & (m[1:] == sg) & ((Bv[1:] != Bo[1:]) | (Bv[:-1] != Bo[:-1]))
                pad = np.zeros((ee.shape[0], ee.shape[1]+2), np.int8); pad[:, 1:-1] = ee; dd = np.diff(pad, axis=1)
                rs, cs = np.nonzero(dd == 1); L = np.nonzero(dd == -1)[1]-cs
                for i in np.nonzero(L >= 7)[0]:
                    r, c0 = rs[i], cs[i]; prow = (r+1) if sg else r; orow = r if sg else (r+1)     # 창백한 정원 쪽 줄 / 반대쪽 줄
                    step = -1 if not sg else 1
                    for j, c in enumerate(range(c0+2, c0+L[i]-2, 5)):
                        seg = slice(c, c+3)
                        rows = [prow, prow+step] if j % 2 == 0 else [orow, orow-step]
                        val = Bv[orow, c] if j % 2 == 0 else PG
                        for rr_ in rows:
                            if 0 <= rr_ < Bv.shape[0]:
                                okc = fl[rr_, seg] & ~lk[rr_, seg]; Bv[rr_, seg] = np.where(okc, val, Bv[rr_, seg]); nfix += 1
        if nfix == 0: break
    bad = (B2 != B) & ~np.isin(B2,""")
s = s.replace("새경계만_곧은32칸이상=straight_runs(ch & nd.binary_erosion(Dz['core'] | nd.binary_dilation(Dz['core'], iterations=80), iterations=2) & ~(nd.binary_dilation(~Dz['core']) & Dz['core']), 8),", "")
open('M10b.py', 'w', encoding='utf8').write(s)
