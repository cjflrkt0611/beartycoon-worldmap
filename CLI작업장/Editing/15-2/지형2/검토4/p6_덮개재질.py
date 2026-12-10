"""검토4 p6: 덮개(풀·고사리·덤불·낙엽·꽃)와 지면 재질. 바뀐 열 ↔ 같은 열 전 ↔ 둘레 안 바뀐 땅, 격자 풀, 64×64 평지 창 주재질, 골 바닥 칠 줄, 못 바닥 섞임, 벼랑 옆면 흙. 읽기만."""
import os, sys, json, collections
import numpy as np
from scipy import ndimage as nd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rd
UP = rd.HERE.parent
CAT = {}
for q in ('short_grass',): CAT[q] = '짧은풀'
for q in ('tall_grass',): CAT[q] = '큰풀'
for q in ('fern',): CAT[q] = '고사리'
for q in ('large_fern',): CAT[q] = '큰고사리'
for q in ('bush', 'firefly_bush', 'sweet_berry_bush'): CAT[q] = '덤불'
for q in ('leaf_litter',): CAT[q] = '낙엽'
for q in ('dandelion', 'poppy', 'cornflower', 'oxeye_daisy', 'azure_bluet', 'allium', 'blue_orchid', 'lily_of_the_valley', 'red_tulip', 'white_tulip', 'pink_tulip', 'orange_tulip',
          'wildflowers', 'pink_petals', 'torchflower', 'peony', 'rose_bush', 'lilac', 'sunflower', 'closed_eyeblossom', 'open_eyeblossom'): CAT[q] = '꽃'
for q in ('short_dry_grass', 'tall_dry_grass', 'dead_bush'): CAT[q] = '마른풀'
for q in ('moss_carpet', 'pale_moss_carpet'): CAT[q] = '이끼깔개'
for q in ('brown_mushroom', 'red_mushroom'): CAT[q] = '버섯'
for q in ('air', 'cave_air'): CAT[q] = '없음'


def dist(ids, names):
    c = collections.Counter(CAT.get(n, '기타') for n in names[ids].tolist()); t = sum(c.values())
    return {k: round(v/t*100, 1) for k, v in sorted(c.items(), key=lambda kv: -kv[1])}, t


out = {}
for R in ('빈1', '빈2'):
    s = np.load(UP/f'{R}_2판'/'설계.npz'); WLV = s['WLV']; RK = s['ROCKM']; BED = s['BED']; PROT = s['PROT']; BX0, BZ0 = [int(v) for v in s['origin']]; SZ, SX = WLV.shape
    m = np.load(rd.HERE/f'p2_{R}_지도.npz'); MX0, MZ0 = [int(v) for v in m['origin']]; names = m['names']
    o_ = (slice(BZ0-MZ0, BZ0-MZ0+SZ), slice(BX0-MX0, BX0-MX0+SX))
    Gb, Ga = m['GYb'][o_].astype(int), m['GYa'][o_].astype(int); TOPa, TOPb = m['TOPa'][o_], m['TOPb'][o_]; A1a, A1b = m['A1a'][o_], m['A1b'][o_]
    WTb = m['WTb'][o_]; PW = WLV > -999; CHG = m['CHG'][o_] > 0; ZZ, XX = np.mgrid[BZ0:BZ0+SZ, BX0:BX0+SX]
    WAT = (WTb > -999) & (WTb >= Gb)
    LYb = m['LYb'][o_]; tree_b = LYb > Gb+1      # 수관·줄기 아래(그늘)
    o = {}
    land = CHG & ~PW & ~RK
    grassy_a = np.isin(names[TOPa], ['grass_block']); grassy_b = np.isin(names[TOPb], ['grass_block'])
    ring = nd.binary_dilation(CHG, iterations=20) & ~nd.binary_dilation(CHG, iterations=2) & ~WAT & ~PROT & (names[TOPb] == 'grass_block')
    sel_a = land & grassy_a
    o['덮개_바뀐열_후(잔디 윗면)'], o['바뀐열_잔디칸'] = dist(A1a[sel_a], names)
    o['덮개_같은열_전(잔디 윗면)'], _ = dist(A1b[land & grassy_b], names)
    o['덮개_둘레20칸_안바뀐땅'], o['둘레칸'] = dist(A1a[ring], names)
    # 그늘 아닌 곳만(둘레가 숲이면 비교가 틀어지므로)
    o['덮개_바뀐열_후_숲밖'], _ = dist(A1a[sel_a & ~tree_b], names)
    o['덮개_둘레_숲밖'], _ = dist(A1a[ring & ~tree_b], names)
    # 짧은 풀 격자
    sg = sel_a & (names[A1a] == 'short_grass'); g9 = ((XX*7+ZZ*13) % 9 == 0)
    o['짧은풀'] = dict(바뀐열=int(sg.sum()), 격자칸비율=round(float((sg & g9).sum()/max(sg.sum(), 1)), 3), 바뀐열중격자칸비율=round(float((sel_a & g9).mean()), 3))
    # 덮개 있음 지도 FFT(가장 바뀐 칸 많은 256 창)
    cov = sel_a & ~np.isin(names[A1a], ['air', 'cave_air'])
    best = None
    for z0 in range(0, SZ-256, 64):
        for x0 in range(0, SX-256, 64):
            c = land[z0:z0+256, x0:x0+256].mean()
            if best is None or c > best[0]: best = (c, z0, x0)
    c, z0, x0 = best; w = cov[z0:z0+256, x0:x0+256].astype(float); w -= w.mean(); F = np.abs(np.fft.fft2(w)); F[0, 0] = 0
    Fs = np.fft.fftshift(F); cz, cx = 128, 128; Fs[cz-2:cz+3, cx-2:cx+3] = 0
    o['덮개_FFT_최고/중앙값'] = round(float(Fs.max()/np.median(Fs)), 1); o['덮개_FFT_창'] = [int(x0+BX0), int(z0+BZ0), round(float(c), 2)]
    # 맨 윗면 재질
    def topd(mask, T_):
        cc = collections.Counter(names[T_[mask]].tolist()); t = sum(cc.values()); return {k: round(v/t*100, 1) for k, v in cc.most_common(8)}
    o['윗면_바뀐열_후'] = topd(land, TOPa); o['윗면_같은열_전'] = topd(land, TOPb)
    o['윗면_둘레20칸'] = topd(nd.binary_dilation(CHG, iterations=20) & ~nd.binary_dilation(CHG, iterations=2) & ~WAT & ~PROT, TOPa)
    # 64×64 평지 창
    gz, gx = np.gradient(nd.uniform_filter(Ga.astype(float), 3)); slope = np.hypot(gz, gx)
    gzb, gxb = np.gradient(nd.uniform_filter(Gb.astype(float), 3)); slopeb = np.hypot(gzb, gxb)
    wins = []
    for z0 in range(0, SZ-63, 32):
        for x0 in range(0, SX-63, 32):
            sl = (slice(z0, z0+64), slice(x0, x0+64))
            if land[sl].mean() < 0.3: continue
            fl = (slope[sl] < 0.3) & ~PW[sl] & ~WAT[sl]
            if fl.mean() < 0.6: continue
            ca = collections.Counter(names[TOPa[sl][fl]].tolist()); cb = collections.Counter(names[TOPb[sl][fl]].tolist())
            wins.append(dict(x=int(x0+BX0), z=int(z0+BZ0), 후주재질=ca.most_common(1)[0][0], 후비율=round(ca.most_common(1)[0][1]/sum(ca.values()), 3),
                             후재질수_1퍼센트이상=int(sum(1 for v in ca.values() if v/sum(ca.values()) >= 0.01)), 전비율=round(cb.most_common(1)[0][1]/sum(cb.values()), 3)))
    o['평지64창'] = dict(창수=len(wins), 후_85미만=[q for q in wins if q['후비율'] < 0.85], 후비율_최저=min([q['후비율'] for q in wins]) if wins else None,
                      전_85미만수=sum(1 for q in wins if q['전비율'] < 0.85))
    # 평지 반점: 경사<0.3, 물 12칸 밖, 바뀐 열에 새로 생긴 흙·자갈·거친 흙·모래 덩이(잔디에 둘러싸임)
    spot_m = np.isin(names[TOPa], ['dirt', 'coarse_dirt', 'gravel', 'sand', 'mud', 'clay']) & ~PW & land & (slope < 0.3) & (nd.distance_transform_edt(~(WAT | PW)) > 12)
    spot_b = np.isin(names[TOPb], ['dirt', 'coarse_dirt', 'gravel', 'sand', 'mud', 'clay'])
    newspot = spot_m & ~spot_b
    lb, k = nd.label(newspot, np.ones((3, 3), bool)); sizes = nd.sum(newspot, lb, range(1, k+1)) if k else []
    GUL = (Gb-Ga >= 2)
    ingul = np.zeros(k+1, bool)
    if k: ingul[np.unique(lb[GUL & (lb > 0)])] = True
    o['평지새반점'] = dict(덩이=int(k), 칸=int(newspot.sum()), 골바닥덩이=int(ingul[1:].sum()), 골밖덩이=int(k-ingul[1:].sum()),
                       골밖_예=[[int(XX[lb == i].mean()), int(ZZ[lb == i].mean()), int(sizes[i-1])] for i in range(1, k+1) if not ingul[i]][:12])
    # 골 바닥 칠(자갈·거친 흙)
    paint = np.isin(names[TOPa], ['gravel', 'coarse_dirt']) & land & ~np.isin(names[TOPb], ['gravel', 'coarse_dirt'])
    lb1, k1 = nd.label(paint, np.ones((3, 3), bool)); sz1 = nd.sum(paint, lb1, range(1, k1+1)) if k1 else np.array([])
    cl = nd.binary_dilation(paint, np.ones((3, 3), bool), iterations=1)        # 2칸 틈까지 붙임
    lb2, k2 = nd.label(cl, np.ones((3, 3), bool)); runs = []
    for i, sl in enumerate(nd.find_objects(lb2)):
        mm = (lb2[sl] == i+1) & paint[sl]
        zz_, xx_ = np.nonzero(mm)
        if len(zz_) < 3: continue
        P = np.c_[xx_, zz_].astype(float); c = P.mean(0); ev, evc = np.linalg.eigh(np.cov((P-c).T)); L_ = float(np.ptp((P-c)@evc[:, 1]))
        runs.append((round(L_, 1), int(len(zz_)), int(c[0]+sl[1].start+BX0), int(c[1]+sl[0].start+BZ0)))
    runs.sort(key=lambda q: -q[0])
    o['새칠_자갈거친흙'] = dict(칸=int(paint.sum()), 자갈=int((paint & (names[TOPa] == 'gravel')).sum()), 거친흙=int((paint & (names[TOPa] == 'coarse_dirt')).sum()),
                         덩이=int(k1), 덩이10칸미만=int((sz1 < 10).sum()), 덩이크기_상위=[int(v) for v in sorted(sz1)[::-1][:8]],
                         틈2칸붙인줄_30칸이상=int(sum(1 for q in runs if q[0] >= 30)), 줄_상위=runs[:8], 골바닥에있는칸=int((paint & GUL).sum()))
    # 벼랑·턱 옆면
    Fd_a, Fs_a, Fd_b, Fs_b = m['FACEd_a'][o_], m['FACEs_a'][o_], m['FACEd_b'][o_], m['FACEs_b'][o_]
    C2 = nd.binary_dilation(CHG, iterations=1)
    o['드러난옆면(3칸↑)'] = dict(후_흙칸=int(Fd_a[C2].sum()), 후_돌칸=int(Fs_a[C2].sum()), 전_흙칸=int(Fd_b[C2].sum()), 전_돌칸=int(Fs_b[C2].sum()),
                              후_흙비율=round(float(Fd_a[C2].sum()/max(Fd_a[C2].sum()+Fs_a[C2].sum(), 1)), 3))
    big = (Fd_a >= 4) & C2
    if big.any():
        lb3, k3 = nd.label(big, np.ones((3, 3), bool)); sz3 = nd.sum(Fd_a*big, lb3, range(1, k3+1)); idx = np.argsort(-sz3)[:8]
        o['흙옆면_큰곳'] = [[int(XX[lb3 == i+1].mean()), int(ZZ[lb3 == i+1].mean()), int(sz3[i])] for i in idx]
    # 못 바닥 3×3 섞임(바닥만)
    if PW.any():
        lbp, kp = nd.label(PW); pp = []
        for i in range(1, kp+1):
            P = lbp == i; core = nd.binary_erosion(P, np.ones((3, 3), bool)); mat = np.where(P, TOPa, -1)
            cnt = np.zeros(P.shape, int)
            for q in np.unique(mat[P]): cnt += nd.maximum_filter((mat == q).astype(np.uint8), 3).astype(int)
            clay = P & (names[TOPa] == 'clay'); lbc, kc = nd.label(clay, np.ones((3, 3), bool)); szc = nd.sum(clay, lbc, range(1, kc+1)) if kc else []
            ring4 = nd.binary_dilation(P, np.ones((9, 9), bool)) & ~P
            ringm = np.where(ring4, TOPa, -1); cntr = np.zeros(P.shape, int)
            for q in np.unique(ringm[ring4]): cntr += nd.maximum_filter((ringm == q).astype(np.uint8), 3).astype(int)
            core_r = ring4 & nd.binary_erosion(ring4, np.ones((3, 3), bool))
            pp.append(dict(x=int(XX[P].mean()), z=int(ZZ[P].mean()), 바닥창_두재질이상=round(float((cnt[core] >= 2).mean()), 3), 점토덩이=[int(v) for v in sorted(szc)[::-1]],
                           테창_두재질이상=round(float((cntr[core_r] >= 2).mean()), 3)))
        o['못_섞임'] = pp
    out[R] = o
    print(R, json.dumps(o, ensure_ascii=False)[:5000], flush=True)
json.dump(out, open(rd.HERE/'p6_결과.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
