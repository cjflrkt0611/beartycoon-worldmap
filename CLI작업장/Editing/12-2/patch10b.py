s = open('M10.py', encoding='utf8').read()
s = s.replace("(nc > 0.64)", "(nc > 0.725)").replace("(nd_ > 0.66)", "(nd_ > 0.74)").replace("(ne > 0.72)", "(ne > 0.80)")
s = s.replace("    R['검사'] = dict(곧은경계16칸이상=straight_runs(conv),", """    def new_straight(minlen=16):
        lab3 = np.zeros(G.shape, np.int8); lab3[conv] = 1; lab3[stone & ~conv] = 2; cnt = 0; best = 0
        for ax in (0, 1):
            m = lab3 if ax == 0 else lab3.T
            for a_, b_ in ((1, 2), (2, 1)):
                ee = (m[1:] == a_) & (m[:-1] == b_); pad = np.zeros((ee.shape[0], ee.shape[1]+2), np.int8); pad[:, 1:-1] = ee; dd = np.diff(pad, axis=1)
                L = np.nonzero(dd == -1)[1]-np.nonzero(dd == 1)[1]
                if len(L): cnt += int((L >= minlen).sum()); best = max(best, int(L.max()))
        return cnt, best
    kept = stone & ~conv; lab, k2 = nd.label(kept); sz2 = np.bincount(lab.ravel()); tiny = (sz2[lab] <= 3) & kept
    ga = ((gn == ID['grass_block']) & land) | conv; lab, k3 = nd.label(ga); sz3 = np.bincount(lab.ravel()); tinyg = (sz3[lab] <= 3) & conv
    R['검사'] = dict(곧은경계16칸이상=straight_runs(conv), 새로생긴_잔디돌경계_곧은16칸이상=new_straight(), 남은돌_1_3칸점=dict(용암6칸안=int(nd.label(tiny & (dl <= 6.5))[1]), 그밖=int(nd.label(tiny & ~(dl <= 6.5))[1])), 새잔디_1_3칸점=int(nd.label(tinyg)[1]),""")
open('M10.py', 'w', encoding='utf8').write(s)
