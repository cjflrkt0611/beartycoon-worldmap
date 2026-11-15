"""05-0A3 검수(읽기만). 전 = 05-0A3_전판독(백업/05-0A3), 후 = 05-0A3_적용후판독.
 - 리전: 바뀐 리전(백업 대비) ⊆ 대상 6, 그 밖 리전 = 해시 목록과 같음(r.9.3 은 읽지 않음)
 - 전체(6리전): 지형 높이·유체·수관/줄기·바이옴 변경 0, 구역 밖 변경 0, 잠금 칸(잠금+굽은 여유+지역 랜드마크) 변경 0, 진입로16·03-1 핵심층 변경 0
 - 구역별 05-0A 자동 검사(곧은 경계·도형·4칸 격자·거울·반복·등고선 띠·반점) + 동심 띠 + 품질 기준 반점
 - 새 검사: 평지(경사<0.3) 세 재질 600칸↑ 덩어리 0, 회백토가 짙은 침엽·짙은 숲 수관 밖 평지에 0, 안산암 평지 0, 고리 꽃밭·가장자리에서 잘린 꽃밭 0
 - ④ 식물 종류 경계 계단: 마른/초록 식물 경계의 4칸 격자 비율·바이옴 경계와 겹침(전/후)
 - 세 재질 칸 수·평지 비율·덩어리 수(전/후), 강도(b5a2_측정: 덮개·맨 잔디 …)
출력: QA/05-0A3_검수.json. 실행: python -I Source/05-0A3_검수.py"""
import sys, json, hashlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy import ndimage as ndi
from b50_공통 import *
import b50_검사 as K
import b5a2_측정 as MS
from b23_접경 import wind_entry_lock
A, na, ba = load_read('05-0A3_전'); B, nb, bb = load_read('05-0A3_적용후')
J = json.loads((ED/'05-0A3_지면설계.json').read_text(encoding='utf8')); Z = np.load(ED/'05-0A3_지면설계.npz')
BJ = json.loads((QA/'05-0A3_백업.json').read_text(encoding='utf8'))
core = np.load(ED/'03-2A_진단.npz')['core31']; E16, _ = wind_entry_lock(ED)
NA = np.array(na, dtype=object); NB = np.array(nb, dtype=object); BA = np.array(ba, dtype=object); BB = np.array(bb, dtype=object)
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
RS = ['r.0.3', 'r.8.5', 'r.1.4', 'r.2.4', 'r.9.5', 'r.10.5']
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
out = {'리전': {}, '구역': {}}
allow = set(r+'.mca' for r in RS)
out['리전']['바뀐리전'] = [f for f in sorted(allow) if sha(REGION/f) != BJ['리전'][f]['백업해시']]
REF = {}
for l in (QA/'리전해시_작업장월드.txt').read_text(encoding='utf8').splitlines():
    p_ = l.split('\t')
    if p_[0].startswith('region/'): REF[p_[0][7:]] = p_[2]
others = [p.name for p in sorted(REGION.glob('*.mca')) if p.name not in allow and p.name != 'r.9.3.mca']
out['리전']['허용밖_바뀐리전'] = [f for f in others if REF.get(f) and sha(REGION/f) != REF[f]]
out['리전']['허용밖_검사한리전수'] = len(others); out['리전']['r.9.3'] = '읽지 않음(0019 작업)'
# 6리전 영역
AR = np.zeros((6000, 6000), bool)
for r in RS:
    rx, rz = map(int, r.split('.')[1:3]); AR[rz*512:rz*512+512, rx*512:rx*512+512] = True
dg = (A['g'] != B['g']) & AR; dfl = ((A['fl'] != B['fl']) | (A['flv'] != B['flv'])) & AR
dgid = (NA[A['gid']] != NB[B['gid']]) & AR; dcov = (NA[A['cov']] != NB[B['cov']]) & AR
dbio = (BA[A['bio']] != BB[B['bio']]) & AR
leafA = np.array(['leaves' in n or '_log' in n for n in na])[A['tid']] & (A['top'] > A['g']+2); leafB = np.array(['leaves' in n or '_log' in n for n in nb])[B['tid']] & (B['top'] > B['g']+2)
ZMall = np.zeros((6000, 6000), bool); LOCKall = ZMall.copy()
for zn, zi in J['구역'].items():
    x0, z0 = zi['x0'], zi['z0']; zm = Z[f'{zn}|ZM']; h, w = zm.shape
    lk = Z[f'{zn}|lock'] | Z[f'{zn}|LANDMARK']
    ZMall[z0:z0+h, x0:x0+w] |= zm | (Z[f'{zn}|NT'] >= 0) | (Z[f'{zn}|NC'] >= 0)
    LOCKall[z0:z0+h, x0:x0+w] |= lk & (Z[f'{zn}|NT'] < 0) & (Z[f'{zn}|NC'] < 0)
anyd = dgid | dcov
out['전체'] = dict(지형높이변경=int(dg.sum()), 유체변경=int(dfl.sum()), 수관_줄기_변경=int(((leafA != leafB) & AR).sum()), 바이옴변경열=int(dbio.sum()),
                 구역밖_블록변경=int((anyd & ~ZMall).sum()), 잠금칸_바닥변경=int((dgid & LOCKall).sum()), 잠금칸_덮개변경=int((dcov & LOCKall).sum()),
                 진입로16_변경=int((anyd & E16).sum()), 핵심층031_변경=int((anyd & core).sum()), 바닥변경=int(dgid.sum()), 덮개변경=int(dcov.sum()))
water = A['fl'] > A['g']
RM = region_map()[0]
rng = np.random.default_rng(3); n_ = ndi.gaussian_filter(rng.standard_normal((800, 800)), 3)
DENSEA = np.array([('leaves' in n) and any(k in n for k in ('spruce', 'pine', 'dark_oak', 'pale_oak')) for n in na])
DENSEB = np.array([('leaves' in n) and any(k in n for k in ('spruce', 'pine', 'dark_oak', 'pale_oak')) for n in nb])
GREEN = ['short_grass', 'tall_grass', 'fern', 'large_fern', 'bush']; DRY = ['short_dry_grass', 'tall_dry_grass', 'dead_bush']
def three(gidn, msk, slope, ndense):
    r = {}
    for m in ('andesite', 'podzol', 'coarse_dirt'):
        mm = (gidn == m) & msk; fl_ = mm & (slope < 0.3)
        lab, n = ndi.label(fl_); sz = np.bincount(lab.ravel())[1:] if n else np.zeros(0, int)
        r[m] = dict(칸=int(mm.sum()), 평지칸=int(fl_.sum()), 평지비율=round(float(fl_.sum())/max(mm.sum(), 1), 3), 평지600덩어리=int((sz >= 600).sum()),
                    평지600덩어리칸=int(sz[sz >= 600].sum()), 평지최대덩어리=int(sz.max()) if len(sz) else 0)
    pz = (gidn == 'podzol') & msk & (slope < 0.3)
    r['회백토_수관밖평지'] = int((pz & (ndense < 0.25)).sum())
    r['안산암_평지'] = r['andesite']['평지칸']
    return r
selftest = {}
for zn, zi in J['구역'].items():
    x, z, s = zi['상자']; M = 40
    sl = (slice(z-M, z+s+M), slice(x-M, x+s+M))
    x0, z0 = zi['x0'], zi['z0']; zm_full = Z[f'{zn}|ZM']; h, w = zm_full.shape
    def cut(a):      # 설계 창(x0,z0,h,w) 배열 → 검사 창(sl)
        o = np.zeros((s+2*M, s+2*M), a.dtype); oz, ox = (z-M)-z0, (x-M)-x0
        o[:, :] = a[oz:oz+s+2*M, ox:ox+s+2*M]; return o
    ZMw = cut(zm_full); EDw = cut(Z[f'{zn}|EDIT']); LMw = cut(Z[f'{zn}|LANDMARK']); MIXw = cut(Z[f'{zn}|MIX']); LKw = cut(Z[f'{zn}|lock'])
    ga = A['g'][sl]; pa = phys_map(A['gid'][sl].astype(int), A['cov'][sl].astype(int), na); pb = phys_map(B['gid'][sl].astype(int), B['cov'][sl].astype(int), nb)
    land = (ga > -64) & (A['fl'][sl] <= ga); path = NA[A['gid'][sl]] == 'dirt_path'
    wsl = water[sl]; dW = ndi.distance_transform_edt(~wsl) if wsl.any() else np.full(wsl.shape, 1e9)
    m = land & ~path & (pa > 0)
    chg = (pa != pb) & m
    gA = NA[A['gid'][sl]]; gB = NB[B['gid'][sl]]; cA = NA[A['cov'][sl]]; cB = NB[B['cov'][sl]]
    r = {}
    r['물가12_변경'] = int(((gA != gB) | (cA != cB))[(dW <= 12) & land].sum())
    n0, n1, lst, _ = K.lines_all(pb, m, c0=pa); r['새곧은경계_정확16'] = n0; r['새곧은경계_1칸32'] = n1; r['새곧은경계목록'] = [dict(l, x=l['x']+x-M, z=l['z']+z-M) for l in lst][:5]
    bl = K.blobs(pb, m); blc = []
    for b_ in bl:
        k = [k for k, v in K.GRPN.items() if v == b_['재질']][0]; lab, _ = ndi.label((pb == k) & m); j = lab[b_['z'], b_['x']]
        if j and chg[lab == j].any(): blc.append(dict(b_, x=b_['x']+x-M, z=b_['z']+z-M))
    r['둥근도형_바뀐덩어리'] = blc
    r['격자4_바뀐칸'] = round(K.grid4(np.where(chg, pb, 0), m, x-M, z-M), 2) if chg.sum() > 50 else '바뀐 칸 적음'
    newmat = (chg & (pb != 1)).astype(np.float32)
    if newmat.sum() > 200:
        nw, fr, _ = K.mirror(newmat, None); r['거울_새재질'] = dict(창=nw, 비율08=round(fr, 4))
        nr, rr, _ = K.repeat(newmat, None); r['반복_새재질'] = dict(창=nr, 비율=round(rr, 4))
    else:
        r['거울_새재질'] = r['반복_새재질'] = '새 재질 적음(200칸 미만)'
    clean = (chg & (pb == 1)).astype(np.float32)
    if clean.sum() > 200:
        nw, fr, _ = K.mirror(clean, None); r['거울_청소층'] = dict(창=nw, 비율08=round(fr, 4))
    bd = K.bands(pb, ga, m); bdc = []
    for b_ in bd:
        k = [k for k, v in K.GRPN.items() if v == b_['재질']][0]; lab, _ = ndi.label((pb == k) & m, structure=np.ones((3, 3))); j = lab[b_['z'], b_['x']]
        if j and chg[lab == j].any(): bdc.append(dict(b_, x=b_['x']+x-M, z=b_['z']+z-M))
    r['등고선띠_바뀐덩어리'] = bdc
    # 반점(새 재질): 섞임 허용 칸(규칙상 블록 단위 섞임) 밖에서만
    nsp = 0; nis = 0; lsp = []
    newc = chg & (pb != 1)
    for k in np.unique(pb[newc]):
        lab, nl = ndi.label((pb == k) & m)
        sz = np.bincount(lab.ravel()); nn_ = np.bincount(lab.ravel(), weights=(newc & (pb == k)).ravel().astype(float))
        mx = np.bincount(lab.ravel(), weights=((pb == k) & MIXw).ravel().astype(float))
        for j in np.nonzero(nn_ > 0)[0]:
            if j == 0 or mx[j] >= 0.5*sz[j]: continue
            if sz[j] < 50 or (sz[j] < 600 and nn_[j] > 0.7*sz[j]):
                zz, xx = np.nonzero(lab == j); lsp.append(dict(재질=K.GRPN.get(int(k)), 칸=int(sz[j]), 새칸=int(nn_[j]), x=int(xx.mean())+x-M, z=int(zz.mean())+z-M))
                if sz[j] < 50: nsp += 1
                else: nis += 1
    r['반점50_새재질_섞임구역밖'] = nsp; r['외딴600_새재질_섞임구역밖'] = nis; r['반점목록'] = lsp[:6]
    r['섞임구역_새재질칸'] = int((newc & MIXw).sum())
    # 동심 띠
    rb = RM[sl]; rbd = np.zeros_like(rb, bool); rbd[:, 1:] |= rb[:, 1:] != rb[:, :-1]; rbd[1:, :] |= rb[1:, :] != rb[:-1, :]
    refs = {'해안·물가': dW, '지역경계': ndi.distance_transform_edt(~rbd) if rbd.any() else np.full(rb.shape, 1e9)}
    ca = pa.astype(np.int32) + 20*(gA == 'rooted_dirt'); cb = pb.astype(np.int32) + 20*(gB == 'rooted_dirt')
    mm = land & ~path
    r['동심띠_재질_블록'] = [dict(h_, x=h_['x']+x-M, z=h_['z']+z-M) for h_ in MS.concentric(ca, cb, mm, refs)]
    # 섞임 묶음 판정: 블록 단위 섞임(회백토 ≤35%·거친 흙 ≤30%)은 모든 거리 등고선에 경계 칸을 만들어 블록 검사로는 늘 걸린다.
    # 칸마다 σ2 주변 비율로 '주재질 / 주재질+섞임재질(비율 12%↑)' 묶음 지도를 만들고, 그 묶음 경계(섞임 구역의 가장자리)가 지역 경계·해안선과 나란한지 본다.
    KS = sorted(set(np.unique(ca[mm]).tolist()) | set(np.unique(cb[mm]).tolist()) | {99})     # 99 = 자체 시험 가짜 띠
    def mixlabel(c, msk):
        """칸마다 σ3 주변 비율 → 묶음 = 주재질×100 + (7%↑ 섞인 둘째 재질, 없으면 0). 전·후 같은 부호. 섞임 구역 하나가 한 묶음이 됨."""
        den = np.maximum(ndi.gaussian_filter(msk.astype(np.float32), 3.0), 1e-3)
        F = np.stack([ndi.gaussian_filter(((c == k) & msk).astype(np.float32), 3.0)/den for k in KS])
        o = np.argsort(-F, 0); d1 = np.array(KS)[o[0]]; f2 = np.take_along_axis(F, o[1:2], 0)[0]; d2 = np.array(KS)[o[1]]
        return (d1*100 + np.where(f2 >= 0.07, d2, 0)).astype(np.int32)
    # 걸린 띠마다: 칸의 절반 이상이 시험 구역 마스크 가장자리 4칸 안이면 '구역가장자리'(시험 범위를 자른 선, 전체 적용 때는 없음)로 따로 센다
    zedge = ndi.binary_dilation(ZMw ^ ndi.binary_erosion(ZMw), iterations=4)
    lkr = LKw | LMw | ~ZMw; ledge = ndi.binary_dilation(lkr ^ ndi.binary_erosion(lkr), iterations=4) & ~zedge      # 잠금(물가 여유·구조물·지역 랜드마크) 가장자리
    def conc_split(la_, lb_, msk):
        lab_ = la_; out_in, out_edge = [], []
        for h_ in MS.concentric(la_, lb_, msk, refs, masks=False):
            out_in.append(h_)
        hits_, hm_ = MS.concentric(la_, lb_, msk, refs, masks=True)
        labh, nh = ndi.label(ndi.binary_dilation(hm_, iterations=1), structure=np.ones((3, 3)))
        res_in, res_edge = [], []
        for h_ in hits_:
            j = labh[min(max(h_['z'], 0), labh.shape[0]-1), min(max(h_['x'], 0), labh.shape[1]-1)]
            cells = (labh == j) & hm_ if j else np.zeros_like(hm_)
            if not cells.any():     # 중심이 띠 밖이면 가장 가까운 띠 덩어리
                d_, (iz_, ix_) = ndi.distance_transform_edt(labh == 0, return_indices=True); j = labh[iz_[h_['z'], h_['x']], ix_[h_['z'], h_['x']]]; cells = (labh == j) & hm_
            fe = float(zedge[cells].mean()) if cells.any() else 0.0
            fl_ = float(ledge[cells].mean()) if cells.any() else 0.0
            d2 = dict(h_, x=h_['x']+x-M, z=h_['z']+z-M, 구역가장자리비율=round(fe, 2), 잠금가장자리비율=round(fl_, 2))
            (res_edge if fe >= 0.5 else (res_lock if fl_ >= 0.5 else res_in)).append(d2)
        return res_in, res_edge
    res_lock = []
    chg_d = ndi.binary_dilation(ca != cb, iterations=1)       # 흐림 때문에 안 바뀐 칸(잠긴 사막 안 층 등)의 묶음 값이 바뀌어 '새 경계'로 잡히지 않게
    la_ = mixlabel(ca, mm); lb_ = np.where(chg_d, mixlabel(cb, mm), la_)
    r['동심띠_재질'], r['동심띠_재질_구역가장자리'] = conc_split(la_, lb_, mm)
    r['동심띠_재질_잠금가장자리'] = res_lock
    # 곧은 경계도 섞임 묶음 지도에서(블록 섞임 점이 우연히 한 줄에 놓인 것은 무늬가 아님). 블록 그대로 잰 값은 참고.
    mx_ = m & ~ndi.binary_dilation(MIXw & newc, iterations=1)
    n0m, n1m, lstm, _ = K.lines_all(pb, mx_, c0=pa)
    r['새곧은경계_블록그대로(참고)'] = dict(정확16=r['새곧은경계_정확16'], 칸32=r['새곧은경계_1칸32'])
    inl = [l for l in lstm if not zedge[min(max(l['z'], 0), zedge.shape[0]-1), min(max(l['x'], 0), zedge.shape[1]-1)]]
    edl = [l for l in lstm if zedge[min(max(l['z'], 0), zedge.shape[0]-1), min(max(l['x'], 0), zedge.shape[1]-1)]]
    del r['새곧은경계_정확16'], r['새곧은경계_1칸32']
    r['새곧은경계_구역안'] = len(inl)
    r['새곧은경계목록'] = [dict(l, x=l['x']+x-M, z=l['z']+z-M) for l in inl][:8]
    r['새곧은경계_구역가장자리'] = [dict(l, x=l['x']+x-M, z=l['z']+z-M) for l in edl][:8]
    r['새곧은경계_합계(섞임칸 뺌)'] = dict(정확16=n0m, 칸32=n1m, 구역안=len(inl), 구역가장자리=len(edl))
    r['동심띠_바이옴'] = '바이옴 변경 0(검사 대상 없음)' if not dbio[sl].any() else len(MS.concentric(A['bio'][sl].astype(int), B['bio'][sl].astype(int), (ga > -64), refs))
    # 식물 종류(마른/초록) 경계 동심 띠(④②)
    ptA = np.where(np.isin(cA, DRY), 2, np.where(np.isin(cA, GREEN), 1, 0)); ptB = np.where(np.isin(cB, DRY), 2, np.where(np.isin(cB, GREEN), 1, 0))
    r['동심띠_식물종류'] = len(MS.concentric(ptA, ptB, mm & (ptB > 0), refs))
    st_ = {}
    rs_ = np.random.default_rng(7).random(ca.shape)
    if rbd.any():
        def ft(fk):
            cd_ = ndi.binary_dilation(ca != fk, iterations=1); return len(MS.concentric(la_, np.where(cd_, mixlabel(fk, mm), la_), mm, refs))
        fake = ca.copy(); fake[(refs['지역경계'] <= 12) & mm] = 99; st_['지역경계가짜띠'] = ft(fake)
        fake = ca.copy(); fake[(refs['지역경계'] <= 12) & mm & (rs_ < 0.25)] = 99; st_['지역경계가짜띠_25%섞임'] = ft(fake)
        fake = cb.copy(); fake[(refs['지역경계'] > 14) & (refs['지역경계'] <= 26) & mm & (rs_ < 0.2)] = 99; st_['이번결과에_가짜섞임띠_더함'] = ft(fake)
    if wsl.any():
        fake = ca.copy(); fake[(dW > 0) & (dW <= 12) & mm] = 99
        cd_ = ndi.binary_dilation(ca != fake, iterations=1); st_['물가가짜띠'] = len(MS.concentric(la_, np.where(cd_, mixlabel(fake, mm), la_), mm, refs))
    selftest[zn] = st_
    # 품질 기준 반점: 잔디에 둘러싸인 흙·자갈·모래(크기 무관), 지형 이유 없음(섞임 허용 칸은 규칙상 이유)
    gs = ndi.gaussian_filter(ga.astype(np.float32), 1.5); gz_, gx_ = np.gradient(gs); slope = np.hypot(gz_, gx_)
    curv = ga.astype(np.float32) - ndi.gaussian_filter(ga.astype(np.float32), 4.0); ridge = (curv > 1.0) & (slope > 0.2)
    canB = np.array(['leaves' in n_ for n_ in nb])[B['tid'][sl]] & (B['top'][sl] > B['g'][sl]+2)
    canS = ndi.gaussian_filter(canB.astype(np.float32), 7.0) > 0.12
    loose = np.isin(gB, ['dirt', 'coarse_dirt', 'gravel', 'sand', 'red_sand', 'rooted_dirt']) & land
    logcov = ndi.binary_dilation(np.isin(cB, [c_ for c_ in set(cB.ravel()) if ('_log' in c_ or '_wood' in c_ or c_ in ('cactus', 'mushroom_stem', 'sugar_cane'))]), iterations=1)
    terr8 = ndi.distance_transform_edt(~np.char.endswith(gB.astype(str), 'terracotta')) <= 8
    lab, nl = ndi.label(loose); spots = []; spots_new = []
    grassB = (gB == 'grass_block'); inbox = np.zeros_like(loose); inbox[M:M+s, M:M+s] = True
    for j in range(1, nl+1):
        bm = lab == j
        if not (bm & inbox).any(): continue
        ring = ndi.binary_dilation(bm, iterations=2) & ~bm
        if grassB[ring].mean() < 0.6: continue
        reason = (slope[bm] >= 0.3) | ridge[bm] | (dW[bm] <= 12) | canS[bm] | logcov[bm] | terr8[bm] | (RM[sl][bm] == 7) | MIXw[bm]
        if reason.mean() >= 0.3: continue
        zz, xx = np.nonzero(bm); d_ = dict(칸=int(bm.sum()), 재질=str(gB[bm][0]), x=int(xx.mean())+x-M, z=int(zz.mean())+z-M, 바뀐칸포함=bool(chg[bm].any()), 편집칸=bool(EDw[bm].any()))
        spots.append(d_)
    r['품질기준_반점'] = dict(수=len(spots), 편집칸에있는것=sum(1 for q in spots if q['편집칸']), 목록=sorted(spots, key=lambda q: -q['칸'])[:8])
    # 새 검사: 세 재질(측정 칸 = 구역 마스크 ∩ 육지 ∩ 지역 랜드마크 밖)
    ndA = ndi.gaussian_filter((DENSEA[A['tid'][sl]] & (A['top'][sl] > ga+2)).astype(np.float32), 3.0)
    ndB = ndi.gaussian_filter((DENSEB[B['tid'][sl]] & (B['top'][sl] > B['g'][sl]+2)).astype(np.float32), 3.0)
    meas = ZMw & land & ~LMw
    r['세재질_전'] = three(gA, meas, slope, ndA); r['세재질_후'] = three(gB, meas, slope, ndB)
    r['세재질_후_편집칸'] = three(gB, meas & EDw, slope, ndB)
    r['세재질_후_잠금칸에남은것'] = three(gB, meas & ~EDw, slope, ndB)
    box = np.zeros_like(meas); box[M:M+s, M:M+s] = True
    r['세재질_상자전체(랜드마크 밖)_전'] = three(gA, box & land & ~LMw, slope, ndA); r['세재질_상자전체(랜드마크 밖)_후'] = three(gB, box & land & ~LMw, slope, ndB)
    # 회백토 섞임 비율: 짙은 수관(σ3 0.45↑) 아래 바닥 중 회백토
    under = meas & (ndB > 0.45)
    r['짙은수관아래_회백토%'] = round(100*float(((gB == 'podzol') & under).sum())/max(under.sum(), 1), 1) if under.sum() > 300 else '짙은 수관 적음'
    # 꽃밭 모양
    pt = cut(Z[f'{zn}|PATCH']); comp = []; ring_n = 0; edge_n = 0
    for j in np.unique(pt[pt > 0]):
        bm = pt == j; a_ = bm.sum(); per = (bm[:, 1:] != bm[:, :-1]).sum()+(bm[1:, :] != bm[:-1, :]).sum()
        comp.append(round(float(4*np.pi*a_/max(per, 1)**2*(4/np.pi)**2*np.pi/4), 2))
        if (ndi.binary_fill_holes(bm).sum() - a_) > 0.05*a_: ring_n += 1
        bd_ = bm & ~ndi.binary_erosion(bm)
        if (bd_ & ~ZMw).sum() > 0 or (bd_ & ndi.binary_dilation(~ZMw, iterations=6)).sum() > 0.25*bd_.sum(): edge_n += 1
    r['꽃밭'] = dict(수=len(comp), 둥근정도=comp, 고리꽃밭=ring_n, 가장자리잘린꽃밭=edge_n)
    # 식물 종류 경계(④·②): 마른/초록 경계의 4칸 격자 비율, 바이옴 칸 경계와 겹치는 비율
    if zn[0] in ('②', '④'):
        bio4 = B['bio'][sl]
        bE = np.zeros_like(rb, bool); bE[:, 1:] |= bio4[:, 1:] != bio4[:, :-1]; bE[1:, :] |= bio4[1:, :] != bio4[:-1, :]
        bEd = ndi.binary_dilation(bE, iterations=1)
        def ptstat(pt_):
            mk = (pt_ > 0)
            src = np.where(mk, pt_, 0).astype(np.float32)
            sm = ndi.gaussian_filter((pt_ == 2).astype(np.float32), 2.0)/np.maximum(ndi.gaussian_filter(mk.astype(np.float32), 2.0), 1e-3)
            cls_ = (sm > 0.5).astype(np.int32) + 1
            gm = mk.any() and K.grid4(cls_, land & ndi.binary_dilation(mk, iterations=2), x-M, z-M)
            ex = np.zeros_like(mk); ex[:, 1:] |= cls_[:, 1:] != cls_[:, :-1]; ex[1:, :] |= cls_[1:, :] != cls_[:-1, :]
            ex &= land & ndi.binary_dilation(mk, iterations=2)
            return dict(격자4비율=round(float(gm), 2), 경계칸=int(ex.sum()), 바이옴경계와겹침=round(float((ex & bEd).sum())/max(ex.sum(), 1), 3))
        r['식물종류경계'] = dict(전=ptstat(ptA), 후=ptstat(ptB))
        dd = (ptA != ptB) & (ptA > 0) & (ptB > 0)
        r['식물종류바꾼칸'] = int(dd.sum())
    r['강도'] = {nm: MS.measure(D, n__, b__, (x, z, s)) for nm, D, n__, b__ in (('전', A, na, ba), ('후', B, nb, bb))}
    out['구역'][zn] = r
out['동심띠_자체시험'] = selftest
cw, cf, _ = K.mirror((n_ > np.quantile(n_, 0.85)).astype(np.float32)); cr, crr, _ = K.repeat((n_ > np.quantile(n_, 0.85)).astype(np.float32))
out['자연대조'] = dict(거울창=cw, 거울08=round(cf, 4), 반복창=cr, 반복=round(crr, 4))
(QA/'05-0A3_검수.json').write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding='utf8')
print(json.dumps(out['리전'], ensure_ascii=False)); print(json.dumps(out['전체'], ensure_ascii=False)); print('대조', out['자연대조'], '자체시험', selftest)
for zn, r in out['구역'].items():
    print(zn, json.dumps({k: (len(v) if isinstance(v, list) else v) for k, v in r.items() if k not in ('강도', '새곧은경계목록', '반점목록', '세재질_상자전체(랜드마크 밖)_전', '세재질_상자전체(랜드마크 밖)_후')}, ensure_ascii=False))
    for nm, v in r['강도'].items():
        print('   ', nm, json.dumps({k: v[k] for k in ('덮개%', '맨잔디', '큰풀%(식물중)', '꽃%(식물중)', '숲바닥재질%(수관아래)', '낙엽깔개%(활엽수관아래)', '묶음별덮개%')}, ensure_ascii=False))
