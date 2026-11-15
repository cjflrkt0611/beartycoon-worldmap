"""05-0A 시험 구역 검수(읽기만): 저장 월드 재판독(Editing/05-0A_적용후판독.npz)을 적용 전 판독(05-0A_판독.npz)과 비교.
항목: 바뀐 리전 = 허용 안, 구역 밖 변경 0, 잠금 칸 변경 0, 지형 높이·유체·나무(줄기·잎) 변경 0,
      재질 검사(새 곧은 경계 정확 16↑·±1칸 32↑, 둥근 도형, 4칸 격자, 거울 대칭·반복(새 재질 층, 자연 대조와 비교), 등고선 띠, 반점 50 미만·외딴 600 미만),
      바이옴 검사(새 곧은 경계 64↑, 새 28×28 미만 섬, 날씨: 눈 바닥에 비·추운 바이옴 드러난 땅), 지표 식물 수.
출력: QA/05-0A_검수.json. 실행: python -I Source/05-0A_검수.py"""
import sys, json, hashlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy import ndimage as ndi
from b50_공통 import *
import b50_검사 as K
from b21보정_직선 import straight_new
A, na, ba = load_read('05-0A_'); B, nb, bb = load_read('05-0A_적용후')
J = json.loads((ED/'05-0A_지면설계.json').read_text(encoding='utf8')); Z = np.load(ED/'05-0A_지면설계.npz')
BJ = json.loads((QA/'05-0A_백업.json').read_text(encoding='utf8'))
R = np.load(ED/'05-0A_실측.npz')['R']; core = np.load(ED/'03-2A_진단.npz')['core31']
NA = np.array(na, dtype=object); NB = np.array(nb, dtype=object); BA = np.array(ba, dtype=object); BB = np.array(bb, dtype=object)
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'; BK = WS/'백업/05-0시험'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
out = {'리전': {}, '구역': {}}
allow = set(r+'.mca' for r in BJ['허용리전'])
changed_regions = []
for p in sorted(REGION.glob('*.mca')):
    if p.name in allow:
        if sha(p) != BJ['리전'][p.name]['백업해시']: changed_regions.append(p.name)
out['리전']['바뀐리전'] = changed_regions
# 허용 밖 리전: 해시 목록과 비교
REF = {}
for l in (QA/'리전해시_작업장월드.txt').read_text(encoding='utf8').splitlines():
    p_ = l.split('\t')
    if p_[0].startswith('region/'): REF[p_[0][7:]] = p_[2]
out['리전']['허용밖_바뀐리전'] = [p.name for p in sorted(REGION.glob('*.mca')) if p.name not in allow and REF.get(p.name) and sha(p) != REF[p.name]]
# 전체 열 비교
dg = A['g'] != B['g']; dfl = (A['fl'] != B['fl']) | (A['flv'] != B['flv'])
dgid = NA[A['gid']] != NB[B['gid']]; dcov = NA[A['cov']] != NB[B['cov']]
dbio = BA[A['bio']] != BB[B['bio']]
leafA = np.array(['leaves' in n or '_log' in n for n in na])[A['tid']] & (A['top'] > A['g']+2); leafB = np.array(['leaves' in n or '_log' in n for n in nb])[B['tid']] & (B['top'] > B['g']+2)
ZMall = np.zeros((6000, 6000), bool); LOCKall = ZMall.copy(); BIOPLAN = ZMall.copy()
for zn, zi in J['구역'].items():
    x0, z0 = zi['x0'], zi['z0']; zm = Z[f'{zn}|ZM']; lk = Z[f'{zn}|lock']; h, w = zm.shape
    plan = zm | (Z[f'{zn}|NT'] >= 0) | (Z[f'{zn}|NC'] >= 0)
    ZMall[z0:z0+h, x0:x0+w] |= plan; LOCKall[z0:z0+h, x0:x0+w] |= lk & zm & (Z[f'{zn}|NT'] < 0) & (Z[f'{zn}|NC'] < 0)
    bt = Z[f'{zn}|BIO'] >= 0; bpl = np.repeat(np.repeat(bt, 4, 0), 4, 1)[:h, :w]; BIOPLAN[z0:z0+bpl.shape[0], x0:x0+bpl.shape[1]] |= bpl
anyd = dgid | dcov
zm4 = ndi.binary_dilation(ZMall, iterations=4)        # 바이옴 4칸 칸이 구역 경계에 걸쳐도 됨
out['전체'] = dict(지형높이변경=int(dg.sum()), 유체변경=int(dfl.sum()), 구역밖_블록변경=int((anyd & ~ZMall).sum()), 구역밖_바이옴변경=int((dbio & ~ndi.binary_dilation(BIOPLAN, iterations=1)).sum()),
                 잠금칸_바닥변경=int((dgid & LOCKall).sum()), 잠금칸_덮개변경=int((dcov & LOCKall).sum()), 수관_줄기_변경=int((leafA != leafB).sum()),
                 바닥변경=int(dgid.sum()), 덮개변경=int(dcov.sum()), 바이옴변경열=int(dbio.sum()))
rng = np.random.default_rng(3); n_ = ndi.gaussian_filter(rng.standard_normal((800, 800)), 3)
for zn, zi in J['구역'].items():
    x, z, s = zi['상자']; M = 24
    sl = (slice(z-M, z+s+M), slice(x-M, x+s+M))
    ga = A['g'][sl]; pa = phys_map(A['gid'][sl].astype(int), A['cov'][sl].astype(int), na); pb = phys_map(B['gid'][sl].astype(int), B['cov'][sl].astype(int), nb)
    land = (ga > -64) & (A['fl'][sl] <= ga); path = NA[A['gid'][sl]] == 'dirt_path'
    m = land & ~path & (pa > 0)
    chg = (pa != pb) & m
    r = {}
    n0, n1, lst, _ = K.lines_all(pb, m, c0=pa); r['새곧은경계_정확16'] = n0; r['새곧은경계_1칸32'] = n1; r['새곧은경계목록'] = [dict(l, x=l['x']+x-M, z=l['z']+z-M) for l in lst][:5]
    bl = K.blobs(pb, m); blc = []
    for b_ in bl:
        k = [k for k, v in K.GRPN.items() if v == b_['재질']][0]; lab, _ = ndi.label((pb == k) & m); j = lab[b_['z'], b_['x']]
        if j and chg[lab == j].any(): blc.append(dict(b_, x=b_['x']+x-M, z=b_['z']+z-M))
    r['둥근도형_바뀐덩어리'] = blc
    r['격자4_바뀐칸'] = round(K.grid4(np.where(chg, pb, 0), m, x-M, z-M), 2) if chg.sum() > 50 else '바뀐 칸 적음'
    newmat = (chg & (pb != 1)).astype(np.float32)    # 새로 놓인 잔디 아닌 재질
    if newmat.sum() > 200:
        nw, fr, _ = K.mirror(newmat, None); r['거울_새재질'] = dict(창=nw, 비율08=round(fr, 4))
        nr, rr, _ = K.repeat(newmat, None); r['반복_새재질'] = dict(창=nr, 비율=round(rr, 4))
    else:
        r['거울_새재질'] = r['반복_새재질'] = '새 재질 적음(200칸 미만) — 해당 없음'
    clean = (chg & (pb == 1)).astype(np.float32)
    if clean.sum() > 200:
        nw, fr, _ = K.mirror(clean, None); r['거울_청소층'] = dict(창=nw, 비율08=round(fr, 4))
    bd = K.bands(pb, ga, m); bdc = []
    for b_ in bd:
        k = [k for k, v in K.GRPN.items() if v == b_['재질']][0]; lab, _ = ndi.label((pb == k) & m, structure=np.ones((3, 3))); j = lab[b_['z'], b_['x']]
        if j and chg[lab == j].any(): bdc.append(dict(b_, x=b_['x']+x-M, z=b_['z']+z-M))
    r['등고선띠_바뀐덩어리'] = bdc
    # 반점: 바뀐 새 재질이 든 50칸 미만 덩어리 / 외딴: 600칸 미만이고 덩어리의 70% 넘게가 새 칸(원래 같은 재질에 거의 안 닿음)
    nsp = 0; nis = 0; lsp = []
    newc = chg & (pb != 1)
    for k in [k for k in np.unique(pb[newc])]:
        lab, nl = ndi.label((pb == k) & m)
        sz = np.bincount(lab.ravel()); nn_ = np.bincount(lab.ravel(), weights=(newc & (pb == k)).ravel().astype(float))
        for j in np.nonzero(nn_ > 0)[0]:
            if j == 0: continue
            if sz[j] < 50 or (sz[j] < 600 and nn_[j] > 0.7*sz[j]):
                zz, xx = np.nonzero(lab == j); lsp.append(dict(재질=K.GRPN.get(int(k)), 칸=int(sz[j]), 새칸=int(nn_[j]), x=int(xx.mean())+x-M, z=int(zz.mean())+z-M))
                if sz[j] < 50: nsp += 1
                else: nis += 1
    r['반점50_새재질'] = nsp; r['외딴600_새재질'] = nis; r['반점목록'] = lsp[:6]
    # 청소로 생긴 잔디 쪽은 '구멍 메움'이라 반점 검사는 새 재질만. 청소 뒤 남은 옛 조각(반달 잔재) 검사: 바뀐 덩어리에 닿은 옛 재질 덩어리 중 폭 4 미만
    rem = []
    for k in [k for k in np.unique(pa[chg & (pb == 1)]) if k != 1]:
        lab, nl = ndi.label((pb == k) & m)
        if nl == 0: continue
        touch = np.bincount(lab.ravel(), weights=ndi.binary_dilation(chg & (pb == 1), iterations=1).ravel().astype(float)) > 0
        sz = np.bincount(lab.ravel())
        for j in np.nonzero(touch)[0]:
            if j == 0: continue
            b_ = lab == j; e = (b_[:, 1:] != b_[:, :-1]).sum()+(b_[1:, :] != b_[:-1, :]).sum(); wdt = 2*sz[j]/max(e, 1)
            if wdt < 4 and sz[j] >= 20:
                zz, xx = np.nonzero(b_); rem.append(dict(재질=K.GRPN.get(int(k)), 칸=int(sz[j]), 폭=round(float(wdt), 1), x=int(xx.mean())+x-M, z=int(zz.mean())+z-M))
    r['청소뒤_가는잔재'] = rem
    # 바이옴
    b4a = A['bio'][sl][2::4, 2::4].astype(np.int64); b4b_n = BB[B['bio'][sl][2::4, 2::4]]
    allnames = sorted(set(BA.tolist()) | set(BB.tolist())); ix = {n: i for i, n in enumerate(allnames)}
    ca = np.vectorize(ix.get)(BA[b4a]); cb = np.vectorize(ix.get)(b4b_n)
    lm = (ga[2::4, 2::4] > -64)
    nbl, lbl, _ = straight_new(ca, cb, lm & ndi.binary_dilation(ca != cb, iterations=2), L=16, tol=0)
    r['바이옴_새곧은경계64'] = nbl; r['바이옴_새곧은경계목록'] = [dict(l, x=l['x']*4+x-M, z=l['z']*4+z-M, 길이=l['길이']*4) for l in lbl][:5]
    isl = []
    for k in np.unique(cb):
        lab, nl = ndi.label(cb == k); labc, _ = ndi.label(ca == k); szc = np.bincount(labc.ravel())
        if nl == 0: continue
        sz = np.bincount(lab.ravel())
        for j in np.nonzero(sz < 49)[0]:
            if j == 0: continue
            cm = lab == j
            if cm[0].any() or cm[-1].any() or cm[:, 0].any() or cm[:, -1].any(): continue
            if (ca != cb)[cm].any() or ((labc[cm] > 0).any() and szc[labc[cm]].max() >= 49):
                zz, xx = np.nonzero(cm); isl.append(dict(바이옴=allnames[k], 칸=int(sz[j]), x=int(xx.mean()*4)+x-M, z=int(zz.mean()*4)+z-M))
    r['바이옴_새섬28'] = isl
    tr = {}
    for nm, D, NN_, BN_ in (('전', A, NA, BA), ('후', B, NB, BB)):
        L = weather_lut(list(BN_))
        g_ = D['g'][sl].astype(int); w = L[D['bio'][sl], np.clip(g_+1, -64, 320)+64]
        snow = land & (np.isin(NN_[D['gid'][sl]], ['snow_block', 'powder_snow']) | (NN_[D['cov'][sl]] == 'snow'))
        ph_ = phys_map(D['gid'][sl].astype(int), D['cov'][sl].astype(int), list(NN_))
        expo = land & ~snow & np.isin(ph_, (1, 2, 3, 6, 7, 9, 10))
        zmw = ZMall[sl]
        tr[nm] = dict(눈바닥_비=int((snow & (w == 1) & zmw).sum()), 눈바닥_경계=int((snow & (w == 3) & zmw).sum()), 드러난땅_눈=int((expo & (w == 2) & zmw).sum()))
    r['날씨_구역안'] = tr
    bcomp = {}
    for nm, D, BN_ in (('전', A, BA), ('후', B, BB)):
        v, c = np.unique(BN_[D['bio'][z:z+s, x:x+s]], return_counts=True); bcomp[nm] = {a: round(b/c.sum()*100, 1) for a, b in sorted(zip(v, c), key=lambda q: -q[1]) if b/c.sum() > 0.005}
    r['바이옴구성'] = bcomp
    cvA = NA[A['cov'][z:z+s, x:x+s]]; cvB = NB[B['cov'][z:z+s, x:x+s]]
    pl = {}
    for k_, ns_ in PLANT_GROUPS.items(): pl[k_] = [int(np.isin(cvA, ns_).sum()), int(np.isin(cvB, ns_).sum())]
    pl['맨잔디(덮개 없음)'] = [int(((NA[A['gid'][z:z+s, x:x+s]] == 'grass_block') & (cvA == 'air')).sum()), int(((NB[B['gid'][z:z+s, x:x+s]] == 'grass_block') & (cvB == 'air')).sum())]
    r['지표식물_전후'] = pl
    tp = {}
    for nm, D, NN_ in (('전', A, NA), ('후', B, NB)):
        v, c = np.unique(NN_[D['gid'][z:z+s, x:x+s]], return_counts=True); tp[nm] = {a: int(b) for a, b in sorted(zip(v, c), key=lambda q: -q[1])[:10]}
    r['바닥구성'] = tp
    out['구역'][zn] = r
cw, cf, _ = K.mirror((n_ > np.quantile(n_, 0.85)).astype(np.float32)); cr, crr, _ = K.repeat((n_ > np.quantile(n_, 0.85)).astype(np.float32))
out['자연대조'] = dict(거울창=cw, 거울08=round(cf, 4), 반복창=cr, 반복=round(crr, 4))
(QA/'05-0A_검수.json').write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding='utf8')
print(json.dumps(out['리전'], ensure_ascii=False)); print(json.dumps(out['전체'], ensure_ascii=False)); print('대조', out['자연대조'])
for zn, r in out['구역'].items():
    print(zn, {k: (len(v) if isinstance(v, list) else v) for k, v in r.items() if k not in ('지표식물_전후', '바닥구성', '바이옴구성', '새곧은경계목록', '바이옴_새곧은경계목록', '반점목록')})
