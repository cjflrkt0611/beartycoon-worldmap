"""03-2B1 보정 검수(읽기만): 저장 월드 재판독(Editing/03-2B1보정_저장후판독.npz)과 적용 전 판독(Editing/03-2A_판독.npz = 원본 W07 03-1 반영본)을 비교한다.
항목: 리전 바이트(바뀐 리전 = 설계 리전, 나머지 원본 해시와 같음), 구간별 비율(목표·결과·차이), 인접 64×64 급변 15%p, 전환선 겹침,
직선 흔적(리전선·W 마스크 외곽·03-1 핵심층 테두리), 지름 8 미만 재질 반점, 보존(지역 본체·03-1 핵심층·9차 지형), 유체·바다, 흙길·구조물,
나무(그루 수·수종 비율·줄기 없는 수관·수관 없는 줄기), 바이옴, 관문 1·2 지형.
보정 추가: 수관을 걷어 낸 지면 재질 직선(정확 16칸·±1칸 32칸, 도메인 테두리·도메인 사이 포함), 북쪽 해안(Z<330) 바닥, 창백한 정원 범위·섬, 관문 벽 흙, 4×4 격자.
출력: QA/03-2B1보정_검수.json, Editing/03-2B1보정_검수.npz, Editing/03-2B1보정_나무_저장후.npz
실행: python -I Source/03-2B1보정_검수.py"""
import sys, json, hashlib, time
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import numpy as np
from scipy import ndimage as ndi
from b21_접경 import *
ED = WS/'Editing'; QA = WS/'QA'; ROOT = WS.parent
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
A = np.load(ED/'03-2A_판독.npz'); B = np.load(ED/'03-2B1보정_저장후판독.npz')
nA = json.loads((ED/'03-2A_블록이름.json').read_text(encoding='utf8')); nB = json.loads((ED/'03-2B1보정_저장후_블록이름.json').read_text(encoding='utf8'))
bA = json.loads((ED/'03-2A_바이옴이름.json').read_text(encoding='utf8')); bB = json.loads((ED/'03-2B1보정_저장후_바이옴이름.json').read_text(encoding='utf8'))
# B 번호를 A 이름 체계로(새 이름은 뒤에 붙임)
names = list(nA)
def remap(arr, src, dst):
    lut = np.array([dst.index(n) if n in dst else (dst.append(n) or len(dst)-1) for n in src], np.int32)
    return lut[arr]
gA, gB = A['g'].astype(np.int32), B['g'].astype(np.int32)
gidA, covA, tidA = A['gid'].astype(np.int32), A['cov'].astype(np.int32), A['tid'].astype(np.int32)
gidB, covB, tidB = remap(B['gid'], nB, names), remap(B['cov'], nB, names), remap(B['tid'], nB, names)
bnames = list(bA); bioA = A['bio'].astype(np.int32); bioB = remap(B['bio'], bB, bnames)
topA, topB = A['top'].astype(np.int32), B['top'].astype(np.int32)
flA, flB = A['fl'], B['fl']; flvA, flvB = A['flv'], B['flv']
M = np.load(ED/'03-2A_측정.npz'); p = M['p'].astype(np.float32); own = M['own']; pair = M['pair']
Dg = np.load(ED/'03-2A_진단.npz'); core = Dg['core31']; chg9 = Dg['chg9']
wz = np.load(ROOT/'통합월드_W07/Editing/01_W구역_W05.npz')['mask']; sea = np.load(ED/'03-2A_바다.npy')
Z = np.load(ED/'03-2B1보정_설계.npz'); Jd = json.loads((ED/'03-2B1보정_설계.json').read_text(encoding='utf8'))
H, W = gA.shape
DOM = domains(wz, pair); ANY = DOM['TT'] | DOM['TW'] | DOM['VT']
AM = allow_mask()
water = flA > gA; land = ~water
R = {}
# ---------------- 리전 바이트 ----------------
REF = {}
for l in (QA/'리전해시_원본W07.txt').read_text(encoding='utf8').splitlines():
    q = l.split('\t')
    if q[0].startswith('region/'): REF[q[0][7:]] = q[2]
diffreg = sorted(p_.name for p_ in REGION.glob('*.mca') if hashlib.sha256(p_.read_bytes()).hexdigest() != REF.get(p_.name))
R['리전'] = dict(원본과다른리전=diffreg, 개수=len(diffreg), 설계리전과같음=set(diffreg) == set(Jd['리전']), 허용밖=[r for r in diffreg if r[:-4] not in ALLOW],
                백업이원본과같음=all(hashlib.sha256((WS/'백업/03-2'/r).read_bytes()).hexdigest() == REF[r] for r in Jd['리전']))
log('리전', R['리전']['개수'], R['리전']['설계리전과같음'])
# ---------------- 바뀐 열 ----------------
dG = gA != gB; dGid = gidA != gidB; dCov = covA != covB; dTop = (topA != topB) | (tidA != tidB); dBio = bioA != bioB
chg_any = dG | dGid | dCov | dTop | dBio
chg_floor = dG | dGid | dCov
R['바뀐열'] = dict(지반높이=int(dG.sum()), 맨위블록=int(dGid.sum()), 덮개=int(dCov.sum()), 최상단_나무수관=int(dTop.sum()), 바이옴=int(dBio.sum()), 어느것이든=int(chg_any.sum()),
                 허용리전밖=int((chg_any & ~AM).sum()))
# ---------------- 보존 ----------------
pathA = gidA == names.index('dirt_path')
EXCN = np.array([any(k in n for k in ('planks', 'slab', 'stairs', 'bricks', 'wall', 'glass', 'concrete', 'polished', 'chiseled', 'cut_', 'smooth_stone', 'hay',
                                      'crafting', 'bone_block', 'fence')) for n in names])
exA = EXCN[gidA]
R['보존'] = {
    '지역본체_바뀐열(어느것이든)': int((chg_any & (own > 0)).sum()),
    '03-1핵심층·탐험요소(3칸확장)_바뀐열': int((chg_any & core).sum()),
    '03-1_9차열_지형변경': int((dG & chg9).sum()), '03-1_9차열_바닥재질변경': int(((dGid | dCov) & chg9).sum()),
    '흙길_변경열': int((pathA & (dG | dGid)).sum()), '구조물블록_변경열': int((exA & (dG | dGid)).sum()),
    '유체_변경열': int(((flA != flB) | (flvA != flvB)).sum()), '바다열_변경': int((chg_any & sea).sum()), '물아래_지반변경': int((water & (dG | dGid)).sum()),
    '도메인밖_바닥변경열': int((chg_floor & ~ANY & ~ndi.binary_dilation(Z['gm'], iterations=1)).sum()),
}
# 도메인 밖 바뀐 열의 종류(나무 수관이 경계 너머로 걸친 것 등)
R['보존']['도메인밖_수관·바이옴만'] = int((chg_any & ~ANY & ~chg_floor).sum())
log('보존', R['보존'])
# ---------------- 비율 ----------------
phA, gravA = phys_map(gidA, covA, names); phB, gravB = phys_map(gidB, covB, names)
RAT = {}
for t in TYPES:
    dom = DOM[t] & land
    c0 = meas_cls(t, phA, gravA); c1 = meas_cls(t, phB, gravB)
    a = zone_table(t, c0, dom, p, land); b = zone_table(t, c1, dom, p, land)
    RAT[t] = {zn: dict(목표=b[zn]['목표'], 전=a[zn]['값'], 후=b[zn]['값'], 차=b[zn]['차'], 분모=b[zn]['분모']) for zn in b}
R['바닥비율'] = RAT
# ---------------- 64×64 급변 ----------------
def jumps(cls, dom, k3=True):
    Bk = 64; Hn = 6000//Bk
    m = dom & (cls > 0)
    den = m[:Hn*Bk, :Hn*Bk].reshape(Hn, Bk, Hn, Bk).sum((1, 3)); ok = den >= 400
    cnt = 0; tot = 0; worst = []
    ks = (1, 2, 3) if k3 else (1,)
    for k in ks:
        num = (m & (cls == k))[:Hn*Bk, :Hn*Bk].reshape(Hn, Bk, Hn, Bk).sum((1, 3)); fr = num/np.maximum(den, 1)*100
        for ax in (0, 1):
            if ax == 0: a1, a2, o = fr[:-1], fr[1:], ok[:-1] & ok[1:]
            else: a1, a2, o = fr[:, :-1], fr[:, 1:], ok[:, :-1] & ok[:, 1:]
            dif = np.abs(a1-a2)*o; tot += int(o.sum()); bad = dif > 15; cnt += int(bad.sum())
            for z_, x_ in zip(*np.nonzero(bad)): worst.append((round(float(dif[z_, x_]), 1), int(x_*Bk+32), int(z_*Bk+32), k))
    worst.sort(reverse=True)
    return dict(비교쌍=tot//len(ks), 초과=cnt, 비율=round(cnt/max(tot, 1)*100, 1), 최악=worst[:4])
JM = {}
for t in TYPES:
    dom = DOM[t] & land
    JM[t] = dict(전=jumps(meas_cls(t, phA, gravA), dom, t != 'VT'), 후=jumps(meas_cls(t, phB, gravB), dom, t != 'VT'))
    # 이번에 바뀐 열이 든 표본 쌍만
R['급변_64표본'] = JM
log('급변', {t: (v['전']['비율'], v['후']['비율']) for t, v in JM.items()})
# ---------------- 반점(지름 8 미만) ----------------
chgcol = chg_floor & ANY
SP = {}
for k, nm in ((1, '잔디'), (2, '서리토양·자갈'), (3, '암반'), (4, '눈')):
    out = {}
    for tag, ph_ in (('전', phA), ('후', phB)):
        lab, n = ndi.label((ph_ == k) & ANY, structure=np.ones((3, 3)))
        sz = np.bincount(lab.ravel())
        out[tag+'_50미만덩어리'] = int((sz[1:] < 50).sum())
        if tag == '후':
            hc = np.bincount(lab.ravel(), weights=(chgcol & (phA != phB)).ravel()) > 0
            out['후_바뀐칸이든_50미만'] = int(((sz < 50) & hc)[1:].sum())
            op = ndi.binary_opening((ph_ == k) & ANY, structure=np.ones((7, 7)) * (np.add.outer(np.arange(-3, 4)**2, np.arange(-3, 4)**2) <= 9))
            out['후_바뀐칸중_폭8미만띠'] = int(((ph_ == k) & ANY & ~op & chgcol & (phA != phB)).sum())
    SP[nm] = out
R['반점'] = SP
log('반점', SP)
# ---------------- 직선 흔적 ----------------
def straight_runs(c, m, L=24):
    c = np.where(m, c, 0).astype(np.int16)
    ex = (c[:, :-1] != c[:, 1:]) & (c[:, :-1] > 0) & (c[:, 1:] > 0); ez = (c[:-1, :] != c[1:, :]) & (c[:-1, :] > 0) & (c[1:, :] > 0)
    st = ndi.label(ex, structure=np.array([[0, 1, 0], [0, 1, 0], [0, 1, 0]]))[0]; l1 = np.bincount(st.ravel()); k1 = np.nonzero(l1 >= L)[0]; k1 = k1[k1 > 0]
    sh = ndi.label(ez, structure=np.array([[0, 0, 0], [1, 1, 1], [0, 0, 0]]))[0]; l2 = np.bincount(sh.ravel()); k2 = np.nonzero(l2 >= L)[0]; k2 = k2[k2 > 0]
    sv = np.isin(st, k1); shh = np.isin(sh, k2)
    mv = np.zeros(c.shape, bool); mv[:, :-1] |= sv; mv[:-1, :] |= shh
    return len(k1)+len(k2), mv
RB = np.zeros((H, W), bool); RB[:, 511::512] = True; RB[:, 512::512] = True; RB[511::512, :] = True; RB[512::512, :] = True
wedge = np.zeros((H, W), bool)
for wv in (2, 3):
    mm = wz == wv; wedge |= mm ^ ndi.binary_erosion(mm)
for code in (103, 304, 405):
    mm = (wz == 11) & (pair == code); wedge |= mm ^ ndi.binary_erosion(mm)
wedge = ndi.binary_dilation(wedge, iterations=1)
cedge = ndi.binary_dilation(core ^ ndi.binary_erosion(core), iterations=2)
STR = {}
for t in TYPES:
    dom = DOM[t] & land
    nA_, mvA = straight_runs(meas_cls(t, phA, gravA), dom); nB_, mvB = straight_runs(meas_cls(t, phB, gravB), dom)
    newl = mvB & ~mvA
    STR[t] = dict(직선경계24이상_전=nA_, 후=nB_, 새로생긴직선칸=int(newl.sum()), 그중_리전선위=int((newl & RB).sum()), 그중_W마스크외곽위=int((newl & wedge).sum()),
                  그중_핵심층테두리위=int((newl & cedge).sum()))
# W 마스크 외곽 64블록 완충 확인: 외곽선을 사이에 둔 이웃 칸의 분류가 다른 비율(후) vs 외곽선 안쪽 32칸 평행선(대조)
ed = ndi.distance_transform_edt(~(wz == 0) & True) if False else None
for t in TYPES:
    c = meas_cls(t, phB, gravB); m = DOM[t] & land
    din = ndi.distance_transform_edt(m)
    def cross_rate(band):
        e = band & m
        zz, xx = np.nonzero(e)
        ok = (zz > 0) & (zz < H-1) & (xx > 0) & (xx < W-1)
        zz, xx = zz[ok], xx[ok]
        d1 = (c[zz, xx] != c[zz, xx+1]) & (c[zz, xx+1] > 0); d2 = (c[zz, xx] != c[zz+1, xx]) & (c[zz+1, xx] > 0)
        return round(float((d1 | d2).mean())*100, 2) if len(zz) else None
    STR[t]['외곽선1칸_분류다름%'] = cross_rate((din >= 0.5) & (din < 1.5) & ~ndi.binary_dilation(own > 0, iterations=2))
    STR[t]['안쪽32칸_대조%'] = cross_rate((din >= 31.5) & (din < 32.5))
# 바이옴 직선(64 이상)
def bio_runs(b, m):
    b = np.where(m, b, -1)
    ex = (b[:, :-1] != b[:, 1:]) & (b[:, :-1] >= 0) & (b[:, 1:] >= 0); ez = (b[:-1, :] != b[1:, :]) & (b[:-1, :] >= 0) & (b[1:, :] >= 0)
    l1 = np.bincount(ndi.label(ex, structure=np.array([[0, 1, 0], [0, 1, 0], [0, 1, 0]]))[0].ravel())[1:]
    l2 = np.bincount(ndi.label(ez, structure=np.array([[0, 0, 0], [1, 1, 1], [0, 0, 0]]))[0].ravel())[1:]
    return int((l1 >= 64).sum()+(l2 >= 64).sum()), int(max(l1.max() if len(l1) else 0, l2.max() if len(l2) else 0))
for t in TYPES:
    STR[t]['바이옴직선64이상_전·최장'] = bio_runs(bioA, DOM[t]); STR[t]['바이옴직선64이상_후·최장'] = bio_runs(bioB, DOM[t])
R['직선흔적'] = STR
log('직선', STR)
# ---------------- 나무 ----------------
def trees(gid, cov, tid, top, g, bio, nms):
    islog = np.array([('_log' in n or '_wood' in n or n == 'mushroom_stem') for n in nms])
    isleaf = np.array([('leaves' in n) for n in nms])
    lab, n = ndi.label(islog[cov], structure=np.ones((3, 3)))
    sl = ndi.find_objects(lab)
    xs = np.zeros(n, np.int32); zs = xs.copy(); lg = xs.copy(); crown = np.zeros(n, bool)
    lm = isleaf[tid]
    for k, s in enumerate(sl):
        m = lab[s] == k+1; zz, xx = np.nonzero(m); zz = zz+s[0].start; xx = xx+s[1].start
        zs[k] = int(zz.mean()); xs[k] = int(xx.mean())
        v, c = np.unique(cov[zz, xx], return_counts=True); lg[k] = v[np.argmax(c)]
        z0, z1 = max(0, zz.min()-4), min(H, zz.max()+5); x0, x1 = max(0, xx.min()-4), min(W, xx.max()+5)
        crown[k] = lm[z0:z1, x0:x1].any()
    return xs, zs, lg, crown
TA = np.load(ED/'03-2A_나무.npz'); txA, tzA, lgA, crA = TA['x'], TA['z'], TA['log'], TA['leaf'] >= 0
txB, tzB, lgB, crB = trees(gidB, covB, tidB, topB, gB, bioB, names)
np.savez_compressed(ED/'03-2B1보정_나무_저장후.npz', x=txB, z=tzB, log=lgB, crown=crB)
kA = tree_kind([names[i] for i in lgA]); kB = tree_kind([names[i] for i in lgB])
snowc = names.index('snow') if 'snow' in names else -1
TR = {}
for t in TYPES:
    out = {}
    for zi, zn in ((1, '예고대'), (2, '혼합대'), (3, '진입대')):
        r_ = {}
        for tag, tx, tz, kk, cr in (('전', txA, tzA, kA, crA), ('후', txB, tzB, kB, crB)):
            s = DOM[t][tz, tx] & (zone_of(p[tz, tx]) == zi) & (kk > 0) & cr
            want = 1 if t != 'VT' else 2
            r_[tag+'_그루'] = int(s.sum()); r_[tag+'%'] = round(float((kk[s] == want).mean()*100) if s.any() else 0, 1)
        r_['목표%'] = TREE_T[t][zi-1]; r_['차'] = round(r_['후%']-r_['목표%'], 1)
        out[zn] = r_
    TR[t] = out
# 줄기 없는 수관(2D 근사): 최상단이 잎인 칸 중 반경 7 안에 줄기 밑동이 없는 칸 — 바뀐 열 둘레에서 전후 비교
def orphan_leaf(cov, tid, nms):
    islog = np.array([('_log' in n or '_wood' in n or n == 'mushroom_stem') for n in nms]); isleaf = np.array([('leaves' in n) for n in nms])
    trunk = ndi.binary_dilation(islog[cov], iterations=7)
    return isleaf[tid] & ~trunk
zoneT = ndi.binary_dilation(dTop, iterations=8)
oA = orphan_leaf(covA, tidA, names) & zoneT; oB = orphan_leaf(covB, tidB, names) & zoneT
# 수관 없는 줄기: 밑동 덩어리 중 반경 4 안 최상단 잎이 없는 것(새로 생긴 것)
nocrA = int((~crA & zoneT[tzA, txA]).sum()); nocrB = int((~crB & zoneT[tzB, txB]).sum())
APP = json.loads((QA/'03-2B1보정_적용_기록.json').read_text(encoding='utf8'))
rs = APP['리전']
TR['그루수_도메인'] = dict(전=int((ANY[tzA, txA] & crA).sum()), 후=int((ANY[tzB, txB] & crB).sum()))
TR['교체'] = dict(설계=len(Jd['교체']), 지움=sum(v.get('나무_지움', 0) for v in rs.values()), 심음=sum(v.get('나무_심음', 0) for v in rs.values()),
                자리없어되돌림=sum(v.get('나무_자리없어되돌림', 0) for v in rs.values()),
                주의='리전 경계에 걸친 나무는 양쪽 리전에서 한 번씩 세므로 합이 그루 수보다 크다')
TR['줄기없는수관_2D근사칸'] = dict(전=int(oA.sum()), 후=int(oB.sum()))
TR['수관없는줄기_밑동'] = dict(전=nocrA, 후=nocrB)
TR['교체상자_3D'] = dict(수관없는잎_전=sum(v['수관없는잎_전후'][0] for v in rs.values()), 수관없는잎_후=sum(v['수관없는잎_전후'][1] for v in rs.values()),
                       잎없는줄기_전=sum(v['잎없는줄기_전후'][0] for v in rs.values()), 잎없는줄기_후=sum(v['잎없는줄기_전후'][1] for v in rs.values()))
R['나무'] = TR
log('나무', TR['그루수_도메인'], TR['줄기없는수관_2D근사칸'], TR['수관없는줄기_밑동'], TR['교체상자_3D'])
# ---------------- 전환선(7.4 순서·겹침) ----------------
bn = np.array(bnames, dtype=object)
BIOS = {'TT': (TW_BIO, SNOWY), 'TW': (SNOWY, ['forest']), 'VT': (['pale_garden'], TW_BIO)}
ORD = {}
for t in TYPES:
    m = DOM[t] & land
    sub = (slice(None, None, 4), slice(None, None, 4)); mm = m[sub]
    c = meas_cls(t, phB, gravB)
    fidx = np.where(c == 1, 0.0, np.where(c == 2, 0.5 if t != 'VT' else 1.0, np.where(c == 3, 1.0, np.nan))) if t != 'VT' else np.where(c == 1, 0.0, np.where(c == 2, 1.0, np.nan))
    bz = bn[bioB]; Ab, Bb = BIOS[t]
    bidx = np.where(np.isin(bz, Bb), 1.0, np.where(np.isin(bz, Ab), 0.0, 0.5))
    vfull = np.full((H, W), np.nan, np.float32)
    s = DOM[t][tzB, txB] & crB & (kB > 0)
    if t == 'TT': vv = np.where(kB[s] == 1, 0.0, 1.0)
    elif t == 'TW': vv = np.where(kB[s] == 2, 0.0, 1.0)
    else: vv = np.where(kB[s] == 2, 0.0, 1.0)
    vfull[tzB[s], txB[s]] = vv
    def field(a):
        a = np.where(mm, a[sub], np.nan); wgt = (~np.isnan(a)).astype(float); a0 = np.nan_to_num(a)
        num = ndi.gaussian_filter(a0, 6); den = ndi.gaussian_filter(wgt, 6)
        return np.where(den > 0.05, num/np.maximum(den, 1e-6), np.nan)
    def contour(f):
        a = f >= 0.5; v = ~np.isnan(f); e = np.zeros_like(a)
        e[:-1] |= (a[:-1] != a[1:]) & v[:-1] & v[1:]; e[:, :-1] |= (a[:, :-1] != a[:, 1:]) & v[:, :-1] & v[:, 1:]
        return e & mm
    ff = np.full((H, W), np.nan, np.float32); ff[m] = fidx[m]; bf = np.full((H, W), np.nan, np.float32); bf[m] = bidx[m]
    cf, cb, cv = contour(field(ff)), contour(field(bf)), contour(field(vfull))
    def overlap(a, b):
        near = a & ndi.binary_dilation(b, iterations=2); lab, n = ndi.label(near, structure=np.ones((3, 3)))
        if n == 0: return 0
        return int((np.bincount(lab.ravel())[1:]*4).max())
    # 단면(p 0.05칸 평균) 50% 지점
    bins = np.linspace(0, 1, 21)
    def prof(val, pp):
        out = []
        for i in range(20):
            s_ = (pp >= bins[i]) & (pp < bins[i+1]) & ~np.isnan(val)
            out.append(float(np.nanmean(val[s_])) if s_.sum() > 30 else np.nan)
        return out
    def cross(cu, frac):
        cu = np.array(cu); v = ~np.isnan(cu)
        if v.sum() < 4: return None
        vi = np.nonzero(v)[0]; a0 = np.nanmean(cu[vi[:2]]); a1 = np.nanmean(cu[vi[-2:]])
        if abs(a1-a0) < 1e-6: return None
        tt = (cu-a0)/(a1-a0)
        for i in range(20):
            if v[i] and tt[i] >= frac: return round((bins[i]+bins[i+1])/2, 3)
        return None
    pf = p[m]
    pv_ = p[tzB[s], txB[s]]
    prs = {'식생': prof(vv, pv_), '재질': prof(fidx[m], pf), '바이옴': prof(bidx[m], pf)}
    ORD[t] = dict(겹침_최장블록={'식생–재질': overlap(cv, cf), '식생–바이옴': overlap(cv, cb), '재질–바이옴': overlap(cf, cb)},
                  시작15={k: cross(v, 0.15) for k, v in prs.items()}, 중앙50={k: cross(v, 0.5) for k, v in prs.items()})
R['전환선'] = ORD
log('전환선', ORD)
# ---------------- 관문 ----------------
GT = []
for gtd in json.loads((QA/'03-2B1보정_설계수치.json').read_text(encoding='utf8'))['관문']:
    X0, Z0, X1, Z1 = gtd['상자']; s = np.s_[Z0:Z1+1, X0:X1+1]
    a, b = gA[s].astype(float), gB[s].astype(float)
    inner = np.zeros(a.shape, bool); inner[3:-3, 3:-3] = True
    def maxstep(x): return int(max(np.abs(np.diff(x, axis=0))[inner[1:] & inner[:-1]].max(), np.abs(np.diff(x, axis=1))[inner[:, 1:] & inner[:, :-1]].max()))
    def walls(x):
        ex_ = (np.abs(np.diff(x, axis=1)) >= 4); ez_ = (np.abs(np.diff(x, axis=0)) >= 4)
        l1 = np.bincount(ndi.label(ex_, structure=np.array([[0, 1, 0], [0, 1, 0], [0, 1, 0]]))[0].ravel())[1:]
        l2 = np.bincount(ndi.label(ez_, structure=np.array([[0, 0, 0], [1, 1, 1], [0, 0, 0]]))[0].ravel())[1:]
        return [int((l1 >= 16).sum()+(l2 >= 16).sum()), int(l1[l1 >= 16].sum()+l2[l2 >= 16].sum())]
    dd = b-a
    GT.append(dict(번호=gtd['번호'], 이름=gtd['이름'], 바뀐열=int((dd != 0).sum()), 최대올림=int(dd.max()), 최대깎음=int(-dd.min()), 바뀐열최고Y=int(b[dd != 0].max()) if (dd != 0).any() else None,
                   최대이웃단차_전후=[maxstep(a), maxstep(b)], 직선단_줄·칸_전후=[walls(a), walls(b)], 흙길칸변경=int((pathA[s] & ((gA != gB) | dGid)[s]).sum())))
R['관문'] = GT
R['지형변경_관문밖'] = int((dG & ~ndi.binary_dilation(Z['gm'], iterations=0)).sum())
R['바뀐열_최고지면Y'] = int(gB[dG].max()) if dG.any() else None
log('관문', GT)

# ================= 보정 추가 검사 =================
from b21보정_직선 import fill_under, straight_new
EXT = {}
LOGB = np.array([('_log' in n or '_wood' in n) for n in names]); LEAFB = np.array(['leaves' in n for n in names])
def ground_cls(gid_, cov_, tid_, top_, g_):
    ph_, _ = phys_map(gid_, cov_, names)
    trunk_ = LOGB[cov_]
    unk = trunk_ | ((gid_ == names.index('dirt')) & ndi.binary_dilation(trunk_, iterations=1))     # 지면(gid)은 수관 아래 실제 지면, 줄기 칸·밑동 흙만 메움
    return ph_, unk
mchk = ndi.binary_dilation(ANY, iterations=2) & land
phA_, unkA = ground_cls(gidA, covA, tidA, topA, gA); phB_, unkB = ground_cls(gidB, covB, tidB, topB, gB)
cA = fill_under(phA_, unkA); cB = fill_under(phB_, unkB)
n16, l16, m16 = straight_new(cA, cB, mchk, L=16, tol=0); n32, l32, m32 = straight_new(cA, cB, mchk, L=32, tol=1); nref, lref, mref = straight_new(cA, cB, mchk, L=16, tol=1)
EXT['직선_수관걷은지면'] = dict(정확16이상_새로=n16, 흔들1칸32이상_새로=n32, 참고_흔들1칸16이상=nref, 목록=(l16+l32)[:40], 참고목록=lref[:60])
# 0011 저장본 대조(같은 검사)
try:
    B0 = np.load(ED/'03-2B1_저장후판독.npz'); n0 = json.loads((ED/'03-2B1_저장후_블록이름.json').read_text(encoding='utf8'))
    g0_ = B0['g'].astype(np.int32); gid0 = remap(B0['gid'], n0, names); cov0 = remap(B0['cov'], n0, names); tid0 = remap(B0['tid'], n0, names); top0 = B0['top'].astype(np.int32)
    ph0_, unk0 = ground_cls(gid0, cov0, tid0, top0, g0_); c0_ = fill_under(ph0_, unk0)
    EXT['직선_수관걷은지면']['대조_0011저장본'] = dict(정확16=straight_new(cA, c0_, mchk, L=16, tol=0)[0], 흔들1칸32=straight_new(cA, c0_, mchk, L=32, tol=1)[0], 흔들1칸16=straight_new(cA, c0_, mchk, L=16, tol=1)[0])
    # 검토 문제 2 위치(Z≈1233·X≈4032·Z≈1290, Z≈1230–1260 X3940–4000)에서 0011 저장본의 직선이 잡히는지
    _, l0a, m0a = straight_new(cA, c0_, mchk, L=16, tol=1)
    box = np.zeros((H, W), bool); box[1215:1325, 3890:4180] = True
    EXT['직선_수관걷은지면']['검토문제2상자_직선칸'] = dict(대조_0011=int((m0a & box).sum()), 보정=int((mref & box).sum()))
    del B0, g0_, gid0, cov0, tid0, top0, ph0_, unk0, c0_
except FileNotFoundError:
    pass
log('직선(수관 걷음)', {k: v for k, v in EXT['직선_수관걷은지면'].items() if '목록' not in k})
# 북쪽 해안 Z<330 (TT·TW): 나무 자리(교체 나무 줄기·밑동 둘레 2칸) 밖 바닥 변경
NCm = np.zeros((H, W), bool); NCm[:330] = True; NCm &= DOM['TT'] | DOM['TW']
treepos = ndi.binary_dilation(LOGB[covA] | LOGB[covB], iterations=2)
EXT['북쪽해안_Z330미만'] = dict(바닥변경열_나무자리밖=int((chg_floor & NCm & ~treepos).sum()), 바닥변경열_전체=int((chg_floor & NCm).sum()), 맨위블록변경_나무자리밖=int((dGid & NCm & ~treepos).sum()))
# 창백한 정원
bnB = np.array(bnames, dtype=object)
paleA = (bnB[bioA] == 'pale_garden') & DOM['VT']; paleB = (bnB[bioB] == 'pale_garden') & DOM['VT']
lfB = np.array([('leaves' in n) and ('spruce' not in n) for n in names])
canB = lfB[tidB] & (topB > gB+1)
dcan = ndi.distance_transform_edt(~canB)
p4 = paleB[2::4, 2::4]; newp4 = (paleB & ~paleA)[2::4, 2::4]
lab, n = ndi.label(p4); sz = np.bincount(lab.ravel()); allnew = np.bincount(lab.ravel(), weights=(~newp4).ravel()) == 0
EXT['창백한정원'] = dict(전_열=int(paleA.sum()), 후_열=int(paleB.sum()), 새로바뀐열=int((paleB & ~paleA).sum()), 새로바뀐열중_p03이상=int((paleB & ~paleA & (p >= 0.34)).sum()),
                      새로바뀐열중_활엽수관8칸안=int((paleB & ~paleA & (dcan <= 8)).sum()), 새로바뀐열중_활엽잎최상단=int((paleB & ~paleA & canB).sum()),
                      섬28미만_전부새것=int(((sz < 48) & allnew)[1:].sum()))
# 관문 벽: 관문 상자 안 1:1보다 가파른(이웃 단차 2 이상) 칸 맨 위가 흙·잔디·거친 흙·포드졸인 칸(전후)
SOFTN = np.array([n in ('dirt', 'grass_block', 'coarse_dirt', 'podzol', 'rooted_dirt') for n in names])
def dmax_(gg):
    d = np.zeros_like(gg)
    for ax in (0, 1):
        for sh in (1, -1): d = np.maximum(d, gg-np.roll(gg, sh, ax))
    return d
GW = []
for gtd in json.loads((QA/'03-2B1보정_설계수치.json').read_text(encoding='utf8'))['관문']:
    X0, Z0, X1, Z1 = gtd['상자']; s_ = np.s_[Z0:Z1+1, X0:X1+1]
    dA = dmax_(gA[s_]); dB = dmax_(gB[s_])
    GW.append(dict(번호=gtd['번호'], 가파른칸_흙잔디맨위_전=int((SOFTN[gidA[s_]] & (dA >= 2)).sum()), 후=int((SOFTN[gidB[s_]] & (dB >= 2)).sum()),
                   그중_바뀐칸=int((SOFTN[gidB[s_]] & (dB >= 2) & (dGid | dG)[s_]).sum()),
                   후_맨위재질=dict(zip(*np.unique(np.array(names, dtype=object)[gidB[s_][(dGid | dG)[s_]]], return_counts=True))) if ((dGid | dG)[s_]).any() else {}))
EXT['관문벽'] = GW
# 4×4 격자: 새 암반 칸에서 4칸 경계를 넘는 이웃 쌍과 안쪽 이웃 쌍의 '블록 다름' 비율(격자면 경계 쪽이 훨씬 큼, 1에 가까울수록 격자 없음)
def grid_ratio(mask):
    gb = gidB
    a = mask[:, :-1] & mask[:, 1:]; diff = gb[:, :-1] != gb[:, 1:]
    xs = np.arange(W-1)[None, :]; cross = ((xs+1) % 4 == 0)
    r_cross = diff[a & cross].mean() if (a & cross).any() else np.nan; r_in = diff[a & ~cross].mean() if (a & ~cross).any() else np.nan
    return round(float(r_cross), 3), round(float(r_in), 3), round(float(r_cross/max(r_in, 1e-6)), 2)
rockB = phB_ == 3; newrock = rockB & dGid & ANY
EXT['4x4격자_새암반'] = {t: dict(zip(('경계쌍다름', '안쪽쌍다름', '비'), grid_ratio(newrock & DOM[t]))) for t in TYPES}
log('추가', {k: v for k, v in EXT.items() if k != '직선_수관걷은지면'})
R['보정추가'] = EXT
np.savez_compressed(ED/'03-2B1보정_검수.npz', chg_floor=chg_floor, chg_any=chg_any, dbio=dBio, dtop=dTop, str16=m16, str32=m32, strref=mref)
(QA/'03-2B1보정_검수.json').write_text(json.dumps(R, ensure_ascii=False, indent=1, default=int), encoding='utf8')
for t in TYPES:
    print(t, {zn: (v['전'], v['후'], v['목표']) for zn, v in RAT[t].items()})
    print('  나무', {zn: (v['전%'], v['후%'], v['목표%']) for zn, v in TR[t].items()})
log('끝')
