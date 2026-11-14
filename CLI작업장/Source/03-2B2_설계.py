"""03-2B2 서부 접경 설계(월드 쓰기 없음): W1 화산–엘프, W4 로비–엘프, W7 엘프–늪, W11 서부 짝(화산–엘프 102, 엘프–늪 212, 로비–늪 612).
출발: 지금 작업장 월드(B1 보정 결과) = Editing/03-2B1보정_저장후판독.npz. B1에서 바뀐 열(원본 03-2A 판독과 다른 열)은 잠금 + 그 테두리 32블록 완충.
B1 보정에서 굳힌 규칙(03-2B1보정_설계.py)을 그대로 쓴다
 - 노이즈는 블록 단위 매끄러운 노이즈만(4×4·8×8 반복·계단 문턱 없음)
 - 완충 32블록(지역 본체 테두리·도메인 이음선·B1 바뀐 열 테두리) / 64블록(도메인 밖·허용 리전 밖·03-1 잠김), 거리 ±6블록 굽은 흔들림
 - p 0.05칸 목표는 잠기지 않은 칸 안에서만, 칸 문턱은 p로 연속 보간, p에 ±0.05 굽은 흔들림, 점수장·p는 ±9블록 굽은 노이즈로 비틂
 - 보충 없음(잠긴 칸 몫을 자유 칸에 몰지 않음). 못 맞춘 몫은 부족으로 보고
 - 암반 = σ4 경사 1:2 안팎·능선·기존 바위 둘레만, 윤곽은 사면을 따라(원 열기 없음), 기존 바위·능선·절벽에 닿지 않은 새 암반 없앰, 폭 5 미만 띠 메움
 - 600칸 미만이면서 원래 같은 재질 30% 미만인 외딴 새 덩어리 없앰
 - 수관 걷은 지면 재질로 새 직선(정확 16칸·±1칸 32칸) 0, 남으면 둘레 되돌림
사용자 결정(B2)
 1 재질은 지형 우선: 숲 바닥(포드졸·이끼·거친 흙)은 나무 덩어리 아래·가장자리만, 자갈은 바위 둘레 산록만, 진흙은 기존 진흙 둘레의 낮은 곳만(물 추가 0)
 2 비율은 지형이 허락하는 만큼
 3 ① 창백한 나무 = 기존 자작(새로 만들지 않음) ② W4 뒤집기(20·25·55 → 55·25·20) ③ 관문 없음(시야 가리는 새 나무: W4 밀도 보강만, 길 6칸 밖)
 4 창백한 정원: 화산 쪽 p>0.7(±0.04 굽은 흔들림), 4×4칸 16열 모두 활엽 수관(엘프 짙은참나무 포함)에서 8칸 밖, 28×28 미만 섬 없음
 5 엘프 나무 예고: W4·W7 엘프 쪽 혼합·진입대에 엘프 본체 축소형 짙은참나무 틀(Editing/03-2B2_나무틀.json '엘프축소') 군락, 교체로(W4만 +35그루 보강)
출력: Editing/03-2B2_설계.npz·json, QA/03-2B2_설계수치.json, Preview/03-2B2_설계확인_*.png
시드 32221. 실행: python -I Source/03-2B2_설계.py"""
import sys, json, time
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import numpy as np
from scipy import ndimage as ndi
from scipy.special import ndtr
from b22_접경 import *
ED = WS/'Editing'; QA = WS/'QA'; PV = WS/'Preview'; ROOT = WS.parent
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
# ---------------- 읽기(지금 작업장 = B1 보정 저장본) ----------------
S0 = np.load(ED/'03-2B1보정_저장후판독.npz')
names = json.loads((ED/'03-2B1보정_저장후_블록이름.json').read_text(encoding='utf8'))
bnames = json.loads((ED/'03-2B1보정_저장후_바이옴이름.json').read_text(encoding='utf8'))
g = S0['g'].astype(np.int32); gid = S0['gid'].astype(np.int32); cov = S0['cov'].astype(np.int32); fl = S0['fl']
tid = S0['tid'].astype(np.int32); top = S0['top'].astype(np.int32); bio = S0['bio'].astype(np.int32)
A0 = np.load(ED/'03-2A_판독.npz'); nA = json.loads((ED/'03-2A_블록이름.json').read_text(encoding='utf8')); bA = json.loads((ED/'03-2A_바이옴이름.json').read_text(encoding='utf8'))
NAo = np.array(nA, dtype=object); NBo = np.array(names, dtype=object)
B1CHG = (NAo[A0['gid']] != NBo[gid]) | (NAo[A0['cov']] != NBo[cov]) | (A0['g'] != g) | (NAo[A0['tid']] != NBo[tid]) | (A0['top'] != top) | \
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
DOM = domains(wz, pair); ANY = DOM['VE'] | DOM['LE'] | DOM['ES'] | DOM['LS']
TYPEMAP = np.zeros((H, W), np.uint8)
for i, t in enumerate(TYPES): TYPEMAP[DOM[t]] = i+1
pc = p_common(p0, wz, pair)
ph = phys_map(gid, cov, names)
NI = {n: i for i, n in enumerate(names)}
EXCN = np.array([any(k in n for k in ('planks', 'slab', 'stairs', 'bricks', 'wall', 'glass', 'concrete', 'polished', 'chiseled', 'cut_', 'smooth_stone', 'hay',
                                      'crafting', 'bone_block', 'fence')) for n in names])
LOGN = np.array([('_log' in n or '_wood' in n or n == 'mushroom_stem') for n in names])
LEAFN = np.array(['leaves' in n for n in names])
PLANTN = np.array([n in ('short_grass', 'tall_grass', 'fern', 'large_fern', 'dandelion', 'poppy', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'allium',
                         'blue_orchid', 'red_tulip', 'orange_tulip', 'white_tulip', 'pink_tulip', 'bush', 'firefly_bush', 'leaf_litter', 'snow',
                         'short_dry_grass', 'tall_dry_grass', 'dead_bush', 'sweet_berry_bush', 'pink_petals', 'wildflowers', 'lily_of_the_valley') for n in names])
path = gid == NI['dirt_path']; path2 = ndi.binary_dilation(path, iterations=2)
trunk = LOGN[cov]
near_water = ndi.binary_dilation(water, iterations=3)
locked = ~land | (own > 0) | near_water | path2 | EXCN[gid] | core | sea | ~AM | np.isin(ph, (0, 4, 10)) | B1CHG | chg9
log('B1 바뀐 열', int(B1CHG.sum()), '그중 B2 도메인', int((B1CHG & ANY).sum()), '잠금', int((ANY & locked).sum()), '/', int(ANY.sum()))
GRP = np.zeros(32, np.uint8); GRP[1] = 1; GRP[[2, 6, 7, 8, 9]] = 2; GRP[3] = 3; GRP[4] = 4; GRP[5] = 5; GRP[10] = 6
grp0 = GRP[ph]
# ---------------- 노이즈(블록 단위, 격자 없음) ----------------
rng = np.random.default_rng(32221)
def snoise(sig):
    if sig < 3:
        a = ndi.gaussian_filter(rng.standard_normal((H, W)).astype(np.float32), sig)
    else:
        a = ndi.gaussian_filter(rng.standard_normal((H//4+2, W//4+2)).astype(np.float32), sig/4)
        a = ndi.zoom(a, 4, order=3)[:H, :W]
    a -= a.mean(); a /= a.std()+1e-9
    return a.astype(np.float32)
NR = snoise(3.0); NM = snoise(8.0); NL = snoise(24.0); NB = snoise(1.6); NP = snoise(20.0); NU = snoise(16.0); NF = snoise(2.5); NZ = snoise(6.0)
log('노이즈')
# ---------------- 지형 장 ----------------
gf = g.astype(np.float32)
g3 = ndi.gaussian_filter(gf, 2.5); gz_, gx_ = np.gradient(g3); slope3 = np.hypot(gx_, gz_); del gz_, gx_
lapF = ndi.gaussian_filter(gf, 2.0)-ndi.gaussian_filter(gf, 6.0)
g4 = ndi.gaussian_filter(gf, 4.0); gz_, gx_ = np.gradient(g4); slope4 = np.hypot(gx_, gz_); del gz_, gx_, g4
drock = ndi.distance_transform_edt(ph != 3).astype(np.float32)
wetS = wet_src(ph, water, sea)
dwet = ndi.distance_transform_edt(~wetS).astype(np.float32)
# 진흙 씨앗: 150칸 이상 기존 진흙 덩어리만(작은 점에서 거리로 키우면 원형 덩어리가 생김 — 설계 1차 그림 확인)
_lab, _n = ndi.label(ph == 5, structure=np.ones((3, 3))); _sz = np.bincount(_lab.ravel()); _sz[0] = 0
MUDSEED = (_sz >= 150)[_lab]; del _lab
dmud, imud = ndi.distance_transform_edt(~MUDSEED, return_indices=True)
hmud = g[imud[0], imud[1]]; del imud
dpath = ndi.distance_transform_edt(~path).astype(np.float32)
log('지형장')
# ---------------- 완충(굽은 경계) ----------------
seam = np.zeros((H, W), bool)
for t in TYPES: seam |= DOM[t] & ndi.binary_dilation(ANY & ~DOM[t], iterations=1)
FS64 = (~ANY & (own == 0) & land) | ~AM | core | chg9
FS32 = (own > 0) | seam | B1CHG
NW = np.clip(3*snoise(4.0), -6, 6)
S_ = np.minimum(np.clip((ndi.distance_transform_edt(~FS64)-6+NW)/64, 0, 1), np.clip((ndi.distance_transform_edt(~FS32)-6+NW)/32, 0, 1)).astype(np.float32)
S_[FS64 | FS32] = 0; del NW
U = ndtr(NU).astype(np.float32)
FADE_OK = S_ > U
log('완충')
# ---------------- 나무 교체 ----------------
TPL = json.loads((ED/'03-2B2_나무틀.json').read_text(encoding='utf8'))
TPL['화산'] = json.loads((ED/'03-2B1_나무틀.json').read_text(encoding='utf8'))['화산']
for k in TPL:
    for t_ in TPL[k]:
        if '높이' not in t_: t_['높이'] = int(max(b[1] for b in t_['블록'])+1)
tx, tz, ty, th = T['x'], T['z'], T['y'], T['h']
tbase = tree_base([nA[i] for i in T['log']]); crowned = T['leaf'] >= 0
twet6 = dwet[tz, tx] <= 6
lockT = ndi.binary_dilation((own > 0) | core | sea | ~AM | B1CHG | chg9, iterations=8) | ndi.binary_dilation(water, iterations=3)
elig_all = ~lockT[tz, tx] & FADE_OK[tz, tx] & (dpath[tz, tx] > 4) & crowned
TT_ = TYPEMAP[tz, tx]
ptree = pc[tz, tx]
rt = np.random.default_rng(32222)
SWAP = []; swapped = np.zeros(len(tx), bool); newcls = np.zeros(len(tx), np.uint8)
TCLS = {t: tree_cls(t, tbase, crowned, twet6) for t in TYPES}
def add_swap(k, t, to_cls, kn, th_):
    tl = TPL[kn]
    hs = np.array([abs(tt['높이']-int(th_)) for tt in tl])
    order = list(np.argsort(hs+rt.random(len(tl))*3))
    order = [o for o in order if tl[o]['반지름'] < dpath[tz[k], tx[k]]-1] if k >= 0 else order
    if not order: return False
    if k >= 0:
        SWAP.append(dict(i=int(k), x=int(tx[k]), z=int(tz[k]), y=int(ty[k]), 유형=t, 원래=int(TCLS[t][k]), 새=int(to_cls), 틀종류=kn, 틀후보=[int(o) for o in order[:6]],
                         회전=int(rt.integers(4)), 원래높이=int(th[k])))
        swapped[k] = True; newcls[k] = to_cls
    return True
SHORT_T = {}
for t in TYPES:
    sel = (TT_ == TYPES.index(t)+1) & (TCLS[t] > 0)
    idx = np.nonzero(sel)[0]
    cls = TCLS[t]; tg = TREE_T[t]; short = []
    for b in range(10):
        pm = (b+0.5)/10
        ii = idx[(ptree[idx] >= b/10) & ((ptree[idx] < (b+1)/10) if b < 9 else (ptree[idx] <= 1.0001))]
        if len(ii) == 0: continue
        fr = [interp3(pm, [v[c] for v in tg])/100 for c in range(3)]
        el = elig_all[ii] & ~swapped[ii]
        pr = NZ[tz[ii], tx[ii]]+rt.random(len(ii))*0.05
        def pick(mask, n):
            c = ii[mask & el & ~swapped[ii]]
            if n <= 0 or len(c) == 0: return []
            o = np.argsort(-(NZ[tz[c], tx[c]]+rt.random(len(c))*0.05))[:n]
            return list(c[o])
        if t == 'VE':
            n3 = int((cls[ii] == 3).sum()); d3 = int(round(fr[2]*len(ii)))-n3
            if d3 > 0:
                got = [k for k in pick((tbase[ii] == 'oak') & crowned[ii], d3) if add_swap(k, t, 3, '화산', th[k])]
            elif d3 < 0:
                got = [k for k in pick((tbase[ii] == 'spruce') & crowned[ii], -d3) if add_swap(k, t, 1, '엘프축소', th[k])]
            else: got = []
            # 엘프 쪽 일반 참나무 일부를 엘프 축소형 짙은참나무로(예고대 50% → p0.5에서 0)
            share = float(np.interp(pm, [0.15, 0.5], [0.5, 0.0]))
            c1 = (cls[ii] == 1) & ~swapped[ii]; ndark = int(((tbase[ii] == 'dark_oak') & c1).sum())
            nd = int(round(share*int(c1.sum())))-ndark
            got2 = [k for k in pick((tbase[ii] == 'oak') & crowned[ii], nd) if add_swap(k, t, 1, '엘프축소', th[k])]
            short.append(dict(p=round(pm, 2), 그루=len(ii), 화산고목_목표=round(fr[2]*100), 교체=len(got), 엘프짙은참나무로=len(got2),
                              화산고목_부족=int(max(0, d3-len(got))) if d3 > 0 else 0, 창백한나무_현재=round(float((cls[ii] == 2).mean()*100), 1), 창백한나무_목표=round(fr[1]*100)))
        elif t == 'LE':
            n3 = int((cls[ii] == 3).sum()); d3 = int(round(fr[2]*len(ii)))-n3
            over = np.array([(cls[ii] == c).mean()-fr[c-1] for c in (1, 2)])
            src_order = [1, 2] if over[0] >= over[1] else [2, 1]
            got = []
            for sc in src_order:
                need = d3-len(got)
                got += [k for k in pick((cls[ii] == sc), need) if add_swap(k, t, 3, '엘프축소', th[k])]
            short.append(dict(p=round(pm, 2), 그루=len(ii), 엘프_목표=round(fr[2]*100), 교체=len(got), 엘프_부족=int(max(0, d3-len(got)))))
        else:
            n1 = int((cls[ii] == 1).sum()); d1 = int(round(fr[0]*len(ii)))-n1
            got = [k for k in pick((cls[ii] == 2), d1) if add_swap(k, t, 1, '엘프축소', th[k])] if t == 'ES' else []
            # 물가 6칸 안 활엽(늪 수목)은 늪 쪽(p≥0.3, LS는 p≥0.5)에서 늪 본체 참나무 틀로(분류 그대로, 모습만)
            pth = 0.3 if t == 'ES' else 0.5
            got3 = [k for k in pick((cls[ii] == 3), 10**6) if pm >= pth and add_swap(k, t, 3, '늪', th[k])] if pm >= pth else []
            short.append(dict(p=round(pm, 2), 그루=len(ii), 엘프_목표=round(fr[0]*100), 엘프로=len(got), 엘프_부족=int(max(0, d1-len(got))) if t == 'ES' else None,
                              늪틀로=len(got3), 늪수목_현재=round(float((cls[ii] == 3).mean()*100), 1), 늪수목_목표=round(fr[2]*100)))
    SHORT_T[t] = short
log('나무 교체', len(SWAP), {t: sum(1 for s in SWAP if s['유형'] == t) for t in TYPES})
# W4 밀도 보강(+약 35그루, 03-2A 4.4): 엘프 쪽(p>0.6) 엘프 축소형 교체 나무 둘레 5–16블록에 군락으로
NEW = []
le_sw = np.array([[s['x'], s['z']] for s in SWAP if s['유형'] == 'LE' and s['틀종류'] == '엘프축소'])
alltree = np.zeros((H, W), bool); alltree[tz, tx] = True
dtree = ndi.distance_transform_edt(~alltree)
if len(le_sw):
    swm = np.zeros((H, W), bool); swm[le_sw[:, 1], le_sw[:, 0]] = True
    dsw = ndi.distance_transform_edt(~swm)
    cand = DOM['LE'] & (pc > 0.6) & ~locked & (ph == 1) & (slope3 < 0.35) & FADE_OK & (dpath > 6) & (dtree >= 7) & (dwet > 4) & (dsw >= 5) & (dsw <= 16) & ~trunk
    cz_, cx_ = np.nonzero(cand)
    sc = -dsw[cz_, cx_]/16+NZ[cz_, cx_]+rt.random(len(cz_))*0.3
    taken = np.zeros((H, W), bool)
    for o in np.argsort(-sc):
        if len(NEW) >= 35: break
        z_, x_ = int(cz_[o]), int(cx_[o])
        if taken[max(z_-7, 0):z_+8, max(x_-7, 0):x_+8].any(): continue
        tl = TPL['엘프축소']; order = [int(q) for q in np.argsort(rt.random(len(tl)))[:6] if tl[q]['반지름'] < dpath[z_, x_]-1]
        if not order: continue
        NEW.append(dict(i=-1-len(NEW), x=x_, z=z_, y=int(g[z_, x_]), 유형='LE', 원래=0, 새=3, 틀종류='엘프축소', 틀후보=order, 회전=int(rt.integers(4)), 원래높이=11, 새로심음=True))
        taken[z_, x_] = True
SWAP += NEW
log('W4 밀도 보강', len(NEW))
# 교체 후 숲 덩어리(바닥 재질 후보)
def disk(r):
    y, x = np.mgrid[-r:r+1, -r:r+1]; return x*x+y*y <= r*r
kind_after = {}
for t in TYPES:
    k_ = TCLS[t].copy(); k_[swapped] = newcls[swapped]; kind_after[t] = k_
cs = np.zeros((H, W), np.float32); ca = np.zeros((H, W), np.float32)
sprA = ((tbase == 'spruce') & ~swapped) | (swapped & (newcls == 3) & (TT_ == 1))
sprA &= ~(swapped & (TT_ == 1) & (newcls == 1))
np.add.at(cs, (tz[crowned & sprA], tx[crowned & sprA]), 1)
np.add.at(ca, (tz[crowned], tx[crowned]), 1)
for s in NEW: ca[s['z'], s['x']] += 1
def stand(pts):
    dn = ndi.gaussian_filter(pts, 6)*(2*np.pi*36)
    m = (dn+0.5*NF) >= 3.0
    m = ndi.binary_closing(m, structure=disk(2))
    lab, n = ndi.label(m); sz = np.bincount(lab.ravel()); sz[0] = 0
    return (sz >= 120)[lab]
can_s = stand(cs); can_a = stand(ca)
log('숲 덩어리', int((can_s & ANY).sum()), int((can_a & ANY).sum()))
# ---------------- 바닥 배분 ----------------
STRWALL = ndi.binary_dilation(Dg['wmap'], iterations=6)
thr = 0.5+0.08*NR
rock_ok = ((slope4 >= thr) | ((lapF > 1.2) & (slope4 >= 0.3)) | ((drock <= 2) & (slope4 >= 0.3))) & ~STRWALL
rock_s = 2*np.clip(slope4-0.3, 0, 1.5)+0.6*np.clip(lapF/3, 0, 1)+0.3*np.clip((g3-100)/60, 0, 1)+0.5*(drock <= 3)+0.25*NR
apron = (drock <= 4) & (slope3 >= 0.3)
# 진흙: 기존 진흙 12칸 안, 그 진흙보다 1칸 넘게 높지 않은 낮은 곳, 완만한 곳
low = g <= hmud+1
# 거리 상한을 굽은 노이즈로 2–14칸 사이에서 흔든다(윤곽이 씨앗의 평행 띠·원이 되지 않게)
mud_ok = (dmud <= 2+12*ndtr(1.3*NM)) & low & (slope3 < 0.35)
mud_s = -0.5*dmud/12+0.6*np.clip((hmud+1-g)/2, 0, 1)+0.7*NM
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
rock_ok = warp(rock_ok, 0) > 0.5; rock_s = warp(rock_s); mud_s = warp(mud_s); pq = np.clip(warp(pq), 0, 1)
mud_ok = (warp(mud_ok, 0) > 0.5) & low & (slope3 < 0.35)
del WZ, WX
log('비틀기')
newg = grp0.copy()
SHORT = {}
CEN = (np.arange(20)+0.5)/20
for t in TYPES:
    dom = DOM[t] & land & (ph > 0)
    base_ = dom & ~locked
    el = base_ & (ph == 1) & ~trunk                                   # 잔디(흙)만 바꾼다. 기존 포드졸·거친 흙·자갈·암반·진흙은 그대로
    tgts = FLOOR_T[t]
    bidx = np.minimum((pq*20).astype(np.int32), 19)
    Nb = np.bincount(bidx[base_], minlength=20).astype(np.float64)
    mc0 = meas_cls(t, ph, water, sea, dwet)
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
        sel = cand & free & (score >= np.interp(pcl, CEN, thr_))
        new[sel] = val; free[sel] = False
        return np.bincount(bi[sel], minlength=20).astype(np.float64)
    TG = np.array([[interp3(c, [v[k] for v in tgts])/100 for k in range(3)] for c in CEN])
    if t in ('VE', 'LE'):
        w3 = TG[:, 2]*Nb-ex[2]
        nR = alloc(rock_s[ez, ex_], rock_ok[ez, ex_], w3, 3)
        stand_ = (can_s if t == 'VE' else can_a)[ez, ex_]; ap = apron[ez, ex_]
        w2 = TG[:, 1]*Nb-ex[1]
        nC = alloc(1.0*stand_+0.6*ap+0.2*NB[ez, ex_], stand_ | ap, w2, 2)
        short = [dict(p=round(float(CEN[b]), 3), 칸=int(Nb[b]), 목표=[round(x*100) for x in TG[b]], 현재=[round(float(ex[k][b]/max(Nb[b], 1)*100), 1) for k in range(3)],
                      암반_부족=int(max(0, round(w3[b]-nR[b]))), 흙자갈_부족=int(max(0, round(w2[b]-nC[b])))) for b in range(20) if Nb[b] > 0]
    else:
        w3 = TG[:, 2]*Nb-ex[2]
        nM = alloc(mud_s[ez, ex_], mud_ok[ez, ex_], w3, 5)
        stand_ = can_a[ez, ex_]
        w2 = TG[:, 1]*Nb-ex[1]
        nC = alloc(1.0*stand_-0.02*np.minimum(dwet[ez, ex_], 40)+0.2*NB[ez, ex_], stand_ & (pcl >= 0.15), w2, 2)
        short = [dict(p=round(float(CEN[b]), 3), 칸=int(Nb[b]), 목표=[round(x*100) for x in TG[b]], 현재=[round(float(ex[k][b]/max(Nb[b], 1)*100), 1) for k in range(3)],
                      진흙_부족=int(max(0, round(w3[b]-nM[b]))), 습윤토양_부족=int(max(0, round(w2[b]-nC[b])))) for b in range(20) if Nb[b] > 0]
    newg[ez, ex_] = new
    SHORT[t] = short
log('배분', {t: int(((newg != grp0) & DOM[t]).sum()) for t in TYPES})
ELALL = ANY & land & ~locked & (ph == 1) & ~trunk
OKK = {3: rock_ok | (slope4 >= 0.3), 5: mud_ok, 2: can_a | can_s | apron}
for k, sg in ((3, 1.5), (5, 2.0), (2, 2.0)):
    mk = newg == k
    sm = ndi.gaussian_filter(mk.astype(np.float32), sg) > 0.5
    add = ELALL & sm & ~mk & (newg == 1) & OKK[k]
    rem = ELALL & mk & ~sm
    newg[add] = k; newg[rem] = 1
log('묶기')
D7 = disk(3); D5 = disk(2)
ELB = ELALL
KS = (1, 2, 3, 5)
def deband(newg):
    ind = np.stack([ndi.gaussian_filter(((newg == k) & ANY).astype(np.float32), 2.0) for k in KS])
    maj = np.array(KS, np.uint8)[np.argmax(ind, axis=0)]; del ind
    nearchg = ndi.binary_dilation((newg != grp0) & ANY, iterations=4)
    for k in KS:
        m = (newg == k) & ANY
        thin = m & ~ndi.binary_dilation(ndi.binary_opening(m, structure=D5), iterations=1) & ELB
        r = thin & nearchg & (maj != k)
        r &= ~((maj == 3) & (slope4 < 0.3)) & ~((maj == 5) & ~mud_ok) & ~((maj == 2) & ~OKK[2])
        newg[r] = maj[r]
    return newg
def cleanup(newg, rounds=2):
    for _ in range(rounds):
        newg = deband(newg)
        for k in KS:
            chg = newg != grp0
            m = (newg == k) & ANY
            op = ndi.binary_opening(m, structure=D7)
            keep = m & ndi.binary_dilation(op, iterations=3)
            r = m & ~keep & chg
            newg[r] = grp0[r]
        chg = newg != grp0
        for k in KS:
            m = (newg == k) & ANY
            lab, n = ndi.label(m, structure=np.ones((3, 3)))
            if n == 0: continue
            sz = np.bincount(lab.ravel()); hc = np.bincount(lab.ravel(), weights=chg.ravel()) > 0
            small = (sz < 50) & hc; small[0] = False
            r = small[lab] & chg
            newg[r] = grp0[r]
    # 기존 바위·능선·절벽에 닿지 않은 새 암반, 기존 진흙에 닿지 않은 새 진흙은 없앰
    for k, anchor in ((3, (grp0 == 3) | (lapF > 1.5) | (slope3 >= 0.9)), (5, ndi.binary_dilation(MUDSEED, iterations=1))):
        m = (newg == k) & ANY
        lab, n = ndi.label(m, structure=np.ones((3, 3)))
        if n:
            ok = np.bincount(lab.ravel(), weights=(anchor & m).ravel()) > 0; ok[0] = True
            r = ~ok[lab] & (newg != grp0) & m
            newg[r] = grp0[r]
    # 600칸 미만·원래 같은 재질 30% 미만 외딴 새 덩어리
    for k in KS:
        m = (newg == k) & ANY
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
    for k in (2, 3, 5):
        chg_ = (newg != grp0) & ANY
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
NSTRAIGHT = straight_revert(newg)
newg = cleanup(newg)
log('직선형 덩어리 되돌림', NSTRAIGHT)
# 사면을 따라 구불구불하게 이어진 가는 새 암반 띠(평균 폭 2·넓이/둘레 < 12, 1차 타일 X1390–1450 Z2040–2170): 등고선 띠로 보이므로 되돌림
def worm_revert(newg):
    nrev = 0
    m = (newg == 3) & (grp0 != 3) & ANY
    lab, n = ndi.label(m, structure=np.ones((3, 3)))
    for i, s in enumerate(ndi.find_objects(lab)):
        mm = lab[s] == i+1; a = int(mm.sum())
        if a < 150: continue
        per = int((mm & ~ndi.binary_erosion(mm)).sum())
        if 2*a/max(per, 1) < 12:
            sub = newg[s]; sub[mm] = grp0[s][mm]; nrev += a
    return nrev
NWORM = worm_revert(newg)
newg = cleanup(newg)
log('가는 암반 띠 되돌림', NWORM)
# ---------------- 직선 재질 경계 검사(수관 걷은 지면) ----------------
from b21보정_직선 import fill_under, straight_new
unknownA = trunk | ((gid == NI['dirt']) & ndi.binary_dilation(trunk, iterations=1))
CHG = (newg != grp0) & ANY
mchk = ndi.binary_dilation(ANY, iterations=2) & land
c0 = fill_under(grp0, unknownA)
def straight2(c1):
    n1, l1, m1 = straight_new(c0, c1, mchk, L=16, tol=0); n2, l2, m2 = straight_new(c0, c1, mchk, L=32, tol=1)
    return n1+n2, l1+l2, m1 | m2, (n1, n2)
c1 = fill_under(newg, unknownA & ~CHG)
NSTR, STRL, STRM, NPAIR = straight2(c1)
NPAIR1 = NPAIR
log('1차 새 직선(정확16, ±1칸32)', NPAIR, [(q['축'], q['길이'], q['x'], q['z']) for q in STRL[:10]])
it = 0
while NSTR and it < 4:
    rad = ndi.distance_transform_edt(~STRM)
    r = CHG & (rad < 5+2*NR)
    newg[r] = grp0[r]; newg = cleanup(newg)
    CHG = (newg != grp0) & ANY
    c1 = fill_under(newg, unknownA & ~CHG)
    NSTR, STRL, STRM, NPAIR = straight2(c1); it += 1
NSTRb = straight_new(c0, c1, mchk, L=16, tol=1)[0]
log('새 직선 재질 경계(정확16, ±1칸32)', NPAIR, '참고 ±1칸16', NSTRb, '반복', it)
log('바뀌는 열', int(CHG.sum()), {t: int((CHG & DOM[t]).sum()) for t in TYPES})
# ---------------- 블록 지정 ----------------
KEYS = ['', 'AIR']
def K(s):
    if s not in KEYS: KEYS.append(s)
    return KEYS.index(s)
GR = K('minecraft:grass_block[snowy=false]')
POD, CD, GRV = K('minecraft:podzol[snowy=false]'), K('minecraft:coarse_dirt'), K('minecraft:gravel')
STN, AND, MCOB = K('minecraft:stone'), K('minecraft:andesite'), K('minecraft:mossy_cobblestone')
SMB, TUF, BAS, BLK = K('minecraft:smooth_basalt'), K('minecraft:tuff'), K('minecraft:basalt[axis=y]'), K('minecraft:blackstone')
MOSS, MUD = K('minecraft:moss_block'), K('minecraft:mud')
NEWTOP = np.zeros((H, W), np.uint8); NEWCOV = np.zeros((H, W), np.uint8)
def qmix(mask, vals, cuts, nz=NB):
    q = nz[mask]; r = np.argsort(np.argsort(q))/max(len(q), 1)
    out = np.full(len(q), vals[-1], np.uint8); acc = 0
    for v, c in zip(vals[:-1], cuts):
        acc += c; out[(r < acc) & (out == vals[-1])] = v
    return out
TM = TYPEMAP
ve, le, es = TM == 1, TM == 2, (TM == 3) | (TM == 4)
m = CHG & (newg == 2) & (ve | le) & apron; NEWTOP[m] = qmix(m, [GRV, CD], [0.7])                # 바위 둘레 산록: 자갈 위주
m = CHG & (newg == 2) & (ve | le) & ~apron; NEWTOP[m] = CD                                        # 숲 덩어리 아래: 거친 흙
m = CHG & (newg == 2) & es; NEWTOP[m] = qmix(m, [MOSS, CD, POD], [0.35, 0.35])                    # 습윤 토양
m = CHG & (newg == 3) & ve; NEWTOP[m] = qmix(m, [STN, TUF, SMB, BAS, BLK], [0.50, 0.20, 0.15, 0.10])   # 화산 지반(B1 VT와 같은 섞기)
m = CHG & (newg == 3) & ~ve; NEWTOP[m] = qmix(m, [STN, AND, MCOB], [0.60, 0.30])
m = CHG & (newg == 5); NEWTOP[m] = MUD
cov_plant = PLANTN[cov]
m = CHG & np.isin(newg, (2, 3)) & cov_plant & (NEWTOP != MOSS) & (NEWTOP != POD); NEWCOV[m] = 1     # 돌·자갈·거친 흙 위 풀·꽃 지움
NEWPH = ph.copy()
for kk, v in ((GR, 1), (POD, 6), (CD, 2), (GRV, 7), (STN, 3), (AND, 3), (MCOB, 3), (SMB, 3), (TUF, 3), (BAS, 3), (BLK, 3), (MOSS, 9), (MUD, 5)):
    NEWPH[NEWTOP == kk] = v
log('블록 지정', 'top', int((NEWTOP > 0).sum()), 'cov', int((NEWCOV > 0).sum()))
# ---------------- 바이옴(4×4) ----------------
bn = np.array(bnames, dtype=object)
B4 = bio[2::4, 2::4]; P4 = pc[2::4, 2::4]; T4 = TM[2::4, 2::4]
N4 = NZ[2::4, 2::4]; NL4 = NL[2::4, 2::4]; NP4 = NP[2::4, 2::4]
lock4 = (core | (own > 0) | sea | ~AM | B1CHG | chg9)[2::4, 2::4] | ~FADE_OK[2::4, 2::4]
lock16 = (core | (own > 0) | sea | ~AM | B1CHG | chg9).reshape(H//4, 4, W//4, 4).any(axis=(1, 3))
lock4 |= lock16          # 바다·보존 열이 하나라도 든 4×4칸은 바꾸지 않는다(1차 검수: 바다 걸친 칸 15열)
cur4 = bn[B4]
# 활엽 수관(엘프 짙은참나무 포함): 지금 수관 + 새 엘프 축소형 자리 반경 7
lfB = np.array([('leaves' in n) and ('spruce' not in n) for n in names])
canB = lfB[tid] & (top > g+1)
for s in SWAP:
    if s['틀종류'] == '엘프축소': canB[max(s['z']-7, 0):s['z']+8, max(s['x']-7, 0):s['x']+8] |= disk(7)[:min(s['z']+8, H)-max(s['z']-7, 0), :min(s['x']+8, W)-max(s['x']-7, 0)] if (s['z'] >= 7 and s['x'] >= 7) else False
dcan = ndi.distance_transform_edt(~canB)
F4 = dcan.reshape(H//4, 4, W//4, 4).min(axis=(1, 3)) > 8
del dcan
BIO_RULE = {'VE': ('pale', 0.70), 'LE': ('forest', 0.37), 'ES': ('swamp', 0.37)}
def biome_plan(shift):
    BT = np.full(B4.shape, '', dtype=object)
    # VE: 화산 쪽 끝만 창백한 정원
    q4 = P4+0.04*NP4
    m = (T4 == 1) & (q4 > BIO_RULE['VE'][1]+shift.get('VE', 0)) & F4 & np.isin(cur4, ('forest', 'windswept_hills', 'plains'))
    BT[m] = 'pale_garden'
    q4b = P4+0.04*NP4+0.07*NL4          # 큰 매끄러운 노이즈만(σ6 잔노이즈는 4×4칸 반점을 만듦 — 1차 타일 W4·W7)
    m = T4 == 2
    th_ = BIO_RULE['LE'][1]+shift.get('LE', 0)
    BT[m & (q4b >= th_) & np.isin(cur4, ('plains',))] = 'forest'
    BT[m & (q4b < th_) & np.isin(cur4, ('forest',))] = 'plains'
    m = T4 == 3
    th_ = BIO_RULE['ES'][1]+shift.get('ES', 0)
    BT[m & (q4b >= th_) & np.isin(cur4, ('forest', 'plains'))] = 'swamp'
    BT[m & (q4b < th_) & np.isin(cur4, ('swamp', 'plains'))] = 'forest'
    BCH = (BT != '') & (BT != cur4) & ~lock4 & (T4 > 0)
    FB = np.where(BCH, BT, cur4)
    for fv in np.unique(FB[T4 > 0]):
        lab, n = ndi.label((FB == fv) & (T4 > 0))
        if n == 0: continue
        sz = np.bincount(lab.ravel()); allnew = np.bincount(lab.ravel(), weights=(~BCH).ravel()) == 0
        isl = (sz < 48) & allnew; isl[0] = False
        BCH &= ~isl[lab]
    lab, n = ndi.label(BCH); sz = np.bincount(lab.ravel()); smallb = sz < 4; smallb[0] = False
    BCH &= ~smallb[lab]
    # 반점 정리: 바뀌는 칸 덩어리(같은 새 바이옴)가 48칸(≈28×28블록) 미만이면 바꾸지 않고, 결과 바이옴의 48칸 미만 구멍·섬(도메인 안)은 둘레 바이옴으로 메운다
    for _ in range(2):
        for bv in np.unique(BT[BCH]):
            lab, n = ndi.label(BCH & (BT == bv)); sz = np.bincount(lab.ravel()); sm = sz < 48; sm[0] = False
            BCH &= ~sm[lab]
        FB = np.where(BCH, BT, cur4)
        for bv in ('forest', 'plains', 'swamp', 'pale_garden'):
            other = (FB != bv) & (T4 > 0)
            lab, n = ndi.label(other); sz = np.bincount(lab.ravel())
            edge_ = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1], lab[ndi.binary_dilation(T4 == 0) & (T4 > 0)]]))
            hole = (sz < 48); hole[0] = False; hole[edge_] = False
            hm = hole[lab] & ~lock4 & (T4 > 0) & (T4 <= 3) & ndi.binary_dilation(FB == bv, iterations=1)     # W11 로비–늪(LS)은 바이옴 그대로
            hm &= np.isin(cur4, ('forest', 'plains', 'swamp', 'windswept_hills')) | (cur4 == bv)
            if bv == 'pale_garden': hm &= F4 & (T4 == 1)
            if bv == 'swamp': hm &= T4 >= 3
            BT[hm] = bv; BCH |= hm & (cur4 != bv); BCH &= ~(hm & (cur4 == bv))
    # 창백한 정원 28×28 미만 섬(기존 포함 전체 덩어리 기준) 없앰
    FB = np.where(BCH, BT, cur4)
    pal = (FB == 'pale_garden') & (T4 == 1)
    lab, n = ndi.label(pal | ((cur4 == 'pale_garden') & (T4 == 0))); sz = np.bincount(lab.ravel()); isl = sz < 48; isl[0] = False
    BCH &= ~(isl[lab] & BCH & (BT == 'pale_garden'))
    return BT, BCH
from b22_접경 import trans_overlap
BA = {'VE': (('forest', 'windswept_hills', 'plains'), ('pale_garden',)), 'LE': (('plains',), ('forest',)), 'ES': (('forest', 'plains'), ('swamp',)), 'LS': (('forest', 'plains'), ('swamp',))}
shift = {}; OVL = {}; TRIED = []
dwet_new = ndi.distance_transform_edt(~wet_src(NEWPH, water, sea)).astype(np.float32)
MC_NEW = {t: meas_cls(t, NEWPH, water, sea, dwet_new) for t in TYPES}
def overlaps(shift):
    BT, BCH = biome_plan(shift)
    bfull = np.where(np.repeat(np.repeat(BCH, 4, 0), 4, 1)[:H, :W], np.repeat(np.repeat(BT, 4, 0), 4, 1)[:H, :W], bn[bio])
    o = {}
    for t in TYPES:
        a_, b_ = BA[t]
        bidx = np.where(np.isin(bfull, b_), 1.0, np.where(np.isin(bfull, a_), 0.0, 0.5))
        o[t] = trans_overlap(MC_NEW[t], bidx, DOM[t] & land)
    return o
OVL = overlaps(shift); TRIED.append((dict(shift), dict(OVL)))
log('전환선 겹침(재질–바이옴)', OVL)
# 64 이상이면 그 유형의 바이옴 경계를 양쪽으로 옮겨 보며(재질은 그대로) 64 미만이 되는 가장 작은 이동을 고른다
for t in [t for t in BIO_RULE if OVL[t] >= 64]:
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
BIOT = np.full(B4.shape, -1, np.int16)
for i, nm in enumerate(BNAMES): BIOT[BCH & (BT == nm)] = i
FULLB = ['minecraft:'+nm for nm in BNAMES]
log('바이옴 바뀌는 4×4칸', int(BCH.sum()), {nm: int((BIOT == i).sum()) for i, nm in enumerate(BNAMES)})
# 바닥–바이옴 날씨: 눈·얼음 바닥 위 비 오는 바이옴(새로), 추운 바이옴 안 새 잔디
SNOWYB = {'snowy_plains', 'snowy_taiga', 'frozen_peaks', 'snowy_slopes', 'frozen_river', 'ice_spikes', 'grove', 'jagged_peaks', 'snowy_beach', 'frozen_ocean'}
bch_full = np.repeat(np.repeat(BCH, 4, 0), 4, 1)[:H, :W]
WEATHER = dict(눈바닥_위_새_비바이옴=int((bch_full & (ph == 4)).sum()), 추운바이옴_안_새잔디=int((CHG & (NEWPH == 1) & np.isin(bn[bio], list(SNOWYB))).sum()),
               도메인_눈얼음바닥열=int((ANY & (ph == 4)).sum()))
# ---------------- 리전 ----------------
def regions_of(mask):
    zz, xx = np.nonzero(mask); return {f'r.{a}.{b}.mca' for a, b in set(zip((xx//512).tolist(), (zz//512).tolist()))}
touch = (NEWTOP > 0) | (NEWCOV > 0)
tb = np.zeros((H, W), bool)
for s_ in SWAP: tb[max(s_['z']-8, 0):s_['z']+9, max(s_['x']-8, 0):s_['x']+9] = True
REGS = sorted(regions_of(touch | tb | bch_full))
bad = [r for r in REGS if r[:-4] not in ALLOW]
assert not bad, bad
log('리전', len(REGS), REGS)
# ---------------- 수치 ----------------
SIM = {}
for t in TYPES:
    dom = DOM[t] & land
    den = land | ((water & ~sea) if t in ('ES', 'LS') else False)
    domw = DOM[t] & den
    a_ = zone_table(t, meas_cls(t, ph, water, sea, dwet), domw, pc, den & ~EXCN[gid] & ~path)
    b_ = zone_table(t, meas_cls(t, NEWPH, water, sea, dwet_new), domw, pc, den & ~EXCN[gid] & ~path)
    SIM[t] = dict(현재=a_, 설계후=b_, 바뀌는열=int((CHG & DOM[t]).sum()),
                  잠긴열비율={zn: round(float((dom & locked & (zone_of(pc) == zi)).sum()/max(int((dom & (zone_of(pc) == zi)).sum()), 1)*100), 1) for zi, zn in ((1, '예고대'), (2, '혼합대'), (3, '진입대'))},
                  바닥부족=SHORT[t], 나무=SHORT_T[t], 나무교체=sum(1 for s in SWAP if s['유형'] == t and not s.get('새로심음')), 새로심음=sum(1 for s in SWAP if s['유형'] == t and s.get('새로심음')))
    sel = (TT_ == TYPES.index(t)+1) & (TCLS[t] > 0); zt = zone_of(ptree)
    tr = {}
    ka = kind_after[t]
    for zi, zn in ((1, '예고대'), (2, '혼합대'), (3, '진입대')):
        ss = sel & (zt == zi)
        c0_ = np.bincount(TCLS[t][ss], minlength=4)[1:]; c1_ = np.bincount(ka[ss], minlength=4)[1:].astype(float)
        if t == 'LE': c1_[2] += sum(1 for s in NEW if zone_of(np.array([pc[s['z'], s['x']]]))[0] == zi)
        tr[zn] = dict(그루=int(ss.sum()), 현재=[round(x/max(c0_.sum(), 1)*100, 1) for x in c0_], 설계후=[round(x/max(c1_.sum(), 1)*100, 1) for x in c1_], 목표=list(TREE_T[t][zi-1]))
    SIM[t]['나무비율'] = tr
spots = {}
for k, nm in ((2, '흙·자갈·습윤토양'), (3, '암반'), (5, '진흙')):
    lab, n = ndi.label((newg == k) & ANY, structure=np.ones((3, 3)))
    sz = np.bincount(lab.ravel()); hc = np.bincount(lab.ravel(), weights=CHG.ravel()) > 0
    spots[nm] = int(((sz < 50) & hc)[1:].sum())
R = dict(출발='Editing/03-2B1보정_저장후판독.npz(지금 작업장)', B1바뀐열=int(B1CHG.sum()), B1바뀐열중_B2도메인=int((B1CHG & ANY).sum()), B1바뀐열_변경예정=int((B1CHG & (CHG | tb | bch_full)).sum()),
         시뮬레이션=SIM, 반점=spots, 새직선_정확16·흔들32=NPAIR, 일차=NPAIR1, 참고_흔들16=NSTRb, 직선되돌림반복=it, 직선형덩어리되돌림=NSTRAIGHT, 가는암반띠되돌림=NWORM,
         전환선겹침=OVL, 바이옴경계이동=shift, 겹침시도=TRIED,바이옴={nm: int((BIOT == i).sum()) for i, nm in enumerate(BNAMES)}, 날씨=WEATHER,
         리전=REGS, 나무교체=len(SWAP)-len(NEW), 새로심음=len(NEW), 바뀌는열=int(CHG.sum()), 덮개지움=int((NEWCOV == 1).sum()),
         바닥블록={KEYS[k]: int((NEWTOP == k).sum()) for k in range(2, len(KEYS)) if (NEWTOP == k).any()})
(QA/'03-2B2_설계수치.json').write_text(json.dumps(R, ensure_ascii=False, indent=1, default=int), encoding='utf8')
np.savez_compressed(ED/'03-2B2_설계.npz', newg=newg, grp0=grp0, newph=NEWPH, ph=ph, chg=CHG, newtop=NEWTOP, newcov=NEWCOV, biot=BIOT, typemap=TYPEMAP,
                    fade=S_.astype(np.float16), locked=locked, b1chg=B1CHG, pc=pc.astype(np.float16))
(ED/'03-2B2_설계.json').write_text(json.dumps(dict(KEYS=KEYS, 바이옴=FULLB, 교체=SWAP, 리전=REGS), ensure_ascii=False), encoding='utf8')
for t in TYPES:
    print(t, TNAME[t], '바뀌는열', SIM[t]['바뀌는열'], '잠김%', SIM[t]['잠긴열비율'])
    for zn in ('예고대', '혼합대', '진입대'):
        print('   ', zn, '현재', SIM[t]['현재'][zn]['값'], '설계', SIM[t]['설계후'][zn]['값'], '목표', SIM[t]['설계후'][zn]['목표'], '| 나무', SIM[t]['나무비율'][zn])
print('반점', spots, '날씨', WEATHER)
# ---------------- 설계 확인 그림(위 = 지금, 아래 = 설계) ----------------
from PIL import Image
COL = {0: (90, 90, 90), 1: (96, 160, 64), 2: (130, 98, 62), 3: (128, 128, 132), 4: (240, 244, 250), 5: (80, 62, 52), 6: (220, 210, 150)}
def render(gm, box, step=1, outline=None):
    x0, z0, x1, z1 = box
    a = gm[z0:z1:step, x0:x1:step]; img = np.zeros(a.shape+(3,), np.float32)
    for k, c in COL.items(): img[a == k] = c
    img[water[z0:z1:step, x0:x1:step]] = (52, 90, 170)
    hs = gf[z0:z1:step, x0:x1:step]; sh = np.clip(1+0.06*(np.roll(hs, 1, 0)-hs)+0.06*(np.roll(hs, 1, 1)-hs), 0.7, 1.25)
    img = img*sh[..., None]
    out_ = ~ANY[z0:z1:step, x0:x1:step]; img[out_] *= 0.5
    if outline is not None:
        o = outline[z0:z1:step, x0:x1:step]; img[o] = (255, 60, 200)
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
bnew_full = np.where(bch_full, np.repeat(np.repeat(BT, 4, 0), 4, 1)[:H, :W], bn[bio])
def bedge(bm):
    e = np.zeros((H, W), bool); e[:, :-1] |= bm[:, :-1] != bm[:, 1:]; e[:-1, :] |= bm[:-1, :] != bm[1:, :]; return e & ANY
be0 = bedge(bn[bio]); be1 = bedge(bnew_full)
BOX = {'W1': (80, 560, 2080, 3000), 'W4': (1720, 2440, 2530, 3150), 'W7': (240, 2640, 1960, 4960), 'W11로비늪': (1860, 2730, 2860, 4250)}
for nm, box in BOX.items():
    st = 2 if (box[2]-box[0]) > 1200 else 1
    a = render(grp0, box, st, be0); b = render(newg, box, st, be1)
    c = Image.new('RGB', (a.width*2+8, a.height), (20, 20, 20)); c.paste(a, (0, 0)); c.paste(b, (a.width+8, 0))
    c.save(PV/f'03-2B2_설계확인_{nm}.png')
log('끝')
