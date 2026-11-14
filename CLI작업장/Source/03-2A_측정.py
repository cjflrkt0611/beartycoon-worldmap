"""03-2A 측정(읽기만): W1–W11 3구간 식생·바닥 비율, 64×64 표본 급변, 직선 경계, 전환 순서·겹침, 미지정 공간.

측정 정의(설정집 7.8 [제안] 구체화):
- 진행도 p = dA/(dA+dB). A = 7.6 표 첫째 요소 쪽 지역(예고대 쪽), B = 셋째 요소 쪽. 거리는 지역 owner 마스크까지(2블록 격자 EDT).
- 섬 owner는 W05 위치라 W07(2단계 섬 이동)과 어긋남 → 실제 섬 육지 덩어리로 다시 만든다(보정 근거: QA/03-2A_마스크검사.json).
- 바닥 분모: 육지 열(W7 외 수면 제외) 중 길(dirt_path)·구조물 블록(판재·벽돌·계단·반블록·유리 등) 제외. 지반 위 눈층은 눈으로 센다.
- 식생 분모: 나무 그루(줄기 밑동 덩어리 1 = 1그루). W5·W6·W8은 나무가 거의 없거나(사막 쪽 0) 7.1 식생 요소가 '공간'이라 지표 식물(풀·마른 풀·관목·선인장) 열로 센다.
출력: QA/03-2A_측정.json, Editing/03-2A_측정.npz (p, zone, fcls, vcls_cover)
"""
from pathlib import Path
import json, numpy as np
from scipy import ndimage as ndi
WS = Path(__file__).resolve().parents[1]; ROOT = WS.parent; ED = WS/'Editing'; QA = WS/'QA'
d = np.load(ED/'03-2A_판독.npz'); g = d['g'].astype(np.int32); gid = d['gid']; cov = d['cov']; fl = d['fl']; bio = d['bio']; top = d['top']
names = json.loads((ED/'03-2A_블록이름.json').read_text(encoding='utf8'))
bnames = json.loads((ED/'03-2A_바이옴이름.json').read_text(encoding='utf8'))
T = np.load(ED/'03-2A_나무.npz')
own0 = np.load(ROOT/'통합월드_W07/Editing/01_owner_W05.npz')['mask']
wz = np.load(ROOT/'통합월드_W07/Editing/01_W구역_W05.npz')['mask']
sea = np.load(ED/'03-2A_바다.npy')
water = fl > g
land = ~water
N = len(names)
def S(*keys, exact=()):
    return np.array([(n in exact) or any(k in n for k in keys) for n in names])
# ---------- owner 보정(섬) ----------
own = own0.copy(); own[np.isin(own, [8, 9, 10, 11])] = 0
lab, nl = ndi.label(land)
sz = ndi.sum(np.ones_like(lab), lab, np.arange(1, nl+1))
ISL = {}
for k in np.argsort(-sz)[1:5]:
    m = lab == k+1; zz, xx = np.nonzero(m); cx = xx.mean()
    ISL[int(cx)] = m
for i, cx in enumerate(sorted(ISL)):   # 서→동: 버려진 섬, 아칼라, 포니?, … 실제 x 순서로 8–11 번호 재부여
    own[ISL[cx]] = 20+i
RN = {1: '화산', 2: '엘프', 3: '황혼', 4: '툰드라', 5: '바람', 6: '로비', 7: '사막', 12: '쌍둥이산·늪', 20: '섬1', 21: '섬2', 22: '섬3', 23: '섬4'}
# ---------- 2블록 격자 거리 ----------
def edt(mask):
    m2 = mask[::2, ::2]
    return (ndi.distance_transform_edt(~m2)*2).astype(np.float32)
DIST = {r: edt(own == r) for r in RN}
def up(a): return np.repeat(np.repeat(a, 2, 0), 2, 1)
# ---------- 분류표 ----------
grassish = S(exact=('grass_block', 'podzol', 'dirt', 'moss_block', 'rooted_dirt', 'mycelium'))
coarse = S(exact=('coarse_dirt',))
gravel = S(exact=('gravel',)); sand = S(exact=('sand', 'red_sand', 'sandstone', 'smooth_sandstone', 'cut_sandstone'))
clay = S(exact=('clay',)); mud = S(exact=('mud',))
snow = S(exact=('snow_block', 'powder_snow')); ice = S('ice')
rock = S(exact=('stone', 'andesite', 'cobblestone', 'mossy_cobblestone', 'diorite', 'granite', 'calcite', 'tuff', 'deepslate', 'dripstone_block'))
volc = S(exact=('basalt', 'smooth_basalt', 'polished_basalt', 'blackstone', 'magma_block', 'obsidian'))
terra = S('terracotta')
excl = S('planks', 'slab', 'stairs', 'bricks', 'wall', 'glass', 'concrete', 'polished_andesite', 'chiseled', 'cut_', 'smooth_stone', 'hay', 'crafting', 'bone_block', exact=('dirt_path',))
snowcov = np.zeros(N, bool); snowcov[names.index('snow')] = True if 'snow' in names else False
litter = np.zeros(N, bool)
if 'leaf_litter' in names: litter[names.index('leaf_litter')] = True
ID = gid.astype(np.int32)
isS = snow[ID] | ice[ID] | snowcov[cov]
F = dict(grass=grassish[ID] & ~snowcov[cov], coarse=coarse[ID] & ~snowcov[cov], gravel=gravel[ID], sand=sand[ID], clay=clay[ID], mud=mud[ID], snow=isS,
         rock=rock[ID] & ~snowcov[cov], volc=volc[ID], terra=terra[ID], litter=litter[cov] & grassish[ID])
EXC = excl[ID]
# 지표 식물(공간형 식생)
green = S(exact=('short_grass', 'tall_grass', 'fern', 'large_fern', 'poppy', 'dandelion', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'allium', 'blue_orchid', 'lilac', 'peony', 'rose_bush', 'sunflower', 'red_tulip', 'orange_tulip', 'white_tulip', 'pink_tulip', 'pink_petals', 'firefly_bush', 'bush'))
dry = S(exact=('short_dry_grass', 'tall_dry_grass', 'dead_bush'))
cact = S(exact=('cactus',))
# 수면(습윤)까지 거리
wet_src = (water & ~sea) | mud[ID]
dwet = up(edt(wet_src))
dsea = up(edt(sea))
# 나무 표
tx, tz = T['x'], T['z']; tlog = np.array([names[i] for i in T['log']]); tleaf = np.array([names[i] if i >= 0 else '' for i in T['leaf']]); tbio = np.array([bnames[i] for i in T['bio']])
tground = np.array([names[i] for i in gid[tz, tx]]); tsnow = snowcov[cov[tz, tx]] | np.isin(tground, ['snow_block', 'powder_snow'])
TWI = np.isin(tbio, ['maple', 'copper', 'amber', 'russet', 'olive'])
broad = np.isin([l.split('_log')[0].split('_wood')[0] for l in tlog], ['oak', 'birch', 'dark_oak', 'cherry'])
darkoak = np.char.startswith(tlog, 'dark_oak'); oak = np.char.startswith(tlog, 'oak'); birch = np.char.startswith(tlog, 'birch')
spruce = np.char.find(tlog, 'spruce') >= 0; mush = tlog == 'mushroom_stem'; nocrown = tleaf == ''
twet = dwet[tz, tx] <= 6
# W 정의: (A, B, 식생 방식, 바닥 3분류 함수, 식생 3분류, 목표)
def fc(*parts):
    """parts: 분류 키 묶음 3개 → 1/2/3, 기타 0"""
    out = np.zeros(g.shape, np.uint8)
    for i, ks in enumerate(parts):
        m = np.zeros(g.shape, bool)
        for k in ks: m |= F[k]
        out[m & (out == 0)] = i+1
    return out
W = {
 1: dict(A=2, B=1, 이름='화산–엘프', 요소=('엘프', '창백한 나무', '화산 고목'), 바닥요소=('잔디', '창백한 재·흙', '화산 지반'),
         veg=lambda: np.where(darkoak | mush | oak, 1, np.where(birch, 2, np.where(spruce | nocrown, 3, 0))),
         floor=lambda: fc(['grass', 'litter'], ['coarse', 'gravel', 'clay'], ['rock', 'volc', 'snow']),
         tv=[(70, 25, 5), (45, 35, 20), (15, 35, 50)], tf=[(75, 15, 10), (50, 20, 30), (20, 25, 55)]),
 2: dict(A=3, B=4, 이름='황혼–툰드라', 요소=('단풍', '서리 침엽수', '툰드라 암반 수목'), 바닥요소=('낙엽·잔디', '서리 토양', '돌·눈'),
         veg=lambda: np.where(broad, 1, np.where(spruce & ~tsnow, 2, np.where(spruce & tsnow, 3, 0))),
         floor=lambda: fc(['grass', 'litter'], ['coarse', 'gravel', 'clay'], ['rock', 'snow', 'volc']),
         tv=[(60, 35, 5), (30, 45, 25), (5, 45, 50)], tf=[(60, 30, 10), (30, 30, 40), (10, 25, 65)]),
 3: dict(A=4, B=5, 이름='툰드라–바람', 요소=('설원 수목', '고산(침엽) 수목', '바람 초지 수목'), 바닥요소=('눈', '암반', '잔디·흙'),
         veg=lambda: np.where(spruce & tsnow, 1, np.where(spruce & ~tsnow, 2, np.where(broad, 3, 0))),
         floor=lambda: fc(['snow'], ['rock', 'gravel', 'volc'], ['grass', 'coarse', 'litter']),
         tv=[(60, 35, 5), (30, 35, 35), (5, 30, 65)], tf=[(55, 40, 5), (25, 45, 30), (5, 40, 55)]),
 4: dict(A=6, B=2, 이름='로비–엘프', 요소=('로비 참나무', '산록(자작·가문비)', '엘프 가장자리(짙은참나무)'), 바닥요소=('잔디', '흙·자갈', '암반'),
         veg=lambda: np.where(darkoak | mush, 3, np.where(oak, 1, np.where(birch | spruce, 2, 0))),
         floor=lambda: fc(['grass', 'litter'], ['coarse', 'gravel', 'clay', 'sand'], ['rock', 'volc']),
         tv=[(50, 40, 10), (20, 35, 45), (5, 20, 75)], tf=[(55, 25, 20), (30, 30, 40), (20, 25, 55)]),
 6: dict(A=6, B=7, 이름='로비–사막', 요소=('푸른 풀', '마른 풀·관목', '사막(선인장·맨모래)'), 바닥요소=('잔디·흙', '테라코타', '모래·자갈'), cover=True,
         floor=lambda: fc(['grass', 'coarse', 'litter'], ['terra'], ['sand', 'gravel']),
         tv=[(70, 25, 5), (40, 35, 25), (10, 30, 60)], tf=[(75, 15, 10), (45, 30, 25), (15, 35, 50)]),
 7: dict(A=2, B=12, 이름='엘프–늪', 요소=('엘프 수목', '습윤 산록 수목', '늪 수목(물가 6칸)'), 바닥요소=('숲 잔디', '습윤 토양', '진흙·물'), water=True,
         veg=lambda: np.where(darkoak | mush, 1, np.where(twet & (oak | birch), 3, np.where(oak | birch | spruce, 2, 0))),
         floor=None,
         tv=[(50, 40, 10), (20, 35, 45), (5, 25, 70)], tf=[(50, 40, 10), (20, 35, 45), (5, 25, 70)]),
 8: dict(A=5, B=7, 이름='바람–사막', 요소=('푸른 풀', '마른 풀·관목', '사막(선인장·맨모래)'), 바닥요소=('잔디·흙', '침식 암반', '테라코타·모래'), cover=True,
         floor=lambda: fc(['grass', 'coarse', 'litter'], ['rock', 'gravel', 'volc'], ['terra', 'sand']),
         tv=[(60, 35, 5), (30, 45, 25), (5, 40, 55)], tf=[(60, 35, 5), (30, 40, 30), (5, 35, 60)]),
}
pfield = np.full(g.shape, np.nan, np.float32)
for w, c in W.items():
    m = wz == w
    zz, xx = np.nonzero(m)
    da = DIST[c['A']][zz//2, xx//2]; db = DIST[c['B']][zz//2, xx//2]
    pfield[zz, xx] = da/np.maximum(da+db, 1e-3)
# W5 노드: 로비 / 바람 / 툰드라 — p = d로비/(d로비+d바람)
m5 = wz == 5; zz, xx = np.nonzero(m5)
da = DIST[6][zz//2, xx//2]; db = DIST[5][zz//2, xx//2]; pfield[zz, xx] = da/np.maximum(da+db, 1e-3)
# W9: 본토 해안 육지 쪽만(바다 거리), W10: 늪 → 바다
for w, A in ((9, None), (10, 12)):
    m = (wz == w); zz, xx = np.nonzero(m)
    da = DIST[A][zz//2, xx//2] if A else np.minimum.reduce([DIST[r][zz//2, xx//2] for r in (1, 2, 3, 4, 5, 6, 7, 12)])
    db = dsea[zz, xx]; pfield[zz, xx] = da/np.maximum(da+db, 1e-3)
# W11: 가장 가까운 두 지역
m11 = wz == 11; zz, xx = np.nonzero(m11)
keys = [r for r in RN]
D = np.stack([DIST[r][zz//2, xx//2] for r in keys])
o = np.argsort(D, 0)[:2]
r1 = np.array(keys)[o[0]]; r2 = np.array(keys)[o[1]]
a = np.minimum(r1, r2); b = np.maximum(r1, r2)
dA = np.take_along_axis(D, np.where(r1 == a, o[0], o[1])[None], 0)[0]; dB = np.take_along_axis(D, np.where(r1 == a, o[1], o[0])[None], 0)[0]
pfield[zz, xx] = dA/np.maximum(dA+dB, 1e-3)
pair = np.zeros(g.shape, np.int16); pair[zz, xx] = a*100+b
zone = np.zeros(g.shape, np.uint8)
ok = ~np.isnan(pfield)
zone[ok & (pfield < 0.3)] = 1; zone[ok & (pfield >= 0.3) & (pfield <= 0.7)] = 2; zone[ok & (pfield > 0.7)] = 3
# ---------- 비율 ----------
def floor_den(w):
    base = land.copy() if not W.get(w, {}).get('water') else (land | (water & ~sea))
    return base & ~EXC
def w7floor():
    out = np.zeros(g.shape, np.uint8)
    wetc = (water & ~sea) | F['mud']
    out[wetc] = 3
    soil = (F['grass'] | F['coarse'] | F['clay'] | F['litter']) & ~wetc
    out[soil & (dwet <= 8)] = 2
    out[F['coarse'] | F['clay']] = np.where(out[F['coarse'] | F['clay']] == 3, 3, 2)
    out[soil & (dwet > 8) & (out == 0)] = 1
    return out
covcls = np.zeros(g.shape, np.uint8)
covcls[green[cov]] = 1; covcls[dry[cov]] = 2; covcls[cact[cov]] = 3
covcls[(covcls == 0) & (F['sand'] | F['terra']) & (cov == 0)] = 3   # 맨 모래·테라코타(식물 없음) = 사막 공간
R = {}; FCLS = np.zeros(g.shape, np.uint8); VCOV = covcls
treecls = {}
for w, c in W.items():
    m = wz == w
    fcls = w7floor() if w == 7 else c['floor']()
    den = floor_den(w) & m
    FCLS[m] = fcls[m]
    zr = {}
    tv = np.zeros(len(tx), np.int8)
    if not c.get('cover'):
        tv = c['veg'](); treecls[w] = tv
    for zi, zn in ((1, '예고대'), (2, '혼합대'), (3, '진입대')):
        mz = den & (zone == zi)
        fc_ = np.bincount(fcls[mz], minlength=4)
        ftot = int(mz.sum()); fcls_tot = int(fc_[1:].sum())
        frac_f = [round(fc_[i]/max(fcls_tot, 1)*100, 1) for i in (1, 2, 3)]
        if c.get('cover'):
            mm = m & (zone == zi) & (covcls > 0)
            vc_ = np.bincount(covcls[mm], minlength=4); vt = int(vc_[1:].sum())
        else:
            sel = (zone[tz, tx] == zi) & m[tz, tx]
            vc_ = np.bincount(tv[sel], minlength=4); vt = int(vc_[1:].sum())
        frac_v = [round(vc_[i]/max(vt, 1)*100, 1) for i in (1, 2, 3)]
        tvz = c['tv'][zi-1]; tfz = c['tf'][zi-1]
        zr[zn] = dict(바닥=frac_f, 바닥목표=list(tfz), 바닥분모=fcls_tot, 바닥미분류=round((ftot-fcls_tot)/max(ftot, 1)*100, 1),
                      식생=frac_v, 식생목표=list(tvz), 식생분모=vt,
                      바닥차=[round(frac_f[i]-tfz[i], 1) for i in range(3)], 식생차=[round(frac_v[i]-tvz[i], 1) for i in range(3)],
                      면적=int((m & (zone == zi)).sum()))
    R[w] = dict(이름=c['이름'], A=RN[c['A']], B=RN[c['B']], 식생요소=c['요소'], 바닥요소=c['바닥요소'], 식생방식='지표식물 열' if c.get('cover') else '나무 그루', 구간=zr)
# W5 노드: 바닥 3분류(잔디 / 자갈 하안 / 암반) 노드 중심(혼합대)
c5 = fc(['grass', 'coarse', 'litter'], ['gravel', 'sand', 'clay'], ['rock', 'volc', 'snow'])
FCLS[m5] = c5[m5]
r5 = {}
for zi, zn in ((1, '로비측'), (2, '노드 중심'), (3, '바람측')):
    mz = m5 & (zone == zi) & land & ~EXC
    fc_ = np.bincount(c5[mz], minlength=4); t_ = int(fc_[1:].sum())
    wetband = (m5 & (zone == zi) & land & (dwet <= 24)).sum()/max(1, (m5 & (zone == zi) & land).sum())
    r5[zn] = dict(바닥=[round(fc_[i]/max(t_, 1)*100, 1) for i in (1, 2, 3)], 바닥목표=[35, 30, 35] if zi == 2 else None, 강24칸안비율=round(float(wetband)*100, 1), 면적=int((m5 & (zone == zi)).sum()))
R[5] = dict(이름='로비·바람·툰드라 교차(노드)', 구간=r5)
# W9·W10 육지 쪽(참고, 설계 대상 아님)
for w in (9, 10):
    m = wz == w
    c_ = fc(['grass', 'coarse', 'litter'], ['sand', 'gravel', 'clay'], ['rock', 'volc', 'mud'])
    FCLS[m] = c_[m]
    rr = {}
    for zi, zn in ((1, '예고대'), (2, '혼합대'), (3, '진입대')):
        mz = m & (zone == zi) & land & ~EXC
        fc_ = np.bincount(c_[mz], minlength=4); t_ = int(fc_[1:].sum())
        rr[zn] = dict(육지바닥=[round(fc_[i]/max(t_, 1)*100, 1) for i in (1, 2, 3)], 육지열=int(mz.sum()), 물열=int((m & (zone == zi) & water).sum()))
    R[w] = dict(이름={9: '본토–네 섬', 10: '늪 남쪽 해안'}[w], 메모='물·해안·해저는 03-3 범위. 육지 바닥만 참고로 잼', 구간=rr)
# W11: 짝별 서명 비율
def sig_tree(r):
    return {1: spruce & ~tsnow | nocrown, 2: darkoak | mush, 3: broad & TWI, 4: spruce & tsnow, 5: oak & ~TWI, 6: oak & ~TWI, 7: np.zeros(len(tx), bool), 12: (oak | birch) & twet}.get(r, np.zeros(len(tx), bool))
def sig_floor(r):
    return {1: F['volc'] | F['rock'] | F['coarse'], 2: F['grass'], 3: F['grass'] | F['litter'], 4: F['snow'] | F['rock'], 5: F['grass'] | F['rock'], 6: F['grass'],
            7: F['sand'] | F['terra'], 12: F['mud'] | ((water & ~sea))}.get(r, np.zeros(g.shape, bool))
pr = {}
up_, cnt = np.unique(pair[m11], return_counts=True)
for pc, n in sorted(zip(up_, cnt), key=lambda t: -t[1]):
    if n < 60000: continue
    a_, b_ = pc//100, pc % 100
    m = (pair == pc)
    sa, sb = sig_floor(a_), sig_floor(b_)
    fa = sa & ~sb; fb = sb & ~sa
    ta, tb = sig_tree(a_), sig_tree(b_)
    zr = {}
    for zi, zn in ((1, '예고대'), (2, '혼합대'), (3, '진입대')):
        mz = m & (zone == zi) & land & ~EXC
        A_, B_ = int((mz & fa).sum()), int((mz & fb).sum())
        sel = mz[tz, tx]
        TA, TB = int((sel & ta & ~tb).sum()), int((sel & tb & ~ta).sum())
        zr[zn] = dict(바닥A비율=round(A_/max(A_+B_, 1)*100, 1), 바닥서명열=A_+B_, 바닥중립=round(1-(A_+B_)/max(int(mz.sum()), 1), 3)*100,
                      식생A비율=round(TA/max(TA+TB, 1)*100, 1), 식생서명그루=TA+TB, 목표A={1: 80, 2: 50, 3: 20}[zi])
    pr[f'{RN.get(a_, a_)}–{RN.get(b_, b_)}'] = dict(면적=int(n), 구간=zr)
R[11] = dict(이름='나머지 연결지대(짝별)', 짝=pr)
np.savez_compressed(ED/'03-2A_측정.npz', p=np.nan_to_num(pfield, nan=-1).astype(np.float16), zone=zone, fcls=FCLS, vcov=VCOV, pair=pair, own=own.astype(np.uint8))
np.savez_compressed(ED/'03-2A_나무분류.npz', **{f'w{w}': v for w, v in treecls.items()})
(QA/'03-2A_측정.json').write_text(json.dumps(R, ensure_ascii=False, indent=1, default=int), encoding='utf8')
for w in sorted(R):
    print('==', w, R[w]['이름'])
    if 'A' in R[w]: print('  A', R[w]['A'], 'B', R[w]['B'], R[w]['식생방식'])
    if w == 11:
        for k, v in R[w]['짝'].items(): print('  ', k, v['면적'], {z: (vv['바닥A비율'], vv['식생A비율'], vv['식생서명그루']) for z, vv in v['구간'].items()})
        continue
    for z, v in R[w]['구간'].items(): print('  ', z, v)
