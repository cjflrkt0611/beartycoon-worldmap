"""12-21 2단계: 1칸 구멍·돌출 후보를 찾아 좁히는 기준(둘레 면 맞춤·계단 단·밀도·잠금)으로 가른다(읽기만).
사용: 12-21_2_찾기.py <지도 전|후> <회차> [기준 json 경로]
 회차 1 = 출발점 지도에서 전부, 회차 2↑ = 작업본 지도에서 '앞 회차에 바꾼 열 2칸 안에 새로 생긴 것'만.
결과: Editing\\12-21\\후보<회차>.npz (후보마다 수치·탈락 사유·고칠 높이), 후보<회차>.json(요약)"""
import sys, importlib.util, pathlib, json, collections, time
sp = importlib.util.spec_from_file_location('k21', str(pathlib.Path(__file__).with_name('12-21_공통.py'))); K = importlib.util.module_from_spec(sp); sp.loader.exec_module(K)
import numpy as np
from scipy import ndimage as ndi
C, F, io, P, ED, W, S8 = K.C, K.F, K.io, K.P, K.ED, K.W, K.S8
which = sys.argv[1]; PASS = int(sys.argv[2])
CRIT = dict(깊이최대=2, 둘레잔차평균최대=0.6, 가운데잔차최소=0.9, 단잇기최대=2, 밀도창=32, 밀도최대=0.04, 밀도넘을때_가운데잔차최소=1.8, 변화최대=2)
if len(sys.argv) > 3: CRIT.update(json.load(open(sys.argv[3], encoding='utf8')))
P('기준', CRIT)
REASONS = ['통과', '표시(건물·유체·동굴·나무·뜬블록)', '깊이3↑', '잠금', '계단 단 끝·꺾인 점', '둘레 울퉁불퉁', '가운데 덜 튐', '밀도(자연 거칠기)', '고칠 높이 없음', '앞 회차와 무관(옮겨 간 것 아님)']

M = K.mosaic(which)
H, Hs, fluidcol, valid, excl, I = F.prep(M)
big = np.int16(400); Hc = np.where(valid, Hs, big)
clo = ndi.grey_closing(Hc, size=(3, 3)); RA = (clo - Hc).astype(np.int16); RA[~valid] = 0
Ho = np.where(valid, H, np.int16(-100)); opn = ndi.grey_opening(Ho, size=(3, 3)); RB = (Ho - opn).astype(np.int16); RB[~valid] = 0; RB[fluidcol & (M['hf'].astype(np.int16) - 64 >= H)] = 0
roughA = (ndi.maximum_filter(clo, 5) - ndi.minimum_filter(clo, 5)).astype(np.int16)
roughB = (ndi.maximum_filter(opn, 5) - ndi.minimum_filter(opn, 5)).astype(np.int16)
L, lock = K.locks(M, H, valid, fluidcol)
P('잠금 열', {k: int(v.sum()) for k, v in L.items()}, '합', int(lock.sum()))
zmap, znames = K.zone_map()

# 앞 회차 정보(2회차↑): 바뀐 열, 출발점의 특징 칸, 출발점 기준 밀도
MEASURE = PASS >= 90          # 재기 전용: 회차 제한 없이 전부, 밀도는 출발점 기준
if MEASURE:
    near = None; d0 = np.load(ED / '특징_전.npz'); dens = d0['dens']
elif PASS > 1:
    chg = np.zeros((W, W), bool)
    for q in range(1, PASS):
        d = np.load(ED / f'결정{q}.npz'); chg |= d['fix'] != 0
    near = ndi.binary_dilation(chg, iterations=2)
    d0 = np.load(ED / '특징_전.npz'); feat0 = d0['feat']; dens = d0['dens']
else:
    near = None

rows = []      # x, z, 종류(0 구멍 1 돌출), 넓이, 깊이, 둘레(0 평탄 속 1 완만 2 거친 비탈), 지역, 둘레잔차, 가운데잔차, 단잇기, 밀도, 고칠높이차, 사유
fix = np.zeros((W, W), np.int8)          # 고칠 높이 차(+ 메움, − 깎음)
featall = np.zeros((W, W), bool); spike = np.zeros((W, W), bool)
labs = {}
for kind, R, rough in ((0, RA, roughA), (1, RB, roughB)):
    m = R >= 1; lab, n = ndi.label(m, S8); labs[kind] = lab
    idx = np.arange(1, n + 1); area = ndi.sum(m, lab, idx).astype(int); mxd = ndi.maximum(R, lab, idx).astype(int)
    sl = ndi.find_objects(lab)
    small = [lb for lb in np.nonzero(area <= 4)[0] + 1 if (sl[lb - 1][0].stop - sl[lb - 1][0].start) <= 2 and (sl[lb - 1][1].stop - sl[lb - 1][1].start) <= 2]
    P('종류', kind, '덩어리', n, '2×2 이하', len(small))
    for lb in small:
        s = sl[lb - 1]; z0, z1, x0, x1 = s[0].start, s[0].stop, s[1].start, s[1].stop
        bm = lab[z0:z1, x0:x1] == lb; featall[z0:z1, x0:x1] |= bm
        zz, xx = np.nonzero(bm); zz = zz + z0; xx = xx + x0
        dp = int(mxd[lb - 1]); kz, kx = int(zz[0]), int(xx[0])
        ctx = 0 if rough[kz, kx] <= 1 else (1 if rough[kz, kx] <= 3 else 2)
        zn = int(zmap[kz, kx])
        # 12-13 표시
        if kind == 0:
            flag = excl[zz, xx].any() or fluidcol[zz, xx].any() or (M['cav'][zz, xx] >= 4).any() or dp >= 6 or M['tree'][max(0, z0 - 1):z1 + 1, max(0, x0 - 1):x1 + 1].any()
        else:
            flag = excl[zz, xx].any() or (M['gap'][zz, xx] > 0).any() or M['tree'][zz, xx].any()
        rec = [int(xx.mean() + .5), int(zz.mean() + .5), kind, int(bm.sum()), dp, ctx, zn, -1.0, 0.0, -1, -1.0, 0, 0]
        if PASS > 1 and not MEASURE and not (near[zz, xx].any() and not feat0[zz, xx].any()):
            rec[12] = 9; rows.append(rec); continue
        if flag: rec[12] = 1; rows.append(rec); continue
        if dp > CRIT['깊이최대']: rec[12] = 2; rows.append(rec); continue
        # 둘레 면 맞춤: 덩어리 상자 ±2 창, 덩어리 칸 뺀 칸에 평면
        wz0, wz1, wx0, wx1 = max(0, z0 - 2), min(W, z1 + 2), max(0, x0 - 2), min(W, x1 + 2)
        hw = H[wz0:wz1, wx0:wx1].astype(np.float64); inb = np.zeros(hw.shape, bool); inb[zz - wz0, xx - wx0] = True
        ok = ~inb & valid[wz0:wz1, wx0:wx1] & ~fluidcol[wz0:wz1, wx0:wx1]
        gz, gx = np.mgrid[wz0:wz1, wx0:wx1]
        if ok.sum() < 12: rec[12] = 5; rows.append(rec); continue
        A = np.stack([np.ones(ok.sum()), (gx[ok] - kx).astype(float), (gz[ok] - kz).astype(float)], 1)
        coef, *_ = np.linalg.lstsq(A, hw[ok], rcond=None)
        pl = coef[0] + coef[1] * (gx - kx) + coef[2] * (gz - kz)
        rr = hw - pl; ringmad = float(np.abs(rr[ok]).mean()); cres = rr[inb]
        sgn = -1 if kind == 0 else 1
        cmin = float((sgn * cres).min())           # 덩어리 칸 모두가 이만큼 이상 튐
        rec[7] = round(ringmad, 3); rec[8] = round(cmin, 3)
        # 계단 단: 덩어리와 같은 높이 쪽(구멍: ≤ 덩어리 최고, 돌출: ≥ 덩어리 최저)으로 4방 이어진 칸 수(9×9 창, 덩어리 빼고)
        hb = int(H[zz, xx].max()) if kind == 0 else int(H[zz, xx].min())
        tz0, tz1, tx0, tx1 = max(0, z0 - 4), min(W, z1 + 4), max(0, x0 - 4), min(W, x1 + 4)
        ht = H[tz0:tz1, tx0:tx1]; same = (ht <= hb) if kind == 0 else (ht >= hb)
        same &= valid[tz0:tz1, tx0:tx1]
        lt, _ = ndi.label(same); ids = np.unique(lt[zz - tz0, xx - tx0]); ids = ids[ids > 0]
        ext = int(np.isin(lt, ids).sum()) - int(bm.sum())
        rec[9] = ext
        if ext <= CRIT['단잇기최대']: spike[zz, xx] = True       # 혼자 튀는 점(계단 단이 아닌 것) — 밀도 셈에 씀
        if lock[zz, xx].any(): rec[12] = 3; rows.append(rec); continue
        if ext > CRIT['단잇기최대']: rec[12] = 4; rows.append(rec); continue
        if ringmad > CRIT['둘레잔차평균최대']: rec[12] = 5; rows.append(rec); continue
        if cmin < CRIT['가운데잔차최소']: rec[12] = 6; rows.append(rec); continue
        # 고칠 높이: 맞춘 면 반올림, 둘레 8방 안쪽으로 자름(새 돌출·구멍 안 만들게), 변화 ±2 이하
        ring8 = ndi.binary_dilation(inb, S8) & ~inb & valid[wz0:wz1, wx0:wx1]
        tgt = np.rint(pl[inb]).astype(int); cur = H[zz, xx].astype(int)
        if kind == 0:
            tgt = np.minimum(tgt, int(hw[ring8].min())); tgt = np.minimum(tgt, cur + CRIT['변화최대']); tgt = np.minimum(tgt, 240); dlt = tgt - cur; good = (dlt > 0).all()
        else:
            tgt = np.maximum(tgt, int(hw[ring8].max())); tgt = np.maximum(tgt, cur - CRIT['변화최대']); dlt = tgt - cur; good = (dlt < 0).all()
        if not good: rec[12] = 8; rows.append(rec); continue
        rec[11] = int(dlt.mean())
        rec[12] = -1          # 밀도 판정 전 통과
        rows.append(rec)
        fix[zz, xx] = dlt

R_ = np.array(rows, dtype=np.float64)
# 밀도: 2×2 이하 특징 칸(표시·깊이 상관없이 모든 1칸 요철)의 32칸 창(가운데 기준, 미끄러지는 창) 비율 — 회차 1 지도 기준으로 고정
if PASS == 1 and which == '전':
    dens = ndi.uniform_filter(spike.astype(np.float32), CRIT['밀도창'], mode='constant')      # 밀도 = 혼자 튀는 점(표시 없음·깊이≤2·계단 단 아님, 둘레·잠금 무관) 칸 비율
    densall = ndi.uniform_filter(featall.astype(np.float32), CRIT['밀도창'], mode='constant')
    np.savez_compressed(ED / '특징_전.npz', feat=featall, spike=spike, dens=dens.astype(np.float16), densall=densall.astype(np.float16))
    pp = np.array([r[12] == -1 for r in rows]); xs_ = np.array([r[0] for r in rows]); zs_ = np.array([r[1] for r in rows])
    dv = dens[zs_[pp], xs_[pp]]; da = densall[zs_[pp], xs_[pp]]
    P('밀도 앞까지 통과', int(pp.sum()), '튀는 점 밀도 넘는 수', {t: int((dv > t).sum()) for t in (0.005, 0.01, 0.02, 0.03, 0.04)}, '모든 요철 밀도 넘는 수', {t: int((da > t).sum()) for t in (0.02, 0.04, 0.06, 0.08, 0.10)})
xs = R_[:, 0].astype(int); zs = R_[:, 1].astype(int)
R_[:, 10] = np.round(dens[zs, xs].astype(np.float64), 4)
pend = R_[:, 12] == -1
over = pend & (R_[:, 10] > CRIT['밀도최대']) & (R_[:, 8] < CRIT['밀도넘을때_가운데잔차최소'])
R_[over, 12] = 7; R_[pend & ~over, 12] = 0
# 밀도로 빠진 칸은 고칠 높이에서 지움
for kind in (0, 1):
    sel = (R_[:, 12] == 7) & (R_[:, 2] == kind)
    if sel.any():
        lab = labs[kind]; ids = lab[zs[sel], xs[sel]]; lut = np.zeros(lab.max() + 1, bool); lut[ids] = True; lut[0] = False; fix[lut[lab]] = 0
np.savez_compressed(ED / f'후보{PASS}.npz', rows=R_.astype(np.float32), fix=fix, cols=np.array(['x', 'z', '종류', '넓이', '깊이', '둘레', '지역', '둘레잔차', '가운데잔차', '단잇기', '밀도', '고칠차', '사유']))
summ = {}
for kind, kn in ((0, '구멍'), (1, '돌출')):
    k = R_[:, 2] == kind
    summ[kn] = {REASONS[r]: int(((R_[:, 12] == r) & k).sum()) for r in range(len(REASONS))}
    summ[kn + '_2×2이하_전체'] = int(k.sum())
    t = k & (R_[:, 12] == 0)
    summ[kn + '_통과_둘레별'] = {nm: int((t & (R_[:, 5] == c)).sum()) for c, nm in enumerate(['평탄 속', '완만', '거친 비탈'])}
    summ[kn + '_통과_지역별'] = {znames[z]: int((t & (R_[:, 6] == z)).sum()) for z in range(len(znames))}
    summ[kn + '_통과_깊이별'] = {str(d): int((t & (R_[:, 4] == d)).sum()) for d in (1, 2)}
    tg = k & (R_[:, 12] != 1) & (R_[:, 12] != 2) & (R_[:, 12] != 9)
    summ[kn + '_표시없고깊이1-2_둘레별'] = {nm: int((tg & (R_[:, 5] == c)).sum()) for c, nm in enumerate(['평탄 속', '완만', '거친 비탈'])}
summ['고칠 칸'] = int((fix != 0).sum()); summ['메울 칸'] = int((fix > 0).sum()); summ['깎을 칸'] = int((fix < 0).sum())
summ['기준'] = CRIT
P(json.dumps(summ, ensure_ascii=False, indent=1))
json.dump(summ, open(ED / f'후보{PASS}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
