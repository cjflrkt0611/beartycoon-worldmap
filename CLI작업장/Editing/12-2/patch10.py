s = open('M10.py', encoding='utf8').read()
s = s.replace("    stone = (gn == ID['stone']) & land & T\n", "    dT = nd.distance_transform_edt(~T)                     # 범위 밖으로는 잡음 따라 0–70칸까지만 번지게(네모 가장자리 선 방지)\n    TS = T | (dT < 70*nc)\n    stone = (gn == ID['stone']) & land & TS\n")
s = s.replace("    conv |= small\n", """    conv |= small
    for _ in range(3):      # 1–11칸 점 정리: 잔디 속 돌 점은 잔디로, 돌 속 잔디 점은 돌 그대로
        rest = stone & ~conv
        conv |= rest & ~drop_small(rest, 12) & ~(dl <= 6.5) & ~art & ~d['trunk']
        ga = ((gn == ID['grass_block']) & land) | conv
        conv &= drop_small(ga, 12)
""")
s = s.replace("(nc > 0.80) & (dk < 26+30*na)", "(nc > 0.64) & (dk < 30+40*na)").replace("(nd_ > 0.80) & (rel < 0.15)", "(nd_ > 0.66) & (rel < 0.2)").replace("(ne > 0.84) & (dk < 14+16*na)", "(ne > 0.72) & (dk < 18+24*na)")
s = s.replace("범위밖_바뀐칸=int((conv & ~T).sum())", "범위밖으로_번진_바뀐칸=int((conv & ~T).sum())")
s = s.replace("    def spk(s):", """    def winchg(s, W=64):
        ok = 0; tot = 0; fm = flat & land
        for z in range(0, G.shape[0]-W, W):
            for x in range(0, G.shape[1]-W, W):
                if conv[z:z+W, x:x+W].sum() < 400: continue
                m = fm[z:z+W, x:x+W]
                if m.sum() < 1000: continue
                u, c = np.unique(s[z:z+W, x:x+W][m], return_counts=True); tot += 1; ok += c.max()/m.sum() >= 0.85
        return [int(ok), tot]
    def spk(s):""")
s = s.replace("             보조A=", "             바뀐칸있는창_주재질85이상=dict(전=winchg(gn), 후A=winchg(surfA), 후B=winchg(surfB)),\n             보조A=")
s = s.replace("    R['검사'] = dict(", """    def longest(m):
        best = (0, None)
        for ax in (0, 1):
            mm = m if ax == 0 else m.T; e = mm[1:] != mm[:-1]
            for sg in (True, False):
                ee = e & (mm[1:] == sg); pad = np.zeros((ee.shape[0], ee.shape[1]+2), np.int8); pad[:, 1:-1] = ee; dd = np.diff(pad, axis=1)
                rs, cs = np.nonzero(dd == 1); re, ce = np.nonzero(dd == -1); L = ce-cs
                for i in np.argsort(-L)[:3]:
                    if L[i] > best[0]: best = (int(L[i]), (('z' if ax == 0 else 'x'), int(rs[i]+1+(z0 if ax == 0 else x0)), int(cs[i]+(x0 if ax == 0 else z0))))
        return best
    print('가장 긴 곧은 경계', longest(conv))
    R['검사'] = dict(""")
s = s.replace("VWS = [(1100, 1700, 180, '남쪽 평지에서 북쪽(화산)을 봄'), (700, 1100, 270, '서쪽 평지에서 동쪽(화산)을 봄'), (1180, 1955, 135, '남쪽 가장자리에서 북서쪽을 봄')]",
 "VWS = [(1100, 1700, 180, '남쪽 평지에서 북쪽(화산)을 봄'), (560, 1000, 270, '서쪽 평지에서 동쪽(화산)을 봄'), (1180, 1955, 135, '남쪽 가장자리에서 북서쪽을 봄'), (1150, 1640, 90, '용암 천 옆에서 서쪽을 봄')]")
s = s.replace("'①②③'[i]", "'①②③④'[i]").replace('"①②③"[i]', '"①②③④"[i]')
s = s.replace("pitch=-5, W=720, H=400, maxd=420", "pitch=-7, W=720, H=400, maxd=420")
open('M10.py', 'w', encoding='utf8').write(s)
c = open('c12.py', encoding='utf8').read().replace("if t < 40:   # 블록 가장자리 선", "if t < 14:   # 블록 가장자리 선")
open('c12.py', 'w', encoding='utf8').write(c)
