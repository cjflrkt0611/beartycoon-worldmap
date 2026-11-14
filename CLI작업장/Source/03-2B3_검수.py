"""03-2B3 검수(읽기만): 저장 월드 재판독(Editing/03-2B3_저장후판독.npz)을 B3 적용 전 작업장(Editing/03-2B2_저장후판독.npz = B1·B2 결과)과 비교한다.
B2 검수표 항목 전부 + B3 추가(B1·B2 바뀐 열 변경 0, 바람 진입로 둘레 16칸 변경 0, 바람 외벽 12칸 새 나무 0, 단색 외 테라코타 새로 0,
지표 식물 지형 단위·선인장 밀도, 백업/03-2B3 해시 = 적용 전 작업장).
출력: QA/03-2B3_검수.json, Editing/03-2B3_검수.npz, Editing/03-2B3_나무_저장후.npz
실행: python -I Source/03-2B3_검수.py"""
import sys, json, hashlib, time
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import numpy as np
from scipy import ndimage as ndi
from b23_접경 import *
from b21보정_직선 import fill_under, straight_new
ED = WS/'Editing'; QA = WS/'QA'; ROOT = WS.parent
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
A = np.load(ED/'03-2B2_저장후판독.npz'); B = np.load(ED/'03-2B3_저장후판독.npz')
nA = json.loads((ED/'03-2B2_저장후_블록이름.json').read_text(encoding='utf8')); nB = json.loads((ED/'03-2B3_저장후_블록이름.json').read_text(encoding='utf8'))
bA = json.loads((ED/'03-2B2_저장후_바이옴이름.json').read_text(encoding='utf8')); bB = json.loads((ED/'03-2B3_저장후_바이옴이름.json').read_text(encoding='utf8'))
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
NM = np.array(names, dtype=object)
M = np.load(ED/'03-2A_측정.npz'); p0 = M['p'].astype(np.float32); own = M['own']; pair = M['pair']
Dg = np.load(ED/'03-2A_진단.npz'); core = Dg['core31']; chg9 = Dg['chg9']
wz = np.load(ROOT/'통합월드_W07/Editing/01_W구역_W05.npz')['mask']; sea = np.load(ED/'03-2A_바다.npy')
Z = np.load(ED/'03-2B3_설계.npz'); Jd = json.loads((ED/'03-2B3_설계.json').read_text(encoding='utf8'))
B12 = Z['b12']; ENTRY16 = Z['entry16']; WALL12 = Z['wall12']
H, W = gA.shape
DOM = domains(wz, pair); ANY = DOM['LD'] | DOM['WD'] | DOM['TL']; FLR = DOM['LD'] | DOM['WD']
pc = p_common(p0, wz, pair)
AM = allow_mask()
water = flA > gA; land = ~water
R = {}
# ---------------- 리전 바이트 ----------------
REF = {}
for l in (QA/'리전해시_작업장월드.txt').read_text(encoding='utf8').splitlines():
    q = l.split('\t')
    if q[0].startswith('region/'): REF[q[0][7:]] = q[2]
HS = {p_.name: hashlib.sha256(p_.read_bytes()).hexdigest() for p_ in REGION.glob('*.mca')}
diffreg = sorted(n for n, h in HS.items() if h != REF.get(n))
BKD = WS/'백업/03-2B3'
bkh = {p_.name: hashlib.sha256(p_.read_bytes()).hexdigest() for p_ in BKD.glob('*.mca')}
ORIG = {}
for l in (QA/'리전해시_원본W07.txt').read_text(encoding='utf8').splitlines():
    q = l.split('\t')
    if q[0].startswith('region/'): ORIG[q[0][7:]] = q[2]
R['리전'] = dict(적용전과다른리전=diffreg, 개수=len(diffreg), 설계리전=len(Jd['리전']), 설계리전중_안바뀐것=sorted(set(Jd['리전'])-set(diffreg)),
                허용밖=[r for r in diffreg if r[:-4] not in ALLOW], 설계리전밖=sorted(set(diffreg)-set(Jd['리전'])),
                백업개수=len(bkh), 백업이적용전과같음=all(bkh[r] == REF[r] for r in bkh), 백업에없는바뀐리전=[r for r in diffreg if r not in bkh],
                안바뀐허용리전_백업바이트그대로=all(HS[r] == bkh[r] for r in bkh if r not in diffreg),
                원본W07과다른리전수=sum(1 for n, h in HS.items() if h != ORIG.get(n)))
log('리전', R['리전'])
# ---------------- 바뀐 열 ----------------
CACT_N = NM == 'cactus'
cactB = CACT_N[covB] & ~CACT_N[covA]
dG = gA != gB; dGid = gidA != gidB; dCov = covA != covB; dTop = (topA != topB) | (tidA != tidB); dBio = bioA != bioB
chg_any = dG | dGid | dCov | dTop | dBio
chg_floor = dG | dGid | dCov
R['바뀐열'] = dict(지반높이=int(dG.sum()), 맨위블록=int(dGid.sum()), 덮개=int(dCov.sum()), 최상단_나무수관=int(dTop.sum()), 바이옴=int(dBio.sum()), 어느것이든=int(chg_any.sum()),
                 허용리전밖=int((chg_any & ~AM).sum()), 새선인장열=int(cactB.sum()))
pathA = gidA == names.index('dirt_path')
EXCN = np.array([any(k in n for k in ('planks', 'slab', 'stairs', 'bricks', 'wall', 'glass', 'concrete', 'polished', 'chiseled', 'cut_', 'smooth_stone', 'hay',
                                      'crafting', 'bone_block', 'fence')) for n in names])
exA = EXCN[gidA]
R['보존'] = {
    'B1·B2바뀐열_변경(어느것이든)': int((chg_any & B12).sum()), 'B1·B2바뀐열수': int(B12.sum()),
    '바람진입로둘레16칸_변경(어느것이든)': int((chg_any & ENTRY16).sum()), '바람진입로둘레16칸_열수': int(ENTRY16.sum()),
    '지역본체_바뀐열(어느것이든)': int((chg_any & (own > 0)).sum()),
    '03-1핵심층·탐험요소(3칸확장)_바뀐열': int((chg_any & core).sum()),
    '03-1_9차열_바뀐열(어느것이든)': int((chg_any & chg9).sum()),
    '흙길_변경열': int((pathA & (dG | dGid)).sum()), '구조물블록_변경열': int((exA & (dG | dGid)).sum()),
    '유체_변경열': int(((flA != flB) | (flvA != flvB)).sum()), '바다열_변경': int((chg_any & sea).sum()), '물아래_지반변경': int((water & (dG | dGid)).sum()),
    '도메인밖_바닥변경열': int((chg_floor & ~ANY).sum()), '도메인밖_수관·바이옴만': int((chg_any & ~ANY & ~chg_floor).sum()),
    '지형변경열': int(dG.sum()),
}
R['보존']['도메인밖_바닥변경_내역'] = dict(zip(*[x.tolist() for x in np.unique(NM[gidB[chg_floor & ~ANY]], return_counts=True)])) if (chg_floor & ~ANY).any() else {}
TERR_COL = np.array([(n.endswith('_terracotta') and 'glazed' not in n) for n in names])
R['테라코타'] = dict(새로_단색외테라코타열=int((dGid & TERR_COL[gidB]).sum()), 새로_단색테라코타열=int((dGid & (NM[gidB] == 'terracotta')).sum()),
                   도메인_단색외_전=int((FLR & TERR_COL[gidA]).sum()), 도메인_단색외_후=int((FLR & TERR_COL[gidB]).sum()),
                   새로_테라코타_블록종류=sorted(set(NM[gidB[dGid & np.isin(NM[gidB], [n for n in names if 'terracotta' in n])]].tolist())))
log('보존', R['보존'], R['테라코타'])
# ---------------- 비율 ----------------
phA = phys_map(gidA, covA, names); phB = phys_map(gidB, covB, names)
MCA = {t: meas_cls(t, phA) for t in ('LD', 'WD')}; MCB = {t: meas_cls(t, phB) for t in ('LD', 'WD')}
RAT = {}; PRAT = {}
plA = plant_cls(covA, phA, names); plB = plant_cls(covB, phB, names)
for t in ('LD', 'WD'):
    den = land & ~EXCN[gidA] & ~pathA
    a = zone_table(t, MCA[t], DOM[t], pc, den); b = zone_table(t, MCB[t], DOM[t], pc, den)
    RAT[t] = {zn: dict(목표=b[zn]['목표'], 전=a[zn]['값'], 후=b[zn]['값'], 차=b[zn]['차'], 분모=b[zn]['분모'], 판정='±8 안' if max(abs(x) for x in b[zn]['차']) <= 8 else '±8 밖') for zn in b}
    a = zone_table(t, plA, DOM[t], pc, land, T=PLANT_T[t]); b = zone_table(t, plB, DOM[t], pc, land, T=PLANT_T[t])
    PRAT[t] = {zn: dict(목표=b[zn]['목표'], 전=a[zn]['값'], 후=b[zn]['값'], 차=b[zn]['차'], 분모=b[zn]['분모'], 판정='±8 안' if max(abs(x) for x in b[zn]['차']) <= 8 else '±8 밖') for zn in b}
R['바닥비율'] = RAT; R['지표식물비율'] = PRAT
z0 = zone_of(p0)
W11R = {}
for code, nm, fa, fb in ((607, '로비–사막(A=로비)', lambda ph: np.isin(ph, (1, 2)), lambda ph: np.isin(ph, (10, 11))),
                         (507, '바람–사막(A=바람)', lambda ph: np.isin(ph, (1, 3)), lambda ph: np.isin(ph, (10, 11)))):
    m = (wz == 11) & (pair == code); out = {}
    for zi, zn in ((1, '예고대'), (2, '혼합대'), (3, '진입대')):
        mz = m & (z0 == zi) & ~EXCN[gidA] & ~pathA & land
        r_ = {}
        for tag, ph_ in (('전', phA), ('후', phB)):
            a_, b_ = fa(ph_) & ~fb(ph_), fb(ph_) & ~fa(ph_)
            A_, B_ = int((mz & a_).sum()), int((mz & b_).sum())
            r_[tag] = round(A_/max(A_+B_, 1)*100, 1)
        r_['목표A'] = {1: 80, 2: 50, 3: 20}[zi]
        out[zn] = r_
    W11R[nm] = out
R['W11짝_서명비율'] = W11R
log('비율', {t: {zn: (v['전'], v['후'], v['목표']) for zn, v in RAT[t].items()} for t in RAT}, {t: {zn: (v['전'], v['후']) for zn, v in PRAT[t].items()} for t in PRAT})
# ---------------- 64×64 급변 ----------------
def jumps(cls, dom):
    Bk = 64; Hn = 6000//Bk
    m = dom & (cls > 0)
    den = m[:Hn*Bk, :Hn*Bk].reshape(Hn, Bk, Hn, Bk).sum((1, 3)); ok = den >= 400
    cnt = 0; tot = 0; worst = []
    for k in (1, 2, 3):
        num = (m & (cls == k))[:Hn*Bk, :Hn*Bk].reshape(Hn, Bk, Hn, Bk).sum((1, 3)); fr = num/np.maximum(den, 1)*100
        for ax in (0, 1):
            if ax == 0: a1, a2, o = fr[:-1], fr[1:], ok[:-1] & ok[1:]
            else: a1, a2, o = fr[:, :-1], fr[:, 1:], ok[:, :-1] & ok[:, 1:]
            dif = np.abs(a1-a2)*o; tot += int(o.sum()); bad = dif > 15; cnt += int(bad.sum())
            for z_, x_ in zip(*np.nonzero(bad)): worst.append((round(float(dif[z_, x_]), 1), int(x_*Bk+32), int(z_*Bk+32), k))
    worst.sort(reverse=True)
    return dict(비교쌍=tot//3, 초과=cnt, 비율=round(cnt/max(tot, 1)*100, 1), 최악=worst[:4])
R['급변_64표본'] = {t: dict(전=jumps(MCA[t], DOM[t] & land), 후=jumps(MCB[t], DOM[t] & land)) for t in ('LD', 'WD')}
log('급변', {t: (v['전']['비율'], v['후']['비율']) for t, v in R['급변_64표본'].items()})
# ---------------- 반점·외딴 덩어리·4×4 격자 ----------------
GRP = np.zeros(32, np.uint8); GRP[[1, 2, 6, 8, 9]] = 1; GRP[3] = 3; GRP[4] = 4; GRP[5] = 5; GRP[7] = 7; GRP[10] = 10; GRP[11] = 11
grA, grB = GRP[phA], GRP[phB]
grB2 = np.where(grB == 7, np.where(DOM['LD'], 10, 3), grB); grA2 = np.where(grA == 7, np.where(DOM['LD'], 10, 3), grA)     # 자갈은 LD 모래 무리·WD 암반 무리로 셈(설계와 같음)
chgcol = chg_floor & FLR & (grA2 != grB2)
SP = {}
D7 = np.add.outer(np.arange(-3, 4)**2, np.arange(-3, 4)**2) <= 9
for k, nm in ((1, '잔디·흙'), (3, '침식암반'), (10, '모래·자갈'), (11, '테라코타')):
    m = (grB2 == k) & FLR
    lab, n = ndi.label(m, structure=np.ones((3, 3)))
    sz = np.bincount(lab.ravel()); hc = np.bincount(lab.ravel(), weights=chgcol.ravel()) > 0
    orig = np.bincount(lab.ravel(), weights=((grA2 == k) & m).ravel())
    op = ndi.binary_opening(m, structure=D7)
    SP[nm] = dict(후_바뀐칸이든_50미만=int(((sz < 50) & hc)[1:].sum()), 후_외딴새덩어리_600미만_원래30미만=int(((sz < 600) & hc & (orig < 0.3*sz))[1:].sum()),
                  후_바뀐칸중_폭8미만띠=int((m & ~op & chgcol).sum()), 새로바뀐열=int((chgcol & m).sum()))
lapF = ndi.gaussian_filter(gA.astype(np.float32), 2.0)-ndi.gaussian_filter(gA.astype(np.float32), 6.0)
g3 = ndi.gaussian_filter(gA.astype(np.float32), 2.5); gz_, gx_ = np.gradient(g3); slope3 = np.hypot(gx_, gz_); del gz_, gx_
def anchored(k, anchor):
    m = (grB2 == k) & FLR; lab, n = ndi.label(m, structure=np.ones((3, 3)))
    ok = np.bincount(lab.ravel(), weights=(anchor & m).ravel()) > 0; hc = np.bincount(lab.ravel(), weights=chgcol.ravel()) > 0
    return int((~ok & hc)[1:].sum())
SP['침식암반']['기존바위·능선·절벽에_안닿은_새덩어리'] = anchored(3, (grA2 == 3) | (lapF > 1.5) | (slope3 >= 0.9))
SP['테라코타']['기존테라코타·바위·능선·절벽에_안닿은_새덩어리'] = anchored(11, (grA2 == 11) | (grA2 == 3) | (lapF > 1.5) | (slope3 >= 0.9))
SP['모래·자갈']['기존모래에_안닿은_새덩어리'] = anchored(10, (grA == 10) | ((own == 7) & land))
new_terr = chgcol & (grB2 == 11)
g4 = ndi.gaussian_filter(gA.astype(np.float32), 4.0); gz_, gx_ = np.gradient(g4); slope4 = np.hypot(gx_, gz_); del gz_, gx_, g4
SP['테라코타']['새칸_경사1:2이상_또는능선_비율%'] = round(float(((slope4[new_terr] >= 0.4) | (lapF[new_terr] > 1.0)).mean()*100), 1) if new_terr.any() else None
SP['테라코타']['새칸_평균경사'] = round(float(slope4[new_terr].mean()), 3) if new_terr.any() else None
new_sand = chgcol & (grB2 == 10)
lowrel = ndi.gaussian_filter(gA.astype(np.float32), 12.0)-gA
g3b = ndi.gaussian_filter(gA.astype(np.float32), 2.5); gz_, _ = np.gradient(g3b)
SP['모래·자갈']['새칸_둘레보다낮거나같음%'] = round(float((lowrel[new_sand] > -0.5).mean()*100), 1) if new_sand.any() else None
SP['모래·자갈']['새칸_북향아님%'] = round(float((gz_[new_sand] <= 0.05).mean()*100), 1) if new_sand.any() else None
del gz_, g3b
def grid_ratio(mask):
    gb = gidB
    a = mask[:, :-1] & mask[:, 1:]; diff = gb[:, :-1] != gb[:, 1:]
    xs = np.arange(W-1)[None, :]; cross = ((xs+1) % 4 == 0)
    rc = diff[a & cross].mean() if (a & cross).any() else np.nan; ri = diff[a & ~cross].mean() if (a & ~cross).any() else np.nan
    return [round(float(rc), 3), round(float(ri), 3), round(float(rc/max(ri, 1e-6)), 2)]
SP['4x4격자_새칸(경계쌍·안쪽쌍·비)'] = {nm: grid_ratio(chgcol & (grB2 == k)) for k, nm in ((10, '모래·자갈'), (11, '테라코타'), (3, '침식암반'))}
# 모래·자갈 아래 받침: 새로 바뀐 모래·자갈 열의 아래 칸은 적용 단계에서 확인(적용 기록 '사암받침')
R['반점'] = SP
log('반점', SP)
# ---------------- 지표 식물 지형 단위·선인장 ----------------
DRYN = np.isin(NM, DRY_N); GREENN = np.isin(NM, GREEN_N)
newdry = DRYN[covB] & ~DRYN[covA] & FLR
lab, n = ndi.label(ndi.binary_dilation(newdry, iterations=6) & FLR)
cnt = np.bincount(lab.ravel(), weights=newdry.ravel()); cnt[0] = 0
area = np.bincount(lab.ravel()); area[0] = 0
dryarea = Z['dryarea']
ex_sel = newdry & ~ndi.binary_dilation(dryarea, iterations=1)
R['지표식물'] = dict(푸른풀에서_마른풀로=int((newdry & GREENN[covA]).sum()), 새_마른풀_전체=int(newdry.sum()), 마른풀_지움=int((DRYN[covA] & ~DRYN[covB] & FLR).sum()),
                   푸른풀_지움=int((GREENN[covA] & ~GREENN[covB] & ~DRYN[covB] & FLR).sum()),
                   새마른풀_무리수_반경6=int(n), 새마른풀_무리_5칸미만=int(((cnt < 5) & (cnt > 0)).sum()), 새마른풀_무리_5칸미만_열=int(cnt[(cnt < 5) & (cnt > 0)].sum()),
                   새마른풀_건조덩어리밖=int(ex_sel.sum()),
                   건조덩어리_600칸미만=int(((np.bincount(ndi.label(dryarea)[0].ravel())[1:]) < 600).sum()))
CA = {}
for t in ('LD', 'WD'):
    z3 = DOM[t] & land & (zone_of(pc) == 3)
    cA_ = int((CACT_N[covA] & DOM[t]).sum()); cB_ = int((CACT_N[covB] & DOM[t]).sum())
    CA[t] = dict(전=cA_, 후=cB_, 진입대_1천칸당_후=round(int((CACT_N[covB] & z3).sum())/max(int(z3.sum()), 1)*1000, 3),
                 새선인장_아래모래=int((cactB & DOM[t] & np.isin(NM[gidB], ('sand', 'red_sand'))).sum()), 새선인장=int((cactB & DOM[t]).sum()),
                 새선인장_p07미만=int((cactB & DOM[t] & (pc <= 0.7)).sum()))
R['선인장'] = CA
log('식물', R['지표식물'], CA)
# ---------------- 직선(수관 걷은 지면) ----------------
LOGB = np.array([('_log' in n or '_wood' in n) for n in names])
def ground(gid_, cov_, gr_):
    trunk_ = LOGB[cov_]
    unk = trunk_ | ((gid_ == names.index('dirt')) & ndi.binary_dilation(trunk_, iterations=1))
    return fill_under(gr_, unk)
mchk = ndi.binary_dilation(FLR, iterations=2) & land
cA = ground(gidA, covA, grA2); cB = ground(gidB, covB, grB2)
n16, l16, m16 = straight_new(cA, cB, mchk, L=16, tol=0); n32, l32, m32 = straight_new(cA, cB, mchk, L=32, tol=1); nref, lref, mref = straight_new(cA, cB, mchk, L=16, tol=1)
STR = dict(정확16이상_새로=n16, 흔들1칸32이상_새로=n32, 참고_흔들1칸16이상=nref, 목록=(l16+l32)[:40], 참고목록=lref[:60])
for t in ('LD', 'WD'):
    c = MCB[t]; m = DOM[t] & land
    din = ndi.distance_transform_edt(m)
    def cross_rate(band):
        e = band & m; zz, xx = np.nonzero(e)
        ok = (zz > 0) & (zz < H-1) & (xx > 0) & (xx < W-1); zz, xx = zz[ok], xx[ok]
        d1 = (c[zz, xx] != c[zz, xx+1]) & (c[zz, xx+1] > 0); d2 = (c[zz, xx] != c[zz+1, xx]) & (c[zz+1, xx] > 0)
        return round(float((d1 | d2).mean())*100, 2) if len(zz) else None
    STR[t] = {'외곽선1칸_분류다름%': cross_rate((din >= 0.5) & (din < 1.5) & ~ndi.binary_dilation(own > 0, iterations=2)), '안쪽32칸_대조%': cross_rate((din >= 31.5) & (din < 32.5))}
def bio_runs(b, m):
    b = np.where(m, b, -1)
    ex = (b[:, :-1] != b[:, 1:]) & (b[:, :-1] >= 0) & (b[:, 1:] >= 0); ez = (b[:-1, :] != b[1:, :]) & (b[:-1, :] >= 0) & (b[1:, :] >= 0)
    l1 = np.bincount(ndi.label(ex, structure=np.array([[0, 1, 0], [0, 1, 0], [0, 1, 0]]))[0].ravel())[1:]
    l2 = np.bincount(ndi.label(ez, structure=np.array([[0, 0, 0], [1, 1, 1], [0, 0, 0]]))[0].ravel())[1:]
    return [int((l1 >= 64).sum()+(l2 >= 64).sum()), int(max(l1.max() if len(l1) else 0, l2.max() if len(l2) else 0))]
for t in TYPES:
    STR.setdefault(t, {})
    STR[t]['바이옴직선64이상_전·최장'] = bio_runs(bioA, DOM[t]); STR[t]['바이옴직선64이상_후·최장'] = bio_runs(bioB, DOM[t])
R['직선'] = STR
log('직선', {k: v for k, v in STR.items() if '목록' not in k})
# ---------------- 나무 ----------------
def trees(cov, tid, nms):
    islog = np.array([('_log' in n or '_wood' in n or n == 'mushroom_stem') for n in nms]); isleaf = np.array([('leaves' in n) for n in nms])
    lab, n = ndi.label(islog[cov], structure=np.ones((3, 3)))
    sl = ndi.find_objects(lab)
    xs = np.zeros(n, np.int32); zs = xs.copy(); lg = xs.copy(); crown = np.zeros(n, bool)
    lm = isleaf[tid]
    for k, s in enumerate(sl):
        m = lab[s] == k+1; zz, xx = np.nonzero(m); zz = zz+s[0].start; xx = xx+s[1].start
        zs[k] = int(zz.mean()); xs[k] = int(xx.mean())
        v, c = np.unique(cov[zz, xx], return_counts=True); lg[k] = v[np.argmax(c)]
        z0_, z1_ = max(0, zz.min()-4), min(H, zz.max()+5); x0_, x1_ = max(0, xx.min()-4), min(W, xx.max()+5)
        crown[k] = lm[z0_:z1_, x0_:x1_].any()
    return xs, zs, lg, crown
box = ndi.binary_dilation(ANY, iterations=16)
def trees_in(cov, tid):
    return trees(np.where(box, cov, 0), tid, names)
txA, tzA, lgA, crA = trees_in(covA, tidA); txB, tzB, lgB, crB = trees_in(covB, tidB)
np.savez_compressed(ED/'03-2B3_나무_저장후.npz', x=txB, z=tzB, log=lgB, crown=crB)
baseA = tree_base([names[i] for i in lgA]); baseB = tree_base([names[i] for i in lgB])
bn = np.array(bnames, dtype=object)
TR = {}
for tag, tx, tz, bs, cr, bio_ in (('전', txA, tzA, baseA, crA, bioA), ('후', txB, tzB, baseB, crB, bioB)):
    s = DOM['TL'][tz, tx] & cr
    twi = np.isin(bn[bio_[tz, tx]], TWI)
    sigA = s & np.isin(bs, ('oak', 'dark_oak', 'birch', 'cherry')) & twi; sigB = s & (bs == 'oak') & ~twi
    out = {}
    for zi, zn in ((1, '예고대'), (2, '혼합대'), (3, '진입대')):
        zz = zone_of(pc[tz, tx]) == zi
        a_, b_ = int((sigA & zz).sum()), int((sigB & zz).sum())
        out[zn] = dict(황혼서명=a_, 로비서명=b_, 황혼비율=round(a_/max(a_+b_, 1)*100, 1), 목표=TL_SIG_T[zi-1])
    TR['황혼–로비_서명나무(03-2A 4.9 정의: 단풍 바이옴 안 활엽 / 그 밖 참나무)_'+tag] = out
TR['그루수_도메인(수관 있는 것)'] = dict(전=int((ANY[tzA, txA] & crA).sum()), 후=int((ANY[tzB, txB] & crB).sum()))
TR['그루수_TL(수관 있는 것)'] = dict(전=int((DOM['TL'][tzA, txA] & crA).sum()), 후=int((DOM['TL'][tzB, txB] & crB).sum()))
setA = set(zip(txA.tolist(), tzA.tolist()))
newT = np.array([(x, z) not in setA for x, z in zip(txB.tolist(), tzB.tolist())])
TR['바람외벽12칸_새나무'] = int((newT & WALL12[tzB, txB]).sum()); TR['바람외벽12칸_나무_전후'] = [int(WALL12[tzA, txA].sum()), int(WALL12[tzB, txB].sum())]
TR['바람진입로16칸_나무_전후'] = [int(ENTRY16[tzA, txA].sum()), int(ENTRY16[tzB, txB].sum())]
TR['LD·WD_그루수_전후'] = [int((FLR[tzA, txA] & crA).sum()), int((FLR[tzB, txB] & crB).sum())]
APP = json.loads((QA/'03-2B3_적용_기록.json').read_text(encoding='utf8')); rs = APP['리전']
TR['교체'] = dict(설계교체=len(Jd['교체']), 지움=sum(v.get('나무_지움', 0) for v in rs.values()), 심음=sum(v.get('나무_심음', 0) for v in rs.values()),
                자리없어되돌림=sum(v.get('나무_자리없어되돌림', 0) for v in rs.values()), 최종_로비틀로바뀜=sum(1 for v in APP['나무'].values() if v[0] == '심음'),
                최종_되돌림=sum(1 for v in APP['나무'].values() if v[0] == '되돌림'), 주의='리전 경계에 걸친 교체 나무는 양쪽 리전에서 한 번씩 센다(지움·심음)')
TR['교체상자_3D'] = dict(수관없는잎_전=sum(v['수관없는잎_전후'][0] for v in rs.values()), 수관없는잎_후=sum(v['수관없는잎_전후'][1] for v in rs.values()),
                       잎없는줄기_전=sum(v['잎없는줄기_전후'][0] for v in rs.values()), 잎없는줄기_후=sum(v['잎없는줄기_전후'][1] for v in rs.values()))
R['나무'] = TR
log('나무', TR)
# ---------------- 전환선 겹침·순서 ----------------
BA = {'LD': (('plains', 'forest', 'windswept_hills', 'taiga'), ('desert',)), 'WD': (('forest', 'plains', 'snowy_taiga', 'taiga', 'windswept_hills'), ('desert',))}
ORD = {}
for t in ('LD', 'WD'):
    out = {}
    for tag, bio_, mc in (('전', bioA, MCA[t]), ('후', bioB, MCB[t])):
        a_, b_ = BA[t]; bz = bn[bio_]
        bidx = np.where(np.isin(bz, b_), 1.0, np.where(np.isin(bz, a_), 0.0, 0.5))
        out[tag] = trans_overlap(mc, bidx, DOM[t] & land, loc=True)
        if tag == '후':
            bins = np.linspace(0, 1, 21); m = DOM[t] & land
            def prof(val):
                o = []
                for i in range(20):
                    s_ = m & (pc >= bins[i]) & (pc < bins[i+1]) & ~np.isnan(val)
                    o.append(float(np.nanmean(val[s_])) if s_.sum() > 30 else np.nan)
                return np.array(o)
            fv = np.where(mc == 1, 0.0, np.where(mc == 2, 0.5, np.where(mc == 3, 1.0, np.nan)))
            def cross(cu, frac):
                v = ~np.isnan(cu)
                if v.sum() < 4: return None
                vi = np.nonzero(v)[0]; a0 = np.nanmean(cu[vi[:2]]); a1 = np.nanmean(cu[vi[-2:]])
                if abs(a1-a0) < 1e-6: return None
                tt = (cu-a0)/(a1-a0)
                for i in range(20):
                    if v[i] and tt[i] >= frac: return round((bins[i]+bins[i+1])/2, 3)
                return None
            pv = np.where(plB == 1, 0.0, np.where(plB == 2, 0.5, np.where(plB == 3, 1.0, np.nan)))
            pf, pb, pp = prof(fv), prof(bidx), prof(pv)
            out['식생(지표식물)_시작15·중앙50'] = [cross(pp, 0.15), cross(pp, 0.5)]; out['재질_시작15·중앙50'] = [cross(pf, 0.15), cross(pf, 0.5)]; out['바이옴_중앙50'] = cross(pb, 0.5)
    ORD[t] = out
R['전환선_재질–바이옴_겹침(길이,x,z,64이상조각수)'] = ORD
log('전환선', ORD)
# 바이옴 반점
b4 = bioB[2::4, 2::4]; d4 = dBio[2::4, 2::4]; a4 = ANY[2::4, 2::4]
nis = 0; isl_list = []
for bv in np.unique(b4[a4]):
    lab, n = ndi.label((b4 == bv) & a4); sz = np.bincount(lab.ravel()); hc = np.bincount(lab.ravel(), weights=d4.ravel()) > 0
    k = np.nonzero((sz < 48) & hc)[0]; k = k[k > 0]
    nis += len(k)
    for kk in k[:10]:
        zz, xx = np.nonzero(lab == kk); isl_list.append([bnames[bv], int(sz[kk]), int(xx.mean()*4), int(zz.mean()*4)])
R['바이옴반점_48칸미만_바뀐칸포함'] = dict(개수=nis, 예=isl_list[:20])
# 남은 옛 바이옴 섬: 바뀐 칸에 완전히 둘러싸인 48칸 미만 덩어리(바뀌지 않은 칸만으로 된 것)
rem = []
for bv in np.unique(b4[a4]):
    lab, n = ndi.label((b4 == bv) & a4)
    for k, s in enumerate(ndi.find_objects(lab)):
        if s is None: continue
        s2 = (slice(max(s[0].start-1, 0), s[0].stop+1), slice(max(s[1].start-1, 0), s[1].stop+1))
        mm = lab[s2] == k+1
        if mm.sum() >= 48 or d4[s2][mm].any(): continue
        ring = ndi.binary_dilation(mm) & ~mm
        if ring.any() and d4[s2][ring].any() and (d4[s2][ring].all() or (b4[s2][ring] == b4[s2][ring][0]).all()):
            zz, xx = np.nonzero(mm); rem.append([bnames[bv], int(mm.sum()), int((xx.mean()+s2[1].start)*4), int((zz.mean()+s2[0].start)*4)])
R['남은옛바이옴섬_48칸미만_바뀐칸에둘러싸임'] = dict(개수=len(rem), 예=rem[:20], 정의='바뀌지 않은 48칸 미만 덩어리 중 둘레가 모두 바뀐 칸이거나, 둘레가 한 바이옴이고 그 일부가 바뀐 것')
_u, _c = np.unique(bioA[dBio].astype(np.int64)*1000+bioB[dBio], return_counts=True)
R['바이옴_바뀐열_내역'] = {f'{bnames[a//1000]}→{bnames[a % 1000]}': int(c) for a, c in zip(_u, _c)}
log('바이옴 반점', nis, R['바이옴_바뀐열_내역'])
# ---------------- 바닥–바이옴 날씨 ----------------
snowtopB = (phB == 4) | (NM[tidB] == 'snow') | (NM[covB] == 'snow')
coldB = np.isin(bn[bioB], SNOWYB)
R['날씨'] = dict(눈·눈층_위_비바이옴_새로=int((snowtopB & ~coldB & (dBio | chg_floor)).sum()), 추운바이옴안_새잔디=int((coldB & (phB == 1) & (phA != 1)).sum()),
                도메인_눈얼음바닥=int((phB == 4).sum() and (ANY & (phB == 4)).sum()), 도메인_눈층포함=int((ANY & snowtopB).sum()),
                눈덮인타이가에서_숲으로_열=int(((bn[bioA] == 'snowy_taiga') & (bn[bioB] == 'forest')).sum()),
                그중_눈있는열=int(((bn[bioA] == 'snowy_taiga') & (bn[bioB] == 'forest') & snowtopB).sum()))
R['바뀐열_최고지면Y'] = int(gB[chg_floor].max()) if chg_floor.any() else None
np.savez_compressed(ED/'03-2B3_검수.npz', chg_floor=chg_floor, chg_any=chg_any, dbio=dBio, dtop=dTop, str16=m16, str32=m32, strref=mref, newdry=newdry, cact=cactB)
(QA/'03-2B3_검수.json').write_text(json.dumps(R, ensure_ascii=False, indent=1, default=int), encoding='utf8')
log('끝', R['날씨'])
