"""12-13 2단계: 전체 지도를 이어 붙여 유형별(A 구멍·B 돌출·C 닫힌 그릇·D 스무스 흔적·E 그 밖) 후보를 찾아 목록(csv)과 중간 자료를 쓴다(읽기만).
쓰기: python -I -X utf8 12-13_2_찾기.py [mosaic] [AB] [C] [D] [E]"""
import sys, importlib.util, pathlib, json, csv, collections, time
spec = importlib.util.spec_from_file_location('c13', str(pathlib.Path(__file__).with_name('12-13_공통.py'))); C = importlib.util.module_from_spec(spec); spec.loader.exec_module(C)
import numpy as np
from scipy import ndimage as ndi
ED = C.ED; W = 6144; N = 6000
def P(*a): print(*a, flush=True)
def mosaic(which):
    f = ED/f'전체지도_{which}.npz'
    if f.exists():
        d = np.load(f); return {k: d[k] for k in d.files}
    M = {}; names = []; nid = {}; bn = []; bid = {}; mt = {}
    def g(n, tab, lst):
        if n not in tab: tab[n] = len(lst); lst.append(n)
        return tab[n]
    BIO = np.full((W//4, W//4), -1, np.int16)
    for p in sorted((ED/('지도_'+which)).glob('r.*.npz')):
        _, rx, rz, _ = p.name.split('.'); rx = int(rx); rz = int(rz); d = np.load(p); mt[p.stem] = float(d['mtime'])
        if 'hg' not in d.files: continue
        re = np.array([g(str(n), nid, names) for n in d['names']], np.int16); rb = np.array([g(str(n), bid, bn) for n in d['bionames']]+[-1], np.int16)
        sl = (slice(rz*512, rz*512+512), slice(rx*512, rx*512+512))
        for k in d.files:
            if k in ('names', 'bionames', 'bio', 'chunks', 'err', 'mtime'): continue
            if k not in M: M[k] = np.zeros((W, W), d[k].dtype)
            M[k][sl] = re[d[k]] if k in ('top', 'ab', 'sf') else d[k]
        BIO[rz*128:rz*128+128, rx*128:rx*128+128] = rb[d['bio']]
    M['bio'] = BIO; M['names'] = np.array(names); M['bionames'] = np.array(bn)
    np.savez_compressed(f, **M); json.dump(mt, open(ED/f'리전시각_{which}.json', 'w'))
    return M
SEEDS = {'화산': (1080, 1114), '황혼의 숲': (2800, 1000), '북부 툰드라': (4300, 800), '바람 고원': (4950, 1950), '엘프': (700, 2900), '로비': (3100, 3250), '중앙 들판': (2900, 2100), '사막': (4900, 3900), '쌍둥이산·늪': (1750, 4300), '바다 섬': (3100, 5100), '남동 해안': (4800, 5300), '남서 해안': (700, 5300)}
def zone_of(x, z):
    k = list(SEEDS); d = [np.hypot(x-SEEDS[n][0], z-SEEDS[n][1]) for n in k]; return k[int(np.argmin(d))]
def tp(M, x, z):
    """설 수 있는 자리: 그 열 지면 위(유체면 위), 발 Y"""
    return int(max(M['hg'][z, x], M['hf'][z, x] if M['hf'][z, x] > M['hg'][z, x] else 0))-64+1
def prep(M):
    nm = M['names']; idx = {n: i for i, n in enumerate(nm)}; I = lambda *ns: [idx[n] for n in ns if n in idx]
    H = M['hg'].astype(np.int16)-64; fluidcol = (M['hf'] > M['hg']) & np.isin(M['sf'], I('water', 'lava', 'bubble_column', 'lily_pad', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant', 'ice'))
    fluidcol |= (M['hf'] > M['hg'])
    Hs = np.where(fluidcol, M['hf'].astype(np.int16)-64, H)
    valid = M['have'].copy(); valid[N:] = False; valid[:, N:] = False
    excl = ndi.binary_dilation(M['art'], iterations=2)
    for (x0, x1, z0, z1) in C.boxes(): excl[max(0, z0-8):z1+9, max(0, x0-8):x1+9] = True
    excl |= ~valid
    return H, Hs, fluidcol, valid, excl, I
def write_csv(name, rows, header):
    with open(ED/f'목록_{name}.csv', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f); w.writerow(header); w.writerows(rows)
    P('  목록', name, len(rows))
def small_feats(R, maxarea, M, H, excl, kind):
    """R = 잔차(≥1 인 칸이 구멍/돌출). 넓이 ≤maxarea 인 덩어리만"""
    m = R >= 1; lab, n = ndi.label(m, np.ones((3, 3))); P('   덩어리', n)
    idx = np.arange(1, n+1); area = ndi.sum(m, lab, idx).astype(int); keep = np.nonzero(area <= maxarea)[0]+1
    dep = ndi.maximum(R, lab, idx)[keep-1].astype(int); pos = ndi.maximum_position(R, lab, keep); ar = area[keep-1]
    sl = ndi.find_objects(lab); out = []
    for i, (lb, (z, x)) in enumerate(zip(keep, pos)):
        s = sl[lb-1]; hh = s[0].stop-s[0].start; ww = s[1].stop-s[1].start
        if hh > 2 or ww > 2: continue   # 1×1, 1×2, 2×2 안에 드는 것만
        out.append((int(x), int(z), int(ar[i]), int(dep[i])))
    return out
if __name__ == '__main__':
    which = 'canon'; args = sys.argv[1:] or ['AB', 'C', 'D', 'E']
    if 'orig' in args: which = 'orig'; args = [a for a in args if a != 'orig'] or ['AB']
    M = mosaic(which); P('지도', which, M['hg'].shape, '청크 있는 열', int(M['have'].sum()))
    H, Hs, fluidcol, valid, excl, I = prep(M); nm = M['names']; sfx = '' if which == 'canon' else '_원본'
    Hf = Hs.astype(np.float32)
    if 'AB' in args:
        P('== A 구멍 / B 돌출')
        big = np.int16(400); Hc = np.where(valid, Hs, big)  # 맵 밖은 높게(구멍으로 안 잡히게)
        clo = ndi.grey_closing(Hc, size=(3, 3)); RA = (clo-Hc).astype(np.int16); RA[~valid] = 0
        Ho = np.where(valid, H, np.int16(-100)); opn = ndi.grey_opening(Ho, size=(3, 3)); RB = (Ho-opn).astype(np.int16); RB[~valid] = 0; RB[fluidcol & (M['hf'].astype(np.int16)-64 >= H)] = 0
        rowsA = []
        for x, z, ar, dp in small_feats(RA, 4, M, H, excl, 'A'):
            ex = bool(excl[z, x]); tr = bool(M['tree'][max(0, z-1):z+2, max(0, x-1):x+2].any()); cv = int(M['cav'][z, x]); fl = bool(fluidcol[z, x])
            cls = '깊이1' if dp == 1 else ('깊이2-3' if dp <= 3 else '깊이4+')
            flag = '건물·인공' if ex else ('유체' if fl else ('동굴 입구?' if cv >= 4 or dp >= 6 else ('나무 밑' if tr else '')))
            rowsA.append((x, tp(M, x, z), z, ar, dp, cls, flag, str(nm[M['top'][z, x]]), zone_of(x, z)))
        # 물·용암으로 찬 작은 구멍: 유체 열 덩어리(4방) 넓이 ≤4, 둘레가 땅
        lab, n = ndi.label(fluidcol & valid); area = ndi.sum(fluidcol, lab, np.arange(1, n+1)).astype(int); small = np.nonzero(area <= 4)[0]+1; pos = ndi.center_of_mass(fluidcol, lab, small); rowsW = []
        for lb, (z, x) in zip(small, pos):
            z = int(round(z)); x = int(round(x))
            if lab[z, x] != lb: zz, xx = np.nonzero(lab[max(0, z-2):z+3, max(0, x-2):x+3] == lb); z = max(0, z-2)+zz[0]; x = max(0, x-2)+xx[0]
            d = int(M['hf'][z, x])-int(M['hg'][z, x]); rowsW.append((x, tp(M, x, z), z, int(area[lb-1]), d, str(nm[M['sf'][z, x]]), '건물·인공' if excl[z, x] else '', zone_of(x, z)))
        rowsB = []
        for x, z, ar, dp in small_feats(RB, 4, M, H, excl, 'B'):
            ex = bool(excl[z, x]); gp = int(M['gap'][z, x]); tr = bool(M['tree'][z, x])
            flag = '건물·인공' if ex else ('뜬 블록' if gp > 0 else ('나무 열' if tr else ''))
            rowsB.append((x, tp(M, x, z), z, ar, dp, '높이1' if dp == 1 else ('높이2-3' if dp <= 3 else '높이4+'), flag, str(nm[M['top'][z, x]]), zone_of(x, z)))
        write_csv('A_구멍'+sfx, rowsA, ['x', 'y', 'z', '크기', '깊이', '분류', '표시', '지표', '지역']); write_csv('A_유체구멍'+sfx, rowsW, ['x', 'y', 'z', '크기', '유체깊이', '유체', '표시', '지역']); write_csv('B_돌출'+sfx, rowsB, ['x', 'y', 'z', '크기', '높이', '분류', '표시', '지표', '지역'])
        np.savez_compressed(ED/f'잔차_AB{sfx}.npz', RA=RA.astype(np.int8), RB=np.clip(RB, 0, 100).astype(np.int8))
        for nmk, rows, fi in (('A', rowsA, 6), ('B', rowsB, 6)):
            c = collections.Counter((r[5], r[fi]) for r in rows); P('  ', nmk, '분류×표시', sorted(c.items()))
            P('  ', nmk, '지역별(표시 없는 것)', collections.Counter(r[8] for r in rows if not r[fi]).most_common())
        P('   A 유체', collections.Counter((r[5], r[6]) for r in rowsW).most_common(8))
    if 'C' in args:
        P('== C 닫힌 오목(채우기)'); t0 = time.time()
        Hx = np.where(valid, Hs, np.int16(-200)); S = ~valid; fill = Hx.copy(); st = np.ones((3, 3), bool)
        lo, hi = int(Hx[valid].min()), int(Hx[valid].max())
        for L in range(lo, hi+1):
            cand = (~S) & (Hx <= L)
            if not cand.any(): continue
            lab, n = ndi.label(cand, st); adj = ndi.binary_dilation(S, st) & cand; lut = np.zeros(n+1, bool); lut[np.unique(lab[adj])] = True; lut[0] = False; new = lut[lab]
            fill[new] = np.maximum(Hx[new], L); S |= new
            if L % 20 == 0: P('    높이', L, '남은 칸', int((~S).sum()), '%.0f초' % (time.time()-t0))
        dep = (fill-Hx).astype(np.int16); dep[~valid] = 0; np.savez_compressed(ED/'채움깊이.npz', dep=np.clip(dep, 0, 127).astype(np.int8))
        P('   닫힌 오목 칸', int((dep > 0).sum()), '시간 %.0f초' % (time.time()-t0))
    if 'C' in args or 'C2' in args:
        dep = np.load(ED/'채움깊이.npz')['dep'].astype(np.int16); m = dep > 0; lab, n = ndi.label(m, np.ones((3, 3))); idx = np.arange(1, n+1); area = ndi.sum(m, lab, idx).astype(int); mxd = ndi.maximum(dep, lab, idx).astype(int)
        P('   오목 덩어리', n, '넓이 분포', {k: int(((area >= a) & (area < b)).sum()) for k, (a, b) in {'1-4': (1, 5), '5-19': (5, 20), '20-99': (20, 100), '100-999': (100, 1000), '1000-5000': (1000, 5001), '5000+': (5001, 10**9)}.items()})
        sel = np.nonzero((area >= 20) & (area <= 5000) & (mxd >= 2))[0]+1; sl = ndi.find_objects(lab); lapl = np.abs(Hf-ndi.uniform_filter(Hf, 3)); rows = []
        for lb in sel:
            s = sl[lb-1]; z0, z1, x0, x1 = max(0, s[0].start-12), s[0].stop+12, max(0, s[1].start-12), s[1].stop+12; mm = lab[z0:z1, x0:x1] == lb; a = int(mm.sum())
            if excl[z0:z1, x0:x1][mm].mean() > 0.2 or fluidcol[z0:z1, x0:x1][mm].mean() > 0.05: continue
            zz, xx = np.nonzero(mm); cz, cx = zz.mean(), xx.mean(); rmax = np.hypot(zz-cz, xx-cx).max()+0.5; rnd = a/(np.pi*rmax**2)
            per = (mm[1:] != mm[:-1]).sum()+(mm[:, 1:] != mm[:, :-1]).sum(); circ = min(1.0, 4*np.pi*a/(per*0.82)**2)
            hh = Hf[z0:z1, x0:x1]; d = dep[z0:z1, x0:x1][mm]; gz, gx = np.gradient(ndi.uniform_filter(hh, 3)); sg = np.hypot(gz, gx)[mm]
            ring = ndi.binary_dilation(mm, iterations=10) & ~ndi.binary_dilation(mm, iterations=2); lin = lapl[z0:z1, x0:x1][mm].mean(); lout = lapl[z0:z1, x0:x1][ring].mean() if ring.any() else 0
            tops = M['top'][z0:z1, x0:x1][mm]; u, c = np.unique(tops, return_counts=True); share = c.max()/a; nmat = int((c/a >= 0.05).sum())
            # 가운데가 가장 깊고 가장자리로 고르게 얕아지는가: 깊이와 중심 거리의 상관
            rr = np.hypot(zz-cz, xx-cx); corr = float(np.corrcoef(rr, d)[0, 1]) if a > 5 and d.std() > 0 else 0
            smooth = float(np.clip(1-lin/(lout+0.08), 0, 1))
            score = 30*rnd+15*circ+20*share+15*smooth+10*np.clip(-corr, 0, 1)+10*np.clip(d.max()/6, 0, 1)
            k = int(np.argmax(d)); x = x0+int(xx[k]); z = z0+int(zz[k])
            rows.append((x, tp(M, x, z), z, a, int(d.max()), round(float(score), 1), round(float(rnd), 2), round(float(circ), 2), round(float(share), 2), nmat, round(smooth, 2), round(corr, 2), round(float(sg.mean()), 2), str(nm[u[np.argmax(c)]]), x0+int(cx), z0+int(cz), zone_of(x, z)))
        rows.sort(key=lambda r: -r[5]); write_csv('C_그릇', rows, ['x', 'y', 'z', '크기', '깊이', '점수', '둥글기', '원형도', '주재질비율', '재질수', '매끈함', '깊이-거리상관', '평균경사', '주재질', '중심x', '중심z', '지역'])
        P('   C 후보', len(rows), '점수 70↑', sum(1 for r in rows if r[5] >= 70), '60↑', sum(1 for r in rows if r[5] >= 60), '지역별(60↑)', collections.Counter(r[16] for r in rows if r[5] >= 60).most_common())
    if 'D' in args:
        P('== D 스무스 흔적')
        lapl = np.abs(Hf-ndi.uniform_filter(Hf, 3)); lapl[~valid] = 0; Rin = ndi.uniform_filter(lapl, 7); Rctx = ndi.uniform_filter(lapl, 41)
        gz, gx = np.gradient(ndi.uniform_filter(Hf, 9)); s9 = np.hypot(gz, gx)
        cand = (Rin < 0.04) & (Rctx > 0.16) & (s9 > 0.06) & valid & ~fluidcol & ~excl; cand = ndi.binary_opening(cand, iterations=2)
        lab, n = ndi.label(cand); idx = np.arange(1, n+1); area = ndi.sum(cand, lab, idx).astype(int); sel = np.nonzero((area >= 80) & (area <= 8000))[0]+1; sl = ndi.find_objects(lab); rows = []
        for lb in sel:
            s = sl[lb-1]; mm = lab[s] == lb; a = int(mm.sum()); zz, xx = np.nonzero(mm); cz, cx = zz.mean(), xx.mean(); rmax = np.hypot(zz-cz, xx-cx).max()+0.5; rnd = a/(np.pi*rmax**2); bf = a/mm.size
            ratio = float(Rctx[s][mm].mean()/(Rin[s][mm].mean()+0.01)); score = 40*max(rnd, bf if min(mm.shape) >= 6 else 0)+30*np.clip(ratio/20, 0, 1)+30*np.clip(a/600, 0, 1)
            x = s[1].start+int(cx); z = s[0].start+int(cz)
            rows.append((x, tp(M, x, z), z, a, round(float(s9[s][mm].mean()), 2), round(float(score), 1), round(float(rnd), 2), round(float(bf), 2), round(ratio, 1), str(nm[M['top'][z, x]]), zone_of(x, z)))
        rows.sort(key=lambda r: -r[5]); write_csv('D1_매끈한판', rows, ['x', 'y', 'z', '크기', '평균경사', '점수', '둥글기', '상자채움', '둘레거칠기배', '지표', '지역'])
        P('   D1', len(rows), '지역별', collections.Counter(r[10] for r in rows).most_common())
        # D2 재질 원·사각 판: 잔디 바탕 속 다른 재질 판
        grass = np.isin(M['top'], I('grass_block')); rows = []
        for mat in ('stone', 'dirt', 'coarse_dirt', 'gravel', 'andesite', 'sand', 'cobblestone', 'podzol', 'tuff', 'diorite', 'granite', 'clay', 'mud', 'snow_block', 'rooted_dirt', 'moss_block'):
            if not I(mat): continue
            m = (M['top'] == I(mat)[0]) & valid & ~fluidcol & ~excl; lab, n = ndi.label(m); idx = np.arange(1, n+1); area = ndi.sum(m, lab, idx).astype(int); sel = np.nonzero((area >= 30) & (area <= 3000))[0]+1; sl = ndi.find_objects(lab)
            for lb in sel:
                s = sl[lb-1]; z0, z1, x0, x1 = max(0, s[0].start-4), s[0].stop+4, max(0, s[1].start-4), s[1].stop+4; mm = lab[z0:z1, x0:x1] == lb; a = int(mm.sum())
                ring = ndi.binary_dilation(mm, iterations=3) & ~mm; gs = grass[z0:z1, x0:x1][ring].mean()
                if gs < 0.85: continue
                zz, xx = np.nonzero(mm); cz, cx = zz.mean(), xx.mean(); rmax = np.hypot(zz-cz, xx-cx).max()+0.5; rnd = a/(np.pi*rmax**2); hh = np.ptp(zz)+1; ww = np.ptp(xx)+1; bf = a/(hh*ww)
                shape = '원' if rnd >= 0.78 else ('사각' if bf >= 0.92 and min(hh, ww) >= 5 else '')
                if not shape: continue
                x = x0+int(xx[np.argmin(np.hypot(zz-cz, xx-cx))]); z = z0+int(zz[np.argmin(np.hypot(zz-cz, xx-cx))])
                rows.append((x, tp(M, x, z), z, a, shape, round(float(max(rnd, bf))*100, 1), round(float(rnd), 2), round(float(bf), 2), mat, int(ww), int(hh), zone_of(x, z)))
        rows.sort(key=lambda r: (-r[5], -r[3])); write_csv('D2_재질판', rows, ['x', 'y', 'z', '크기', '모양', '점수', '둥글기', '상자채움', '재질', '폭x', '폭z', '지역'])
        P('   D2', len(rows), collections.Counter((r[8], r[4]) for r in rows).most_common(12))
        # D3 풀 사이 흙·돌 노출(작은 것): 잔디에 둘러싸인 1–29칸 흙(위가 공기)
        rows = []
        for mat in ('dirt', 'stone'):
            if not I(mat): continue
            m = (M['top'] == I(mat)[0]) & valid & ~fluidcol & ~excl & np.isin(M['ab'], I('air')); lab, n = ndi.label(m); idx = np.arange(1, n+1); area = ndi.sum(m, lab, idx).astype(int)
            g8 = ndi.uniform_filter(grass.astype(np.float32), 5); pos = ndi.center_of_mass(m, lab, idx); mg = ndi.mean(g8, lab, idx)
            for lb, a, (z, x), gq in zip(idx, area, pos, mg):
                if a > 29 or gq < 0.6: continue
                z = int(round(z)); x = int(round(x))
                if lab[z, x] != lb:
                    zz, xx = np.nonzero(lab[max(0, z-3):z+4, max(0, x-3):x+4] == lb)
                    if not len(zz): continue
                    z = max(0, z-3)+zz[0]; x = max(0, x-3)+xx[0]
                rows.append((x, tp(M, x, z), z, int(a), mat, round(float(gq), 2), bool(M['tree'][z, x]), zone_of(x, z)))
        write_csv('D3_풀사이노출', rows, ['x', 'y', 'z', '크기', '재질', '둘레잔디비율', '나무열', '지역'])
        P('   D3', len(rows), collections.Counter((r[4], '1칸' if r[3] == 1 else ('2-4' if r[3] <= 4 else '5-29')) for r in rows).most_common(), '지역', collections.Counter(r[7] for r in rows).most_common(6))
    if 'E' in args:
        P('== E 그 밖')
        def clusters(mask, name, extra=None, it=2):
            mask = mask & valid & ~excl; lab, n = ndi.label(ndi.binary_dilation(mask, iterations=it)); idx = np.arange(1, n+1)
            if n == 0: write_csv(name, [], ['x', 'y', 'z', '칸수', '지역']); return []
            cnt = ndi.sum(mask, lab, idx).astype(int); pos = ndi.maximum_position(mask.astype(np.int8), lab, idx); rows = []
            for c, (z, x) in zip(cnt, pos): rows.append((int(x), tp(M, x, z), int(z), int(c), str(nm[M['top'][z, x]]), str(nm[M['sf'][z, x]]), zone_of(x, z)))
            rows.sort(key=lambda r: -r[3]); write_csv(name, rows, ['x', 'y', 'z', '칸수', '지표', '맨위', '지역']); P('   ', name, '무리', len(rows), '칸', int(mask.sum()), '지역', collections.Counter(r[6] for r in rows).most_common(6)); return rows
        clusters(M['fall'] > 0, 'E1_뜬모래자갈'); clusters(M['flo'] > 0, 'E2_뜬유체'); clusters(M['fls'] > 0, 'E3_끊긴유체벽'); clusters(M['cov'] > 0, 'E4_받침없는덮개'); clusters(M['snp'] > 0, 'E5_풀위눈')
        # E6 뜬 덩어리: 맨 위 지면 블록 밑이 공기(gap>0)인 열 무리 가운데, 둘레가 모두 더 낮은 것
        g = (M['gap'] > 0) & valid & ~excl; lab, n = ndi.label(g, np.ones((3, 3))); idx = np.arange(1, n+1); area = ndi.sum(g, lab, idx).astype(int); sl = ndi.find_objects(lab); rows = []
        for lb in np.nonzero(area <= 60)[0]+1:
            s = sl[lb-1]; z0, z1, x0, x1 = max(0, s[0].start-1), s[0].stop+1, max(0, s[1].start-1), s[1].stop+1; mm = lab[z0:z1, x0:x1] == lb; ring = ndi.binary_dilation(mm, np.ones((3, 3))) & ~mm
            hin = H[z0:z1, x0:x1][mm]; gp = M['gap'][z0:z1, x0:x1][mm]; hout = H[z0:z1, x0:x1][ring]
            if not ring.any() or hout.max() >= hin.min(): continue   # 옆이 같은 높이 이상이면 처마·다리(붙어 있음)
            zz, xx = np.nonzero(mm); x = x0+int(xx[0]); z = z0+int(zz[0]); rows.append((x, tp(M, x, z), z, int(mm.sum()), int(gp.min()), bool(M['tree'][z0:z1, x0:x1][mm].any()), str(nm[M['top'][z, x]]), zone_of(x, z)))
        rows.sort(key=lambda r: -r[3]); write_csv('E6_뜬덩어리', rows, ['x', 'y', 'z', '열수', '밑빈칸', '나무열', '지표', '지역']); P('    E6 뜬 덩어리', len(rows), collections.Counter(r[6] for r in rows).most_common(8), collections.Counter(r[7] for r in rows).most_common(6))
        # E7 얇은 껍질 밑 빈칸: 완만한 곳(9칸 경사<0.4)에서 지표 블록 바로 밑이 공기
        gz, gx = np.gradient(ndi.uniform_filter(Hf, 9)); s9 = np.hypot(gz, gx); clusters((M['gap'] > 0) & (s9 < 0.4) & ~M['tree'], 'E7_껍질밑빈칸', it=1)
