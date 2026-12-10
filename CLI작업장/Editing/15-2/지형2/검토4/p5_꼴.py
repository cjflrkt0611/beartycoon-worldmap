"""검토4 p5: 인위적인 꼴(세계 전/후 지면으로). 곧은 턱, 빈1 벼랑(고리 지표·둑·같은 높이 테·곧추선/무너진), 골(바닥 단면·끝·빠지는 곳), 바위(높이/폭·바위 재질), 빈2 구릉(방향·간격·한 줄). 읽기만."""
import os, sys, json, collections
import numpy as np
from scipy import ndimage as nd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rd
UP = rd.HERE.parent
ROCKN = ('stone', 'andesite', 'tuff', 'cobblestone', 'mossy_cobblestone', 'granite', 'diorite')


def sstep(t): t = np.clip(t, 0, 1); return t*t*(3-2*t)


def steps(H, k=3):
    a = np.pad(np.abs(np.diff(H, axis=0)) >= k, ((0, 1), (0, 0))); b = np.pad(np.abs(np.diff(H, axis=1)) >= k, ((0, 0), (0, 1))); return a | b


def straight(M, n=16):
    ks = [np.ones((1, n), bool), np.ones((n, 1), bool), np.eye(n, dtype=bool), np.eye(n, dtype=bool)[::-1]]
    return sum(int(nd.binary_erosion(M, k).sum()) for k in ks)


def straight_pts(M, n=16):
    ks = [np.ones((1, n), bool), np.ones((n, 1), bool), np.eye(n, dtype=bool), np.eye(n, dtype=bool)[::-1]]
    o = np.zeros(M.shape, bool)
    for k in ks: o |= nd.binary_erosion(M, k)
    return o


def straight_tol(M, n=32):
    cnt_a = nd.uniform_filter(nd.binary_dilation(M, np.ones((3, 1), bool)).astype(float), (1, n)) >= 0.999
    cnt_b = nd.uniform_filter(nd.binary_dilation(M, np.ones((1, 3), bool)).astype(float), (n, 1)) >= 0.999
    return int(cnt_a.sum()), int(cnt_b.sum())


out = {}
for R in ('빈1', '빈2'):
    s = np.load(UP/f'{R}_2판'/'설계.npz'); WLV = s['WLV']; RK = s['ROCKM']; BX0, BZ0 = [int(v) for v in s['origin']]; SZ, SX = WLV.shape
    m = np.load(rd.HERE/f'p2_{R}_지도.npz'); MX0, MZ0 = [int(v) for v in m['origin']]; names = m['names']
    o_ = (slice(BZ0-MZ0, BZ0-MZ0+SZ), slice(BX0-MX0, BX0-MX0+SX))
    Gb, Ga = m['GYb'][o_].astype(int), m['GYa'][o_].astype(int); PW = WLV > -999; Ha = np.where(PW, WLV, Ga); TOPa = m['TOPa'][o_]
    CHG = m['CHG'][o_] > 0; C9 = nd.binary_dilation(CHG, np.ones((9, 9), bool)); ZZ, XX = np.mgrid[BZ0:BZ0+SZ, BX0:BX0+SX]
    o = {}
    s0, s1 = steps(Gb) & C9, steps(Ha) & C9; new = s1 & ~s0; RKd = nd.binary_dilation(RK, iterations=1)
    o['3칸턱'] = dict(전=int(s0.sum()), 후=int(s1.sum()), 새로=int(new.sum()), 새로_바위빼고=int((new & ~RKd).sum()))
    o['곧은16'] = dict(전=straight(s0), 후=straight(s1), 새턱만=straight(new))
    sp = straight_pts(new & ~RKd)
    if sp.any():
        lb, k = nd.label(nd.binary_dilation(sp, np.ones((3, 3), bool))); o['곧은16_새턱_자리'] = [[int(XX[lb == i].mean()), int(ZZ[lb == i].mean())] for i in range(1, k+1)][:10]
    o['±1칸32'] = dict(전=straight_tol(s0), 후=straight_tol(s1), 새턱만=straight_tol(new & ~RKd))
    t2n = steps(Ha, 2) & ~steps(Gb, 2) & C9
    o['새2칸턱'] = dict(칸=int(t2n.sum()), 곧은16=straight(t2n))
    sp2 = straight_pts(t2n)
    if sp2.any():
        lb, k = nd.label(nd.binary_dilation(sp2, np.ones((3, 3), bool))); o['새2칸턱_곧은16_자리'] = [[int(XX[lb == i].mean()), int(ZZ[lb == i].mean()), int((lb == i).sum())] for i in range(1, k+1)][:12]
    # 바위
    lb, n = nd.label(RK); rk = []; isrock = np.isin(names[TOPa], ROCKN)
    for i in range(1, n+1):
        mm = lb == i
        if mm.sum() < 4: continue
        ring = nd.binary_dilation(mm, iterations=3) & ~mm & ~PW
        base = np.median(Ha[ring]) if ring.any() else Ha[mm].min()
        hgt = float(Ha[mm].max()-base)
        zz_, xx_ = np.nonzero(mm); P = np.c_[xx_, zz_].astype(float); c = P.mean(0)
        ev, evc = np.linalg.eigh(np.cov((P-c).T)) if len(P) > 2 else (np.array([1, 1]), np.eye(2))
        w_short = float(np.ptp((P-c)@evc[:, 0])+1); w_long = float(np.ptp((P-c)@evc[:, 1])+1)
        rk.append(dict(x=int(c[0]+BX0), z=int(c[1]+BZ0), 칸=int(mm.sum()), 높이=round(hgt, 1), 짧은폭=round(w_short, 1), 긴폭=round(w_long, 1), 바위재질비율=round(float(isrock[mm].mean()), 2)))
    o['바위덩이수'] = len(rk); o['바위_높이>=짧은폭'] = [q for q in rk if q['높이'] >= q['짧은폭']]
    o['바위칸_바위재질비율'] = round(float(isrock[RK].mean()), 3) if RK.any() else None
    o['바위칸_윗면재질'] = dict(collections.Counter(names[TOPa[RK]].tolist()).most_common(8))
    o['바위높이_분포'] = [q['높이'] for q in sorted(rk, key=lambda q: -q['높이'])[:15]]
    if R == '빈1':
        HX, HZ = 3230, 2324
        def samp(M, x, z):
            xi = np.clip(np.round(x-BX0).astype(int), 0, SX-1); zi = np.clip(np.round(z-BZ0).astype(int), 0, SZ-1); return M[zi, xi]
        r = np.arange(40, 340, 1.0); rows = []
        for th in np.arange(-35, 95.1, 1.0):
            a = np.radians(th); xs = HX+np.cos(a)*r; zs = HZ+np.sin(a)*r
            n_ = samp(Ha, xs, zs).astype(float); g_ = samp(Gb, xs, zs).astype(float); rk_ = samp(RK, xs, zs)
            w = 6; drop6 = n_[:-w]-n_[w:]; drop6 = np.where(rk_[:-w] | rk_[w:], -99, drop6)
            if drop6.max() < 2: rows.append(dict(각=float(th), 벼랑=False)); continue
            i = int(np.argmax(drop6)); sl = np.r_[n_[:-1]-n_[1:], 0]
            j0 = i
            while j0 > 0 and sl[j0-1] >= 0.5: j0 -= 1
            j1 = i+w
            while j1 < len(r)-1 and sl[j1] >= 0.5: j1 += 1
            top, bot = n_[j0], n_[j1]
            back = n_[max(j0-60, 0):j0+1]; behind = float(n_[j0]-back.min())
            gback = g_[max(j0-60, 0):j0+1]; gbehind = float(g_[j0]-gback.min())
            # 구멍 쪽으로 가며 오르는 칸(바깥으로 오르는 땅): 반지름 60~j0 사이에서 r+3 이 r 보다 높은 점
            seg = n_[20:j0+1]; gseg = g_[20:j0+1]
            up_out = int((seg[3:]-seg[:-3] >= 1).sum()) if len(seg) > 3 else 0; gup_out = int((gseg[3:]-gseg[:-3] >= 1).sum()) if len(gseg) > 3 else 0
            maxstep = int(np.abs(np.diff(n_[j0:j1+1])).max())
            rows.append(dict(각=float(th), 벼랑=True, 반지름=float(r[j0]), x=int(xs[j0]), z=int(zs[j0]), 위=int(top), 밑=int(bot), 높이=int(top-bot), 면폭=int(j1-j0), 최대한칸턱=maxstep,
                             마루뒤오목=round(behind, 1), 원래마루뒤오목=round(gbehind, 1), 바깥으로오르는점=up_out, 원래바깥으로오르는점=gup_out, 올림=int((n_-g_)[max(j0-70, 0):j0+1].max())))
        act = [q for q in rows if q['벼랑']]
        h = np.array([q['높이'] for q in act]); rad = np.array([q['반지름'] for q in act]); beh = np.array([q['마루뒤오목'] for q in act]); gbeh = np.array([q['원래마루뒤오목'] for q in act])
        top = np.array([q['위'] for q in act]); ms = np.array([q['최대한칸턱'] for q in act])
        best = cur = 1
        for a_, b_ in zip(top[:-1], top[1:]):
            cur = cur+1 if a_ == b_ else 1; best = max(best, cur)
        typ = (ms >= 3).astype(int); runs = []; cur = 1
        for a_, b_ in zip(typ[:-1], typ[1:]):
            if a_ == b_: cur += 1
            else: runs.append(cur); cur = 1
        runs.append(cur)
        o['벼랑'] = dict(각도수=len(act), 벼랑없는각도=int(sum(1 for q in rows if not q['벼랑'])), 높이_분포=dict(최소=int(h.min()), 십분위=[int(v) for v in np.percentile(h, [10, 25, 50, 75, 90])], 최대=int(h.max())),
                       높이6_13각도=int(((h >= 6) & (h <= 13)).sum()), 반지름_평균=round(float(rad.mean()), 1), 반지름_표준편차=round(float(rad.std()), 1), 고리지표=round(float(rad.std()/rad.mean()), 3),
                       마루뒤오목_분포=[round(float(v), 1) for v in np.percentile(beh, [10, 50, 75, 90, 100])], 마루뒤오목3이상=int((beh >= 3).sum()), 마루뒤오목4이상=int((beh >= 4).sum()),
                       원래마루뒤오목_분포=[round(float(v), 1) for v in np.percentile(gbeh, [10, 50, 90, 100])], 마루뒤오목_원래보다2이상큼=int((beh-gbeh >= 2).sum()),
                       바깥으로오르는점_합=int(sum(q['바깥으로오르는점'] for q in act)), 원래바깥으로오르는점_합=int(sum(q['원래바깥으로오르는점'] for q in act)),
                       같은마루높이_최장각도=int(best), 곧추선각도=int((ms >= 3).sum()), 무너진각도=int((ms <= 2).sum()), 번갈음_구간길이=runs, 한칸6이상=int((ms >= 6).sum()))
        o['벼랑_각도별'] = [{k: q[k] for k in ('각', '반지름', 'x', 'z', '위', '밑', '높이', '면폭', '최대한칸턱', '마루뒤오목', '원래마루뒤오목', '올림')} for q in act if q['각'] % 5 == 0]
        o['벼랑_둑큰곳'] = [{k: q[k] for k in ('각', 'x', 'z', '위', '마루뒤오목', '원래마루뒤오목', '올림')} for q in sorted(act, key=lambda q: -(q['마루뒤오목']-q['원래마루뒤오목']))[:8]]
        # 넓게: 구멍 둘레 60–260칸, -35°~95° 에서 바깥으로 오르는 칸(반지름 방향 기울기 ≥ 1/3)
        th_ = np.degrees(np.arctan2(ZZ-HZ, XX-HX)); rr = np.hypot(XX-HX, ZZ-HZ); ux, uz = (XX-HX)/np.maximum(rr, 1), (ZZ-HZ)/np.maximum(rr, 1)
        def outward_rise(H):
            gz, gx = np.gradient(H.astype(float)); return (gx*ux+gz*uz)
        zone = (rr > 60) & (rr < 260) & (th_ > -35) & (th_ < 95) & CHG
        o['바깥으로오르는칸(기울기>=0.34)'] = dict(전=int(((outward_rise(nd.uniform_filter(Gb.astype(float), 3)) >= 0.34) & zone).sum()), 후=int(((outward_rise(nd.uniform_filter(Ha.astype(float), 3)) >= 0.34) & zone).sum()), 범위칸=int(zone.sum()))
        # 골
        def path(ctrl, seed, amp, sig=30.0, step=2.0):
            P = np.array(ctrl, float); seg = []
            for a, b in zip(P[:-1], P[1:]):
                k = max(int(np.hypot(*(b-a))/step), 1); seg.append(a+(b-a)*np.linspace(0, 1, k, endpoint=False)[:, None])
            seg.append(P[-1:]); Q = np.vstack(seg); Q = nd.gaussian_filter1d(Q, 10, axis=0, mode='nearest')
            dv = np.gradient(Q, axis=0); dv /= np.linalg.norm(dv, axis=1, keepdims=True)+1e-9; nrm = np.c_[-dv[:, 1], dv[:, 0]]
            mm_ = len(Q); g = np.random.default_rng(seed)
            o1 = nd.gaussian_filter1d(g.standard_normal(mm_), sig/step, mode='nearest'); o1 = o1/(o1.std()+1e-9)*amp
            o2 = nd.gaussian_filter1d(g.standard_normal(mm_), 4/step, mode='nearest'); o2 = o2/(o2.std()+1e-9)*amp*0.15
            i_ = np.arange(mm_); tp_ = sstep(i_/12)*sstep((mm_-1-i_)/12)
            return Q+nrm*((o1+o2)*tp_)[:, None]
        fl = np.load(rd.HERE/'p4_빈1_흐름.npz'); Lba = fl['Lba']; pa = fl['pa']; HOLE = fl['HOLE']
        GULLY = [('북', [(3292, 1985), (3302, 2080), (3276, 2180), (3252, 2262), (3238, 2292)], 61, 14),
                 ('북동', [(3482, 1995), (3415, 2088), (3350, 2172), (3292, 2242), (3254, 2294)], 62, 16),
                 ('남서', [(3042, 2492), (3108, 2452), (3172, 2420), (3210, 2386), (3228, 2356)], 63, 7)]
        gl = {}
        for nm_, ctrl, sd, amp in GULLY:
            Q = path(ctrl, sd, amp); fl_, og_, lb_ = [], [], []
            for x, z in Q:
                iz, ix = int(round(z))-BZ0, int(round(x))-BX0
                if not (0 <= iz < SZ and 0 <= ix < SX): continue
                sl = (slice(max(iz-3, 0), iz+4), slice(max(ix-3, 0), ix+4))
                k_ = np.argmin(Ha[sl]); fl_.append(Ha[sl].flat[k_]); og_.append(Gb[sl].min()); lb_.append(int(Lba[sl].flat[k_]))
            fl_ = np.array(fl_); og_ = np.array(og_); dep = og_-fl_
            dist = np.hypot(Q[:len(fl_), 0]-HX, Q[:len(fl_), 1]-HZ)
            vis = np.nonzero(dep >= 2)[0]
            cm = np.minimum.accumulate(fl_); upm = fl_-cm
            gl[nm_] = dict(점=len(fl_), 깊이2이상_마지막점_구멍중심거리=round(float(dist[vis[-1]]), 1) if len(vis) else None, 끝점_구멍중심거리=round(float(dist[-1]), 1),
                          바닥단면_20점마다=[int(v) for v in fl_[::20]], 깊이단면_20점마다=[int(v) for v in dep[::20]],
                          누적최소보다1이상높은점=int((upm >= 1).sum()), 누적최소보다2이상=int((upm >= 2).sum()), 최대=int(upm.max()),
                          빠지는곳={({1: '상자끝', 2: '기존물', 3: '큰구멍', 4: '새못'}).get(k, str(k)): int(v) for k, v in zip(*np.unique(lb_, return_counts=True))},
                          깊이최대=int(dep.max()), 깊이평균=round(float(dep[dep > 0].mean()), 2) if (dep > 0).any() else 0)
        o['골'] = gl
    else:
        D = np.where(RK, 0, Ga-Gb).astype(float)
        lb, n = nd.label(nd.binary_opening(D >= 1, np.ones((3, 3), bool))); hills = []; BXc, BZc = 2730, 2120
        for i in range(1, n+1):
            mm = lb == i
            if mm.sum() < 300: continue
            zz_, xx_ = np.nonzero(mm); w = D[mm]; P = np.c_[xx_+BX0, zz_+BZ0].astype(float); c = (P*w[:, None]).sum(0)/w.sum()
            ev, evc = np.linalg.eigh(np.cov((P-c).T, aweights=w)); ax = evc[:, 1]; proj = (P-c)@ax; perp = (P-c)@evc[:, 0]
            tb = np.array([BXc, BZc])-c; tb /= np.linalg.norm(tb)
            if ax@tb < 0: ax = -ax; proj = -proj
            ends = [c+ax*proj.min(), c+ax*proj.max()]
            hills.append(dict(가운데=[int(c[0]), int(c[1])], 칸=int(mm.sum()), 높이=round(float(w.max()), 1), 길이=int(np.ptp(proj)), 폭=int(np.ptp(perp)), 긴축=round(float(np.degrees(np.arctan2(ax[1], ax[0]))), 1),
                              뼈쪽끝=[int(v) for v in ends[1]], 뼈반대끝=[int(v) for v in ends[0]]))
        hills.sort(key=lambda q: -q['칸'])
        cs = np.array([q['가운데'] for q in hills], float); dd = np.hypot(*(cs[:, None, :]-cs[None, :, :]).transpose(2, 0, 1)); np.fill_diagonal(dd, np.inf)
        o['구릉'] = hills; o['구릉_가장가까운이웃'] = [int(v) for v in dd.min(1)]
        pa_ = []
        for i in range(len(hills)):
            for j in range(i+1, len(hills)):
                pa_.append(dict(쌍=[i, j], 방향차=round(abs((hills[i]['긴축']-hills[j]['긴축']+90) % 180-90), 1), 거리=int(dd[i, j]),
                                뼈반대끝_x차=abs(hills[i]['뼈반대끝'][0]-hills[j]['뼈반대끝'][0]), 가운데_x차=abs(hills[i]['가운데'][0]-hills[j]['가운데'][0]), 가운데_z차=abs(hills[i]['가운데'][1]-hills[j]['가운데'][1])))
        o['구릉쌍'] = pa_
        # 세 점이 한 줄(가운데들): 세 가운데의 곧은 정도
        trip = []
        import itertools
        for a, b, c_ in itertools.combinations(range(len(hills)), 3):
            P = cs[[a, b, c_]]; cc = P-P.mean(0); ev = np.linalg.eigvalsh(np.cov(cc.T)); trip.append(dict(셋=[a, b, c_], 굽음비=round(float(np.sqrt(ev[0]/ev[1])), 3)))
        o['구릉_세개_한줄정도(작을수록 곧음)'] = sorted(trip, key=lambda q: q['굽음비'])[:4]
    out[R] = o
    print(R, json.dumps({k: v for k, v in o.items() if k not in ('벼랑_각도별',)}, ensure_ascii=False)[:5000], flush=True)
json.dump(out, open(rd.HERE/'p5_결과.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
