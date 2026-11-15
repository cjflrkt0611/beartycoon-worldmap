"""05-0A2 강도 시험 검수(읽기만). 전 = 05-0A 전 판독(05-0A_판독), A = 05-0A 결과(05-0A_적용후판독), A2 = 이번(05-0A2_적용후판독).
 - 리전: 바뀐 리전(백업/05-0시험 대비) = 허용 9 안, 허용 밖 리전 = 해시 목록과 같음(r.9.3 은 0017 작업이라 따로 표시)
 - 전체: 지형 높이·유체·수관/줄기 변경 0, 구역 밖 변경 0, 잠금 칸 변경 0
 - 구역별 05-0A 자동 검사(곧은 경계·도형·4칸 격자·거울·반복·등고선 띠·반점) + 동심 띠(재질·바이옴 경계가 지역 경계·해안선 거리 등고선과 ±2칸 64칸↑)
 - 품질 기준 반점 검사: 경사<0.3·능선 아님·물가 12칸 밖·수관 장 밖의, 잔디에 둘러싸인 흙·자갈·모래 덩어리 수(크기 무관)
 - 강도 세 줄 표(b5a2_측정): 덮개·맨 잔디·큰 풀·꽃밭·숲 바닥·낙엽·바이옴
출력: QA/05-0A2_검수.json. 실행: python -I Source/05-0A2_검수.py"""
import sys, json, hashlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy import ndimage as ndi
from b50_공통 import *
import b50_검사 as K
import b5a2_측정 as MS
from b21보정_직선 import straight_new
from b23_접경 import wind_entry_lock
P0, n0_, b0_ = load_read('05-0A_'); PA, nA_, bA_ = load_read('05-0A_적용후'); B, nb, bb = load_read('05-0A2_적용후')
A = P0; na, ba = n0_, b0_
J = json.loads((ED/'05-0A2_지면설계.json').read_text(encoding='utf8')); Z = np.load(ED/'05-0A2_지면설계.npz')
BJ = json.loads((QA/'05-0A_백업.json').read_text(encoding='utf8'))
core = np.load(ED/'03-2A_진단.npz')['core31']; E16, _ = wind_entry_lock(ED)
NA = np.array(na, dtype=object); NB = np.array(nb, dtype=object); BA = np.array(ba, dtype=object); BB = np.array(bb, dtype=object)
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
RS = ['r.1.4', 'r.2.4', 'r.3.4', 'r.3.5', 'r.7.2', 'r.7.3', 'r.8.3', 'r.9.5', 'r.10.5']
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
out = {'리전': {}, '구역': {}}
allow = set(r+'.mca' for r in RS)
out['리전']['바뀐리전'] = [p.name for p in sorted(REGION.glob('*.mca')) if p.name in BJ['리전'] and sha(p) != BJ['리전'][p.name]['백업해시']]
REF = {}
for l in (QA/'리전해시_작업장월드.txt').read_text(encoding='utf8').splitlines():
    p_ = l.split('\t')
    if p_[0].startswith('region/'): REF[p_[0][7:]] = p_[2]
diff_out = [p.name for p in sorted(REGION.glob('*.mca')) if p.name not in allow and REF.get(p.name) and sha(p) != REF[p.name]]
out['리전']['허용밖_바뀐리전'] = [x for x in diff_out if x != 'r.9.3.mca']
out['리전']['r.9.3(0017 작업, 이번 작업 아님)'] = 'r.9.3.mca' in diff_out
ap = json.loads((QA/'05-0A2_적용_기록.json').read_text(encoding='utf8'))
out['리전']['r.9.3_이번에_씀'] = 'r.9.3.mca' in ap['리전']
# 전체 열 비교(전 ↔ A2)
dg = A['g'] != B['g']; dfl = (A['fl'] != B['fl']) | (A['flv'] != B['flv'])
dgid = NA[A['gid']] != NB[B['gid']]; dcov = NA[A['cov']] != NB[B['cov']]
dbio = BA[A['bio']] != BB[B['bio']]
leafA = np.array(['leaves' in n or '_log' in n for n in na])[A['tid']] & (A['top'] > A['g']+2); leafB = np.array(['leaves' in n or '_log' in n for n in nb])[B['tid']] & (B['top'] > B['g']+2)
ZMall = np.zeros((6000, 6000), bool); LOCKall = ZMall.copy(); BIOPLAN = ZMall.copy()
for zn, zi in J['구역'].items():
    x0, z0 = zi['x0'], zi['z0']; zm = Z[f'{zn}|ZM']; lk = Z[f'{zn}|lock']; h, w = zm.shape
    plan = zm | (Z[f'{zn}|NT'] >= 0) | (Z[f'{zn}|NC'] >= 0)
    ZMall[z0:z0+h, x0:x0+w] |= plan; LOCKall[z0:z0+h, x0:x0+w] |= lk & (Z[f'{zn}|NT'] < 0) & (Z[f'{zn}|NC'] < 0)
    bt = Z[f'{zn}|BIO'] >= 0; bpl = np.repeat(np.repeat(bt, 4, 0), 4, 1)[:h, :w]; BIOPLAN[z0:z0+bpl.shape[0], x0:x0+bpl.shape[1]] |= bpl
anyd = dgid | dcov
out['전체'] = dict(지형높이변경=int(dg.sum()), 유체변경=int(dfl.sum()), 구역밖_블록변경=int((anyd & ~ZMall).sum()), 구역밖_바이옴변경=int((dbio & ~ndi.binary_dilation(BIOPLAN, iterations=1)).sum()),
                 잠금칸_바닥변경=int((dgid & LOCKall).sum()), 잠금칸_덮개변경=int((dcov & LOCKall).sum()), 수관_줄기_변경=int((leafA != leafB).sum()),
                 진입로16_변경=int(((anyd | dbio) & E16).sum()), 핵심층031_변경=int(((anyd | dbio) & core).sum()),
                 바닥변경=int(dgid.sum()), 덮개변경=int(dcov.sum()), 바이옴변경열=int(dbio.sum()))
# 물가 12칸 변경(맵 전체)
water = A['fl'] > A['g']
RM, own, wz, pair = region_map()
rng = np.random.default_rng(3); n_ = ndi.gaussian_filter(rng.standard_normal((800, 800)), 3)
STATES = (('전', P0, n0_, b0_), ('05-0A', PA, nA_, bA_), ('05-0A2', B, nb, bb))
selftest = None
for zn, zi in J['구역'].items():
    x, z, s = zi['상자']; M = 40
    sl = (slice(z-M, z+s+M), slice(x-M, x+s+M))
    ga = A['g'][sl]; pa = phys_map(A['gid'][sl].astype(int), A['cov'][sl].astype(int), na); pb = phys_map(B['gid'][sl].astype(int), B['cov'][sl].astype(int), nb)
    land = (ga > -64) & (A['fl'][sl] <= ga); path = NA[A['gid'][sl]] == 'dirt_path'
    wsl = water[sl]; dW = ndi.distance_transform_edt(~wsl) if wsl.any() else np.full(wsl.shape, 1e9)     # 창 안에 물이 없으면 거리 무한(창 가장자리 거리로 잘못 잡히지 않게)
    m = land & ~path & (pa > 0)
    chg = (pa != pb) & m
    r = {}
    r['물가12_변경'] = int(((NA[A['gid'][sl]] != NB[B['gid'][sl]]) | (NA[A['cov'][sl]] != NB[B['cov'][sl]]))[(dW <= 12) & land].sum())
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
    nsp = 0; nis = 0; lsp = []
    newc = chg & (pb != 1)
    for k in [k for k in np.unique(pb[newc])]:
        lab, nl = ndi.label((pb == k) & m)
        sz = np.bincount(lab.ravel()); nn_ = np.bincount(lab.ravel(), weights=(newc & (pb == k)).ravel().astype(float))
        for j in np.nonzero(nn_ > 0)[0]:
            if j == 0: continue
            if sz[j] < 50 or (sz[j] < 600 and nn_[j] > 0.7*sz[j] and k not in (2, 6, 9)):
                zz, xx = np.nonzero(lab == j); lsp.append(dict(재질=K.GRPN.get(int(k)), 칸=int(sz[j]), 새칸=int(nn_[j]), x=int(xx.mean())+x-M, z=int(zz.mean())+z-M))
                if sz[j] < 50: nsp += 1
                else: nis += 1
    r['반점50_새재질'] = nsp; r['외딴600_새재질'] = nis; r['반점목록'] = lsp[:6]
    # 동심 띠: 재질(물리 분류 + 뿌리 흙 구분)·바이옴, 기준 = 지역 경계 거리·해안선(물) 거리
    rb = RM[sl]; rbd = np.zeros_like(rb, bool); rbd[:, 1:] |= rb[:, 1:] != rb[:, :-1]; rbd[1:, :] |= rb[1:, :] != rb[:-1, :]
    refs = {'해안·물가': dW, '지역경계': ndi.distance_transform_edt(~rbd) if rbd.any() else np.full(rb.shape, 1e9)}
    rootA = (NA[A['gid'][sl]] == 'rooted_dirt'); rootB = (NB[B['gid'][sl]] == 'rooted_dirt')
    ca = pa.astype(np.int32) + 20*rootA; cb = pb.astype(np.int32) + 20*rootB
    mm = land & ~path
    hm = MS.concentric(ca, cb, mm, refs)
    ia = np.vectorize({n: i for i, n in enumerate(sorted(set(BA) | set(BB)))}.get)
    biA = ia(BA[A['bio'][sl]]); biB = ia(BB[B['bio'][sl]])
    hb_ = MS.concentric(biA, biB, (ga > -64), refs)
    r['동심띠_재질'] = [dict(h, x=h['x']+x-M, z=h['z']+z-M) for h in hm]; r['동심띠_바이옴'] = [dict(h, x=h['x']+x-M, z=h['z']+z-M) for h in hb_]
    # 같은 검사로 05-0A 결과도(참고)
    pA_ = phys_map(PA['gid'][sl].astype(int), PA['cov'][sl].astype(int), nA_); NAa = np.array(nA_, dtype=object)
    cA_ = pA_.astype(np.int32) + 20*(NAa[PA['gid'][sl]] == 'rooted_dirt')
    BAa = np.array(bA_, dtype=object)
    r['참고_05-0A_동심띠'] = dict(재질=len(MS.concentric(ca, cA_, mm, refs)), 바이옴=len(MS.concentric(biA, ia(BAa[PA['bio'][sl]]), (ga > -64), refs)))
    # 검사가 띠를 잡는지(자체 시험): 물가 12칸 안 / 지역 경계 12칸 안을 다른 재질로 칠한 가짜 띠
    st_ = {}
    if wsl.any():
        fake = ca.copy(); fake[(dW > 0) & (dW <= 12) & mm] = 99; st_['물가가짜띠'] = len(MS.concentric(ca, fake, mm, refs))
    if rbd.any():
        fake = ca.copy(); fake[(refs['지역경계'] <= 12) & mm] = 99; st_['지역경계가짜띠'] = len(MS.concentric(ca, fake, mm, refs))
    if selftest is None: selftest = {}
    selftest[zn] = st_
    # 품질 기준 반점: 잔디에 둘러싸인 흙·자갈·모래(크기 무관), 지형 이유 없음
    gb_ = NB[B['gid'][sl]]; gs = ndi.gaussian_filter(ga.astype(np.float32), 1.5); gz_, gx_ = np.gradient(gs); slope = np.hypot(gz_, gx_)
    curv = ga.astype(np.float32) - ndi.gaussian_filter(ga.astype(np.float32), 4.0); ridge = (curv > 1.0) & (slope > 0.2)
    canB = np.array(['leaves' in n_ for n_ in nb])[B['tid'][sl]] & (B['top'][sl] > B['g'][sl]+2)
    canS = ndi.gaussian_filter(canB.astype(np.float32), 7.0) > 0.12
    loose = np.isin(gb_, ['dirt', 'coarse_dirt', 'gravel', 'sand', 'red_sand', 'rooted_dirt']) & land
    covB = NB[B['cov'][sl]]
    logcov = ndi.binary_dilation(np.array([('_log' in c_ or '_wood' in c_ or c_ in ('cactus', 'mushroom_stem', 'sugar_cane')) for c_ in covB.ravel()]).reshape(covB.shape), iterations=1)     # 쓰러진 통나무·선인장·버섯 밑
    terr8 = ndi.distance_transform_edt(~np.char.endswith(gb_.astype(str), 'terracotta')) <= 8     # 사막 외벽 발치
    lab, nl = ndi.label(loose); spots = []
    grassB = (gb_ == 'grass_block')
    inbox = np.zeros_like(loose); inbox[M:M+s, M:M+s] = True
    for j in range(1, nl+1):
        bm = lab == j
        if not (bm & inbox).any(): continue
        ring = ndi.binary_dilation(bm, iterations=2) & ~bm
        if grassB[ring].mean() < 0.6: continue
        reason = (slope[bm] >= 0.3) | ridge[bm] | (dW[bm] <= 12) | canS[bm] | logcov[bm] | terr8[bm] | (RM[sl][bm] == 7)
        if reason.mean() >= 0.3: continue
        zz, xx = np.nonzero(bm); spots.append(dict(칸=int(bm.sum()), 재질=str(gb_[bm][0]), x=int(xx.mean())+x-M, z=int(zz.mean())+z-M))
    r['품질기준_반점'] = dict(수=len(spots), 목록=sorted(spots, key=lambda q: -q['칸'])[:8])
    # 층 1 사용(경사·능선·낙석 재질 새 칸)
    r['층1_새칸'] = {k: int(((gb_ == k) & (NA[A['gid'][sl]] != k)).sum()) for k in ('stone', 'andesite', 'cobblestone', 'gravel')}
    r['경사칸(≥1.0, 상자)'] = int((slope[M:M+s, M:M+s] >= 1.0).sum())
    # 바이옴 새 곧은 경계·섬
    b4a = A['bio'][sl][2::4, 2::4].astype(np.int64); b4b_n = BB[B['bio'][sl][2::4, 2::4]]
    allnames = sorted(set(BA.tolist()) | set(BB.tolist())); ix = {n: i for i, n in enumerate(allnames)}
    ca4 = np.vectorize(ix.get)(BA[b4a]); cb4 = np.vectorize(ix.get)(b4b_n)
    lm = (ga[2::4, 2::4] > -64)
    nbl, lbl, _ = straight_new(ca4, cb4, lm & ndi.binary_dilation(ca4 != cb4, iterations=2), L=16, tol=0)
    r['바이옴_새곧은경계64'] = nbl; r['바이옴_새곧은경계목록'] = [dict(l, x=l['x']*4+x-M, z=l['z']*4+z-M, 길이=l['길이']*4) for l in lbl][:5]
    isl = []
    for k in np.unique(cb4):
        lab, nl = ndi.label(cb4 == k); labc, _ = ndi.label(ca4 == k); szc = np.bincount(labc.ravel())
        if nl == 0: continue
        sz = np.bincount(lab.ravel())
        for j in np.nonzero(sz < 49)[0]:
            if j == 0: continue
            cm = lab == j
            if cm[0].any() or cm[-1].any() or cm[:, 0].any() or cm[:, -1].any(): continue
            if (ca4 != cb4)[cm].any() or ((labc[cm] > 0).any() and szc[labc[cm]].max() >= 49):
                zz, xx = np.nonzero(cm); isl.append(dict(바이옴=allnames[k], 칸=int(sz[j]), x=int(xx.mean()*4)+x-M, z=int(zz.mean()*4)+z-M))
    r['바이옴_새섬28'] = isl
    tr = {}
    for nm, D, NN_, BN_ in (('전', A, NA, BA), ('후', B, NB, BB)):
        Lw = weather_lut(list(BN_))
        g_ = D['g'][sl].astype(int); w = Lw[D['bio'][sl], np.clip(g_+1, -64, 320)+64]
        snow = land & (np.isin(NN_[D['gid'][sl]], ['snow_block', 'powder_snow']) | (NN_[D['cov'][sl]] == 'snow'))
        tr[nm] = dict(눈바닥_비=int((snow & (w == 1) & ZMall[sl]).sum()))
    r['날씨_구역안'] = tr
    # 꽃밭 모양(둥근 정도: 4πA/P², 0.8↑ 이면 원·타원에 가까움)
    pt = Z[f'{zn}|PATCH']; x0p, z0p = zi['x0'], zi['z0']; comp = []
    for j in np.unique(pt[pt > 0]):
        bm = pt == j; a_ = bm.sum(); per = (bm[:, 1:] != bm[:, :-1]).sum()+(bm[1:, :] != bm[:-1, :]).sum()
        comp.append(round(float(4*np.pi*a_/max(per, 1)**2*(4/np.pi)**2*np.pi/4), 2))
    r['꽃밭_둥근정도'] = comp
    # 강도 세 줄
    r['강도'] = {nm: MS.measure(D, n__, b__, (x, z, s)) for nm, D, n__, b__ in STATES}
    out['구역'][zn] = r
out['동심띠_자체시험'] = selftest
cw, cf, _ = K.mirror((n_ > np.quantile(n_, 0.85)).astype(np.float32)); cr, crr, _ = K.repeat((n_ > np.quantile(n_, 0.85)).astype(np.float32))
out['자연대조'] = dict(거울창=cw, 거울08=round(cf, 4), 반복창=cr, 반복=round(crr, 4))
(QA/'05-0A2_검수.json').write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding='utf8')
print(json.dumps(out['리전'], ensure_ascii=False)); print(json.dumps(out['전체'], ensure_ascii=False)); print('대조', out['자연대조'], '자체시험', selftest)
for zn, r in out['구역'].items():
    print(zn, json.dumps({k: (len(v) if isinstance(v, list) else v) for k, v in r.items() if k not in ('강도', '새곧은경계목록', '바이옴_새곧은경계목록', '반점목록')}, ensure_ascii=False))
    for nm, v in r['강도'].items():
        print('   ', nm, json.dumps({k: (v[k] if k != '꽃밭' else (v[k]['수'], [p['지름'] for p in v[k]['목록']])) for k in ('덮개%', '맨잔디', '큰풀%(식물중)', '꽃%(식물중)', '꽃밭', '숲바닥재질%(수관아래)', '낙엽깔개%(활엽수관아래)', '묶음별덮개%', '바이옴%')}, ensure_ascii=False))
