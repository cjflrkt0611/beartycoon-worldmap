"""03-2B3 동부·중앙 접경 설계(월드 쓰기 없음): W6 로비–사막(+W11 607), W8 바람–사막(+W11 507), W11 황혼–로비(306).
출발: 지금 작업장 월드(B1·B2 결과) = Editing/03-2B2_저장후판독.npz. B1·B2에서 바뀐 열(원본 03-2A 판독과 다른 열)은 잠금 + 그 테두리 32블록 굽은 완충.
B1·B2에서 굳힌 규칙(03-2B2_설계.py) 그대로
 - 블록 단위 매끄러운 노이즈만, 완충 32/64 블록 ±6 굽은 흔들림, p ±0.05 흔들림 + 점수장 ±9블록 비틀기, 칸 문턱 연속 보간
 - 보충 없음, 600칸 미만·원래 같은 재질 30% 미만 외딴 새 덩어리 없앰, 50칸 미만 반점 없앰, 폭 5 미만 띠 메움, 가는 띠(평균 폭 12 미만) 되돌림
 - 수관 걷은 지면 재질로 새 직선(정확 16칸·±1칸 32칸) 0, 전환선 겹침 64 미만(겹치면 바이옴 경계를 옮김)
B3 지시
 1 사막 재질: 테라코타는 단색 terracotta만. 테라코타 = 건조 능선·경사 큰 곳(기존 테라코타·바위·능선·절벽에 닿는 것만),
   모래 = 남향 낮은 곳(기존 모래 덩어리(150칸 이상)·사막 본체에서 이어 넓힘). 모래·자갈 아래가 공기면 사암으로 받침(적용 단계). 평지 반점 금지
 2 지표 식물: 푸른 풀 → 마른 풀(short/tall_dry_grass)·고사 관목. 지형 단위(굽은 큰 노이즈 + 진행도 + 건조도 점수장의 덩어리, 600칸 미만 덩어리 없음)로만.
   선인장은 모래 위에만, 진입대 1천 칸당 0.5 이하(0.4로 설계)
 3 바람: 외벽 둘레 12칸 새 나무 0(이 묶음은 바람 쪽 나무를 심지 않음), 진입로·공사 흔적 둘레 16칸 잠금(b23_접경.wind_entry_lock),
   W8 북쪽 눈 덮인 타이가 → 숲은 그 4×4칸에 눈(바닥·눈층)이 없을 때만
 4 사막 북서 진입로 협곡 경관: 손대지 않음(바닥 잠금 대상은 아니지만 이번 설계는 지형 0, 길·물가 잠금)
W11 황혼–로비: 바닥 서명 구분 불가 → 바닥 0. 로비 쪽 단풍 활엽 일부를 로비 참나무 틀로(진행도별 황혼 모양 비율 80·50·20), 단풍 바이옴 경계 p0.5.
출력: Editing/03-2B3_설계.npz·json, QA/03-2B3_설계수치.json, Preview/03-2B3_설계확인_*.png
시드 32321. 실행: python -I Source/03-2B3_설계.py"""
import sys, json, time
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import numpy as np
from scipy import ndimage as ndi
from scipy.special import ndtr
from b23_접경 import *
ED = WS/'Editing'; QA = WS/'QA'; PV = WS/'Preview'; ROOT = WS.parent
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
# ---------------- 읽기(지금 작업장 = B2 저장본) ----------------
S0 = np.load(ED/'03-2B2_저장후판독.npz')
names = json.loads((ED/'03-2B2_저장후_블록이름.json').read_text(encoding='utf8'))
bnames = json.loads((ED/'03-2B2_저장후_바이옴이름.json').read_text(encoding='utf8'))
g = S0['g'].astype(np.int32); gid = S0['gid'].astype(np.int32); cov = S0['cov'].astype(np.int32); fl = S0['fl']
tid = S0['tid'].astype(np.int32); top = S0['top'].astype(np.int32); bio = S0['bio'].astype(np.int32)
A0 = np.load(ED/'03-2A_판독.npz'); nA = json.loads((ED/'03-2A_블록이름.json').read_text(encoding='utf8')); bA = json.loads((ED/'03-2A_바이옴이름.json').read_text(encoding='utf8'))
NAo = np.array(nA, dtype=object); NBo = np.array(names, dtype=object)
B12 = (NAo[A0['gid']] != NBo[gid]) | (NAo[A0['cov']] != NBo[cov]) | (A0['g'] != g) | (NAo[A0['tid']] != NBo[tid]) | (A0['top'] != top) | \
      (np.array(bA, dtype=object)[A0['bio']] != np.array(bnames, dtype=object)[bio])
del A0
M = np.load(ED/'03-2A_측정.npz'); p0 = M['p'].astype(np.float32); own = M['own']; pair = M['pair']
Dg = np.load(ED/'03-2A_진단.npz'); core = Dg['core31']; chg9 = Dg['chg9']
T = np.load(ED/'03-2A_나무.npz')
wz = np.load(ROOT/'통합월드_W07/Editing/01_W구역_W05.npz')['mask']
sea = np.load(ED/'03-2A_바다.npy')
H, W = g.shape
water = fl > g; land = ~water
AM = allow_mask()
DOM = domains(wz, pair); ANY = DOM['LD'] | DOM['WD'] | DOM['TL']
FLR = DOM['LD'] | DOM['WD']                       # 바닥·지표 식물을 바꾸는 도메인
TYPEMAP = np.zeros((H, W), np.uint8)
for i, t in enumerate(TYPES): TYPEMAP[DOM[t]] = i+1
pc = p_common(p0, wz, pair)
ph = phys_map(gid, cov, names)
NI = {n: i for i, n in enumerate(names)}
EXCN = np.array([any(k in n for k in ('planks', 'slab', 'stairs', 'bricks', 'wall', 'glass', 'concrete', 'polished', 'chiseled', 'cut_', 'smooth_stone', 'hay',
                                      'crafting', 'bone_block', 'fence')) for n in names])
LOGN = np.array([('_log' in n or '_wood' in n or n == 'mushroom_stem') for n in names])
path = gid == NI['dirt_path']; path2 = ndi.binary_dilation(path, iterations=2)
trunk = LOGN[cov]
near_water = ndi.binary_dilation(water, iterations=3)
ENTRY16, ENTRY0 = wind_entry_lock(ED)
WALL12, WBODY = wind_wall_zone(g, own)
snowtop = (NBo[tid] == 'snow') | (NBo[cov] == 'snow') | (ph == 4)
locked = ~land | (own > 0) | near_water | path2 | EXCN[gid] | core | sea | ~AM | np.isin(ph, (0, 4, 5)) | B12 | chg9 | ENTRY16
log('B1·B2 바뀐 열', int(B12.sum()), '그중 B3 도메인', int((B12 & ANY).sum()), '진입로 잠금(도메인)', int((ENTRY16 & ANY).sum()), '잠금', int((FLR & locked).sum()), '/', int(FLR.sum()))
GRP = np.zeros(32, np.uint8); GRP[[1, 2, 6, 8, 9]] = 1; GRP[3] = 3; GRP[4] = 4; GRP[5] = 5; GRP[7] = 7; GRP[10] = 10; GRP[11] = 11
grp0 = GRP[ph]
# ---------------- 노이즈(블록 단위, 격자 없음) ----------------
rng = np.random.default_rng(32321)
def snoise(sig):
    if sig < 3:
        a = ndi.gaussian_filter(rng.standard_normal((H, W)).astype(np.float32), sig)
    else:
        a = ndi.gaussian_filter(rng.standard_normal((H//4+2, W//4+2)).astype(np.float32), sig/4)
        a = ndi.zoom(a, 4, order=3)[:H, :W]
    a -= a.mean(); a /= a.std()+1e-9
    return a.astype(np.float32)
NR = snoise(3.0); NM = snoise(8.0); NL = snoise(24.0); NB = snoise(4.0); NP = snoise(20.0); NU = snoise(16.0); NZ = snoise(6.0); NV = snoise(14.0)
log('노이즈')
# ---------------- 지형 장 ----------------
gf = g.astype(np.float32)
g3 = ndi.gaussian_filter(gf, 2.5); gz_, gx_ = np.gradient(g3); slope3 = np.hypot(gx_, gz_)
aspS = np.where(slope3 > 0.03, -gz_/np.maximum(slope3, 1e-6), 0.0).astype(np.float32)      # +1 = 남쪽(+Z)으로 내려가는 사면(남향)
del gz_, gx_
lapF = ndi.gaussian_filter(gf, 2.0)-ndi.gaussian_filter(gf, 6.0)
g4 = ndi.gaussian_filter(gf, 4.0); gz_, gx_ = np.gradient(g4); slope4 = np.hypot(gx_, gz_); del gz_, gx_, g4
lowrel = (ndi.gaussian_filter(gf, 12.0)-gf).astype(np.float32)                                  # + = 둘레보다 낮음
drock = ndi.distance_transform_edt(ph != 3).astype(np.float32)
dterr = ndi.distance_transform_edt(ph != 11).astype(np.float32)
def seed_of(m, n=150):
    lab, _ = ndi.label(m, structure=np.ones((3, 3))); sz = np.bincount(lab.ravel()); sz[0] = 0
    return (sz >= n)[lab]
SANDSEED = seed_of((ph == 10) & land & ~sea) | ((own == 7) & land & (ph == 10))       # 육지 모래 덩어리만(바다 밑 모래·해변에서 키우지 않음)
TERRSEED = seed_of((ph == 11) & land) | ((own == 7) & land & (ph == 11))
dsand = ndi.distance_transform_edt(~SANDSEED).astype(np.float32)
dpath = ndi.distance_transform_edt(~path).astype(np.float32)
log('지형장', '모래 씨앗', int(SANDSEED.sum()), '테라코타 씨앗', int(TERRSEED.sum()))
# ---------------- 완충(굽은 경계) ----------------
seam = np.zeros((H, W), bool)
for t in TYPES: seam |= DOM[t] & ndi.binary_dilation(ANY & ~DOM[t], iterations=1)
FS64 = (~ANY & (own == 0) & land) | ~AM | core | chg9
FS32 = (own > 0) | seam | B12 | ENTRY16
NW = np.clip(3*snoise(4.0), -6, 6)
S_ = np.minimum(np.clip((ndi.distance_transform_edt(~FS64)-6+NW)/64, 0, 1), np.clip((ndi.distance_transform_edt(~FS32)-6+NW)/32, 0, 1)).astype(np.float32)
S_[FS64 | FS32] = 0; del NW
U = ndtr(NU).astype(np.float32)
FADE_OK = S_ > U
log('완충')
# ---------------- 나무 교체(W11 황혼–로비만) ----------------
TPL = json.loads((ED/'03-2B3_나무틀.json').read_text(encoding='utf8'))
for k in TPL:
    for t_ in TPL[k]:
        if '높이' not in t_: t_['높이'] = int(max(b[1] for b in t_['블록'])+1)
tx, tz, ty, th = T['x'], T['z'], T['y'], T['h']
tbase = tree_base([nA[i] for i in T['log']]); crowned = T['leaf'] >= 0
tbio0 = np.array(bA, dtype=object)[T['bio']]
TWIt = np.isin(tbio0, TWI)
broad = np.isin(tbase, ('oak', 'birch', 'dark_oak', 'cherry'))
lockT = ndi.binary_dilation((own > 0) | core | sea | ~AM | B12 | chg9 | ENTRY16, iterations=8) | ndi.binary_dilation(water, iterations=3)
elig_all = ~lockT[tz, tx] & FADE_OK[tz, tx] & (dpath[tz, tx] > 4) & crowned & ~WALL12[tz, tx]
TT_ = TYPEMAP[tz, tx]; ptree = pc[tz, tx]
TLA = (tbase == 'dark_oak') | (broad & TWIt)            # 황혼 모양(단풍 활엽)
TLB = (tbase == 'oak') & ~TWIt                           # 로비 참나무
rt = np.random.default_rng(32322)
SWAP = []; swapped = np.zeros(len(tx), bool)
def add_swap(k, kn):
    tl = TPL[kn]
    hs = np.array([abs(tt['높이']-int(th[k])) for tt in tl])
    order = list(np.argsort(hs+rt.random(len(tl))*3))
    order = [o for o in order if tl[o]['반지름'] < dpath[tz[k], tx[k]]-1]
    if not order: return False
    SWAP.append(dict(i=int(k), x=int(tx[k]), z=int(tz[k]), y=int(ty[k]), 유형='TL', 원래=1, 새=2, 틀종류=kn, 틀후보=[int(o) for o in order[:6]], 회전=int(rt.integers(4)), 원래높이=int(th[k])))
    swapped[k] = True
    return True
SHORT_T = []
sel = (TT_ == 3) & (TLA | TLB)
idx = np.nonzero(sel)[0]
for b in range(10):
    pm = (b+0.5)/10
    ii = idx[(ptree[idx] >= b/10) & ((ptree[idx] < (b+1)/10) if b < 9 else (ptree[idx] <= 1.0001))]
    if len(ii) == 0: continue
    fa = interp3(pm, TL_SIG_T)/100
    nAa = int(TLA[ii].sum()); need = int(round(nAa-fa*len(ii)))
    got = []
    if need > 0:
        c = ii[TLA[ii] & elig_all[ii] & ~swapped[ii]]
        o = np.argsort(-(NZ[tz[c], tx[c]]+rt.random(len(c))*0.05))[:need]
        got = [k for k in c[o] if add_swap(k, '로비')]
    SHORT_T.append(dict(p=round(pm, 2), 그루=len(ii), 황혼모양_현재=round(nAa/len(ii)*100, 1), 목표=round(fa*100), 교체=len(got), 부족=int(max(0, need-len(got)))))
log('나무 교체(TL)', len(SWAP), '바람 외벽12 안 교체', sum(1 for s in SWAP if WALL12[s['z'], s['x']]))
# ---------------- 바닥 배분(LD·WD) ----------------
STRWALL = ndi.binary_dilation(Dg['wmap'], iterations=6)
thr = 0.5+0.08*NR
rock_ok = ((slope4 >= thr) | ((lapF > 1.2) & (slope4 >= 0.3)) | ((drock <= 2) & (slope4 >= 0.3))) & ~STRWALL
rock_s = 2*np.clip(slope4-0.3, 0, 1.5)+0.6*np.clip(lapF/3, 0, 1)+0.3*np.clip((g3-100)/60, 0, 1)+0.5*(drock <= 3)+0.25*NR
terr_ok = ((slope4 >= thr-0.1) | ((lapF > 1.0) & (slope4 >= 0.25)) | ((dterr <= 2) & (slope4 >= 0.25))) & ~STRWALL
terr_s = 2*np.clip(slope4-0.25, 0, 1.5)+0.8*np.clip(lapF/3, 0, 1)+0.5*(dterr <= 3)+0.25*NR
# 모래: 기존 모래 덩어리·사막 본체에서 2–16칸(굽은 노이즈) 안, 둘레보다 낮거나 같고(lowrel > −0.5) 북향이 아닌(aspS > −0.3) 완만한 곳
sand_ok = (dsand <= 2+14*ndtr(1.3*NM)) & (lowrel > -0.5) & (aspS > -0.3) & (slope3 < 0.45)
sand_s = -0.5*dsand/14+0.5*np.clip(lowrel/2, 0, 1)+0.3*np.clip(aspS, 0, 1)+0.7*NM
WZ = 9*snoise(5.0); WX = 9*snoise(5.0)
def warp(a, order=1):
    out = np.empty((H, W), np.float32); xs = np.arange(W, dtype=np.float32)
    for z0_ in range(0, H, 400):
        z1_ = min(z0_+400, H); zz_ = np.arange(z0_, z1_, dtype=np.float32)[:, None]
        cz_ = np.clip(zz_+WZ[z0_:z1_], 0, H-1); cx_ = np.clip(xs[None, :]+WX[z0_:z1_], 0, W-1)
        lo_ = max(int(cz_.min()), 0)
        out[z0_:z1_] = ndi.map_coordinates(a[lo_:int(cz_.max())+2].astype(np.float32), [cz_-lo_, cx_], order=order, mode='nearest')
    return out
pq = np.clip(pc+0.05*NP, 0, 1)
rock_ok = (warp(rock_ok, 0) > 0.5); rock_s = warp(rock_s); terr_ok = (warp(terr_ok, 0) > 0.5); terr_s = warp(terr_s); sand_s = warp(sand_s); pq = np.clip(warp(pq), 0, 1)
sand_ok = (warp(sand_ok, 0) > 0.5) & (slope3 < 0.45) & (dsand <= 18)
# 비틀기로 경사 조건이 옆 칸으로 밀리지 않게 그 칸의 실제 경사·능선으로 다시 거른다(1차 검수: 새 테라코타 평균 경사 0.27, 경사 큰 곳 0%)
terr_ok &= (slope4 >= 0.35) | ((lapF > 1.0) & (slope4 >= 0.2))
rock_ok &= (slope4 >= 0.3) | (lapF > 1.2)
del WZ, WX
log('비틀기')
newg = grp0.copy()
SHORT = {}
CEN = (np.arange(20)+0.5)/20
for t in ('LD', 'WD'):
    dom = DOM[t] & land & (ph > 0)
    base_ = dom & ~locked
    el = base_ & np.isin(ph, (1, 2)) & ~trunk           # 잔디·흙·거친 흙만 바꾼다. 기존 모래·테라코타·자갈·암반·포드졸·이끼는 그대로
    tgts = FLOOR_T[t]
    bidx = np.minimum((pq*20).astype(np.int32), 19)
    Nb = np.bincount(bidx[base_], minlength=20).astype(np.float64)
    mc0 = meas_cls(t, ph)
    ex = [np.bincount(bidx[base_ & (mc0 == k)], minlength=20).astype(np.float64) for k in (1, 2, 3)]
    ez, ex_ = np.nonzero(el)
    bi = bidx[ez, ex_]; pcl = pq[ez, ex_]
    new = np.ones(len(ez), np.uint8); free = np.ones(len(ez), bool)
    def alloc(score, cand, want, val):
        thr_ = np.full(20, np.inf)
        for b in range(20):
            c = cand & free & (bi == b); n = int(round(max(want[b], 0)))
            if n == 0 or not c.any(): continue
            sc = np.sort(score[c])[::-1]; thr_[b] = sc[min(n, len(sc))-1]
        hi = float(score.max())+1 if len(score) else 1.0
        thr_ = np.where(np.isfinite(thr_), thr_, hi)
        sel_ = cand & free & (score >= np.interp(pcl, CEN, thr_))
        new[sel_] = val; free[sel_] = False
        return np.bincount(bi[sel_], minlength=20).astype(np.float64)
    TG = np.array([[interp3(c, [v[k] for v in tgts])/100 for k in range(3)] for c in CEN])
    if t == 'LD':
        w2 = TG[:, 1]*Nb-ex[1]
        nT = alloc(terr_s[ez, ex_], terr_ok[ez, ex_], w2, 11)
        w3 = TG[:, 2]*Nb-ex[2]
        nS = alloc(sand_s[ez, ex_], sand_ok[ez, ex_], w3, 10)
        short = [dict(p=round(float(CEN[b]), 3), 칸=int(Nb[b]), 목표=[round(x*100) for x in TG[b]], 현재=[round(float(ex[k][b]/max(Nb[b], 1)*100), 1) for k in range(3)],
                      테라코타_부족=int(max(0, round(w2[b]-nT[b]))), 모래자갈_부족=int(max(0, round(w3[b]-nS[b])))) for b in range(20) if Nb[b] > 0]
    else:
        w3 = TG[:, 2]*Nb-ex[2]
        nT = alloc(terr_s[ez, ex_], terr_ok[ez, ex_] & (pcl >= 0.45), w3*0.55, 11)
        nS = alloc(sand_s[ez, ex_], sand_ok[ez, ex_], w3-nT, 10)
        w2 = TG[:, 1]*Nb-ex[1]
        nR = alloc(rock_s[ez, ex_], rock_ok[ez, ex_], w2, 3)
        short = [dict(p=round(float(CEN[b]), 3), 칸=int(Nb[b]), 목표=[round(x*100) for x in TG[b]], 현재=[round(float(ex[k][b]/max(Nb[b], 1)*100), 1) for k in range(3)],
                      침식암반_부족=int(max(0, round(w2[b]-nR[b]))), 테라코타모래_부족=int(max(0, round(w3[b]-nT[b]-nS[b])))) for b in range(20) if Nb[b] > 0]
    newg[ez, ex_] = np.where(new == 1, grp0[ez, ex_], new)
    SHORT[t] = short
log('배분', {t: int(((newg != grp0) & DOM[t]).sum()) for t in ('LD', 'WD')})
ELALL = FLR & land & ~locked & np.isin(ph, (1, 2)) & ~trunk
OKK = {3: rock_ok, 10: sand_ok, 11: terr_ok}
for k, sg in ((3, 1.5), (11, 1.5), (10, 2.0)):
    mk = newg == k
    sm = ndi.gaussian_filter(mk.astype(np.float32), sg) > 0.5
    add = ELALL & sm & ~mk & (newg == grp0) & OKK[k]
    rem = ELALL & mk & ~sm
    newg[add] = k; newg[rem] = grp0[rem]
log('묶기')
def disk(r):
    y, x = np.mgrid[-r:r+1, -r:r+1]; return x*x+y*y <= r*r
D7 = disk(3); D5 = disk(2)
KS = (1, 3, 10, 11)
def deband(newg):
    ind = np.stack([ndi.gaussian_filter(((newg == k) & FLR).astype(np.float32), 2.0) for k in KS])
    maj = np.array(KS, np.uint8)[np.argmax(ind, axis=0)]; del ind
    nearchg = ndi.binary_dilation((newg != grp0) & FLR, iterations=4)
    for k in KS:
        m = (newg == k) & FLR
        thin = m & ~ndi.binary_dilation(ndi.binary_opening(m, structure=D5), iterations=1) & ELALL
        r = thin & nearchg & (maj != k)
        r &= ~((maj == 3) & (slope4 < 0.3)) & ~((maj == 11) & ~OKK[11]) & ~((maj == 10) & ~sand_ok)
        newg[r] = maj[r]
    return newg
ANCH = {3: (grp0 == 3) | (lapF > 1.5) | (slope3 >= 0.9), 11: (grp0 == 11) | (grp0 == 3) | (lapF > 1.5) | (slope3 >= 0.9), 10: ndi.binary_dilation(SANDSEED, iterations=1)}
def cleanup(newg, rounds=2):
    for _ in range(rounds):
        newg = deband(newg)
        for k in KS[1:]:
            chg = newg != grp0
            m = (newg == k) & FLR
            op = ndi.binary_opening(m, structure=D7)
            keep = m & ndi.binary_dilation(op, iterations=3)
            r = m & ~keep & chg
            newg[r] = grp0[r]
        chg = newg != grp0
        for k in KS:
            m = (newg == k) & FLR
            lab, n = ndi.label(m, structure=np.ones((3, 3)))
            if n == 0: continue
            sz = np.bincount(lab.ravel()); hc = np.bincount(lab.ravel(), weights=chg.ravel()) > 0
            small = (sz < 50) & hc; small[0] = False
            r = small[lab] & chg
            newg[r] = grp0[r]
    for k, anchor in ANCH.items():
        m = (newg == k) & FLR
        lab, n = ndi.label(m, structure=np.ones((3, 3)))
        if n:
            ok = np.bincount(lab.ravel(), weights=(anchor & m).ravel()) > 0; ok[0] = True
            r = ~ok[lab] & (newg != grp0) & m
            newg[r] = grp0[r]
    for k in KS:
        m = (newg == k) & FLR
        lab, n = ndi.label(m, structure=np.ones((3, 3)))
        if n == 0: continue
        sz = np.bincount(lab.ravel()); orig = np.bincount(lab.ravel(), weights=((grp0 == k) & m).ravel()); hc = np.bincount(lab.ravel(), weights=((newg != grp0) & m).ravel()) > 0
        iso = (sz < 600) & (orig < 0.3*sz) & hc; iso[0] = False
        r = iso[lab] & (newg != grp0)
        newg[r] = grp0[r]
    return newg
newg = cleanup(newg)
newg = np.where(FADE_OK, newg, grp0)
newg = cleanup(newg)
def straight_revert(newg):
    nrev = 0
    for k in (3, 10, 11):
        chg_ = (newg != grp0) & FLR
        lab, n = ndi.label((newg == k) & chg_, structure=np.ones((3, 3)))
        for i, s in enumerate(ndi.find_objects(lab)):
            mm = lab[s] == i+1
            if mm.sum() < 50: continue
            zz, xx = np.nonzero(mm)
            ev = np.sort(np.linalg.eigvalsh(np.cov(np.stack([zz, xx]).astype(np.float64))))
            if ev[0] <= 0: ev[0] = 1e-3
            if np.sqrt(ev[1]/ev[0]) > 5 and 4*np.sqrt(ev[1]) > 60:
                sub = newg[s]; sub[mm] = grp0[s][mm]; nrev += int(mm.sum())
    return nrev
NSTRAIGHT = straight_revert(newg); newg = cleanup(newg)
log('직선형 덩어리 되돌림', NSTRAIGHT)
def worm_revert(newg):
    """사면을 따라 이어진 가는 새 암반·테라코타 띠(등고선 띠). 모래는 기존 모래밭 가장자리를 넓히는 것이라(바뀐 칸만 보면 늘 가는 테) 빼고, 대신 deband·반점 규칙으로 정리"""
    nrev = 0
    for k in (3, 11):
        m = (newg == k) & (grp0 != k) & FLR
        lab, n = ndi.label(m, structure=np.ones((3, 3)))
        for i, s in enumerate(ndi.find_objects(lab)):
            mm = lab[s] == i+1; a = int(mm.sum())
            if a < 150: continue
            per = int((mm & ~ndi.binary_erosion(mm)).sum())
            if 2*a/max(per, 1) < 12:
                sub = newg[s]; sub[mm] = grp0[s][mm]; nrev += a
    return nrev
NWORM = worm_revert(newg); newg = cleanup(newg)
log('가는 띠 되돌림', NWORM)
# ---------------- 직선 재질 경계 검사(수관 걷은 지면) ----------------
from b21보정_직선 import fill_under, straight_new
unknownA = trunk | ((gid == NI['dirt']) & ndi.binary_dilation(trunk, iterations=1))
CHG = (newg != grp0) & FLR
mchk = ndi.binary_dilation(FLR, iterations=2) & land
c0 = fill_under(grp0, unknownA)
def straight2(c1):
    n1, l1, m1 = straight_new(c0, c1, mchk, L=16, tol=0); n2, l2, m2 = straight_new(c0, c1, mchk, L=32, tol=1)
    return n1+n2, l1+l2, m1 | m2, (n1, n2)
c1 = fill_under(newg, unknownA & ~CHG)
NSTR, STRL, STRM, NPAIR = straight2(c1); NPAIR1 = NPAIR
log('1차 새 직선(정확16, ±1칸32)', NPAIR, [(q['축'], q['길이'], q['x'], q['z']) for q in STRL[:10]])
it = 0
while NSTR and it < 4:
    rad = ndi.distance_transform_edt(~STRM)
    r = CHG & (rad < 5+2*NR)
    newg[r] = grp0[r]; newg = cleanup(newg)
    CHG = (newg != grp0) & FLR
    c1 = fill_under(newg, unknownA & ~CHG)
    NSTR, STRL, STRM, NPAIR = straight2(c1); it += 1
NSTRb = straight_new(c0, c1, mchk, L=16, tol=1)[0]
log('새 직선 재질 경계(정확16, ±1칸32)', NPAIR, '참고 ±1칸16', NSTRb, '반복', it)
log('바뀌는 바닥 열', int(CHG.sum()), {t: int((CHG & DOM[t]).sum()) for t in TYPES})
# ---------------- 블록 지정 ----------------
KEYS = ['', 'AIR']
def K(s):
    if s not in KEYS: KEYS.append(s)
    return KEYS.index(s)
TER = K('minecraft:terracotta')
SAND, RSAND, GRV = K('minecraft:sand'), K('minecraft:red_sand'), K('minecraft:gravel')
STN, AND, COB = K('minecraft:stone'), K('minecraft:andesite'), K('minecraft:cobblestone')
SDG, TDG, DBU = K('minecraft:short_dry_grass'), K('minecraft:tall_dry_grass'), K('minecraft:dead_bush')
NEWTOP = np.zeros((H, W), np.uint8); NEWCOV = np.zeros((H, W), np.uint8)
def qmix(mask, vals, cuts, nz=NB):
    q = nz[mask]; r = np.argsort(np.argsort(q))/max(len(q), 1)
    out = np.full(len(q), vals[-1], np.uint8); acc = 0
    for v, c in zip(vals[:-1], cuts):
        acc += c; out[(r < acc) & (out == vals[-1])] = v
    return out
TM = TYPEMAP
ld, wd = TM == 1, TM == 2
m = CHG & (newg == 11); NEWTOP[m] = TER                                                            # 단색 테라코타만
m = CHG & (newg == 10) & ld; NEWTOP[m] = qmix(m, [SAND, RSAND, GRV], [0.60, 0.25])                  # 모래 60·붉은 모래 25·자갈 15
m = CHG & (newg == 10) & wd; NEWTOP[m] = qmix(m, [SAND, RSAND], [0.70])                             # 모래 70·붉은 모래 30
m = CHG & (newg == 3); NEWTOP[m] = qmix(m, [STN, AND, GRV, COB], [0.40, 0.25, 0.20])                 # 침식 암반
NEWPH = ph.copy()
for kk, v in ((TER, 11), (SAND, 10), (RSAND, 10), (GRV, 7), (STN, 3), (AND, 3), (COB, 3)):
    NEWPH[NEWTOP == kk] = v
log('바닥 블록', {KEYS[k]: int((NEWTOP == k).sum()) for k in range(2, len(KEYS)) if (NEWTOP == k).any()})
# ---------------- 지표 식물(지형 단위) ----------------
PL0 = plant_cls(cov, ph, names)
greenN = np.isin(NBo, GREEN_N)
PG = greenN[cov]                     # 지금 푸른 풀·꽃이 있는 칸
dry_s = pq+0.10*NV+0.06*NL+0.05*np.clip(slope4, 0, 1)+0.04*np.clip(aspS, 0, 1)-0.05*np.clip(lowrel, -1, 1)    # 건조도 점수장(굽은 큰 노이즈)
# 건조 지형 단위(DRYAREA): 진행도 구간마다 육지의 f(p)만큼 건조도 점수가 높은 곳. f = 식물 있는 칸 중 마른 풀 목표 몫(2/(1+2)) — 굽은 큰 노이즈라 덩어리로 묶임
DRYAREA = np.zeros((H, W), bool); SHORT_P = {}
gsm = ndi.gaussian_filter(PG.astype(np.float32), 24); dsm = ndi.gaussian_filter((PL0 == 2).astype(np.float32), 24)
local_dry = dsm/np.maximum(gsm+dsm, 1e-4)
for t in ('LD', 'WD'):
    dom = DOM[t] & land & ~locked & ~ENTRY16
    bidx = np.minimum((pq*20).astype(np.int32), 19)
    TGp = np.array([[interp3(c, [v[k] for v in PLANT_T[t]])/100 for k in range(3)] for c in CEN])
    fdry = TGp[:, 1]/np.maximum(TGp[:, 0]+TGp[:, 1], 1e-6)
    thr_ = np.full(20, np.inf); rec = []
    for b in range(20):
        mb = dom & (bidx == b)
        if not mb.any(): continue
        thr_[b] = np.quantile(dry_s[mb], 1-fdry[b])
        mv = DOM[t] & land & (bidx == b) & np.isin(PL0, (1, 2))
        rec.append(dict(p=round(float(CEN[b]), 3), 식물칸=int(mv.sum()), 마른풀몫_현재=round(float((PL0[mv] == 2).mean()*100), 1) if mv.any() else None, 마른풀몫_목표=round(fdry[b]*100)))
    thr_ = np.where(np.isfinite(thr_), thr_, float(dry_s.max())+1)
    DRYAREA |= dom & (dry_s >= np.interp(pq, CEN, thr_))
    SHORT_P[t] = rec
# 지형 단위: 600칸 미만 건조 덩어리 없앰(낱개 반점 금지), 덩어리 안 2칸 이하 구멍 메움
DRYAREA = ndi.binary_closing(DRYAREA, structure=disk(2)) & FLR & land & ~locked & ~ENTRY16
lab, n = ndi.label(DRYAREA); sz = np.bincount(lab.ravel()); sz[0] = 0
DRYAREA = (sz >= 600)[lab]
del lab
# 푸른 풀 → 마른 풀: 사막 쪽 절반(p ≥ 0.5), 건조 덩어리 안, 둘레(σ24)에서 아직 푸른 풀이 목표보다 많은 곳만(이미 마른 쪽은 그대로 — 거꾸로 푸르게 하지 않음)
fd_map = np.zeros((H, W), np.float32)
for t in ('LD', 'WD'):
    TGp = np.array([[interp3(c, [v[k] for v in PLANT_T[t]])/100 for k in range(3)] for c in CEN])
    fd_map[DOM[t]] = np.interp(pq[DOM[t]], CEN, TGp[:, 1]/np.maximum(TGp[:, 0]+TGp[:, 1], 1e-6))
swapP = DRYAREA & PG & ~CHG & (pq >= 0.5) & (local_dry < fd_map)
NEWCOV[swapP] = qmix(swapP, [SDG, TDG, DBU], [0.65, 0.20], nz=NZ)
# 바닥을 바꾼 칸의 식물: 모래·테라코타 위 푸른 풀 → 마른 풀(건조 덩어리 안) 또는 지움, 암반·자갈 위는 지움
covP = np.array([(n in GREEN_N) or (n in DRY_N) or n == 'leaf_litter' for n in names])[cov]
m = CHG & covP & np.isin(NEWPH, (10, 11)) & DRYAREA; NEWCOV[m] = qmix(m, [SDG, TDG, DBU], [0.65, 0.20], nz=NZ)
m = CHG & covP & ~(np.isin(NEWPH, (10, 11)) & DRYAREA); NEWCOV[m] = 1
log('지표 식물', '건조 덩어리 열', int(DRYAREA.sum()), '풀 → 마른 풀', int(swapP.sum()), '새 바닥 위 마른 풀', int(np.isin(NEWCOV, (SDG, TDG, DBU)).sum()-swapP.sum()), '지움', int((NEWCOV == 1).sum()))
# 선인장: 모래(모래·붉은 모래) 위, 진입대(p>0.7), 건조 덩어리 안, 군락(이웃 5–12칸)으로, 진입대 육지 1천 칸당 0.4 이하
CACT = []
sandtop = np.isin(NBo[gid], ('sand', 'red_sand')) & ~CHG
sandtop |= CHG & np.isin(NEWTOP, (SAND, RSAND))
air_cov = np.array([n == 'air' for n in names])[cov] | (CHG & (NEWCOV == 1)) | np.isin(NEWCOV, (SDG, TDG, DBU))
alltree = np.zeros((H, W), bool); alltree[tz, tx] = True
treeN = ndi.binary_dilation(LOGN[cov] | np.array(['leaves' in n for n in names])[tid] & (top > g+1), iterations=2)
gmax4 = np.maximum.reduce([np.roll(g, s, a) for s, a in ((1, 0), (-1, 0), (1, 1), (-1, 1))])
for t in ('LD', 'WD'):
    z3 = DOM[t] & land & (zone_of(pc) == 3)
    cap = int(0.4*z3.sum()/1000)
    cand = DOM[t] & (pc > 0.7) & sandtop & air_cov & DRYAREA & ~locked & ~ENTRY16 & (gmax4 <= g) & ~treeN & (dpath > 4) & (slope3 < 0.4) & FADE_OK
    cz_, cx_ = np.nonzero(cand)
    sc = NZ[cz_, cx_]+0.5*NL[cz_, cx_]+rt.random(len(cz_))*0.2
    taken = np.zeros((H, W), bool); got = 0
    for o in np.argsort(-sc):
        if got >= cap: break
        z_, x_ = int(cz_[o]), int(cx_[o])
        if taken[max(z_-4, 0):z_+5, max(x_-4, 0):x_+5].any(): continue
        taken[z_, x_] = True; got += 1
        CACT.append(dict(x=x_, z=z_, y=int(g[z_, x_]), 높이=int(rt.choice([1, 2, 2, 3])), 유형=t))
log('선인장', {t: sum(1 for c in CACT if c['유형'] == t) for t in ('LD', 'WD')})
# ---------------- 바이옴(4×4) ----------------
bn = np.array(bnames, dtype=object)
B4 = bio[2::4, 2::4]; P4 = pc[2::4, 2::4]; T4 = TM[2::4, 2::4]
NL4 = NL[2::4, 2::4]; NP4 = NP[2::4, 2::4]
LOCKM = core | (own > 0) | sea | ~AM | B12 | chg9 | ENTRY16
lock4 = LOCKM[2::4, 2::4] | ~FADE_OK[2::4, 2::4]
lock16 = LOCKM.reshape(H//4, 4, W//4, 4).any(axis=(1, 3))
lock4 |= lock16
snow16 = snowtop.reshape(H//4, 4, W//4, 4).any(axis=(1, 3))       # 눈 바닥·눈층이 있는 4×4칸
cur4 = bn[B4]
twi4 = np.isin(cur4, TWI)
_, ti4 = ndi.distance_transform_edt(~twi4, return_indices=True)
near_twi = cur4[ti4[0], ti4[1]]; del ti4
# 사막 쪽 땅: 도메인 안에서 다리·구조물을 빼고 이은 육지 덩어리 중 사막 본체(2칸 안)에 닿는 것. 강 건너(로비 쪽)에는 사막 바이옴을 두지 않는다(1차 타일 X3760 Z3120·Z3520)
_lab, _ = ndi.label(FLR & land & ~EXCN[gid] & ~path)
_ok = np.unique(_lab[ndi.binary_dilation(own == 7, iterations=2) & (_lab > 0)])
DSIDE = np.isin(_lab, _ok[_ok > 0]); del _lab
DS4 = DSIDE.reshape(H//4, 4, W//4, 4).mean(axis=(1, 3)) >= 0.5
BIO_RULE = {'LD': 0.58, 'WD': 0.53, 'TL': 0.50}
def prune_new(BT, BCH):
    """새 바이옴 칸 덩어리가 기존 같은 바이옴(도메인 밖 포함)에 이어지지 않으면 크기와 상관없이 두지 않는다(외딴 새 섬 금지 — 1차 타일 X4220 Z2250)"""
    FB = np.where(BCH, BT, cur4)
    for bv in np.unique(BT[BCH]):
        lab, n = ndi.label(FB == bv)
        has_old = np.bincount(lab.ravel(), weights=((FB == bv) & ~BCH).ravel()) > 0
        BCH &= ~(BCH & (BT == bv) & ~has_old[lab])
    return BCH
SRC = {'LD': (('plains', 'forest', 'windswept_hills', 'taiga'), ('desert',)),
       'WD': (('forest', 'plains', 'snowy_taiga', 'taiga', 'windswept_hills'), ('desert',)),
       'TL': (TWI, ('plains',))}
def biome_plan(shift):
    BT = np.full(B4.shape, '', dtype=object)
    q4b = P4+0.04*NP4+0.07*NL4
    m = T4 == 1; th_ = BIO_RULE['LD']+shift.get('LD', 0)
    BT[m & (q4b >= th_) & np.isin(cur4, SRC['LD'][0])] = 'desert'
    BT[m & (q4b < th_) & (cur4 == 'desert')] = 'plains'
    m = T4 == 2; th_ = BIO_RULE['WD']+shift.get('WD', 0)
    BT[m & (q4b >= th_) & np.isin(cur4, SRC['WD'][0])] = 'desert'
    BT[m & (q4b < th_) & np.isin(cur4, ('plains', 'snowy_taiga', 'taiga', 'desert'))] = 'forest'
    m = T4 == 3; th_ = BIO_RULE['TL']+shift.get('TL', 0)
    BT[m & (q4b >= th_) & twi4] = 'plains'
    BT[m & (q4b < th_) & (cur4 == 'plains')] = near_twi[m & (q4b < th_) & (cur4 == 'plains')]
    BCH = (BT != '') & (BT != cur4) & ~lock4 & (T4 > 0)
    BCH &= ~(snow16 & np.isin(cur4, SNOWYB))           # 눈 있는 칸의 추운 바이옴은 그대로(비 오는 눈밭 금지)
    BCH &= ~(snow16 & (BT == 'desert'))
    BCH &= ~((BT == 'desert') & ~DS4)                  # 사막 바이옴은 사막 쪽 땅에만
    FB = np.where(BCH, BT, cur4)
    for fv in np.unique(FB[T4 > 0]):
        lab, n = ndi.label((FB == fv) & (T4 > 0))
        if n == 0: continue
        sz = np.bincount(lab.ravel()); allnew = np.bincount(lab.ravel(), weights=(~BCH).ravel()) == 0
        isl = (sz < 48) & allnew; isl[0] = False
        BCH &= ~isl[lab]
    for _ in range(2):
        for bv in np.unique(BT[BCH]):
            lab, n = ndi.label(BCH & (BT == bv)); sz = np.bincount(lab.ravel()); sm = sz < 48; sm[0] = False
            BCH &= ~sm[lab]
        FB = np.where(BCH, BT, cur4)
        for bv in ('forest', 'plains', 'desert') + TWI:
            other = (FB != bv) & (T4 > 0)
            lab, n = ndi.label(other); sz = np.bincount(lab.ravel())
            edge_ = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1], lab[ndi.binary_dilation(T4 == 0) & (T4 > 0)]]))
            hole = (sz < 48); hole[0] = False; hole[edge_] = False
            hm = hole[lab] & ~lock4 & (T4 > 0) & ndi.binary_dilation(FB == bv, iterations=1) & ~snow16
            okc = {'forest': ('forest', 'plains', 'snowy_taiga', 'taiga', 'desert', 'windswept_hills'), 'plains': ('plains', 'forest', 'desert', 'taiga', 'windswept_hills') + TWI,
                   'desert': ('desert', 'plains', 'forest', 'taiga', 'windswept_hills', 'snowy_taiga')}.get(bv, (bv, 'plains'))
            hm &= np.isin(cur4, okc)
            if bv == 'desert': hm &= (T4 <= 2) & DS4
            if bv in TWI: hm &= T4 == 3
            if bv == 'forest': hm &= T4 >= 2
            BT[hm] = bv; BCH |= hm & (cur4 != bv); BCH &= ~(hm & (cur4 == bv))
    BCH = prune_new(BT, BCH)
    for bv in np.unique(BT[BCH]):                      # 정리 뒤 남은 48칸 미만 새 덩어리도 없앰
        lab, n = ndi.label(BCH & (BT == bv)); sz = np.bincount(lab.ravel()); sm = sz < 48; sm[0] = False
        BCH &= ~sm[lab]
    # 새 바이옴에 완전히 둘러싸인 48칸 미만 옛 바이옴 섬(완충 무작위 문턱에 걸려 남은 것 — 1차 타일 X2930 Z2360)은 단단한 잠금이 아니면 둘레 바이옴으로 메움
    FB = np.where(BCH, BT, cur4)
    for cv in np.unique(FB[(T4 > 0) & ~BCH]):
        lab, n = ndi.label((FB == cv) & ~BCH & (T4 > 0))
        for k, s in enumerate(ndi.find_objects(lab)):
            if s is None: continue
            s2 = (slice(max(s[0].start-1, 0), s[0].stop+1), slice(max(s[1].start-1, 0), s[1].stop+1))
            mm = lab[s2] == k+1
            if mm.sum() >= 48: continue
            ring = ndi.binary_dilation(mm) & ~mm
            if not ring.any() or not BCH[s2][ring].any(): continue
            one = (FB[s2][ring] == FB[s2][ring][0]).all()
            if not (BCH[s2][ring].all() or one): continue                    # 둘레가 모두 바뀐 칸이거나, 한 바이옴(일부는 이번에 바뀜)일 때
            if (lock16[s2][mm] | snow16[s2][mm]).any(): continue
            u, c = np.unique(FB[s2][ring], return_counts=True); bv = u[np.argmax(c)]
            if bv == '' or bv not in ('forest', 'plains', 'desert') + TWI: continue
            if bv == 'desert' and not DS4[s2][mm].all(): continue
            sub_bt = BT[s2]; sub_bt[mm] = bv
            sub_b = BCH[s2]; sub_b[mm] = cur4[s2][mm] != bv
    return BT, BCH
BA = {'LD': (SRC['LD'][0], ('desert',)), 'WD': (SRC['WD'][0], ('desert',))}
shift = {}; OVL = {}; TRIED = []
MC_NEW = {t: meas_cls(t, NEWPH) for t in ('LD', 'WD')}
def overlaps(shift):
    BT, BCH = biome_plan(shift)
    bfull = np.where(np.repeat(np.repeat(BCH, 4, 0), 4, 1)[:H, :W], np.repeat(np.repeat(BT, 4, 0), 4, 1)[:H, :W], bn[bio])
    o = {}
    for t in ('LD', 'WD'):
        a_, b_ = BA[t]
        bidx = np.where(np.isin(bfull, b_), 1.0, np.where(np.isin(bfull, a_), 0.0, 0.5))
        o[t] = trans_overlap(MC_NEW[t], bidx, DOM[t] & land)
    return o
OVL = overlaps(shift); TRIED.append((dict(shift), dict(OVL)))
log('전환선 겹침(재질–바이옴)', OVL)
for t in [t for t in ('LD', 'WD') if OVL[t] >= 64]:
    best = (OVL[t], 0.0)
    for sh in (0.03, -0.03, 0.06, -0.06, 0.09, -0.09, 0.12, -0.12):
        s2 = dict(shift); s2[t] = sh
        o = overlaps(s2); TRIED.append((s2, o))
        log('  이동', t, sh, o[t])
        if o[t] < best[0]: best = (o[t], sh)
        if o[t] < 64: break
    shift[t] = best[1]
OVL = overlaps(shift)
BT, BCH = biome_plan(shift)
log('전환선 겹침 최종', OVL, shift)
BNAMES = sorted(set(BT[BCH].tolist()))
assert '' not in BNAMES and all(nm in ('forest', 'plains', 'desert') + TWI for nm in BNAMES), BNAMES
BIOT = np.full(B4.shape, -1, np.int16)
for i, nm in enumerate(BNAMES): BIOT[BCH & (BT == nm)] = i
FULLB = [('beartycoon:' if nm in TWI or nm == 'old_lakebed' else 'minecraft:')+nm for nm in BNAMES]     # 단풍 바이옴은 황혼 데이터팩(twilight_autumn) 이름공간
log('바이옴 바뀌는 4×4칸', int(BCH.sum()), {nm: int((BIOT == i).sum()) for i, nm in enumerate(BNAMES)})
bch_full = np.repeat(np.repeat(BCH, 4, 0), 4, 1)[:H, :W]
bnew_full = np.where(bch_full, np.repeat(np.repeat(BT, 4, 0), 4, 1)[:H, :W], bn[bio])
WEATHER = dict(눈바닥·눈층_위_새_비바이옴=int((bch_full & snowtop & ~np.isin(bnew_full, SNOWYB)).sum()), 추운바이옴_안_새잔디=int((CHG & (NEWPH == 1) & np.isin(bnew_full, SNOWYB)).sum()),
               도메인_눈얼음바닥=int((ANY & (ph == 4)).sum()), 도메인_눈층포함=int((ANY & snowtop).sum()),
               눈덮인타이가_숲으로_4x4=int((BCH & (cur4 == 'snowy_taiga') & (BT == 'forest')).sum()))
# ---------------- 리전 ----------------
def regions_of(mask):
    zz, xx = np.nonzero(mask); return {f'r.{a}.{b}.mca' for a, b in set(zip((xx//512).tolist(), (zz//512).tolist()))}
touch = (NEWTOP > 0) | (NEWCOV > 0)
tb = np.zeros((H, W), bool)
for s_ in SWAP: tb[max(s_['z']-8, 0):s_['z']+9, max(s_['x']-8, 0):s_['x']+9] = True
for c_ in CACT: tb[c_['z'], c_['x']] = True
REGS = sorted(regions_of(touch | tb | bch_full))
bad = [r for r in REGS if r[:-4] not in ALLOW]
assert not bad, bad
log('리전', len(REGS), REGS)
# ---------------- 수치 ----------------
SIM = {}
for t in ('LD', 'WD'):
    dom = DOM[t] & land
    den = land & ~EXCN[gid] & ~path
    a_ = zone_table(t, meas_cls(t, ph), dom, pc, den); b_ = zone_table(t, MC_NEW[t], dom, pc, den)
    cov_new = np.where(NEWCOV > 1, 0, cov); cov_new = np.where(NEWCOV == 1, NI['air'], cov_new)
    pn = plant_cls(cov_new, NEWPH, names)
    for k_, v_ in ((SDG, 2), (TDG, 2), (DBU, 2)): pn[NEWCOV == k_] = v_
    for c_ in CACT:
        if c_['유형'] == t: pn[c_['z'], c_['x']] = 3
    pa = zone_table(t, PL0, dom, pc, land, T=PLANT_T[t]); pb = zone_table(t, pn, dom, pc, land, T=PLANT_T[t])
    SIM[t] = dict(바닥_현재=a_, 바닥_설계후=b_, 식물_현재=pa, 식물_설계후=pb, 바뀌는바닥열=int((CHG & DOM[t]).sum()), 식물바꿈열=int((swapP & DOM[t]).sum()),
                  잠긴열비율={zn: round(float((dom & locked & (zone_of(pc) == zi)).sum()/max(int((dom & (zone_of(pc) == zi)).sum()), 1)*100), 1) for zi, zn in ((1, '예고대'), (2, '혼합대'), (3, '진입대'))},
                  바닥부족=SHORT[t], 식물=SHORT_P[t], 선인장=sum(1 for c in CACT if c['유형'] == t),
                  선인장_진입대1천칸당=round(sum(1 for c in CACT if c['유형'] == t)/max(int((dom & (zone_of(pc) == 3)).sum()), 1)*1000, 3))
zt = zone_of(ptree); tr = {}
sel = (TT_ == 3) & (TLA | TLB)
for zi, zn in ((1, '예고대'), (2, '혼합대'), (3, '진입대')):
    ss = sel & (zt == zi)
    a0_ = int((ss & TLA).sum()); a1_ = int((ss & TLA & ~swapped).sum())
    tr[zn] = dict(그루=int(ss.sum()), 황혼모양_현재=round(a0_/max(ss.sum(), 1)*100, 1), 황혼모양_설계후=round(a1_/max(ss.sum(), 1)*100, 1), 목표=TL_SIG_T[zi-1], 교체=int((ss & swapped).sum()))
SIM['TL'] = dict(나무=tr, 나무부족=SHORT_T, 나무교체=len(SWAP), 바람외벽12안_새나무=sum(1 for s in SWAP if WALL12[s['z'], s['x']]))
spots = {}
for k, nm in ((3, '침식암반'), (10, '모래'), (11, '테라코타')):
    lab, n = ndi.label((newg == k) & FLR, structure=np.ones((3, 3)))
    sz = np.bincount(lab.ravel()); hc = np.bincount(lab.ravel(), weights=CHG.ravel()) > 0
    spots[nm] = int(((sz < 50) & hc)[1:].sum())
R = dict(출발='Editing/03-2B2_저장후판독.npz(지금 작업장)', B12바뀐열=int(B12.sum()), B12바뀐열중_B3도메인=int((B12 & ANY).sum()), B12바뀐열_변경예정=int((B12 & (CHG | (NEWCOV > 0) | tb | bch_full)).sum()),
         진입로잠금_도메인=int((ENTRY16 & ANY).sum()), 진입로잠금_변경예정=int((ENTRY16 & (CHG | (NEWCOV > 0) | tb | bch_full)).sum()),
         시뮬레이션=SIM, 반점=spots, 새직선_정확16·흔들32=NPAIR, 일차=NPAIR1, 참고_흔들16=NSTRb, 직선되돌림반복=it, 직선형덩어리되돌림=NSTRAIGHT, 가는띠되돌림=NWORM,
         전환선겹침=OVL, 바이옴경계이동=shift, 겹침시도=TRIED, 바이옴={nm: int((BIOT == i).sum()) for i, nm in enumerate(BNAMES)}, 날씨=WEATHER,
         리전=REGS, 나무교체=len(SWAP), 선인장=len(CACT), 바뀌는바닥열=int(CHG.sum()), 덮개=dict(마른풀로=int(np.isin(NEWCOV, (SDG, TDG, DBU)).sum()), 지움=int((NEWCOV == 1).sum())),
         바닥블록={KEYS[k]: int((NEWTOP == k).sum()) for k in range(2, len(KEYS)) if (NEWTOP == k).any()},
         단색외테라코타_새로=int(sum((NEWTOP == K(k)).sum() for k in KEYS if 'terracotta' in k and k != 'minecraft:terracotta')))
(QA/'03-2B3_설계수치.json').write_text(json.dumps(R, ensure_ascii=False, indent=1, default=int), encoding='utf8')
np.savez_compressed(ED/'03-2B3_설계.npz', newg=newg, grp0=grp0, newph=NEWPH, ph=ph, chg=CHG, newtop=NEWTOP, newcov=NEWCOV, biot=BIOT, typemap=TYPEMAP,
                    fade=S_.astype(np.float16), locked=locked, b12=B12, entry16=ENTRY16, wall12=WALL12, dryarea=DRYAREA, pc=pc.astype(np.float16))
(ED/'03-2B3_설계.json').write_text(json.dumps(dict(KEYS=KEYS, 바이옴=FULLB, 교체=SWAP, 선인장=CACT, 리전=REGS), ensure_ascii=False), encoding='utf8')
for t in ('LD', 'WD'):
    print(t, TNAME[t], '바뀌는바닥열', SIM[t]['바뀌는바닥열'], '식물바꿈', SIM[t]['식물바꿈열'], '잠김%', SIM[t]['잠긴열비율'], '선인장', SIM[t]['선인장'], SIM[t]['선인장_진입대1천칸당'])
    for zn in ('예고대', '혼합대', '진입대'):
        print('   ', zn, '바닥 현재', SIM[t]['바닥_현재'][zn]['값'], '설계', SIM[t]['바닥_설계후'][zn]['값'], '목표', SIM[t]['바닥_설계후'][zn]['목표'],
              '| 식물', SIM[t]['식물_현재'][zn]['값'], '→', SIM[t]['식물_설계후'][zn]['값'], '목표', SIM[t]['식물_설계후'][zn]['목표'])
print('TL', SIM['TL']['나무'])
print('반점', spots, '날씨', WEATHER)
# ---------------- 설계 확인 그림(왼쪽 = 지금, 오른쪽 = 설계) ----------------
from PIL import Image
COL = {0: (90, 90, 90), 1: (96, 160, 64), 3: (128, 128, 132), 4: (240, 244, 250), 5: (80, 62, 52), 7: (150, 145, 140), 10: (222, 204, 140), 11: (168, 98, 70)}
def render(gm, box, step=1, outline=None, dry=None):
    x0, z0, x1, z1 = box
    a = gm[z0:z1:step, x0:x1:step]; img = np.zeros(a.shape+(3,), np.float32)
    for k, c in COL.items(): img[a == k] = c
    if dry is not None:
        d = dry[z0:z1:step, x0:x1:step] & (a == 1); img[d] = (150, 160, 70)
    img[water[z0:z1:step, x0:x1:step]] = (52, 90, 170)
    hs = gf[z0:z1:step, x0:x1:step]; sh = np.clip(1+0.06*(np.roll(hs, 1, 0)-hs)+0.06*(np.roll(hs, 1, 1)-hs), 0.7, 1.25)
    img = img*sh[..., None]
    out_ = ~ANY[z0:z1:step, x0:x1:step]; img[out_] *= 0.5
    if outline is not None:
        o = outline[z0:z1:step, x0:x1:step]; img[o] = (255, 60, 200)
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
def bedge(bm):
    e = np.zeros((H, W), bool); e[:, :-1] |= bm[:, :-1] != bm[:, 1:]; e[:-1, :] |= bm[:-1, :] != bm[1:, :]; return e & ANY
be0 = bedge(bn[bio]); be1 = bedge(bnew_full)
grpN = np.where(CHG, newg, grp0); grpN = np.where(CHG & (NEWTOP == GRV), 7, grpN)
BOX = {'W6': (3160, 2420, 4840, 4260), 'W8': (4100, 1700, 5920, 4200), 'W11황혼로비': (2210, 1900, 3800, 2800)}
for nm, box in BOX.items():
    st = 2 if (box[2]-box[0]) > 1200 else 1
    a = render(grp0, box, st, be0); b = render(grpN, box, st, be1, DRYAREA)
    c = Image.new('RGB', (a.width*2+8, a.height), (20, 20, 20)); c.paste(a, (0, 0)); c.paste(b, (a.width+8, 0))
    c.save(PV/f'03-2B3_설계확인_{nm}.png')
log('끝')
