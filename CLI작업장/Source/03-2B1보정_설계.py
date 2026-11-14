"""03-2B1 보정 설계(월드 쓰기 없음). 근거: review/claude/03-2B1_검토.md 문제 1–5.
0011 설계(Editing/03-2B1_설계.npz·json)에서 나무 교체(SWAP)·관문 지형(GH·GM)·바이옴(창백한 정원 외)은 그대로 쓰고, 바닥 배분을 다시 한다.
바꾼 것
 1 북쪽 해안(Z<330, TT·TW) 바닥 변경 없음 + 그 테두리에서 32블록 굽은 완충. 암반 윤곽은 사면 경사(σ4)·능선·기존 바위를 따르고,
   지름 7 원 열기 대신 '열기 핵에서 3칸 안의 원래 윤곽'만 남김(원·아령 모양 방지). 기존 암반·능선·절벽(경사 0.9+)에 닿지 않은 새 암반 덩어리는 없앰.
 2 직선 원인 제거: (a) W 마스크가 지역 본체(own)·다른 유형 도메인과 맞닿는 곧은 선에 완충이 없었다 → 32블록 굽은 완충
   (b) p 0.05칸마다 '잠긴 칸까지 포함한 칸 전체 목표'를 자유 칸에 몰아 채워 칸 경계(곧은 p 등치선)에서 녹음량이 뛰었다 → 칸마다 잠기지 않은 칸 안에서만 목표,
       칸별 점수 문턱을 p에 따라 연속 보간, p에 큰 노이즈(±0.05)  (c) 완충 문턱 노이즈 U가 8×8칸 계단 → 블록 단위 매끄러운 노이즈
   (d) 점수장·p를 ±9블록 굽은 노이즈로 비틂(곧은 지형선 따라가기 방지)  (e) 폭 5 미만 띠 메움, 600칸 미만 외딴 새 덩어리 없앰
   (f) 수관 걷은 지면 재질로 새 직선(정확 16칸·±1칸 32칸) 검사, 남으면 둘레 되돌림
 3 모든 노이즈를 4×4 반복 대신 블록 단위 매끄러운 노이즈로(암반 혼합 4×4 격자 제거). 암반 판단은 σ2.5 사면 규모 + 띠 두께 검사(계단 단 띠 방지)
 4 창백한 정원: VT 중 p(+굽은 흔들림)<0.3 이면서 황혼 활엽 수관(숲 덩어리)에서 8블록 밖만. 28×28 미만 섬 없앰
 5 관문: 1:1보다 가파른 칸(이웃 단차 2 이상 또는 2칸 단차 3 이상)·원래 암반 칸은 주변 암반(돌·안산암·조약돌), 자갈 안 씀
출력: Editing/03-2B1보정_설계.npz·json, QA/03-2B1보정_설계수치.json, Preview/03-2B1보정_설계확인_*.png
실행: python -I Source/03-2B1보정_설계.py"""
import sys, json, time
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import numpy as np
from scipy import ndimage as ndi
from scipy.special import ndtr
from b21_접경 import *
ED = WS/'Editing'; QA = WS/'QA'; PV = WS/'Preview'; ROOT = WS.parent
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
Z0 = np.load(ED/'03-2B1_설계.npz'); J0 = json.loads((ED/'03-2B1_설계.json').read_text(encoding='utf8'))
ph = Z0['ph']; locked = Z0['locked']; TYPEMAP = Z0['typemap']; GH = Z0['gh']; GM = Z0['gm']; BIOT0 = Z0['biot']
d = np.load(ED/'03-2A_판독.npz'); g = d['g'].astype(np.int32); gid = d['gid'].astype(np.int32); cov = d['cov'].astype(np.int32); fl = d['fl']
tidA = d['tid'].astype(np.int32); topA = d['top'].astype(np.int32)
names = json.loads((ED/'03-2A_블록이름.json').read_text(encoding='utf8'))
M = np.load(ED/'03-2A_측정.npz'); p = M['p'].astype(np.float32); own = M['own']; pair = M['pair']
Dg = np.load(ED/'03-2A_진단.npz'); core = Dg['core31']; chg9 = Dg['chg9']
T = np.load(ED/'03-2A_나무.npz')
wz = np.load(ROOT/'통합월드_W07/Editing/01_W구역_W05.npz')['mask']
H, W = g.shape
water = fl > g; land = ~water
AM = allow_mask()
DOM = domains(wz, pair); ANY = DOM['TT'] | DOM['TW'] | DOM['VT']
ph_chk, isgrav = phys_map(gid, cov, names)
assert (ph_chk == ph).all()
NI = {n: i for i, n in enumerate(names)}
LOGN = np.array([('_log' in n or '_wood' in n or n == 'mushroom_stem') for n in names])
LEAFN = np.array(['leaves' in n for n in names]); SPRL = np.array(['spruce_leaves' in n for n in names])
PLANTN = np.array([n in ('short_grass', 'tall_grass', 'fern', 'large_fern', 'dandelion', 'poppy', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'allium',
                         'blue_orchid', 'red_tulip', 'orange_tulip', 'white_tulip', 'pink_tulip', 'bush', 'firefly_bush', 'leaf_litter', 'snow',
                         'short_dry_grass', 'tall_dry_grass', 'dead_bush', 'sweet_berry_bush', 'pink_petals', 'wildflowers', 'lily_of_the_valley') for n in names])
trunk = LOGN[cov]
locked_floor = locked | chg9
# ---------------- 노이즈(블록 단위, 격자 없음) ----------------
rng = np.random.default_rng(32131)
def snoise(sig):
    if sig < 3:
        a = ndi.gaussian_filter(rng.standard_normal((H, W)).astype(np.float32), sig)
    else:
        a = ndi.gaussian_filter(rng.standard_normal((H//4+2, W//4+2)).astype(np.float32), sig/4)
        a = ndi.zoom(a, 4, order=3)[:H, :W]
    a -= a.mean(); a /= a.std()+1e-9
    return a.astype(np.float32)
NR = snoise(3.0)      # 암반 윤곽 흔들림
NS = snoise(10.0)     # 눈 점수
NL = snoise(24.0)     # 큰 덩어리
NB = snoise(1.6)      # 블록 섞기(굽은 얼룩 4–8칸)
NP = snoise(20.0)     # p 흔들림
NU = snoise(16.0)     # 완충 문턱
NG = snoise(2.0)      # 풀 덮개
NF = snoise(2.5)      # 숲 덩어리 테두리
log('노이즈')
# ---------------- 지형 장 ----------------
gf = g.astype(np.float32)
gs = ndi.gaussian_filter(gf, 1.5); gz_, gx_ = np.gradient(gs); slope = np.hypot(gx_, gz_)
northF = np.clip(gz_/(slope+1e-3), -1, 1)*np.clip(slope*4, 0, 1)
del gs, gz_, gx_
g3 = ndi.gaussian_filter(gf, 2.5); gz_, gx_ = np.gradient(g3); slope3 = np.hypot(gx_, gz_); del gz_, gx_
lapF = ndi.gaussian_filter(gf, 2.0)-ndi.gaussian_filter(gf, 6.0)
gL = ndi.gaussian_filter(gf, 6); gz_, gx_ = np.gradient(gL); slopeL = np.hypot(gx_, gz_)
northL = np.clip(gz_/(slopeL+1e-3), -1, 1)*np.clip(slopeL*5, 0, 1); del gz_, gx_
lapL = ndi.gaussian_filter(gf, 4)-ndi.gaussian_filter(gf, 16)
drock = ndi.distance_transform_edt(ph != 3).astype(np.float32)
log('지형장')
# ---------------- 완충(굽은 경계) ----------------
NC = np.zeros((H, W), bool); NC[:330] = True; NC &= (TYPEMAP == 1) | (TYPEMAP == 2)        # 문제 1: 03-1에서 게임 확인을 마친 북쪽 해안
seam = np.zeros((H, W), bool)
for t in TYPES: seam |= DOM[t] & ndi.binary_dilation(ANY & ~DOM[t], iterations=1)
FS64 = (~ANY & (own == 0) & land) | ~AM | core | chg9
FS32 = (own > 0) | seam | NC
NW = np.clip(3*snoise(4.0), -6, 6)    # 완충 거리 흔들림(±6블록): 거리 등치선이 테두리와 나란한 곧은 선이 되지 않게. 테두리 바로 옆(최소 0–12칸)은 늘 그대로
S_ = np.minimum(np.clip((ndi.distance_transform_edt(~FS64)-6+NW)/64, 0, 1), np.clip((ndi.distance_transform_edt(~FS32)-6+NW)/32, 0, 1)).astype(np.float32)
S_[FS64 | FS32] = 0; del NW
U = ndtr(NU).astype(np.float32)
FADE_OK = S_ > U
log('완충')
# ---------------- 나무(0011 교체 그대로) ----------------
SWAP = J0['교체']
tx, tz = T['x'], T['z']
tkind = tree_kind([names[i] for i in T['log']]); crowned = T['leaf'] >= 0
newkind = tkind.copy()
for s_ in SWAP: newkind[s_['i']] = s_['새']
def disk(r):
    y, x = np.mgrid[-r:r+1, -r:r+1]; return x*x+y*y <= r*r
cs = np.zeros((H, W), np.float32); cb = np.zeros((H, W), np.float32)
np.add.at(cs, (tz[crowned & (newkind == 2)], tx[crowned & (newkind == 2)]), 1)
np.add.at(cb, (tz[crowned & (newkind == 1)], tx[crowned & (newkind == 1)]), 1)
def stand(pts):
    dn = ndi.gaussian_filter(pts, 6)*(2*np.pi*36)
    m = (dn+0.5*NF) >= 3.0
    m = ndi.binary_closing(m, structure=disk(2))
    lab, n = ndi.label(m); sz = np.bincount(lab.ravel()); sz[0] = 0
    return (sz >= 120)[lab]
can_s = stand(cs); can_b = stand(cb)
# ---------------- 바닥 배분(칸마다 잠기지 않은 칸 안에서만 목표) ----------------
STRWALL = ndi.binary_dilation(Dg['wmap'], iterations=6)
# 암반: σ4 사면 규모 경사(계단 단 간격보다 넓게 봐서 단마다 띠가 생기지 않게) + 블록 단위 문턱 흔들림
g4 = ndi.gaussian_filter(gf, 4.0); gz_, gx_ = np.gradient(g4); slope4 = np.hypot(gx_, gz_); del gz_, gx_, g4
thr = 0.5+0.08*NR
rock_ok = ((slope4 >= thr) | ((lapF > 1.2) & (slope4 >= 0.3)) | ((drock <= 2) & (slope4 >= 0.3))) & ~STRWALL
rock_s = 2*np.clip(slope4-0.3, 0, 1.5)+0.6*np.clip(lapF/3, 0, 1)+0.3*np.clip((g3-100)/60, 0, 1)+0.5*(drock <= 3)+0.25*NR
snow_s = 1.0*northL+0.15*northF+0.9*np.clip((gL-95)/45, -1, 1.5)+0.35*np.clip(-lapL/3, 0, 1)+0.35*NS+0.25*NL+0.5*(ph == 4)
pq = np.clip(p+0.05*NP, 0, 1)
# 점수장 비틀기(±9블록 안팎 굽은 노이즈): 원래 지형의 곧은 꺾임선(옛 캔버스 단)·곧은 p 등치선을 그대로 따라가는 경계를 굽힌다
WZ = 9*snoise(5.0); WX = 9*snoise(5.0)
def warp(a, order=1):
    out = np.empty((H, W), np.float32); xs = np.arange(W, dtype=np.float32)
    for z0_ in range(0, H, 400):
        z1_ = min(z0_+400, H); zz_ = np.arange(z0_, z1_, dtype=np.float32)[:, None]
        cz_ = np.clip(zz_+WZ[z0_:z1_], 0, H-1); cx_ = np.clip(xs[None, :]+WX[z0_:z1_], 0, W-1)
        out[z0_:z1_] = ndi.map_coordinates(a.astype(np.float32), [cz_, cx_], order=order, mode='nearest') if False else \
            ndi.map_coordinates(a[max(int(cz_.min()), 0):int(cz_.max())+2].astype(np.float32), [cz_-max(int(cz_.min()), 0), cx_], order=order, mode='nearest')
    return out
rock_ok = warp(rock_ok, 0) > 0.5; rock_s = warp(rock_s); snow_s = warp(snow_s); pq = np.clip(warp(pq), 0, 1)
del WZ, WX
log('비틀기')
newph = ph.copy()
SHORT = {}
CEN = (np.arange(20)+0.5)/20
# 칸(p 0.05)마다 '잠기지 않은 칸' 안에서 목표 칸 수를 정하고 그 점수 문턱을 구한 뒤, 문턱을 p에 따라 연속 보간해 고른다.
# (칸마다 상위 n칸을 따로 고르면 점수가 고른 평지에서 칸 경계 = 곧은 p 등치선을 따라 한쪽 전부 눈, 한쪽 전부 잔디가 된다 — 문제 2의 원인)
for t in TYPES:
    dom = DOM[t] & land & (ph > 0)
    base_ = dom & ~locked_floor
    el = base_ & (ph != 3)
    tgts = FLOOR_T[t]
    bidx = np.minimum((pq*20).astype(np.int32), 19)
    Nb = np.bincount(bidx[base_], minlength=20).astype(np.float64)
    rex = np.bincount(bidx[base_ & (ph == 3)], minlength=20).astype(np.float64)       # 잠기지 않은 기존 암반(그대로 둠)
    ez, ex = np.nonzero(el)
    bi = bidx[ez, ex]; pc = pq[ez, ex]
    cur = ph[ez, ex]; tr = trunk[ez, ex]
    rk = rock_ok[ez, ex] & ~tr; rs = rock_s[ez, ex]; ss = snow_s[ez, ex]
    fr_ok = can_s[ez, ex] | (cur == 2)
    fs = 1.0*can_s[ez, ex]+0.4*(cur == 2)+0.2*NB[ez, ex]
    new = np.where(cur == 4, 1, cur).astype(np.uint8)
    free = np.ones(len(ez), bool)
    def alloc(score, cand, want, val):
        thr = np.full(20, np.inf)
        for b in range(20):
            c = cand & free & (bi == b); n = int(round(max(want[b], 0)))
            if n == 0 or not c.any(): continue
            sc = np.sort(score[c])[::-1]; thr[b] = sc[min(n, len(sc))-1]
        hi = float(score.max())+1 if len(score) else 1.0
        thr = np.where(np.isfinite(thr), thr, hi)
        sel = cand & free & (score >= np.interp(pc, CEN, thr))
        new[sel] = val; free[sel] = False
        return np.bincount(bi[sel], minlength=20).astype(np.float64)
    TG = np.array([[interp3(c, [v[k] for v in tgts])/100 for k in range(len(tgts[0]))] for c in CEN])
    if t == 'TT':
        want3 = TG[:, 2]*Nb-rex
        nR = alloc(rs, rk, np.maximum(want3, 0)*0.5, 3)
        nS = alloc(ss, ~tr, want3-nR, 4)
        nC = alloc(fs, fr_ok, TG[:, 1]*Nb, 2)
        short = [dict(p=round(float(CEN[b]), 3), N=int(Nb[b]), 목표=[round(x*100) for x in TG[b]], 서리토양_부족=int(max(0, round(TG[b, 1]*Nb[b]-nC[b]))),
                      암반눈_부족=int(max(0, round(want3[b]-nR[b]-nS[b])))) for b in range(20) if Nb[b] > 0]
    elif t == 'TW':
        wantR = TG[:, 1]*Nb-rex
        nR = alloc(rs, rk, wantR, 3)
        nS = alloc(ss, ~tr, TG[:, 0]*Nb, 4)
        short = [dict(p=round(float(CEN[b]), 3), N=int(Nb[b]), 목표=[round(x*100) for x in TG[b]], 암반_부족=int(max(0, round(wantR[b]-nR[b]))),
                      눈_부족=int(max(0, round(TG[b, 0]*Nb[b]-nS[b])))) for b in range(20) if Nb[b] > 0]
    else:
        nsig = Nb-np.bincount(bidx[base_ & (ph == 4)], minlength=20)
        wantV = TG[:, 0]*nsig-rex-np.bincount(bi[cur == 2], minlength=20)
        nR = alloc(rs, rk, np.maximum(wantV, 0)*0.6, 3)
        apron = (drock[ez, ex] <= 4) & (slope3[ez, ex] >= 0.3)
        nC = alloc(fs+0.6*apron, fr_ok | apron, wantV-nR, 2)
        new[(cur == 4) & free] = 4
        short = [dict(p=round(float(CEN[b]), 3), N=int(Nb[b]), 목표=[round(TG[b, 0]*100)], 화산재질_부족=int(max(0, round(wantV[b]-nR[b]-nC[b])))) for b in range(20) if Nb[b] > 0]
    newph[ez, ex] = new
    SHORT[t] = short
log('배분')
# 사면 규모로 묶기: 점수 순으로 고른 암반·눈이 잘게 쪼개지지 않게 이웃 다수결(가우스 σ)로 다듬는다(잠기지 않은 칸 안에서만)
ELALL = ANY & land & (ph > 0) & ~locked_floor & (ph != 3) & ~trunk
for k, sg, ok_ in ((3, 1.5, rock_ok | (slope4 >= 0.3)), (4, 2.5, None)):
    mk = newph == k
    sm = ndi.gaussian_filter(mk.astype(np.float32), sg) > 0.5
    if k == 4: sm &= TYPEMAP != 3                                   # 화산–황혼: 눈은 중립(기존만)
    add = ELALL & sm & ~mk & (newph != 3) & (ok_ if ok_ is not None else True)
    rem = ELALL & mk & ~sm & ((TYPEMAP != 3) | (k == 3))
    newph[add] = k
    newph[rem] = np.where(ph[rem] == 4, 1, ph[rem])
log('묶기')
D7 = disk(3); D5 = disk(2)
ELB = ANY & land & (ph > 0) & ~locked_floor & (ph != 3) & ~trunk
def deband(newph, rounds=2):
    # 폭 5 미만 띠(계단 단을 따라 생긴 얇은 암반·눈·잔디 줄, 바뀐 칸 사이에 끼인 원래 재질 줄 포함)를 둘레 다수 재질로 메운다
    for _ in range(rounds):
        ind = np.stack([ndi.gaussian_filter(((newph == k) & ANY).astype(np.float32), 2.0) for k in (1, 2, 3, 4)])
        maj = (np.argmax(ind, axis=0)+1).astype(np.uint8); del ind
        for k in (1, 2, 3, 4):
            m = (newph == k) & ANY
            thin = m & ~ndi.binary_dilation(ndi.binary_opening(m, structure=D5), iterations=1) & ELB
            nearchg = ndi.binary_dilation((newph != ph) & ANY, iterations=4)
            r = thin & nearchg & (maj != k)
            r &= ~((maj == 3) & (slope4 < 0.3)) & ~((maj == 4) & (TYPEMAP == 3) & (ph != 4))
            newph[r] = maj[r]
    return newph
def cleanup(newph, rounds=2):
    for _ in range(rounds):
        newph = deband(newph, 1)
        # 폭 7 미만 띠: 열기 핵에서 3칸 안의 원래(지형) 윤곽만 남김 — 원 모양으로 깎지 않는다
        for k in (1, 2, 3, 4):
            chg = newph != ph
            m = (newph == k) & ANY
            op = ndi.binary_opening(m, structure=D7)
            keep = m & ndi.binary_dilation(op, iterations=3)
            r = m & ~keep & chg
            newph[r] = ph[r]
        chg = newph != ph
        for k in (1, 2, 3, 4):
            m = (newph == k) & ANY
            lab, n = ndi.label(m, structure=np.ones((3, 3)))
            if n == 0: continue
            sz = np.bincount(lab.ravel()); hc = np.bincount(lab.ravel(), weights=chg.ravel()) > 0
            small = (sz < 50) & hc; small[0] = False
            r = small[lab] & chg
            newph[r] = ph[r]
    # 고른 사면 한가운데 홀로 생긴 새 암반 덩어리: 기존 암반·능선(lapF>1.5)·절벽(σ2.5 경사 0.9+) 어느 것에도 닿지 않으면 없앰
    m = (newph == 3) & ANY
    lab, n = ndi.label(m, structure=np.ones((3, 3)))
    if n:
        anchor = (ph == 3) | (lapF > 1.5) | (slope3 >= 0.9)
        ok = np.bincount(lab.ravel(), weights=(anchor & m).ravel()) > 0; ok[0] = True
        r = ~ok[lab] & (newph != ph) & m
        newph[r] = ph[r]
    # 잔디밭·눈밭 한가운데 홀로 생긴 작은 새 덩어리(600칸 미만 ≈ 지름 28 미만, 원래 같은 재질 30% 미만) — 사면 한 면 규모가 아닌 반점은 없앰
    for k in (1, 2, 3, 4):
        m = (newph == k) & ANY
        lab, n = ndi.label(m, structure=np.ones((3, 3)))
        if n == 0: continue
        sz = np.bincount(lab.ravel()); orig = np.bincount(lab.ravel(), weights=((ph == k) & m).ravel()); hc = np.bincount(lab.ravel(), weights=((newph != ph) & m).ravel()) > 0
        iso = (sz < 600) & (orig < 0.3*sz) & hc; iso[0] = False
        r = iso[lab] & (newph != ph)
        newph[r] = ph[r]
    return newph
newph = cleanup(newph)
newph = np.where(FADE_OK, newph, ph)
newph = cleanup(newph)
def straight_revert(newph):
    nrev = 0
    for k in (2, 3, 4):
        chg_ = (newph != ph) & ANY
        lab, n = ndi.label((newph == k) & chg_, structure=np.ones((3, 3)))
        for i, s in enumerate(ndi.find_objects(lab)):
            mm = lab[s] == i+1
            if mm.sum() < 50: continue
            zz, xx = np.nonzero(mm)
            ev = np.sort(np.linalg.eigvalsh(np.cov(np.stack([zz, xx]).astype(np.float64))))
            if ev[0] <= 0: ev[0] = 1e-3
            if np.sqrt(ev[1]/ev[0]) > 5 and 4*np.sqrt(ev[1]) > 60:
                sub = newph[s]; sub[mm] = ph[s][mm]; nrev += int(mm.sum())
    return nrev
NSTRAIGHT = straight_revert(newph)
newph = cleanup(newph)
newph[NC] = ph[NC]
log('직선형 덩어리 되돌림', NSTRAIGHT)
# ---------------- 직선 재질 경계 검사(수관·줄기 칸은 이웃 지면으로 메움) ----------------
from b21보정_직선 import fill_under, straight_new
canopyA = LEAFN[tidA] & (topA > g+1)
unknownA = trunk | ((gid == NI['dirt']) & ndi.binary_dilation(trunk, iterations=1))     # 판독 지면(gid)은 이미 수관 아래 실제 지면 — 줄기 칸·밑동 흙만 메운다
CHG = (newph != ph) & ANY
mchk = ndi.binary_dilation(ANY, iterations=2) & land
c0 = fill_under(ph, unknownA); c1 = fill_under(newph, unknownA & ~CHG)
CHG0 = (Z0['newph'] != ph) & ANY
def straight2(c1):
    """정확한 직선 16칸 이상 + ±1칸 직선 32칸 이상(둘 다 '새로 생긴 것')"""
    n1, l1, m1 = straight_new(c0, c1, mchk, L=16, tol=0); n2, l2, m2 = straight_new(c0, c1, mchk, L=32, tol=1)
    return n1+n2, l1+l2, m1 | m2, (n1, n2)
c10 = fill_under(Z0['newph'], unknownA & ~CHG0)
_, L0, _, N0 = straight2(c10)
N0b = straight_new(c0, c10, mchk, L=16, tol=1)[0]
log('대조: 0011 설계의 새 직선(정확16, ±1칸32, ±1칸16)', N0, N0b, [(q['축'], q['길이'], q['x'], q['z']) for q in L0[:12]])
NSTR, STRL, STRM, NPAIR = straight2(c1)
NSTR1b = straight_new(c0, c1, mchk, L=16, tol=1)[0]
log('보정 1차 새 직선(정확16, ±1칸32, ±1칸16)', NPAIR, NSTR1b, [(q['축'], q['길이'], q['x'], q['z']) for q in STRL[:12]])
NEWPH1 = newph.copy(); NSTR1 = NPAIR
# 새 직선 경계가 있으면 그 둘레 바뀐 칸을 굽은 노이즈 반경(3–7)으로 되돌린다
it = 0
while NSTR and it < 4:
    rad = ndi.distance_transform_edt(~STRM)
    r = CHG & (rad < 5+2*NR)
    newph[r] = ph[r]; newph = cleanup(newph); newph[NC] = ph[NC]
    CHG = (newph != ph) & ANY
    c1 = fill_under(newph, unknownA & ~CHG)
    NSTR, STRL, STRM, NPAIR = straight2(c1); it += 1
NSTRb = straight_new(c0, c1, mchk, L=16, tol=1)[0]
log('새 직선 재질 경계(정확16, ±1칸32)', NPAIR, '참고 ±1칸16', NSTRb, STRL[:6], '반복', it)
log('바뀌는 열', int(CHG.sum()))
# ---------------- 블록 지정 ----------------
KEYS = list(J0['KEYS'])
def K(s):
    if s not in KEYS: KEYS.append(s)
    return KEYS.index(s)
GR, GRS = K('minecraft:grass_block[snowy=false]'), K('minecraft:grass_block[snowy=true]')
POD, CD, GRV = K('minecraft:podzol[snowy=false]'), K('minecraft:coarse_dirt'), K('minecraft:gravel')
STN, AND, COB = K('minecraft:stone'), K('minecraft:andesite'), K('minecraft:cobblestone')
SB, SMB, TUF, BAS, BLK = K('minecraft:snow_block'), K('minecraft:smooth_basalt'), K('minecraft:tuff'), K('minecraft:basalt[axis=y]'), K('minecraft:blackstone')
SN1, SG, LIT = K('minecraft:snow[layers=1]'), K('minecraft:short_grass'), K('minecraft:leaf_litter[facing=north,segment_amount=3]')
FERN = K('minecraft:fern')
NEWTOP = np.zeros((H, W), np.uint8); NEWCOV = np.zeros((H, W), np.uint8)
def qmix(mask, vals, cuts, nz=NB):
    q = nz[mask]; r = np.argsort(np.argsort(q))/max(len(q), 1)
    out = np.full(len(q), vals[-1], np.uint8); acc = 0
    for v, c in zip(vals[:-1], cuts):
        acc += c; out[(r < acc) & (out == vals[-1])] = v
    return out
vt = TYPEMAP == 3
m = CHG & (newph == 1); NEWTOP[m] = GR
m = CHG & (newph == 2) & can_s & ~vt; NEWTOP[m] = POD
m = CHG & (newph == 2) & ~(can_s & ~vt); NEWTOP[m] = qmix(m, [CD, GRV], [0.65])
m = CHG & (newph == 3) & ~vt; NEWTOP[m] = qmix(m, [STN, AND, COB], [0.50, 0.35])
m = CHG & (newph == 3) & vt; NEWTOP[m] = qmix(m, [STN, TUF, SMB, BAS, BLK], [0.50, 0.20, 0.15, 0.10])
snewm = newph == 4
margin = snewm & ndi.binary_dilation(~snewm, iterations=2)
m = CHG & snewm & margin; NEWTOP[m] = GRS
m = CHG & snewm & ~margin; NEWTOP[m] = SB
cov_plant = PLANTN[cov]; cov_air = cov == 0
m = CHG & snewm & (cov_air | cov_plant); NEWCOV[m] = SN1
mm = CHG & snewm & ~margin & (cov_air | cov_plant) & (NB < 0.0); NEWCOV[mm] = 1
m = CHG & np.isin(newph, (2, 3)) & cov_plant; NEWCOV[m] = 1
melt = CHG & (newph == 1) & (ph == 4)
m = melt & (cov == NI.get('snow', -1)); NEWCOV[m] = 1
gq = melt & (NG > 1.0) & (cov_air | (cov == NI.get('snow', -1))); NEWCOV[gq] = np.where(TYPEMAP[gq] == 1, FERN, SG)
litm = can_b & ANY & ~locked & ((ph == 1) & (newph == 1)) & cov_air & (((TYPEMAP == 1) & (p < 0.5)) | ((TYPEMAP == 3) & (p > 0.5))) & FADE_OK & ~NC
q = NB[litm]; r_ = np.argsort(np.argsort(-q))/max(len(q), 1)
lz, lx = np.nonzero(litm); sel_ = r_ < 0.3
NEWCOV[lz[sel_], lx[sel_]] = LIT
log('블록 지정', 'top', int((NEWTOP > 0).sum()), 'cov', int((NEWCOV > 0).sum()))
# ---------------- 바이옴: 창백한 정원만 축소 ----------------
BN0 = J0['바이옴']; ipale = BN0.index('minecraft:pale_garden')
B1 = np.load(ED/'03-2B1_저장후판독.npz'); nB1 = json.loads((ED/'03-2B1_저장후_블록이름.json').read_text(encoding='utf8'))
lfB = np.array([('leaves' in n) and ('spruce' not in n) for n in nB1])     # 황혼 활엽(참나무·짙은참나무·자작) 잎 — 나무는 0011과 같음
canopyB = lfB[B1['tid']] & (B1['top'].astype(np.int32) > B1['g'].astype(np.int32)+1)
dcan = ndi.distance_transform_edt(~canopyB)
F4 = dcan.reshape(H//4, 4, W//4, 4).min(axis=(1, 3)) > 8          # 4×4칸 16열 모두가 활엽 수관에서 8칸 밖
del B1, dcan
P4 = (p+0.04*NP)[2::4, 2::4]
pale0 = BIOT0 == ipale
pale = pale0 & (P4 < 0.3) & F4
lab, n = ndi.label(pale); sz = np.bincount(lab.ravel()); isl = sz < 48; isl[0] = False
pale &= ~isl[lab]
BIOT = BIOT0.copy(); BIOT[pale0 & ~pale] = -1
# 되돌린 뒤 남은 다른 새 바이옴 섬(48칸 미만) 정리는 0011과 같다(창백한 정원 외 변경 없음)
log('창백한 정원 4×4칸', int(pale0.sum()), '→', int(pale.sum()))
# ---------------- 관문 재질(문제 5) ----------------
GH_full = np.where(GM, GH, g)
dmax = np.zeros((H, W), np.int16)
for sh in ((1, 0), (-1, 0), (0, 1), (0, -1)):
    dmax = np.maximum(dmax, (GH_full-np.roll(GH_full, sh, (0, 1))).astype(np.int16))
d2 = np.zeros((H, W), np.int16)
for ax in (0, 1):
    d2 = np.maximum(d2, np.abs(np.roll(GH_full, 1, ax)-np.roll(GH_full, -1, ax)).astype(np.int16))
GTOP = np.zeros((H, W), np.uint8)
grock = GM & ((dmax >= 2) | (d2 >= 3) | ((ph != 1) & (ph != 4)))
GTOP[grock] = qmix(grock, [STN, AND, COB], [0.55, 0.30])
gg1 = GM & ~grock; GTOP[gg1] = np.where(ph[gg1] == 4, SB, GR)
log('관문 칸', int(GM.sum()), '암반', int(grock.sum()), '잔디·눈', int(gg1.sum()))
# ---------------- 리전 ----------------
def regions_of(mask):
    zz, xx = np.nonzero(mask); return {f'r.{a}.{b}.mca' for a, b in set(zip((xx//512).tolist(), (zz//512).tolist()))}
touch = (NEWTOP > 0) | (NEWCOV > 0) | GM
tb = np.zeros((H, W), bool)
for s_ in SWAP: tb[max(s_['z']-8, 0):s_['z']+9, max(s_['x']-8, 0):s_['x']+9] = True
bfull = np.repeat(np.repeat(BIOT >= 0, 4, 0), 4, 1)[:H, :W]
REGS = sorted(regions_of(touch | tb | bfull))
bad = [r for r in REGS if r[:-4] not in ALLOW]
assert not bad, bad
log('리전', len(REGS))
# ---------------- 수치 ----------------
isgrav_n = isgrav.copy(); isgrav_n[CHG] = NEWTOP[CHG] == GRV
SIM = {}
for t in TYPES:
    dom = DOM[t] & land
    SIM[t] = dict(현재=zone_table(t, meas_cls(t, ph, isgrav), dom, p, land), 설계후=zone_table(t, meas_cls(t, newph, isgrav_n), dom, p, land),
                  바뀌는열=int((CHG & DOM[t]).sum()), 부족=SHORT[t])
spots = {}
for k, nm in ((2, '서리토양'), (3, '암반'), (4, '눈')):
    lab, n = ndi.label((newph == k) & ANY, structure=np.ones((3, 3)))
    sz = np.bincount(lab.ravel()); hc = np.bincount(lab.ravel(), weights=CHG.ravel()) > 0
    spots[nm] = int(((sz < 50) & hc)[1:].sum())
GATES = json.loads((QA/'03-2B1_설계수치.json').read_text(encoding='utf8'))['관문']
R = dict(근거='review/claude/03-2B1_검토.md', 시뮬레이션=SIM, 반점=spots, 새직선_정확16·흔들32=NPAIR, 참고_흔들16=NSTRb, 대조_0011설계=dict(정확16·흔들32=N0, 흔들16=N0b), 보정1차=dict(정확16·흔들32=NSTR1, 흔들16=NSTR1b), 새직선목록=STRL[:30], 직선되돌림반복=it, 직선형덩어리되돌림=NSTRAIGHT,
         북쪽해안_바뀐열=int((CHG & NC).sum()), 창백한정원_4x4=[int(pale0.sum()), int(pale.sum())],
         바이옴={nm: int((BIOT == i).sum()) for i, nm in enumerate(BN0)}, 관문=GATES, 관문재질=dict(암반=int(grock.sum()), 잔디눈=int(gg1.sum())),
         리전=REGS, 나무교체=len(SWAP), 바뀌는열=int(CHG.sum()),
         덮개=dict(낙엽깔개=int((NEWCOV == LIT).sum()), 눈층=int((NEWCOV == SN1).sum()), 지움=int((NEWCOV == 1).sum())))
(QA/'03-2B1보정_설계수치.json').write_text(json.dumps(R, ensure_ascii=False, indent=1, default=int), encoding='utf8')
np.savez_compressed(ED/'03-2B1보정_설계.npz', newph=newph, ph=ph, chg=CHG, newtop=NEWTOP, newcov=NEWCOV, gh=GH, gm=GM, gtop=GTOP, biot=BIOT, typemap=TYPEMAP,
                    fade=S_.astype(np.float16), locked=locked, newph1=NEWPH1)
(ED/'03-2B1보정_설계.json').write_text(json.dumps(dict(KEYS=KEYS, 바이옴=BN0, 교체=SWAP, 리전=REGS), ensure_ascii=False), encoding='utf8')
for t in TYPES:
    print(t, TNAME[t], {zn: (SIM[t]['현재'][zn]['값'], SIM[t]['설계후'][zn]['값'], SIM[t]['설계후'][zn]['목표']) for zn in ('예고대', '혼합대', '진입대')})
print('반점', spots)
# ---------------- 설계 확인 그림(문제 위치, 위 = 0011 설계, 아래 = 보정 설계) ----------------
from PIL import Image
COL = {0: (90, 90, 90), 1: (96, 160, 64), 2: (130, 98, 62), 3: (128, 128, 132), 4: (240, 244, 250)}
old = Z0['newph']
def render(phm, box):
    x0, z0, x1, z1 = box
    a = phm[z0:z1, x0:x1]; img = np.zeros(a.shape+(3,), np.float32)
    for k, c in COL.items(): img[a == k] = c
    img[water[z0:z1, x0:x1]] = (52, 90, 170)
    hs = gf[z0:z1, x0:x1]; sh = np.clip(1+0.06*(np.roll(hs, 1, 0)-hs)+0.06*(np.roll(hs, 1, 1)-hs), 0.7, 1.25)
    img = img*sh[..., None]
    out_ = ~ANY[z0:z1, x0:x1]; img[out_] *= 0.5
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).resize(((x1-x0)*2, (z1-z0)*2), Image.NEAREST)
BOXES = {'1_북해안': (3850, 40, 4450, 330), '2_W3서쪽': (3900, 1200, 4250, 1330), '3_W2남쪽': (3750, 1200, 4000, 1310),
         '4_W11화산': (1700, 1850, 1950, 1960), '5_W2서쪽': (3480, 560, 3900, 1000)}
for nm, box in BOXES.items():
    a = render(old, box); b = render(newph, box)
    c = Image.new('RGB', (a.width, a.height*2+6), (20, 20, 20)); c.paste(a, (0, 0)); c.paste(b, (0, a.height+6))
    c.save(PV/f'03-2B1보정_설계확인_{nm}.png')
log('끝')
