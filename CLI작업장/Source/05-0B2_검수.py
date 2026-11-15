"""05-0B2 검수(읽기만). 전 = 05-0B2_전판독(백업/05-0B2), 후 = 05-0B2_적용후판독. B1 검수(05-0B1_검수.py)와 같은 항목 + B2 추가:
 - B1 리전(r.0–3.4) 남긴띠 밖 블록·바이옴 변경 0, 화산 거울 대칭(sym4 방식, 전후), 날씨 불일치(눈 바닥↔비, 잔디↔눈) 전후
 - 지역: 묶음 전체·화산·화산 북쪽 눈산·연결지대(W1·W11)·북서 해안·B1 남긴띠
출력: QA/05-0B2_검수.json. 실행: python -I Source/05-0B2_검수.py"""
import sys, json, hashlib, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy import ndimage as ndi
from b50_공통 import *
import b50_검사 as K
import b5a2_측정 as MS
from b23_접경 import wind_entry_lock
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
J = json.loads((ED/'05-0B2_설계.json').read_text(encoding='utf8')); Z = np.load(ED/'05-0B2_설계.npz')
BJ = json.loads((QA/'05-0B2_백업.json').read_text(encoding='utf8'))
w = J['창']; WX0, WZ0, WX1, WZ1 = w['x0'], w['z0'], w['x1'], w['z1']; sl = (slice(WZ0, WZ1), slice(WX0, WX1)); HH, WW = WZ1-WZ0, WX1-WX0
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
RS = J['리전']
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
out = {'리전': {}, '전체': {}, '묶음': {}, '지역': {}}
allow = set(r+'.mca' for r in RS)
out['리전']['바뀐리전'] = [f for f in sorted(allow) if sha(REGION/f) != BJ['리전'][f]['백업해시']]
out['리전']['바뀐리전_저장시각'] = {f: time.strftime('%Y-%m-%d %H:%M:%S', time.localtime((REGION/f).stat().st_mtime)) for f in out['리전']['바뀐리전']}
REF = {}
for l in (QA/'리전해시_작업장월드.txt').read_text(encoding='utf8').splitlines():
    p_ = l.split('\t')
    if p_[0].startswith('region/'): REF[p_[0][7:]] = p_[2]
others = [p.name for p in sorted(REGION.glob('*.mca')) if p.name not in allow and p.name != 'r.9.3.mca']
out['리전']['허용밖_바뀐리전'] = [f for f in others if REF.get(f) and sha(REGION/f) != REF[f]]
out['리전']['허용밖_검사한리전수'] = len(others); out['리전']['r.9.3'] = '읽지 않음'
log('리전', out['리전'])
A, na, ba = load_read('05-0B2_전'); B, nb, bb = load_read('05-0B2_적용후')
def cut(S): return {k: S[k][sl] for k in ('g', 'gid', 'cov', 'fl', 'flv', 'top', 'tid', 'bio')}
A = cut(A); B = cut(B)
ALLN = list(na) + [n for n in nb if n not in na]; AI = {n: i for i, n in enumerate(ALLN)}
mapB = np.array([AI[n] for n in nb], np.int32)
gA = A['gid'].astype(np.int32); gB = mapB[B['gid']]; cA = A['cov'].astype(np.int32); cB = mapB[B['cov']]
tA = A['tid'].astype(np.int32); tB = mapB[B['tid']]
ALLB = list(ba) + [n for n in bb if n not in ba]; BI_ = {n: i for i, n in enumerate(ALLB)}
bioA = A['bio'].astype(np.int32); bioB = np.array([BI_[n] for n in bb], np.int32)[B['bio']]
NAa = np.array(ALLN, dtype=object)
def L(fn): return np.array([bool(fn(n)) for n in ALLN])
zz_, xx_ = np.mgrid[WZ0:WZ1, WX0:WX1]
AR = (xx_ < 2048) & (zz_ < 2560)          # 20리전(창 안)
REG2 = (xx_ < 2048) & (zz_ < 2048); REGB1 = (xx_ < 2048) & (zz_ >= 2048) & (zz_ < 2560)
ZM = Z['ZM']; EDIT = Z['EDIT']; LOCK = Z['LOCK']; TZ = Z['TZ']; MIX = Z['MIX']; LMK = Z['LMK']; LEFT2 = Z['LEFT2']; ALLOW = Z['ALLOW']
g = A['g'].astype(np.int32); land = (g > -64) & (A['fl'] <= g); water = A['fl'] > g
dW = ndi.distance_transform_edt(~water)
core = np.load(ED/'03-2A_진단.npz')['core31'][sl]; E16 = wind_entry_lock(ED)[0][sl]
LEAFLOG = L(lambda n: 'leaves' in n or '_log' in n or '_wood' in n)
leafA = LEAFLOG[tA] & (A['top'] > g+2); leafB = LEAFLOG[tB] & (B['top'] > B['g']+2)
dgid = (gA != gB); dcov = (cA != cB); dbio = (bioA != bioB)
anyd = dgid | dcov
BIOd = Z['BIO']; bioD = np.repeat(np.repeat(BIOd >= 0, 4, 0), 4, 1)
out['전체'] = dict(지형높이변경=int(((A['g'] != B['g']) & AR).sum()), 유체변경=int((((A['fl'] != B['fl']) | (A['flv'] != B['flv'])) & AR).sum()),
                 용암칸_전후=[int((water & A['flv']).sum()), int(((B['fl'] > B['g']) & B['flv']).sum())],
                 수관_줄기_변경=int(((leafA != leafB) & AR).sum()), 바닥변경=int(dgid.sum()), 덮개변경=int(dcov.sum()), 바이옴변경열=int(dbio.sum()),
                 설계밖_블록변경=int((anyd & ~EDIT).sum()), 설계밖_바이옴변경열=int((dbio & ~bioD).sum()), 묶음리전밖_변경=int(((anyd | dbio) & ~AR).sum()),
                 B1리전_남긴띠밖_블록변경=int((anyd & REGB1 & ~LEFT2).sum()), B1리전_남긴띠밖_바이옴변경열=int((dbio & REGB1 & ~LEFT2).sum()),
                 B1리전_남긴띠안_변경=dict(바닥=int((dgid & LEFT2).sum()), 덮개=int((dcov & LEFT2).sum()), 바이옴열=int((dbio & LEFT2).sum())),
                 잠금칸_바닥변경=int((dgid & LOCK).sum()), 잠금칸_덮개변경=int((dcov & LOCK).sum()), 물가용암12_변경=int((anyd & (dW <= 12) & land).sum()),
                 시험구역_블록변경=int((anyd & TZ).sum()), 시험구역_바이옴변경열=int((dbio & TZ).sum()), 랜드마크_변경=int((anyd & LMK).sum()),
                 진입로16_변경=int((anyd & E16).sum()), 핵심층031_변경=int((anyd & core).sum()))
log('전체', out['전체'])
RM = region_map()[0][sl]
gf = g.astype(np.float32); a_, b_ = np.gradient(ndi.gaussian_filter(gf, 1.5)); slope = np.hypot(a_, b_)
curv = gf - ndi.gaussian_filter(gf, 4.0); ridge = (curv > 1.0) & (slope > 0.2)
path = NAa[gA] == 'dirt_path'
PH = phys_lut(ALLN)
pa = np.where((PH[gA] > 0) & (PH[gA] != 5) & (NAa[cA] == 'snow'), 4, PH[gA]).astype(np.int32)
pb = np.where((PH[gB] > 0) & (PH[gB] != 5) & (NAa[cB] == 'snow'), 4, PH[gB]).astype(np.int32)
m_all = land & ~path & (pa > 0)
chg = (pa != pb) & m_all
canB = L(lambda n: 'leaves' in n)[tB] & (B['top'] > B['g']+2)
cdS = ndi.gaussian_filter(canB.astype(np.float32), 7.0)
DENSE = L(lambda n: 'leaves' in n and any(k in n for k in ('spruce', 'pine', 'dark_oak', 'pale_oak')))
ndB = ndi.gaussian_filter((DENSE[tB] & (B['top'] > B['g']+2)).astype(np.float32), 3.0)
rbd = np.zeros((HH, WW), bool); rbd[:, 1:] |= RM[:, 1:] != RM[:, :-1]; rbd[1:, :] |= RM[1:, :] != RM[:-1, :]
refs = {'해안·물가': dW, '지역경계': ndi.distance_transform_edt(~rbd)}
zedge = ndi.binary_dilation(ZM ^ ndi.binary_erosion(ZM), iterations=4) & ~ndi.binary_dilation(REGB1 & ~LEFT2, iterations=6)
lkr = LOCK | ~ZM; ledge = ndi.binary_dilation(lkr ^ ndi.binary_erosion(lkr), iterations=4) & ~zedge
ca = pa + 20*(NAa[gA] == 'rooted_dirt'); cb = pb + 20*(NAa[gB] == 'rooted_dirt')
mm = land & ~path
KS = sorted(set(np.unique(ca[mm]).tolist()) | set(np.unique(cb[mm]).tolist()))
def mixlabel(c, msk):
    den = np.maximum(ndi.gaussian_filter(msk.astype(np.float32), 3.0), 1e-3)
    best1 = np.full(c.shape, -1.0, np.float32); best2 = best1.copy(); d1 = np.zeros(c.shape, np.int32); d2 = d1.copy()
    for k in KS:
        f = ndi.gaussian_filter(((c == k) & msk).astype(np.float32), 3.0)/den
        up1 = f > best1
        best2 = np.where(up1, best1, np.where(f > best2, f, best2)); d2 = np.where(up1, d1, np.where(f > best2, k, d2))
        best1 = np.where(up1, f, best1); d1 = np.where(up1, k, d1)
    return (d1*100 + np.where(best2 >= 0.07, d2, 0)).astype(np.int32)
chg_d = ndi.binary_dilation(ca != cb, iterations=1)
la_ = mixlabel(ca, mm); lb_ = np.where(chg_d, mixlabel(cb, mm), la_)
log('공용 장')
hits, hm = MS.concentric(la_, lb_, mm, refs, masks=True)
def where_(h_): return int(RM[min(max(h_['z'], 0), HH-1), min(max(h_['x'], 0), WW-1)])
conc = []
labh, _ = ndi.label(ndi.binary_dilation(hm, iterations=1), structure=np.ones((3, 3)))
for h_ in hits:
    j = labh[h_['z'], h_['x']]; cells = (labh == j) & hm if j else np.zeros_like(hm)
    fe = float(zedge[cells].mean()) if cells.any() else 0.0; fl_ = float(ledge[cells].mean()) if cells.any() else 0.0
    conc.append(dict(h_, x=h_['x']+WX0, z=h_['z']+WZ0, 지역=RNAME.get(where_(h_)), 묶음가장자리비율=round(fe, 2), 잠금가장자리비율=round(fl_, 2)))
out['묶음']['동심띠_재질'] = [c for c in conc if c['묶음가장자리비율'] < 0.5 and c['잠금가장자리비율'] < 0.5]
out['묶음']['동심띠_재질_묶음가장자리'] = [c for c in conc if c['묶음가장자리비율'] >= 0.5]
out['묶음']['동심띠_재질_잠금가장자리'] = [c for c in conc if c['묶음가장자리비율'] < 0.5 and c['잠금가장자리비율'] >= 0.5]
out['묶음']['동심띠_재질_블록그대로(참고)'] = len(MS.concentric(ca, cb, mm, refs))
log('동심 띠', len(conc))
bA4 = bioA[2::4, 2::4]; bB4 = bioB[2::4, 2::4]; AR4 = AR[2::4, 2::4]
n0a, l0a, _ = K.biome_lines(bA4, AR4, 16, 0); n1a, l1a, _ = K.biome_lines(bA4, AR4, 32, 1)
from b21보정_직선 import straight_new
n0n, l0n, _ = straight_new(bA4, bB4, AR4, L=16, tol=0); n1n, l1n, _ = straight_new(bA4, bB4, AR4, L=32, tol=1)
n0z, _, _ = K.biome_lines(bB4, AR4, 16, 0); n1z, l1z, _ = K.biome_lines(bB4, AR4, 32, 1)
isA = K.biome_islands(bA4, AR4); isB = K.biome_islands(bB4, AR4)
setA = {(i['바이옴'], i['칸'], i['x'], i['z']) for i in isA}
edgeAR = ndi.binary_dilation(~AR4, iterations=1)
def cutedge(i):
    lab, _ = ndi.label((bB4 == i['바이옴']) & AR4); j = lab[i['z']//4, i['x']//4]
    return bool(j and ((lab == j) & edgeAR).any())
newall = [i for i in isB if (i['바이옴'], i['칸'], i['x'], i['z']) not in setA]
newis = [dict(i, 바이옴=ALLB[i['바이옴']], x=i['x']+WX0, z=i['z']+WZ0) for i in newall if not cutedge(i)]
newcut = [dict(i, 바이옴=ALLB[i['바이옴']], x=i['x']+WX0, z=i['z']+WZ0) for i in newall if cutedge(i)]
def blk(c): return np.repeat(np.repeat(c, 4, 0), 4, 1)
out['묶음']['바이옴'] = dict(곧은경계_전=dict(정확16=n0a, 칸32=n1a), 곧은경계_후=dict(정확16=n0z, 칸32=n1z), 새곧은경계=dict(정확16=n0n, 칸32=n1n, 목록=[dict(l, x=l['x']*4+WX0, z=l['z']*4+WZ0, x1=l['x1']*4+WX0, z1=l['z1']*4+WZ0) for l in l0n+l1n][:8]),
                         섬_전=len(isA), 섬_후=len(isB), 새섬=newis[:10], 새섬수=len(newis), 새섬_묶음리전경계에잘린조각=newcut[:6],
                         동심띠=len(MS.concentric(blk(bA4), blk(bB4), land, refs)))
log('바이옴', out['묶음']['바이옴'])
# 날씨 불일치(그 높이 기온, 4칸 칸): 눈 바닥인데 비 / 잔디·드러난 땅인데 눈
WLA = weather_lut(ALLB)
snowA = (NAa[cA] == 'snow') & land; snowB = (NAa[cB] == 'snow') & land
gmx = g.reshape(HH//4, 4, WW//4, 4).max((1, 3)); landc = land.reshape(HH//4, 4, WW//4, 4).mean((1, 3)) > 0.3
def weather(bio4, snow):
    sc = snow.reshape(HH//4, 4, WW//4, 4).any((1, 3)); sn = WLA[bio4, np.clip(gmx+1, -64, 320)+64]
    return dict(눈바닥인데비칸=int((sc & landc & (sn == 1) & AR4).sum()), 눈바닥인데비_블록=int((blk(sc & (sn == 1)) & snow & AR).sum()),
                눈없는땅인데눈칸=int((~sc & landc & (sn == 2) & AR4).sum()))
out['묶음']['날씨불일치'] = dict(전=weather(bA4, snowA), 후=weather(bB4, snowB), 눈블록=[int((snowA & AR).sum()), int((snowB & AR).sum())])
# 화산 거울 대칭(sym4 방식): 현무암·매끈한 현무암·흑암·응회암 지시, 좌우 거울 상관(창 32, 반 칸 이동, ±8 이동 중 최대)
VMN = L(lambda n: n in ('basalt', 'smooth_basalt', 'blackstone', 'tuff'))
def sym_stat(f, w=32):
    o = []
    for z in range(0, f.shape[0] - w, w // 2):
        for x in range(8, f.shape[1] - w - 8, w // 2):
            best = -1
            for dx in range(-8, 9, 2):
                win = f[z:z+w, x+dx:x+dx+w]; a = win - win.mean()
                if a.std() < 0.2: continue
                best = max(best, (a * (np.flip(win, 1) - win.mean())).mean() / a.var())
            if best > -1: o.append(best)
    return np.array(o)
def symrep(f):
    s = sym_stat(f)
    if not len(s): return dict(창=0)
    return dict(창=int(len(s)), 중앙=round(float(np.median(s)), 3), 비율06=round(float((s > 0.6).mean()), 4), 비율08=round(float((s > 0.8).mean()), 4))
rs_ = np.random.default_rng(3)
SYM = {}
for nm, (z0, z1, x0, x1) in {'sym4 창 X450–1850 Z700–1800': (700, 1800, 450, 1850), '대칭 도장 자리 X1500–1700 Z1420–1680': (1420, 1680, 1500, 1700),
                              '화산 전체 X256–1940 Z227–2010': (227, 2010, 256, 1940)}.items():
    fa = VMN[gA[z0:z1, x0:x1]].astype(float); fb = VMN[gB[z0:z1, x0:x1]].astype(float)
    n_ = ndi.gaussian_filter(rs_.standard_normal(fb.shape), 3); ctrl = (n_ > np.quantile(n_, 1 - max(fb.mean(), 1e-3))).astype(float)
    SYM[nm] = dict(전=symrep(fa), 후=symrep(fb), 대조_자연노이즈=symrep(ctrl), 화산재질비율=[round(float(fa.mean()), 4), round(float(fb.mean()), 4)])
    log('대칭', nm, SYM[nm])
out['묶음']['화산거울대칭_sym4'] = SYM
pt = Z['PATCH']; ring_n = 0; ncomp = 0
for j, s in enumerate(ndi.find_objects(pt), start=1):
    if s is None: continue
    bm = pt[s] == j; a_ = bm.sum(); ncomp += 1
    if (ndi.binary_fill_holes(bm).sum() - a_) > 0.05*a_: ring_n += 1
out['묶음']['꽃밭'] = dict(수=ncomp, 고리꽃밭=ring_n, 목록=J['지면']['꽃밭'])
# ---------------- 지역별 ----------------
oceanW = water & (A['g'] < 55)
dOc = ndi.distance_transform_edt(~ndi.binary_opening(oceanW, iterations=3))
REGS = {'묶음 전체': np.ones((HH, WW), bool), '화산': RM == 1, '화산 북쪽 눈산(Z<700)': (RM == 1) & (zz_ < 700),
        '연결지대(W1·W11·기타)': np.isin(RM, [0, 101, 104, 111]), '북서 해안(바다 150칸 안, X<1100·Z<1800)': (dOc <= 150) & (xx_ < 1100) & (zz_ < 1800),
        'B1 남긴띠(B2 쪽)': LEFT2}
PLN = L(lambda n: n in MS.PLANTS); FLN = L(lambda n: n in MS.FLOWERS); TALLN = L(lambda n: n in MS.TALL); FLOORN = L(lambda n: n in MS.FLOOR)
LITN = L(lambda n: n == 'leaf_litter')
conif = L(lambda n: 'leaves' in n and ('spruce' in n or 'pine' in n))[tB] & (B['top'] > B['g']+2)
broad = ndi.gaussian_filter((canB & ~conif).astype(np.float32), 3.0); cd3 = ndi.gaussian_filter(canB.astype(np.float32), 3.0)
trunk = L(lambda n: '_log' in n or '_wood' in n)[cA]
GRASS = AI['grass_block']; STONE = AI['stone']
GROUPX = dict(MS.GROUP); GROUPX['pale_garden'] = 'V'; GROUPX['windswept_hills'] = 'W'
GNX = dict(MS.GNAME); GNX['V'] = 'pale_garden(재 덮인 풀밭)'; GNX['W'] = 'windswept_hills'
SOILX = L(lambda n: n in ('grass_block', 'podzol', 'coarse_dirt', 'moss_block', 'rooted_dirt', 'dirt', 'mud'))
def strength(gid, cov, bio, bn, m):
    M = m & land & ~trunk
    r = dict(육지칸=int(M.sum()))
    isP = PLN[cov] & M
    r['덮개%'] = round(100*float(isP.sum())/max(M.sum(), 1), 1)
    Ms = M & SOILX[gid]
    r['흙칸중_덮개%'] = round(100*float((PLN[cov] & Ms).sum())/max(Ms.sum(), 1), 1); r['흙칸'] = int(Ms.sum())
    r['맨잔디'] = int(((gid == GRASS) & (cov == AI['air']) & M).sum())
    r['큰풀%(식물중)'] = round(100*float((TALLN[cov] & M).sum())/max(isP.sum(), 1), 1)
    r['꽃%(식물중)'] = round(100*float((FLN[cov] & M).sum())/max(isP.sum(), 1), 1)
    und = M & (cd3 > 0.3); ub = M & (broad > 0.3)
    r['숲바닥재질%(수관아래)'] = round(100*float((FLOORN[gid] & und).sum())/max(und.sum(), 1), 1)
    r['낙엽깔개%(활엽수관아래)'] = round(100*float((LITN[cov] & ub).sum())/max(ub.sum(), 1), 1)
    E = M & EDIT
    r['편집칸_덮개%'] = round(100*float((PLN[cov] & E).sum())/max(E.sum(), 1), 1); r['편집칸'] = int(E.sum())
    Es = E & SOILX[gid] & (slope < 0.6)
    r['편집칸_심을수있는흙_덮개%'] = round(100*float((PLN[cov] & Es).sum())/max(Es.sum(), 1), 1)
    grp = np.array([GROUPX.get(n, '-') for n in bn])[bio]
    gb = {}
    for k in ('P', 'M', 'F', 'D', 'FF', 'C', 'S', 'T', 'Y', 'V', 'W'):
        mk = E & (grp == k) & SOILX[gid] & (slope < 0.6)
        if mk.sum() < 500: continue
        gb[GNX[k]] = dict(칸=int(mk.sum()), 덮개=round(100*float((PLN[cov] & mk).sum())/mk.sum(), 1))
    r['묶음별덮개%(편집칸 심을수있는흙, 그 상태 바이옴)'] = gb
    v, c = np.unique(bio[M], return_counts=True)
    r['바이옴%'] = {bn[a]: round(100*b/c.sum(), 1) for a, b in sorted(zip(v, c), key=lambda q: -q[1]) if b/c.sum() > 0.005}
    v, c = np.unique(gid[M], return_counts=True)
    r['바닥%'] = {ALLN[a]: round(100*b/c.sum(), 1) for a, b in sorted(zip(v, c), key=lambda q: -q[1]) if b/c.sum() > 0.003}
    return r
BNall = np.array(ALLB, dtype=object)
def three(gid, msk, ndense):
    r = {}
    for nm in ('andesite', 'podzol', 'coarse_dirt'):
        mm_ = (gid == AI[nm]) & msk; fl_ = mm_ & (slope < 0.3)
        lab, n = ndi.label(fl_); sz = np.bincount(lab.ravel())[1:] if n else np.zeros(0, int)
        r[nm] = dict(칸=int(mm_.sum()), 평지칸=int(fl_.sum()), 평지600덩어리=int((sz >= 600).sum()), 평지최대덩어리=int(sz.max()) if len(sz) else 0)
    pz = (gid == AI['podzol']) & msk & (slope < 0.3)
    r['회백토_짙은수관밖평지'] = int((pz & (ndense < 0.25)).sum()); r['안산암_평지'] = r['andesite']['평지칸']
    return r
def palette(gid, msk, ed=None):
    flat = msk & land & ~path & (slope < 0.3) & (cdS <= 0.12)
    ids, cnt = np.unique(gid[flat], return_counts=True); top_ids = ids[np.argsort(-cnt)][:24]
    mains = []; nsec = []; nw = 0
    I = {k: np.pad(np.cumsum(np.cumsum(((gid == k) & flat).astype(np.int32), 0), 1), ((1, 0), (1, 0))) for k in top_ids}
    F = np.pad(np.cumsum(np.cumsum(flat.astype(np.int32), 0), 1), ((1, 0), (1, 0)))
    EI = np.pad(np.cumsum(np.cumsum((flat & ed).astype(np.int32), 0), 1), ((1, 0), (1, 0))) if ed is not None else None
    def ws(Ii, z, x): return Ii[z+64, x+64] - Ii[z, x+64] - Ii[z+64, x] + Ii[z, x]
    for z in range(0, HH-64, 32):
        for x in range(0, WW-64, 32):
            n = ws(F, z, x)
            if n < 0.5*64*64: continue
            if EI is not None and ws(EI, z, x) < 0.8*n: continue
            cs = sorted((ws(I[k], z, x) for k in top_ids), reverse=True)
            mains.append(cs[0]/n); nsec.append(sum(1 for c in cs[1:] if c >= 10)); nw += 1
    mains = np.array(mains); nsec = np.array(nsec)
    dots = 0; dots_e = 0; NATS = {'grass_block', 'dirt', 'coarse_dirt', 'podzol', 'rooted_dirt', 'moss_block', 'mud', 'gravel', 'sand', 'red_sand', 'stone', 'andesite', 'tuff', 'cobblestone', 'clay',
                                  'basalt', 'smooth_basalt', 'blackstone'}
    for k in top_ids:
        if k == GRASS or ALLN[k] not in NATS: continue
        lab, n = ndi.label((gid == k) & flat)
        if n == 0: continue
        sz = np.bincount(lab.ravel()); sm = sz < 10; sm[0] = False; dm_ = sm[lab]
        if k == STONE: dm_ &= ~(RM == 1)          # 화산 돌 바탕
        dots += int(dm_.sum()); dots_e += int((dm_ & EDIT).sum())
    if nw == 0: return dict(창=0)
    return dict(창=nw, 주재질비율_분위=[round(float(q), 3) for q in np.quantile(mains, [0.01, 0.05, 0.25, 0.5])], 주재질85미만창=int((mains < 0.85).sum()),
                주재질85미만비율=round(float((mains < 0.85).mean()), 4), 보조재질3가지이상창=int((nsec > 2).sum()), 점섞임칸_평지수관밖=dots, 점섞임칸_편집칸=dots_e)
mB = m_all & ZM
mxB = mB & ~ndi.binary_dilation(MIX & chg & (pb != 1), iterations=1)
_, _, LST, _ = K.lines_all(pb, mxB, c0=pa)
BL = K.blobs(np.where(chg, pb, 0), mB & chg)
BD = K.bands(np.where(chg, pb, 0), g, mB & chg)
def inR(R, it): return bool(R[min(max(it['z'], 0), HH-1), min(max(it['x'], 0), WW-1)])
for rn, R in REGS.items():
    log('지역', rn)
    r = {}
    m = m_all & R & ZM
    lst = [l for l in LST if inR(R, l)]
    inl = [l for l in lst if not zedge[min(max(l['z'], 0), HH-1), min(max(l['x'], 0), WW-1)]]
    r['새곧은경계(섞임칸 뺌)'] = dict(수=len(lst), 묶음안=len(inl), 묶음가장자리=len(lst)-len(inl), 목록=[dict(l, x=l['x']+WX0, z=l['z']+WZ0) for l in inl][:6])
    bl = [b_ for b_ in BL if inR(R, b_)]; r['둥근도형_바뀐덩어리'] = [dict(b_, x=b_['x']+WX0, z=b_['z']+WZ0) for b_ in bl][:5]; r['둥근도형수'] = len(bl)
    r['격자4_바뀐칸'] = round(K.grid4(np.where(chg, pb, 0), m, WX0, WZ0), 3) if (chg & m).sum() > 50 else '바뀐 칸 적음'
    newm = (chg & (pb != 1) & m).astype(np.float32)
    if newm.sum() > 200:
        msk_w = ndi.uniform_filter((R & ZM).astype(np.float32), 32) > 0.5
        nw_, fr, mh = K.mirror(newm, msk_w); r['거울_새재질'] = dict(창=nw_, 비율08=round(fr, 4), 위치=[(x+WX0, z+WZ0, s) for x, z, s in mh][:8])
        nr_, rr, _ = K.repeat(newm, msk_w); r['반복_새재질'] = dict(창=nr_, 비율=round(rr, 4))
    bd = [b_ for b_ in BD if inR(R, b_)]; r['등고선띠_바뀐덩어리'] = len(bd); r['등고선띠목록'] = [dict(b_, x=b_['x']+WX0, z=b_['z']+WZ0) for b_ in bd][:5]
    nsp = nis = 0; lsp = []
    newc = chg & (pb != 1) & m
    for k in np.unique(pb[newc]):
        lab, nl = ndi.label((pb == k) & mB)
        sz = np.bincount(lab.ravel()); nn_ = np.bincount(lab.ravel(), weights=(newc & (pb == k)).ravel().astype(float), minlength=nl+1)
        mx = np.bincount(lab.ravel(), weights=((pb == k) & MIX).ravel().astype(float), minlength=nl+1)
        for j in np.nonzero(nn_ > 0)[0]:
            if j == 0 or mx[j] >= 0.5*sz[j]: continue
            if sz[j] < 50 or (sz[j] < 600 and nn_[j] > 0.7*sz[j]):
                if len(lsp) < 6:
                    zz, xx = np.nonzero(lab == j); lsp.append(dict(재질=K.GRPN.get(int(k)), 칸=int(sz[j]), x=int(xx.mean())+WX0, z=int(zz.mean())+WZ0))
                if sz[j] < 50: nsp += 1
                else: nis += 1
    r['반점50_새재질_섞임구역밖'] = nsp; r['외딴600_새재질_섞임구역밖'] = nis; r['반점목록'] = lsp
    r['동심띠_재질'] = len([c for c in out['묶음']['동심띠_재질'] if rn == '묶음 전체' or inR(R, dict(x=c['x']-WX0, z=c['z']-WZ0))])
    loose = np.isin(gB, [AI[n] for n in ('dirt', 'coarse_dirt', 'gravel', 'sand', 'red_sand', 'rooted_dirt') if n in AI]) & land & R & ZM
    lab, nl = ndi.label(loose); spots = []
    grassB = gB == GRASS
    canS = cdS > 0.12
    logc = ndi.binary_dilation(L(lambda n: '_log' in n or '_wood' in n or n in ('cactus', 'mushroom_stem', 'sugar_cane'))[cB], iterations=1)
    objs = ndi.find_objects(lab)
    for j in range(1, nl+1):
        s = objs[j-1]; s2 = (slice(max(s[0].start-3, 0), s[0].stop+3), slice(max(s[1].start-3, 0), s[1].stop+3))
        bm = lab[s2] == j; ring = ndi.binary_dilation(bm, iterations=2) & ~bm
        if ring.sum() == 0 or grassB[s2][ring].mean() < 0.6: continue
        reason = (slope[s2][bm] >= 0.3) | ridge[s2][bm] | (dW[s2][bm] <= 12) | canS[s2][bm] | logc[s2][bm] | MIX[s2][bm] | path[s2][bm]
        if reason.mean() >= 0.3: continue
        zz, xx = np.nonzero(bm)
        spots.append(dict(칸=int(bm.sum()), 재질=ALLN[int(gB[s2][bm][0])], x=int(xx.mean())+s2[1].start+WX0, z=int(zz.mean())+s2[0].start+WZ0, 편집칸=bool(EDIT[s2][bm].any()), 바뀐칸=bool(chg[s2][bm].any())))
    r['품질기준_반점'] = dict(수=len(spots), 편집칸에있는것=sum(1 for q in spots if q['편집칸']), 목록=sorted(spots, key=lambda q: -q['칸'])[:8])
    meas = ZM & land & R
    ndA = ndi.gaussian_filter((DENSE[tA] & (A['top'] > g+2)).astype(np.float32), 3.0)
    r['세재질_전'] = three(gA, meas, ndA); r['세재질_후'] = three(gB, meas, ndB); r['세재질_후_편집칸'] = three(gB, meas & EDIT, ndB)
    under = meas & (ndB > 0.45)
    r['짙은수관아래_회백토%'] = round(100*float(((gB == AI['podzol']) & under).sum())/max(under.sum(), 1), 1)
    r['팔레트_전'] = palette(gA, R & ZM); r['팔레트_후'] = palette(gB, R & ZM); r['팔레트_후_편집칸80%창'] = palette(gB, R & ZM, EDIT)
    r['강도'] = dict(전=strength(gA, cA, bioA, BNall, R & ZM), 후=strength(gB, cB, bioB, BNall, R & ZM))
    out['지역'][rn] = r
    log(rn, json.dumps({k: (v if not isinstance(v, (list, dict)) else (len(v) if isinstance(v, list) else v)) for k, v in r.items() if k not in ('강도', '세재질_전', '세재질_후', '세재질_후_편집칸', '팔레트_전')}, ensure_ascii=False)[:1800])
cw, cf, _ = K.mirror((ndi.gaussian_filter(rs_.standard_normal((800, 800)), 3) > 0.8).astype(np.float32))
out['자연대조'] = dict(거울08=round(cf, 4))
(QA/'05-0B2_검수.json').write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding='utf8')
log('끝')
