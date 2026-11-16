"""05-0B5 검수(읽기만). 전 = 05-0B5_전판독(백업/05-0B5), 후 = 05-0B5_적용후판독, 3차원 바이옴 = 05-0B5_3D바이옴_전·후. B4 검수와 같은 항목 + B5:
 - 남긴띠 12리전: 마스크 밖 블록·바이옴 변경 0. **맵 전체 남긴띠(어느 묶음도 칠하지 않은 육지) 0**
 - 사막: 외벽·분지·피라미드·화석·진입로·아치(처마) 블록 변경 0, 바깥 바닥 색 테라코타 전후, 팔레트(주재질 85%↑, 보조 2가지)
 - 섬: 바닥 변경(버려진 섬 이끼 낀 돌만), 멜레멜레 화원 블록 0, 포니 협곡(잔디 아닌 바닥) 0, 산호 0, 중앙 해역 변경 0
 - 날씨: 눈 바닥 없음 → 기온 0.3 이하 바이옴(지표·3차원) 0
출력: QA/05-0B5_검수.json. 실행: python -I Source/05-0B5_검수.py"""
import sys, json, hashlib, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy import ndimage as ndi
from b50_공통 import *
import b50_검사 as K
import b5a2_측정 as MS
from b23_접경 import wind_entry_lock
from b21보정_직선 import straight_new
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
J = json.loads((ED/'05-0B5_설계.json').read_text(encoding='utf8')); Z = np.load(ED/'05-0B5_설계.npz')
BJ = json.loads((QA/'05-0B5_백업.json').read_text(encoding='utf8'))
w = J['창']; WX0, WZ0, WX1, WZ1 = w['x0'], w['z0'], w['x1'], w['z1']; sl = (slice(WZ0, WZ1), slice(WX0, WX1)); HH, WW = WZ1-WZ0, WX1-WX0; HC, WC = HH//4, WW//4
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
    if p_[0].startswith('region/') and len(p_) > 2: REF[p_[0][7:]] = p_[2]
others = [p.name for p in sorted(REGION.glob('*.mca')) if p.name not in allow]
out['리전']['허용밖_바뀐리전'] = [f for f in others if REF.get(f) and sha(REGION/f) != REF[f]]
out['리전']['허용밖_기준없는리전'] = [f for f in others if not REF.get(f)]
out['리전']['허용밖_검사한리전수'] = len(others); out['리전']['기준'] = '리전해시_작업장월드(11-16 10:36)'
log('리전', out['리전'])
A0, na, ba = load_read('05-0B5_전'); B0, nb, bb = load_read('05-0B5_적용후')
# 맵 전체 남긴띠: 어느 묶음(B1·B1b·B2·B3·B4·B5)의 칠한 칸(ZM)에도 들지 않은 육지
gF = B0['g'].astype(np.int32); landF = (gF > -64) & ~(B0['fl'].astype(np.int32) > gF)
PAINT = np.zeros(gF.shape, bool); per = {}
for f in ('05-0B1', '05-0B1b', '05-0B2', '05-0B3', '05-0B4', '05-0B5'):
    E_ = np.load(ED/f'{f}_경계.npz'); x0, z0 = [int(v) for v in E_['창'][:2]]; zm = E_['ZM']
    PAINT[z0:z0+zm.shape[0], x0:x0+zm.shape[1]] |= zm; per[f] = int(zm.sum())
left = landF & ~PAINT
zz, xx = np.nonzero(left); rr = (xx//512)*100 + zz//512; u, c = np.unique(rr, return_counts=True)
lab_, nl_ = ndi.label(left); objs_ = ndi.find_objects(lab_); szl = np.bincount(lab_.ravel())
out['맵전체_남긴띠'] = dict(칸=int(left.sum()), 리전별={'r.%d.%d' % (a//100, a % 100): int(b) for a, b in zip(u, c)},
                       덩어리=[dict(칸=int(szl[j]), x0=int(o[1].start), z0=int(o[0].start), x1=int(o[1].stop), z1=int(o[0].stop)) for j, o in enumerate(objs_, 1) if o is not None][:20])
del lab_, gF, landF, PAINT, left
log('맵 전체 남긴띠', out['맵전체_남긴띠'])
def cut(S): return {k: S[k][sl] for k in ('g', 'gid', 'cov', 'fl', 'flv', 'top', 'tid', 'bio')}
A = cut(A0); B = cut(B0); del A0, B0
ALLN = list(na) + [n for n in nb if n not in na]; AI = {n: i for i, n in enumerate(ALLN)}
mapB = np.array([AI[n] for n in nb], np.int32)
gA = A['gid'].astype(np.int32); gB = mapB[B['gid']]; cA = A['cov'].astype(np.int32); cB = mapB[B['cov']]
tA = A['tid'].astype(np.int32); tB = mapB[B['tid']]
ALLB = list(ba) + [n for n in bb if n not in ba]; BI_ = {n: i for i, n in enumerate(ALLB)}
bioA = A['bio'].astype(np.int32); bioB = np.array([BI_[n] for n in bb], np.int32)[B['bio']]
NAa = np.array(ALLN, dtype=object)
def L(fn): return np.array([bool(fn(n)) for n in ALLN])
zz_, xx_ = np.mgrid[WZ0:WZ1, WX0:WX1].astype(np.int32)
AR = np.zeros((HH, WW), bool)
for r in RS:
    rx, rz = map(int, r.split('.')[1:3]); AR[(xx_ >= rx*512) & (xx_ < rx*512+512) & (zz_ >= rz*512) & (zz_ < rz*512+512)] = True
REGM = np.zeros((HH, WW), bool)
for r in J['남긴띠리전']:
    rx, rz = map(int, r.split('.')[1:3]); REGM[(xx_ >= rx*512) & (xx_ < rx*512+512) & (zz_ >= rz*512) & (zz_ < rz*512+512)] = True
ZM = Z['ZM']; EDIT = Z['EDIT']; PLO = Z['PLANTONLY']; LOCK = Z['LOCK']; TZ = Z['TZ']; MIX = Z['MIX']; LMK = Z['LMK']; M5 = Z['M5']; ALLOW = Z['ALLOW']; DONE = Z['DONE']
BAL4 = Z['BALc']; CHB4 = Z['CHB']; DZ = Z['DZ']; BASIN = Z['BASIN']; WALL = Z['WALL']; APN = Z['APN']; ISLID = Z['ISLID']; GARDEN = Z['GARDEN']; MOSSC = Z['MOSSC']
g = A['g'].astype(np.int32); land = (g > -64) & (A['fl'] <= g); water = A['fl'] > g
dW = ndi.distance_transform_edt(~water)
core = np.load(ED/'03-2A_진단.npz')['core31'][sl]; E16 = wind_entry_lock(ED)[0][sl]
LEAFLOG = L(lambda n: 'leaves' in n or '_log' in n or '_wood' in n)
leafA = LEAFLOG[tA] & (A['top'] > g+2); leafB = LEAFLOG[tB] & (B['top'] > B['g']+2)
dgid = (gA != gB); dcov = (cA != cB); dbio = (bioA != bioB)
anyd = dgid | dcov
BIOd = Z['BIO']; bioD = np.repeat(np.repeat(BIOd >= 0, 4, 0), 4, 1)
STRB = np.isin(NAa[gA], [n for n in ALLN if any(k in n for k in ('planks', 'slab', 'stairs', 'fence', 'bricks', 'wall', 'log', 'sandstone', 'bone_block'))]) | \
       np.isin(NAa[cA], [n for n in ALLN if any(k in n for k in ('planks', 'slab', 'stairs', 'fence', 'lantern', 'torch'))])
ISL = ISLID >= 0
OHK = np.load(ED/'05-0B5_처마.npz')['OHK'][sl]
CORAL = L(lambda n: 'coral' in n)
cen = [(3077, 4438), (3718, 4432), (3823, 5066), (3118, 5087)]
def inpoly(x, z, p):
    ins = np.zeros(x.shape, bool)
    for i in range(len(p)):
        x1, y1 = p[i]; x2, y2 = p[(i+1) % len(p)]
        cnd = ((y1 > z) != (y2 > z)) & (x < (x2-x1)*(z-y1)/((y2-y1) if y2 != y1 else 1e-9)+x1); ins ^= cnd
    return ins
CENTRAL = inpoly(xx_, zz_, cen) & water & (np.min([np.hypot(xx_-x, zz_-z) for x, z in cen], 0) > 250)
BIGFL = L(lambda n: n in ('sunflower', 'peony', 'rose_bush', 'lilac'))
out['전체'] = dict(지형높이변경=int(((A['g'] != B['g']) & AR).sum()), 유체변경=int((((A['fl'] != B['fl']) | (A['flv'] != B['flv'])) & AR).sum()),
                 수관_줄기_변경=int(((leafA != leafB) & AR).sum()), 바닥변경=int(dgid.sum()), 덮개변경=int(dcov.sum()), 바이옴변경열=int(dbio.sum()),
                 설계밖_블록변경=int((anyd & ~(EDIT | PLO)).sum()), 설계밖_바닥변경=int((dgid & ~EDIT).sum()), 설계밖_바이옴변경열=int((dbio & ~bioD).sum()), 묶음리전밖_변경=int(((anyd | dbio) & ~AR).sum()),
                 남긴띠리전_마스크밖_블록변경=int((anyd & REGM & ~M5).sum()), 남긴띠리전_마스크밖_바이옴변경열=int((dbio & REGM & ~M5).sum()),
                 남긴띠마스크안_변경=dict(바닥=int((dgid & M5).sum()), 덮개=int((dcov & M5).sum()), 바이옴열=int((dbio & M5).sum())),
                 앞묶음칠한칸_블록변경=int((anyd & DONE).sum()), 앞묶음칠한칸_바이옴변경열=int((dbio & DONE).sum()),
                 구조물블록_변경=int((anyd & STRB).sum()), 잠금칸_바닥변경=int((dgid & LOCK).sum()), 잠금칸_덮개변경=int((dcov & LOCK & ~PLO).sum()),
                 물가12_바닥변경=int((dgid & (dW <= 12) & land).sum()), 물가12_덮개변경=int((dcov & (dW <= 12) & land).sum()), 물가12_덮개변경_아칼라호숫가=int((dcov & (dW <= 12) & land & PLO).sum()),
                 시험구역잠금_블록변경=int((anyd & TZ).sum()), 시험구역잠금_바이옴변경열=int((dbio & TZ).sum()), 시험구역다시칠함_블록변경=int((anyd & Z['TZRE']).sum()),
                 랜드마크_블록변경=int((anyd & LMK).sum()), 랜드마크_바이옴변경열=int((dbio & LMK).sum()), 진입로16_변경=int((anyd & E16).sum()), 핵심층031_변경=int((anyd & core).sum()),
                 사막외벽_블록변경=int((anyd & WALL).sum()), 사막분지_블록변경=int((anyd & BASIN).sum()), 처마열_블록변경=int((anyd & OHK).sum()),
                 섬_바닥변경=int((dgid & ISL).sum()), 섬_바닥변경_이끼낀돌밖=int((dgid & ISL & ~MOSSC).sum()), 멜레멜레화원_블록변경=int((anyd & GARDEN).sum()),
                 키큰꽃4종_변경=int(((BIGFL[cA] | BIGFL[cB]) & dcov).sum()),
                 포니_잔디아닌바닥_변경=int((dgid & (ISLID == 3) & (NAa[gA] != 'grass_block')).sum()), 산호_변경=int(((CORAL[cA] | CORAL[cB] | CORAL[gA] | CORAL[gB]) & anyd).sum()),
                 중앙해역_블록변경=int((anyd & CENTRAL).sum()), 중앙해역_칸=int(CENTRAL.sum()), 산호_중앙해역=int((CORAL[cB] & CENTRAL).sum()))
log('전체', out['전체'])
RM = region_map()[0][sl]
gf = g.astype(np.float32); a_, b_ = np.gradient(ndi.gaussian_filter(gf, 1.5)); slope = np.hypot(a_, b_); del a_, b_
curv = gf - ndi.gaussian_filter(gf, 4.0); ridge = (curv > 1.0) & (slope > 0.2)
path = NAa[gA] == 'dirt_path'
PH = phys_lut(ALLN)
pa = PH[gA].astype(np.int32); pb = PH[gB].astype(np.int32)
m_all = land & ~path & (pa > 0)
chg = (pa != pb) & m_all
canB = L(lambda n: 'leaves' in n)[tB] & (B['top'] > B['g']+2)
cdS = ndi.gaussian_filter(canB.astype(np.float32), 7.0)
DENSE = L(lambda n: 'leaves' in n and any(k in n for k in ('spruce', 'pine', 'dark_oak', 'pale_oak')))
ndB = ndi.gaussian_filter((DENSE[tB] & (B['top'] > B['g']+2)).astype(np.float32), 3.0)
rbd = np.zeros((HH, WW), bool); rbd[:, 1:] |= RM[:, 1:] != RM[:, :-1]; rbd[1:, :] |= RM[1:, :] != RM[:-1, :]
refs = {'해안·물가': dW, '지역경계': ndi.distance_transform_edt(~rbd)}
zedge = ndi.binary_dilation(ZM ^ ndi.binary_erosion(ZM), iterations=4) & ~ndi.binary_dilation(DONE, iterations=6)
lkr = LOCK | ~ZM; ledge = ndi.binary_dilation(lkr ^ ndi.binary_erosion(lkr), iterations=4) & ~zedge
TCOL = L(lambda n: 'terracotta' in n and 'glazed' not in n and n != 'terracotta')
ca = pa + 20*(NAa[gA] == 'rooted_dirt') + 40*TCOL[gA]; cb = pb + 20*(NAa[gB] == 'rooted_dirt') + 40*TCOL[gB]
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
del la_, lb_
def where_(h_): return int(RM[min(max(h_['z'], 0), HH-1), min(max(h_['x'], 0), WW-1)])
conc = []
labh, _ = ndi.label(ndi.binary_dilation(hm, iterations=1), structure=np.ones((3, 3)))
for h_ in hits:
    j = labh[h_['z'], h_['x']]; cells = (labh == j) & hm if j else np.zeros_like(hm)
    fe = float(zedge[cells].mean()) if cells.any() else 0.0; fl_ = float(ledge[cells].mean()) if cells.any() else 0.0
    conc.append(dict(h_, x=h_['x']+WX0, z=h_['z']+WZ0, 지역=RNAME.get(where_(h_)), 묶음가장자리비율=round(fe, 2), 잠금가장자리비율=round(fl_, 2)))
del labh
out['묶음']['동심띠_재질'] = [c for c in conc if c['묶음가장자리비율'] < 0.5 and c['잠금가장자리비율'] < 0.5]
out['묶음']['동심띠_재질_묶음가장자리'] = [c for c in conc if c['묶음가장자리비율'] >= 0.5]
out['묶음']['동심띠_재질_잠금가장자리'] = [c for c in conc if c['묶음가장자리비율'] < 0.5 and c['잠금가장자리비율'] >= 0.5]
log('동심 띠', len(conc))
bA4 = bioA[2::4, 2::4]; bB4 = bioB[2::4, 2::4]; AR4 = AR[2::4, 2::4] & ~(REGM & ~M5)[2::4, 2::4]
def blk(c): return np.repeat(np.repeat(c, 4, 0), 4, 1)
def biochk(m4):
    n0a, _, _ = K.biome_lines(bA4, m4, 16, 0); n1a, _, _ = K.biome_lines(bA4, m4, 32, 1)
    n0n, l0n, _ = straight_new(bA4, bB4, m4, L=16, tol=0); n1n, l1n, _ = straight_new(bA4, bB4, m4, L=32, tol=1)
    n0z, l0z, _ = K.biome_lines(bB4, m4, 16, 0); n1z, l1z, _ = K.biome_lines(bB4, m4, 32, 1)
    isA = K.biome_islands(bA4, m4); isB = K.biome_islands(bB4, m4)
    setA = {(i['바이옴'], i['칸'], i['x'], i['z']) for i in isA}
    edge = ndi.binary_dilation(~m4, iterations=1)
    def cutedge(i):
        lab, _ = ndi.label((bB4 == i['바이옴']) & m4); j = lab[i['z']//4, i['x']//4]
        return bool(j and ((lab == j) & edge).any())
    newall = [i for i in isB if (i['바이옴'], i['칸'], i['x'], i['z']) not in setA]
    newis = [dict(i, 바이옴=ALLB[i['바이옴']], x=i['x']+WX0, z=i['z']+WZ0) for i in newall if not cutedge(i)]
    newcut = [dict(i, 바이옴=ALLB[i['바이옴']], x=i['x']+WX0, z=i['z']+WZ0) for i in newall if cutedge(i)]
    L4 = lambda ls: [dict(l, x=l['x']*4+WX0, z=l['z']*4+WZ0, x1=l['x1']*4+WX0, z1=l['z1']*4+WZ0) for l in ls]
    return dict(곧은경계_전=dict(정확16=n0a, 칸32=n1a), 곧은경계_후=dict(정확16=n0z, 칸32=n1z, 목록=L4(l0z+l1z)[:10]), 새곧은경계=dict(정확16=n0n, 칸32=n1n, 목록=L4(l0n+l1n)[:10]),
                섬_전=len(isA), 섬_후=len(isB), 새섬수=len(newis), 새섬=newis[:10], 새섬_검사칸경계에잘린조각=len(newcut), 잘린조각목록=newcut[:6])
out['묶음']['바이옴'] = biochk(AR4)
bconc = MS.concentric(blk(bA4), blk(bB4), land, refs)
out['묶음']['바이옴']['동심띠'] = len(bconc); out['묶음']['바이옴']['동심띠목록'] = [dict(h, x=h['x']+WX0, z=h['z']+WZ0) for h in bconc][:12]
log('바이옴', out['묶음']['바이옴'])
xc = xx_[2::4, 2::4]; zc = zz_[2::4, 2::4]
TWB = {'사막 X4080–5900 Z2560–4300': (4080, 2560, 5900, 4300), '섬 무리 X2780–4150 Z4100–5450': (2780, 4100, 4150, 5450),
       '로비 남쪽·W9 해안 X2500–4100 Z3500–4300': (2500, 3500, 4100, 4300), '늪·쌍둥이산 남쪽 X1456–2600 Z3584–5200': (1456, 3584, 2600, 5200),
       'B4 남긴띠 쪽 X4096–6000 Z2048–2700': (4096, 2048, 6000, 2700)}
out['묶음']['자리_바이옴'] = {}
def nsmall(b4, m4):
    n = 0
    for k in np.unique(b4[m4]):
        lab, nl = ndi.label((b4 == k) & m4); s_ = np.bincount(lab.ravel())[1:]; n += int((s_ <= 1).sum())
    return n
for nm, (x0, z0, x1, z1) in TWB.items():
    m4 = AR4 & (xc >= x0) & (xc < x1) & (zc >= z0) & (zc < z1)
    r = biochk(m4); r['한칸점(4블록)_전후'] = [nsmall(bA4, m4), nsmall(bB4, m4)]
    v, c = np.unique(bA4[m4], return_counts=True); r['바이옴_전'] = {ALLB[a]: round(100*b/c.sum(), 1) for a, b in sorted(zip(v, c), key=lambda q: -q[1]) if b/c.sum() > 0.01}
    v, c = np.unique(bB4[m4], return_counts=True); r['바이옴_후'] = {ALLB[a]: round(100*b/c.sum(), 1) for a, b in sorted(zip(v, c), key=lambda q: -q[1]) if b/c.sum() > 0.01}
    out['묶음']['자리_바이옴'][nm] = r
log('자리', {k: (v['곧은경계_후'], v['새섬수'], v['바이옴_후']) for k, v in out['묶음']['자리_바이옴'].items()})
# 섬 바이옴(실제 섬 자리)
IK = list(J['섬'])
out['묶음']['섬바이옴'] = {}
for i, nm in enumerate(IK):
    m = (ISLID == i) & land
    for tag, bio in (('전', bioA), ('후', bioB)):
        v, c = np.unique(bio[m], return_counts=True)
        out['묶음']['섬바이옴'].setdefault(nm, {})[tag] = {ALLB[a]: round(100*b/c.sum(), 1) for a, b in sorted(zip(v, c), key=lambda q: -q[1]) if b/c.sum() > 0.005}
# 날씨·높이 눈(눈 바닥 없음 → 추운 바이옴 0)
CLD = np.array([(lambda b_: b_ is not None and b_['기온'] <= 0.3 and bool(b_['강수']))(BINFO.get(n.split(':')[-1])) for n in ALLB])
landc = land.reshape(HC, 4, WC, 4).mean((1, 3)) > 0.3
SNW = ['snow', 'snow_block', 'powder_snow', 'ice', 'packed_ice', 'blue_ice']
snowB = ((NAa[cB] == 'snow') | np.isin(NAa[gB], SNW)) & land
D0 = np.load(ED/'05-0B5_3D바이옴_전.npz'); D1 = np.load(ED/'05-0B5_3D바이옴_후.npz')
c0 = D0['cold'][WZ0//4:WZ1//4, WX0//4:WX1//4]; c1 = D1['cold'][WZ0//4:WZ1//4, WX0//4:WX1//4]
names1 = json.loads((ED/'05-0B5_3D바이옴_후_이름.json').read_text(encoding='utf8')); top1 = D1['top'][WZ0//4:WZ1//4, WX0//4:WX1//4]
ALc = ALLOW.reshape(HC, 4, WC, 4).all((1, 3)); ALany = ALLOW.reshape(HC, 4, WC, 4).any((1, 3))
lst = []
zz4, xx4 = np.nonzero(c1 & ALany & landc)
for i in range(min(len(zz4), 12)): lst.append((int(xx4[i])*4+WX0, int(zz4[i])*4+WZ0, names1[top1[zz4[i], xx4[i]]]))
out['묶음']['날씨'] = dict(눈바닥블록_후=int((snowB & AR).sum()),
                        추운바이옴_지표육지열=dict(전=int((CLD[bioA] & land & ALLOW).sum()), 후=int((CLD[bioB] & land & ALLOW).sum())),
                        높이눈_3차원_허용칸육지=dict(전=int((c0 & ALany & landc).sum()), 후=int((c1 & ALany & landc).sum())),
                        높이눈_3차원_허용칸물=dict(전=int((c0 & ALany & ~landc).sum()), 후=int((c1 & ALany & ~landc).sum())), 남은칸목록=lst)
log('날씨', out['묶음']['날씨'])
pt = Z['PATCH']; ring_n = 0; ncomp = 0
for j, s in enumerate(ndi.find_objects(pt), start=1):
    if s is None: continue
    bm = pt[s] == j; a_ = bm.sum(); ncomp += 1
    if (ndi.binary_fill_holes(bm).sum() - a_) > 0.05*a_: ring_n += 1
out['묶음']['꽃밭'] = dict(수=ncomp, 고리꽃밭=ring_n)
# 사막 바깥 바닥
apm = APN & land
def compo(gid, m):
    v, c = np.unique(gid[m], return_counts=True); s = max(c.sum(), 1)
    return {ALLN[a]: round(100*b/s, 2) for a, b in sorted(zip(v, c), key=lambda q: -q[1]) if b/s > 0.002}
out['묶음']['사막'] = dict(바깥바닥칸=int(apm.sum()), 바깥바닥_전=compo(gA, apm), 바깥바닥_후=compo(gB, apm), 색테라코타_바깥바닥=[int((TCOL[gA] & apm).sum()), int((TCOL[gB] & apm).sum())],
                        색테라코타_외벽=[int((TCOL[gA] & WALL).sum()), int((TCOL[gB] & WALL).sum())], 사막구역_분지외벽밖_잔디쪽_전=compo(gA, DZ & land & ~BASIN & ~WALL & ~APN),
                        사막구역_분지외벽밖_잔디쪽_후=compo(gB, DZ & land & ~BASIN & ~WALL & ~APN))
# ---------------- 지역별 ----------------
REGS = {'묶음 전체': np.ones((HH, WW), bool), '사막(지역)': RM == 7, '사막 바깥(외벽 밖 구역)': DZ & ~BASIN & ~WALL, '섬 넷': ISL,
        '연결지대·접경(로비 남쪽·W6·W8·W9·W10·W11 등)': ~DZ & ~ISL & (np.isin(RM, [0, 6, 101, 104, 105, 106, 107, 108, 109, 110, 111]) | (RM >= 100)), '늪·쌍둥이산·엘프 쪽': np.isin(RM, [2, 12, 13]),
        '남긴띠 마스크': M5}
for i, nm in enumerate(IK): REGS[f'섬 {nm}'] = ISLID == i
PLN = L(lambda n: n in MS.PLANTS); FLN = L(lambda n: n in MS.FLOWERS); TALLN = L(lambda n: n in MS.TALL); FLOORN = L(lambda n: n in MS.FLOOR)
LITN = L(lambda n: n == 'leaf_litter')
conif = L(lambda n: 'leaves' in n and ('spruce' in n or 'pine' in n))[tB] & (B['top'] > B['g']+2)
broad = ndi.gaussian_filter((canB & ~conif).astype(np.float32), 3.0); cd3 = ndi.gaussian_filter(canB.astype(np.float32), 3.0)
trunk = L(lambda n: '_log' in n or '_wood' in n)[cA]
GRASS = AI['grass_block']; STONE = AI['stone']
GROUPX = dict(MS.GROUP); GROUPX['sparse_jungle'] = 'J'; GROUPX['wooded_badlands'] = 'PO'; GNX = dict(MS.GNAME); GNX['J'] = 'sparse_jungle'; GNX['PO'] = 'wooded_badlands(포니)'
SOILX = L(lambda n: n in ('grass_block', 'podzol', 'coarse_dirt', 'moss_block', 'rooted_dirt', 'dirt', 'mud'))
grpLUT = np.array([GROUPX.get(n, '-') for n in ALLB])
EDP = EDIT | PLO
def strength(gid, cov, bio, m):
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
    E = M & EDP
    r['편집칸_덮개%'] = round(100*float((PLN[cov] & E).sum())/max(E.sum(), 1), 1); r['편집칸'] = int(E.sum())
    Es = E & SOILX[gid] & (slope < 0.6)
    r['편집칸_심을수있는흙_덮개%'] = round(100*float((PLN[cov] & Es).sum())/max(Es.sum(), 1), 1)
    grp = grpLUT[bio]
    gb = {}
    for k in ('P', 'M', 'F', 'D', 'FF', 'C', 'S', 'T', 'Y', 'J', 'PO'):
        mk = Es & (grp == k)
        if mk.sum() < 500: continue
        gb[GNX[k]] = dict(칸=int(mk.sum()), 덮개=round(100*float((PLN[cov] & mk).sum())/mk.sum(), 1))
    r['묶음별덮개%(편집칸 심을수있는흙, 그 상태 바이옴)'] = gb
    v, c = np.unique(bio[M], return_counts=True)
    r['바이옴%'] = {ALLB[a]: round(100*b/c.sum(), 1) for a, b in sorted(zip(v, c), key=lambda q: -q[1]) if b/c.sum() > 0.005}
    v, c = np.unique(gid[M], return_counts=True)
    r['바닥%'] = {ALLN[a]: round(100*b/c.sum(), 1) for a, b in sorted(zip(v, c), key=lambda q: -q[1]) if b/c.sum() > 0.003}
    return r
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
    ids, cnt_ = np.unique(gid[flat], return_counts=True); top_ids = ids[np.argsort(-cnt_)][:24]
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
    del I
    mains = np.array(mains); nsec = np.array(nsec)
    dots = 0; dots_e = 0; NATS = {'grass_block', 'dirt', 'coarse_dirt', 'podzol', 'rooted_dirt', 'moss_block', 'mud', 'gravel', 'sand', 'red_sand', 'stone', 'andesite', 'tuff', 'cobblestone', 'clay', 'terracotta'}
    for k in top_ids:
        if k == GRASS or ALLN[k] not in NATS: continue
        lab, n = ndi.label((gid == k) & flat)
        if n == 0: continue
        sz = np.bincount(lab.ravel()); sm = sz < 10; sm[0] = False; dm_ = sm[lab]
        dots += int(dm_.sum()); dots_e += int((dm_ & EDIT).sum())
    if nw == 0: return dict(창=0)
    return dict(창=nw, 주재질비율_분위=[round(float(q), 3) for q in np.quantile(mains, [0.01, 0.05, 0.25, 0.5])], 주재질85미만창=int((mains < 0.85).sum()),
                주재질85미만비율=round(float((mains < 0.85).mean()), 4), 보조재질3가지이상창=int((nsec > 2).sum()), 점섞임칸_평지수관밖=dots, 점섞임칸_편집칸=dots_e)
out['묶음']['사막']['팔레트_바깥바닥'] = dict(전=palette(gA, apm), 후=palette(gB, apm), 후_편집칸80=palette(gB, apm, EDIT))
log('사막', out['묶음']['사막'])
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
        nr_, rr_, _ = K.repeat(newm, msk_w); r['반복_새재질'] = dict(창=nr_, 비율=round(rr_, 4))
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
        del lab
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
    del lab
    r['품질기준_반점'] = dict(수=len(spots), 편집칸에있는것=sum(1 for q in spots if q['편집칸']), 목록=sorted(spots, key=lambda q: -q['칸'])[:8])
    meas = ZM & land & R
    ndA = ndi.gaussian_filter((DENSE[tA] & (A['top'] > g+2)).astype(np.float32), 3.0)
    r['세재질_전'] = three(gA, meas, ndA); r['세재질_후'] = three(gB, meas, ndB); r['세재질_후_편집칸'] = three(gB, meas & EDIT, ndB)
    under = meas & (ndB > 0.45)
    r['짙은수관아래_회백토%'] = round(100*float(((gB == AI['podzol']) & under).sum())/max(under.sum(), 1), 1)
    r['팔레트_전'] = palette(gA, R & ZM); r['팔레트_후'] = palette(gB, R & ZM); r['팔레트_후_편집칸80%창'] = palette(gB, R & ZM, EDIT)
    r['강도'] = dict(전=strength(gA, cA, bioA, R & ZM), 후=strength(gB, cB, bioB, R & ZM))
    out['지역'][rn] = r
    log(rn, json.dumps({k: (v if not isinstance(v, (list, dict)) else (len(v) if isinstance(v, list) else v)) for k, v in r.items() if k not in ('강도', '세재질_전', '세재질_후', '세재질_후_편집칸', '팔레트_전')}, ensure_ascii=False)[:1800])
rs_ = np.random.default_rng(3)
cw, cf, _ = K.mirror((ndi.gaussian_filter(rs_.standard_normal((800, 800)), 3) > 0.8).astype(np.float32))
out['자연대조'] = dict(거울08=round(cf, 4))
(QA/'05-0B5_검수.json').write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding='utf8')
log('끝')
