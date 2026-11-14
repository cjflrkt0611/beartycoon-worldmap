"""03-2B2 검수(읽기만): 저장 월드 재판독(Editing/03-2B2_저장후판독.npz)을 B2 적용 전 작업장(Editing/03-2B1보정_저장후판독.npz = B1 보정 결과)과 비교한다.
B1 보정 검수 항목 전부 + B2 추가(B1 바뀐 열 변경 0, 백업/03-2B2 해시 = 적용 전 작업장, 바닥–바이옴 날씨 불일치, 엘프 나무 예고).
출력: QA/03-2B2_검수.json, Editing/03-2B2_검수.npz, Editing/03-2B2_나무_저장후.npz
실행: python -I Source/03-2B2_검수.py"""
import sys, json, hashlib, time
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import numpy as np
from scipy import ndimage as ndi
from b22_접경 import *
from b21보정_직선 import fill_under, straight_new
ED = WS/'Editing'; QA = WS/'QA'; ROOT = WS.parent
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
A = np.load(ED/'03-2B1보정_저장후판독.npz'); B = np.load(ED/'03-2B2_저장후판독.npz')
nA = json.loads((ED/'03-2B1보정_저장후_블록이름.json').read_text(encoding='utf8')); nB = json.loads((ED/'03-2B2_저장후_블록이름.json').read_text(encoding='utf8'))
bA = json.loads((ED/'03-2B1보정_저장후_바이옴이름.json').read_text(encoding='utf8')); bB = json.loads((ED/'03-2B2_저장후_바이옴이름.json').read_text(encoding='utf8'))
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
M = np.load(ED/'03-2A_측정.npz'); p0 = M['p'].astype(np.float32); own = M['own']; pair = M['pair']
Dg = np.load(ED/'03-2A_진단.npz'); core = Dg['core31']; chg9 = Dg['chg9']
wz = np.load(ROOT/'통합월드_W07/Editing/01_W구역_W05.npz')['mask']; sea = np.load(ED/'03-2A_바다.npy')
Z = np.load(ED/'03-2B2_설계.npz'); Jd = json.loads((ED/'03-2B2_설계.json').read_text(encoding='utf8'))
B1CHG = Z['b1chg']
H, W = gA.shape
DOM = domains(wz, pair); ANY = DOM['VE'] | DOM['LE'] | DOM['ES'] | DOM['LS']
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
BKD = WS/'백업/03-2B2'
bkh = {p_.name: hashlib.sha256(p_.read_bytes()).hexdigest() for p_ in BKD.glob('*.mca')}
R['리전'] = dict(적용전과다른리전=diffreg, 개수=len(diffreg), 설계리전=len(Jd['리전']), 설계리전중_안바뀐것=sorted(set(Jd['리전'])-set(diffreg)),
                허용밖=[r for r in diffreg if r[:-4] not in ALLOW], 설계리전밖=sorted(set(diffreg)-set(Jd['리전'])),
                백업개수=len(bkh), 백업이적용전과같음=all(bkh[r] == REF[r] for r in bkh), 백업에없는바뀐리전=[r for r in diffreg if r not in bkh],
                안바뀐허용리전_백업바이트그대로=all(HS[r] == bkh[r] for r in bkh if r not in diffreg))
log('리전', R['리전'])
# ---------------- 바뀐 열 ----------------
dG = gA != gB; dGid = gidA != gidB; dCov = covA != covB; dTop = (topA != topB) | (tidA != tidB); dBio = bioA != bioB
chg_any = dG | dGid | dCov | dTop | dBio
chg_floor = dG | dGid | dCov
R['바뀐열'] = dict(지반높이=int(dG.sum()), 맨위블록=int(dGid.sum()), 덮개=int(dCov.sum()), 최상단_나무수관=int(dTop.sum()), 바이옴=int(dBio.sum()), 어느것이든=int(chg_any.sum()),
                 허용리전밖=int((chg_any & ~AM).sum()))
pathA = gidA == names.index('dirt_path')
EXCN = np.array([any(k in n for k in ('planks', 'slab', 'stairs', 'bricks', 'wall', 'glass', 'concrete', 'polished', 'chiseled', 'cut_', 'smooth_stone', 'hay',
                                      'crafting', 'bone_block', 'fence')) for n in names])
exA = EXCN[gidA]
R['보존'] = {
    'B1바뀐열_변경(어느것이든)': int((chg_any & B1CHG).sum()), 'B1바뀐열수': int(B1CHG.sum()),
    '지역본체_바뀐열(어느것이든)': int((chg_any & (own > 0)).sum()),
    '03-1핵심층·탐험요소(3칸확장)_바뀐열': int((chg_any & core).sum()),
    '03-1_9차열_바뀐열(어느것이든)': int((chg_any & chg9).sum()),
    '흙길_변경열': int((pathA & (dG | dGid)).sum()), '구조물블록_변경열': int((exA & (dG | dGid)).sum()),
    '유체_변경열': int(((flA != flB) | (flvA != flvB)).sum()), '바다열_변경': int((chg_any & sea).sum()), '물아래_지반변경': int((water & (dG | dGid)).sum()),
    '도메인밖_바닥변경열': int((chg_floor & ~ANY).sum()), '도메인밖_수관·바이옴만': int((chg_any & ~ANY & ~chg_floor).sum()),
    '지형변경열': int(dG.sum()),
}
R['보존']['도메인밖_바닥변경_내역'] = dict(zip(*[x.tolist() for x in np.unique(np.array(names, dtype=object)[gidB[chg_floor & ~ANY]], return_counts=True)])) if (chg_floor & ~ANY).any() else {}
log('보존', R['보존'])
# ---------------- 비율 ----------------
phA = phys_map(gidA, covA, names); phB = phys_map(gidB, covB, names)
dwA = ndi.distance_transform_edt(~wet_src(phA, water, sea)).astype(np.float32); dwB = ndi.distance_transform_edt(~wet_src(phB, water, sea)).astype(np.float32)
MCA = {t: meas_cls(t, phA, water, sea, dwA) for t in TYPES}; MCB = {t: meas_cls(t, phB, water, sea, dwB) for t in TYPES}
RAT = {}
for t in TYPES:
    den = (land | ((water & ~sea) if t in ('ES', 'LS') else False)) & ~EXCN[gidA] & ~pathA
    a = zone_table(t, MCA[t], DOM[t], pc, den); b = zone_table(t, MCB[t], DOM[t], pc, den)
    RAT[t] = {zn: dict(목표=b[zn]['목표'], 전=a[zn]['값'], 후=b[zn]['값'], 차=b[zn]['차'], 분모=b[zn]['분모'], 판정='±8 안' if max(abs(x) for x in b[zn]['차']) <= 8 else '±8 밖') for zn in b}
R['바닥비율'] = RAT
# W11 짝 서명 비율(03-2A 4.9 정의: A 서명 비율 목표 80·50·20)
SIGF = {102: (lambda ph: np.isin(ph, (2, 3, 7)), lambda ph: ph == 1), 212: (lambda ph: ph == 1, lambda ph: (ph == 5) | (water & ~sea)),
        612: (lambda ph: ph == 1, lambda ph: (ph == 5) | (water & ~sea))}
W11R = {}
z0 = zone_of(p0)
for code, (fa, fb) in SIGF.items():
    m = (wz == 11) & (pair == code); out = {}
    for zi, zn in ((1, '예고대'), (2, '혼합대'), (3, '진입대')):
        mz = m & (z0 == zi) & ~EXCN[gidA] & ~pathA
        r_ = {}
        for tag, ph_ in (('전', phA), ('후', phB)):
            a_, b_ = fa(ph_) & ~fb(ph_), fb(ph_) & ~fa(ph_)
            A_, B_ = int((mz & a_).sum()), int((mz & b_).sum())
            r_[tag] = round(A_/max(A_+B_, 1)*100, 1)
        r_['목표A'] = {1: 80, 2: 50, 3: 20}[zi]
        out[zn] = r_
    W11R[{102: '화산–엘프(A=화산)', 212: '엘프–늪(A=엘프)', 612: '로비–늪(A=로비)'}[code]] = out
R['W11짝_서명비율'] = W11R
log('비율', {t: {zn: (v['전'], v['후'], v['목표']) for zn, v in RAT[t].items()} for t in TYPES})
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
R['급변_64표본'] = {t: dict(전=jumps(MCA[t], DOM[t] & land), 후=jumps(MCB[t], DOM[t] & land)) for t in TYPES}
log('급변', {t: (v['전']['비율'], v['후']['비율']) for t, v in R['급변_64표본'].items()})
# ---------------- 반점·외딴 덩어리·4×4 격자 ----------------
GRP = np.zeros(32, np.uint8); GRP[1] = 1; GRP[[2, 6, 7, 8, 9]] = 2; GRP[3] = 3; GRP[4] = 4; GRP[5] = 5; GRP[10] = 6
grA, grB = GRP[phA], GRP[phB]
chgcol = chg_floor & ANY & (grA != grB)
SP = {}
for k, nm in ((1, '잔디'), (2, '흙·자갈·습윤토양'), (3, '암반'), (5, '진흙')):
    m = (grB == k) & ANY
    lab, n = ndi.label(m, structure=np.ones((3, 3)))
    sz = np.bincount(lab.ravel()); hc = np.bincount(lab.ravel(), weights=chgcol.ravel()) > 0
    orig = np.bincount(lab.ravel(), weights=((grA == k) & m).ravel())
    D7 = np.add.outer(np.arange(-3, 4)**2, np.arange(-3, 4)**2) <= 9
    op = ndi.binary_opening(m, structure=D7)
    SP[nm] = dict(후_바뀐칸이든_50미만=int(((sz < 50) & hc)[1:].sum()), 후_외딴새덩어리_600미만_원래30미만=int(((sz < 600) & hc & (orig < 0.3*sz))[1:].sum()),
                  후_바뀐칸중_폭8미만띠=int((m & ~op & chgcol).sum()))
lapF = ndi.gaussian_filter(gA.astype(np.float32), 2.0)-ndi.gaussian_filter(gA.astype(np.float32), 6.0)
g3 = ndi.gaussian_filter(gA.astype(np.float32), 2.5); gz_, gx_ = np.gradient(g3); slope3 = np.hypot(gx_, gz_); del gz_, gx_
m = (grB == 3) & ANY; lab, n = ndi.label(m, structure=np.ones((3, 3)))
anchor = (grA == 3) | (lapF > 1.5) | (slope3 >= 0.9)
okr = np.bincount(lab.ravel(), weights=(anchor & m).ravel()) > 0; hcr = np.bincount(lab.ravel(), weights=chgcol.ravel()) > 0
SP['암반']['기존바위·능선·절벽에_안닿은_새덩어리'] = int((~okr & hcr)[1:].sum())
m = (grB == 5) & ANY; lab, n = ndi.label(m, structure=np.ones((3, 3)))
okm = np.bincount(lab.ravel(), weights=((grA == 5) & m).ravel()) > 0; hcm = np.bincount(lab.ravel(), weights=chgcol.ravel()) > 0
SP['진흙']['기존진흙에_안닿은_새덩어리'] = int((~okm & hcm)[1:].sum())
SP['진흙']['새진흙_물가8칸밖'] = int((chgcol & (phB == 5) & (dwA > 8) & (grA != 5) & ~ndi.binary_dilation(phA == 5, iterations=14)).sum())
def grid_ratio(mask):
    gb = gidB
    a = mask[:, :-1] & mask[:, 1:]; diff = gb[:, :-1] != gb[:, 1:]
    xs = np.arange(W-1)[None, :]; cross = ((xs+1) % 4 == 0)
    rc = diff[a & cross].mean() if (a & cross).any() else np.nan; ri = diff[a & ~cross].mean() if (a & ~cross).any() else np.nan
    return [round(float(rc), 3), round(float(ri), 3), round(float(rc/max(ri, 1e-6)), 2)]
SP['4x4격자_새칸(경계쌍·안쪽쌍·비)'] = {nm: grid_ratio(chgcol & (grB == k)) for k, nm in ((2, '흙·자갈·습윤토양'), (3, '암반'))}
R['반점'] = SP
log('반점', SP)
# ---------------- 직선(수관 걷은 지면, 도메인 테두리·이음선 포함) ----------------
LOGB = np.array([('_log' in n or '_wood' in n) for n in names])
def ground(gid_, cov_, gr_):
    trunk_ = LOGB[cov_]
    unk = trunk_ | ((gid_ == names.index('dirt')) & ndi.binary_dilation(trunk_, iterations=1))
    return fill_under(gr_, unk)
mchk = ndi.binary_dilation(ANY, iterations=2) & land
cA = ground(gidA, covA, grA); cB = ground(gidB, covB, grB)
n16, l16, m16 = straight_new(cA, cB, mchk, L=16, tol=0); n32, l32, m32 = straight_new(cA, cB, mchk, L=32, tol=1); nref, lref, mref = straight_new(cA, cB, mchk, L=16, tol=1)
STR = dict(정확16이상_새로=n16, 흔들1칸32이상_새로=n32, 참고_흔들1칸16이상=nref, 목록=(l16+l32)[:40], 참고목록=lref[:60])
for t in TYPES:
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
for t in TYPES: STR[t]['바이옴직선64이상_전·최장'] = bio_runs(bioA, DOM[t]); STR[t]['바이옴직선64이상_후·최장'] = bio_runs(bioB, DOM[t])
R['직선'] = STR
log('직선', {k: v for k, v in STR.items() if '목록' not in k})
# ---------------- 나무 ----------------
def trees(gid, cov, tid, nms):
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
def trees_in(gid, cov, tid):
    g2 = np.where(box, gid, 0); c2 = np.where(box, cov, 0)
    return trees(g2, c2, tid, names)
txA, tzA, lgA, crA = trees_in(gidA, covA, tidA); txB, tzB, lgB, crB = trees_in(gidB, covB, tidB)
np.savez_compressed(ED/'03-2B2_나무_저장후.npz', x=txB, z=tzB, log=lgB, crown=crB)
baseA = tree_base([names[i] for i in lgA]); baseB = tree_base([names[i] for i in lgB])
TR = {}
for t in TYPES:
    out = {}
    for zi, zn in ((1, '예고대'), (2, '혼합대'), (3, '진입대')):
        r_ = {}
        for tag, tx, tz, bs, cr, dw in (('전', txA, tzA, baseA, crA, dwA), ('후', txB, tzB, baseB, crB, dwB)):
            s = DOM[t][tz, tx] & (zone_of(pc[tz, tx]) == zi)
            cl = tree_cls(t, bs[s], cr[s], dw[tz[s], tx[s]] <= 6); cl = cl[cl > 0]
            c_ = np.bincount(cl, minlength=4)[1:]
            r_[tag+'_그루'] = int(c_.sum()); r_[tag] = [round(x/max(c_.sum(), 1)*100, 1) for x in c_]
        r_['목표'] = list(TREE_T[t][zi-1]); r_['차'] = [round(a-b, 1) for a, b in zip(r_['후'], r_['목표'])]
        out[zn] = r_
    TR[t] = out
TR['분류이름'] = TREE_NAME
TR['그루수_도메인(수관 있는 것)'] = dict(전=int((ANY[tzA, txA] & crA).sum()), 후=int((ANY[tzB, txB] & crB).sum()))
for t, nm in (('LE', 'W4'), ('ES', 'W7·W11엘프늪')):
    TR[f'{nm}_짙은참나무_그루'] = dict(전=int((DOM[t][tzA, txA] & (baseA == 'dark_oak') & crA).sum()), 후=int((DOM[t][tzB, txB] & (baseB == 'dark_oak') & crB).sum()))
APP = json.loads((QA/'03-2B2_적용_기록.json').read_text(encoding='utf8')); rs = APP['리전']
TR['교체'] = dict(설계교체=sum(1 for s in Jd['교체'] if s['i'] >= 0), 설계새로심음=sum(1 for s in Jd['교체'] if s['i'] < 0),
                지움=sum(v.get('나무_지움', 0) for v in rs.values()), 심음=sum(v.get('나무_심음', 0) for v in rs.values()),
                자리없어되돌림=sum(v.get('나무_자리없어되돌림', 0) for v in rs.values()), 새로심음=sum(v.get('새나무_심음', 0) for v in rs.values()),
                새나무건너뜀=sum(v.get('새나무_건너뜀', 0) for v in rs.values()), 주의='리전 경계에 걸친 교체 나무는 양쪽 리전에서 한 번씩 센다')
TR['교체상자_3D'] = dict(수관없는잎_전=sum(v['수관없는잎_전후'][0] for v in rs.values()), 수관없는잎_후=sum(v['수관없는잎_전후'][1] for v in rs.values()),
                       잎없는줄기_전=sum(v['잎없는줄기_전후'][0] for v in rs.values()), 잎없는줄기_후=sum(v['잎없는줄기_전후'][1] for v in rs.values()))
R['나무'] = TR
log('나무', TR['그루수_도메인(수관 있는 것)'], TR['교체'], TR['교체상자_3D'])
# ---------------- 전환선 겹침·순서 ----------------
bn = np.array(bnames, dtype=object)
BA = {'VE': (('forest', 'windswept_hills', 'plains'), ('pale_garden',)), 'LE': (('plains',), ('forest',)), 'ES': (('forest', 'plains'), ('swamp',)), 'LS': (('forest', 'plains'), ('swamp',))}
ORD = {}
for t in TYPES:
    out = {}
    for tag, bio_, mc in (('전', bioA, MCA[t]), ('후', bioB, MCB[t])):
        a_, b_ = BA[t]; bz = bn[bio_]
        bidx = np.where(np.isin(bz, b_), 1.0, np.where(np.isin(bz, a_), 0.0, 0.5))
        out[tag] = trans_overlap(mc, bidx, DOM[t] & land)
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
            pf, pb = prof(fv), prof(bidx)
            out['재질_시작15·중앙50'] = [cross(pf, 0.15), cross(pf, 0.5)]; out['바이옴_중앙50'] = cross(pb, 0.5)
    ORD[t] = out
R['전환선_재질–바이옴_겹침'] = ORD
log('전환선', ORD)
# ---------------- 창백한 정원 ----------------
paleA = (bn[bioA] == 'pale_garden') & DOM['VE']; paleB = (bn[bioB] == 'pale_garden') & DOM['VE']
lfB = np.array([('leaves' in n) and ('spruce' not in n) for n in names])
canB = lfB[tidB] & (topB > gB+1)
dcan = ndi.distance_transform_edt(~canB)
newp = paleB & ~paleA
p4 = (bn[bioB] == 'pale_garden')[2::4, 2::4]
lab, n = ndi.label(p4); sz = np.bincount(lab.ravel()); isl = (sz < 48); isl[0] = False
hasnew = np.bincount(lab.ravel(), weights=newp[2::4, 2::4].ravel()) > 0
R['창백한정원'] = dict(전_열=int(paleA.sum()), 후_열=int(paleB.sum()), 새로바뀐열=int(newp.sum()), 새열중_p066미만=int((newp & (pc < 0.66)).sum()), 새열중_p070미만=int((newp & (pc < 0.70)).sum()),
                     새열중_활엽수관8칸안=int((newp & (dcan <= 8)).sum()), 새열중_활엽잎최상단=int((newp & canB).sum()), 섬28미만_새것포함=int((isl & hasnew)[1:].sum()))
log('창백한정원', R['창백한정원'])
# 바이옴 반점: 도메인 안 4×4칸 바이옴 덩어리 중 48칸(≈28×28블록) 미만이면서 이번에 바뀐 칸이 든 것
b4 = bioB[2::4, 2::4]; d4 = dBio[2::4, 2::4]; a4 = ANY[2::4, 2::4]
nis = 0; isl_list = []
for bv in np.unique(b4[a4]):
    lab, n = ndi.label((b4 == bv) & a4); sz = np.bincount(lab.ravel()); hc = np.bincount(lab.ravel(), weights=d4.ravel()) > 0
    k = np.nonzero((sz < 48) & hc)[0]; k = k[k > 0]
    nis += len(k)
    for kk in k[:10]:
        zz, xx = np.nonzero(lab == kk); isl_list.append([bnames[bv], int(sz[kk]), int(xx.mean()*4), int(zz.mean()*4)])
R['바이옴반점_48칸미만_바뀐칸포함'] = dict(개수=nis, 예=isl_list[:20])
log('바이옴 반점', nis)
# ---------------- 바닥–바이옴 날씨 ----------------
SNOWYB = ['snowy_plains', 'snowy_taiga', 'frozen_peaks', 'snowy_slopes', 'frozen_river', 'ice_spikes', 'grove', 'jagged_peaks', 'snowy_beach', 'frozen_ocean']
snowfloor = phB == 4; coldB = np.isin(bn[bioB], SNOWYB)
R['날씨'] = dict(눈얼음바닥위_비바이옴_새로=int((snowfloor & ~coldB & (dBio | chg_floor)).sum()), 추운바이옴안_새잔디=int((coldB & (phB == 1) & (phA != 1)).sum()),
                도메인_눈얼음바닥=int((snowfloor & ANY).sum()))
R['바뀐열_최고지면Y'] = int(gB[chg_floor].max()) if chg_floor.any() else None
np.savez_compressed(ED/'03-2B2_검수.npz', chg_floor=chg_floor, chg_any=chg_any, dbio=dBio, dtop=dTop, str16=m16, str32=m32, strref=mref)
(QA/'03-2B2_검수.json').write_text(json.dumps(R, ensure_ascii=False, indent=1, default=int), encoding='utf8')
log('끝')
