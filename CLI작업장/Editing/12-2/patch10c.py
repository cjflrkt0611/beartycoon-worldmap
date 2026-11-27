s = open('M10.py', encoding='utf8').read()
s = s.replace("    # ---- 보조 재질(잔디로", """    # 새 잔디–돌 경계가 가로·세로로 16칸 넘게 곧으면 9칸마다 3칸씩 엇갈리게 끊는다
    for _ in range(4):
        lab3 = np.zeros(G.shape, np.int8); lab3[conv] = 1; lab3[stone & ~conv] = 2; nfix = 0
        for ax in (0, 1):
            m = lab3 if ax == 0 else lab3.T; cv = conv if ax == 0 else conv.T; lk = ((dl <= 6.5) | art | d['trunk']); lk = lk if ax == 0 else lk.T
            for a_, b_ in ((1, 2), (2, 1)):
                ee = (m[1:] == a_) & (m[:-1] == b_); pad = np.zeros((ee.shape[0], ee.shape[1]+2), np.int8); pad[:, 1:-1] = ee; dd = np.diff(pad, axis=1)
                rs, cs = np.nonzero(dd == 1); L = np.nonzero(dd == -1)[1]-cs
                for i in np.nonzero(L >= 13)[0]:
                    r, c0 = rs[i], cs[i]; srow = r if b_ == 2 else r+1      # 돌 쪽 줄
                    for c in range(c0+5, c0+L[i]-3, 9):
                        seg = slice(c, c+3+(c % 2))
                        if not lk[srow, seg].any(): cv[srow, seg] = True; nfix += 1
                        else: cv[(r+1 if b_ == 2 else r), seg] = False; nfix += 1
        if nfix == 0: break
    # ---- 보조 재질(잔디로""")
open('M10.py', 'w', encoding='utf8').write(s)
