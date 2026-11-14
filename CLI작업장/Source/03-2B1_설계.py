"""03-2B1 설계(월드 쓰기 없음): B1 북부 묶음 — W2 황혼–툰드라, W3 툰드라–바람, W11 북부 짝(화산–황혼·황혼–툰드라·툰드라–바람), 관문 1·2.
03-2A 설계에서 출발하되 사용자 결정 2(11/14)에 따라 '지형 우선' 배분으로 바닥 분류를 다시 정한다.
- 평지는 잔디 기본. 노출 재질은 지형이 그럴 만한 곳만:
  암반 = 1:2보다 가파른 곳, 볼록한 능선(경사 0.3 이상), 기존 바위 2칸 안 사면(경사 0.3 이상). 기존 암반은 그대로 둔다.
  눈   = 북향·높은 곳·그늘(오목) 점수 순. 남향 낮은 사면부터 녹는다(같은 점수의 역순).
  서리 토양 = 가문비 수관 아래(포드졸), 숲 가장자리 3칸, 암반 아래 산록 4칸(자갈·거친 흙). 낙엽 깔개 = 활엽 수관 아래.
- 비율은 p 0.05칸마다 7.6 목표를 '지형이 허락하는 만큼' 채운다. 후보가 모자라면 잔디로 남기고 보고한다.
- 반점 정리: 같은 재질 덩어리 넓이 50칸(지름 8 원) 미만이면서 바뀐 칸이 든 것은 되돌린다(구멍도 같음).
- W 외곽: 유형이 같은 W11 짝은 같은 거리장(p)으로 이어 칠한다. 범위 밖 이웃(W1·W5·W8·다른 짝)과 닿는 곳만 64블록 완충:
  강도 s = 거리/64, 저주파 노이즈 U(0–1)보다 s가 클 때만 바꾼다(직선 대신 굽은 덩어리 경계).
- 나무: 그루 수 유지, p 0.1칸마다 목표 수종 비율로 교체(줄기·수관 통째). 틀은 지역 원본(Editing/03-2B1_나무틀.json, 03-1B 툰드라 15틀).
- 바이옴: 4×4칸. TT 황혼 단풍 → 타이가(p0.45–0.61) → 눈 덮인 타이가, TW 눈 → 바람 언덕(0.39–0.55) → 숲, VT 창백한 정원 → 황혼 단풍(0.5).
- 관문 1·2: 조화 보간 → ±6 상한 → 1:2 완화 반복, 흙길·둘레 2칸·9차 열·물가 고정.
출력: Editing/03-2B1_설계.npz, Editing/03-2B1_설계.json(교체 나무·블록 목록·관문), QA/03-2B1_설계수치.json, Preview/03-2B1_설계미리보기_*.png
시드 32121. 실행: python -I Source/03-2B1_설계.py"""
import sys, json, time
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import numpy as np
from scipy import ndimage as ndi
from b21_접경 import *
ED = WS/'Editing'; QA = WS/'QA'; PV = WS/'Preview'; ROOT = WS.parent
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
d = np.load(ED/'03-2A_판독.npz'); g = d['g'].astype(np.int32); gid = d['gid'].astype(np.int32); cov = d['cov'].astype(np.int32); fl = d['fl']; bio = d['bio']
names = json.loads((ED/'03-2A_블록이름.json').read_text(encoding='utf8'))
bnames = json.loads((ED/'03-2A_바이옴이름.json').read_text(encoding='utf8'))
M = np.load(ED/'03-2A_측정.npz'); p = M['p'].astype(np.float32); own = M['own']; pair = M['pair']
Dg = np.load(ED/'03-2A_진단.npz'); core = Dg['core31']; chg9 = Dg['chg9']
T = np.load(ED/'03-2A_나무.npz')
wz = np.load(ROOT/'통합월드_W07/Editing/01_W구역_W05.npz')['mask']
sea = np.load(ED/'03-2A_바다.npy')
H, W = g.shape
water = fl > g; land = ~water
AM = allow_mask()
DOM = domains(wz, pair); ANY = DOM['TT'] | DOM['TW'] | DOM['VT']
ph, isgrav = phys_map(gid, cov, names)
NI = {n: i for i, n in enumerate(names)}
EXCN = np.array([any(k in n for k in ('planks', 'slab', 'stairs', 'bricks', 'wall', 'glass', 'concrete', 'polished', 'chiseled', 'cut_', 'smooth_stone', 'hay',
                                      'crafting', 'bone_block', 'fence')) for n in names])
path = gid == NI['dirt_path']; path2 = ndi.binary_dilation(path, iterations=2)
iceT = np.isin(gid, [NI[n] for n in ('ice', 'packed_ice', 'blue_ice') if n in NI])
LOGN = np.array([('_log' in n or '_wood' in n or n == 'mushroom_stem') for n in names])
PLANTN = np.array([n in ('short_grass', 'tall_grass', 'fern', 'large_fern', 'dandelion', 'poppy', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'allium',
                         'blue_orchid', 'red_tulip', 'orange_tulip', 'white_tulip', 'pink_tulip', 'bush', 'firefly_bush', 'leaf_litter', 'snow',
                         'short_dry_grass', 'tall_dry_grass', 'dead_bush', 'sweet_berry_bush', 'pink_petals', 'wildflowers', 'lily_of_the_valley') for n in names])
trunk = LOGN[cov]
near_water = ndi.binary_dilation(water, iterations=3)
locked = ~land | (own > 0) | near_water | path2 | EXCN[gid] | core | sea | ~AM | (ph == 0) | iceT
# 03-1 9차 설산 면: 계단 턱 사이 눈을 녹이면 등고선 띠가 생긴다 → 바닥은 고정(나무·바이옴 전환만)
locked_floor = locked | chg9
log('잠금', int((ANY & locked).sum()), '/', int(ANY.sum()))
# ---------------- 지형 장 ----------------
gf = g.astype(np.float32)
gs = ndi.gaussian_filter(gf, 1.5)
gz_, gx_ = np.gradient(gs); slope = np.hypot(gx_, gz_)
north = np.clip(gz_/(slope+1e-3), -1, 1)*np.clip(slope*4, 0, 1)        # +: 북향(−Z 쪽으로 내려감)
lap = ndi.gaussian_filter(gf, 2.5)-ndi.gaussian_filter(gf, 8)            # +: 볼록(능선), −: 오목(골·그늘)
del gs, gz_, gx_
# 사면 한 면 규모(σ6) 장: 계단·등고선 단위 띠가 생기지 않게 눈·암반 판단은 이것으로
gL = ndi.gaussian_filter(gf, 6)
gz_, gx_ = np.gradient(gL); slopeL = np.hypot(gx_, gz_)
northL = np.clip(gz_/(slopeL+1e-3), -1, 1)*np.clip(slopeL*5, 0, 1)
lapL = ndi.gaussian_filter(gf, 4)-ndi.gaussian_filter(gf, 16)
del gz_, gx_
drock = ndi.distance_transform_edt(ph != 3).astype(np.float32)
rng = np.random.default_rng(32121)
def noise4(sig):
    a = rng.standard_normal((H//4+1, W//4+1)).astype(np.float32)
    a = ndi.gaussian_filter(a, sig); a /= a.std()+1e-9
    return np.repeat(np.repeat(a, 4, 0), 4, 1)[:H, :W]
NZ = 0.55*noise4(1.5)+0.45*noise4(4.0)                                     # 군락(지름 8–24)
NZL = noise4(8.0)                                                           # 큰 덩어리(지름 60 안팎)
NB = noise4(1.5)                                                            # 블록 섞기
Uraw = noise4(6.0); U = (np.argsort(np.argsort(Uraw[::8, ::8].ravel())).reshape(Uraw[::8, ::8].shape)/Uraw[::8, ::8].size).astype(np.float32)
U = np.repeat(np.repeat(U, 8, 0), 8, 1)[:H, :W]; del Uraw
# 64블록 완충 강도
FS = (~ANY & (own == 0) & land) | ~AM | core | chg9                         # 03-1 핵심층·9차 설산 면(바닥 고정)도 완충 기준
dfade = ndi.distance_transform_edt(~FS).astype(np.float32)
S_ = np.clip(dfade/64, 0, 1)
FADE_OK = S_ > U
log('지형장·노이즈')
# ---------------- 나무 교체 ----------------
TPL = json.loads((ED/'03-2B1_나무틀.json').read_text(encoding='utf8'))
TPL['툰드라'] = json.loads((ED/'03-1B_가문비틀_8차.json').read_text(encoding='utf8'))['틀']
for k in TPL:
    for t in TPL[k]:
        if '높이' not in t: t['높이'] = int(max(b[1] for b in t['블록'])+1)
tx, tz, ty, th = T['x'], T['z'], T['y'], T['h']
tlogn = [names[i] for i in T['log']]; tkind = tree_kind(tlogn); crowned = T['leaf'] >= 0
dpath = ndi.distance_transform_edt(~path).astype(np.float32)
lockT = ndi.binary_dilation((own > 0) | core | water | sea | ~AM, iterations=8)
TO = {'TT': {1: '황혼', 2: '툰드라'}, 'TW': {1: '바람', 2: '툰드라'}, 'VT': {1: '황혼', 2: '화산'}}
SWAP = []; TREE_SIM = {}
newkind = tkind.copy()
rt = np.random.default_rng(32122)
for t in TYPES:
    sel = DOM[t][tz, tx] & crowned & (tkind > 0)
    idx = np.nonzero(sel)[0]
    pv = p[tz[idx], tx[idx]]
    elig = ~lockT[tz[idx], tx[idx]] & FADE_OK[tz[idx], tx[idx]] & (dpath[tz[idx], tx[idx]] > 4)
    for b in range(10):
        inb = (pv >= b/10) & (pv < (b+1)/10 if b < 9 else pv <= 1)
        ii = idx[inb]; ee = elig[inb]
        if len(ii) == 0: continue
        frac = interp3((b+0.5)/10, TREE_T[t])/100
        # TT·TW: 활엽(1) 비율, VT: 화산 가문비(2) 비율
        want_k = 1 if t in ('TT', 'TW') else 2
        n_k = int((tkind[ii] == want_k).sum()); tgt = int(round(frac*len(ii)))
        diff = tgt-n_k
        if diff == 0: continue
        src = 3-want_k if diff > 0 else want_k
        cand = ii[ee & (tkind[ii] == src)]
        if len(cand) == 0: continue
        pr = NZ[tz[cand], tx[cand]]*(1 if diff > 0 else -1)+rt.random(len(cand))*0.05
        pick = cand[np.argsort(-pr)[:abs(diff)]]
        to = want_k if diff > 0 else 3-want_k
        for k in pick:
            kn = TO[t][to]
            tl = TPL[kn]
            hs = np.array([abs(tt['높이']-int(th[k])) for tt in tl])
            order = list(np.argsort(hs+rt.random(len(tl))*2))
            order = [o for o in order if tl[o]['반지름'] < dpath[tz[k], tx[k]]-1] or order[:0]
            if not order: continue
            SWAP.append(dict(i=int(k), x=int(tx[k]), z=int(tz[k]), y=int(ty[k]), 유형=t, 원래=int(tkind[k]), 새=int(to), 틀종류=kn, 틀후보=[int(o) for o in order[:6]],
                             회전=int(rt.integers(4)), 원래높이=int(th[k])))
            newkind[k] = to
log('나무 교체', len(SWAP), {t: sum(1 for s in SWAP if s['유형'] == t) for t in TYPES})
# 교체 후 수관
def disk(r):
    y, x = np.mgrid[-r:r+1, -r:r+1]; return x*x+y*y <= r*r
cs = np.zeros((H, W), np.float32); cb = np.zeros((H, W), np.float32)
okt = crowned
np.add.at(cs, (tz[okt & (newkind == 2)], tx[okt & (newkind == 2)]), 1)
np.add.at(cb, (tz[okt & (newkind == 1)], tx[okt & (newkind == 1)]), 1)
# 숲 덩어리: 반경 10 안 그루 수(가우스 σ6 × 넓이) 3그루 이상이 이어진 곳만. 한 그루짜리 원·고리 무늬를 만들지 않는다
def stand(pts):
    dn = ndi.gaussian_filter(pts, 6)*(2*np.pi*36)
    m = dn >= 3.0
    m = ndi.binary_opening(m, structure=disk(4)); m = ndi.binary_closing(m, structure=disk(4))
    return m
can_s = stand(cs); can_b = stand(cb)
edge = np.zeros((H, W), bool)                                               # 숲 가장자리 고리는 쓰지 않음(인위적 고리 무늬)
# ---------------- 바닥 배분 ----------------
newph = ph.copy()
# 암반: 사면 규모로 1:2(0.5)에 가까운 곳(σ6 경사 0.45 이상이면서 그 칸도 0.5 이상), 볼록한 능선, 기존 바위 둘레 사면
rock_ok = ((slopeL >= 0.45) & (slope >= 0.5)) | ((lapL > 1.5) & (slopeL >= 0.3)) | ((drock <= 2) & (slopeL >= 0.3))
# 곧은 절개·옛 캔버스 단(03-2A 진단 '지형 직선 단') 둘레 6칸에는 새 암반을 두지 않는다(직선 띠로 드러남 — 그림 확인 1:화산–황혼 X2030 부근)
STRWALL = ndi.binary_dilation(Dg['wmap'], iterations=6)
rock_ok &= ~STRWALL
rock_s = 2*np.clip(slopeL-0.35, 0, 1.5)+0.6*np.clip(lapL/3, 0, 1)+0.3*np.clip((gL-100)/60, 0, 1)+0.5*(drock <= 3)+0.15*NZL
snow_s = 1.0*northL+0.9*np.clip((gL-95)/45, -1, 1.5)+0.35*np.clip(-lapL/3, 0, 1)+0.35*NZL+0.5*(ph == 4)
SHORT = {}
for t in TYPES:
    dom = DOM[t] & land & (ph > 0)
    el = dom & ~locked_floor & (ph != 3)                                  # 기존 암반은 그대로
    tgts = FLOOR_T[t]
    short = []
    for b in range(20):
        lo, hi = b/20, (b+1)/20
        s = dom & (p >= lo) & ((p < hi) if b < 19 else (p <= 1))
        N = int(s.sum())
        if N == 0: continue
        e = s & el; fx = s & ~el
        ez, ex = np.nonzero(e)
        if len(ez) == 0: continue
        pm = (lo+hi)/2
        cur = ph[ez, ex]
        tr = trunk[ez, ex]
        rk = rock_ok[ez, ex] & ~tr & ~chg9[ez, ex]; rs = rock_s[ez, ex]; ss = snow_s[ez, ex]   # 03-1 9차 설산 열: 새 암반 없음(눈·잔디 전환만)
        fr_ok = (can_s | edge)[ez, ex] | (cur == 2)
        fs = 1.0*can_s[ez, ex]+0.5*edge[ez, ex]+0.4*(cur == 2)+0.2*NZ[ez, ex]
        new = np.where(cur == 4, 1, cur).astype(np.uint8)                   # 기본: 눈은 녹고(잔디), 나머지는 그대로
        free = np.ones(len(ez), bool)
        fph = ph[fx]
        def take(score, cand, n, val):
            n = int(max(0, n))
            c = np.nonzero(cand & free)[0]
            if n == 0 or len(c) == 0: return 0
            o = c[np.argsort(-score[c])[:n]]
            new[o] = val; free[o] = False
            return len(o)
        if t == 'TT':
            t1, t2, t3 = [interp3(pm, [v[k] for v in tgts])/100 for k in range(3)]
            want3 = t3*N-int(((fph == 3) | (fph == 4)).sum())
            nR = take(rs, rk, round(max(want3, 0)*0.5), 3)
            nS = take(ss, ~tr, want3-nR, 4)
            want2 = t2*N-int((fph == 2).sum())
            nC = take(fs, fr_ok, want2, 2)
            short.append(dict(p=round(pm, 3), N=N, 목표=[round(t1*100), round(t2*100), round(t3*100)], 서리토양_부족=int(max(0, round(want2)-nC)), 암반눈_부족=int(max(0, round(want3)-nR-nS))))
        elif t == 'TW':
            t1, t2, t3 = [interp3(pm, [v[k] for v in tgts])/100 for k in range(3)]
            wantR = t2*N-int(((fph == 3) | ((fph == 2) & isgrav[fx])).sum())
            nR = take(rs, rk, wantR, 3)
            wantS = t1*N-int((fph == 4).sum())
            nS = take(ss, ~tr, wantS, 4)
            short.append(dict(p=round(pm, 3), N=N, 목표=[round(t1*100), round(t2*100), round(t3*100)], 암반_부족=int(max(0, round(wantR)-nR)), 눈_부족=int(max(0, round(wantS)-nS))))
        else:
            v = interp3(pm, [x[0] for x in tgts])/100
            nsig = N-int((fph == 4).sum())-int((cur == 4).sum())*0
            wantV = v*nsig-int(((fph == 3) | (fph == 2)).sum())
            nR = take(rs, rk, round(max(wantV, 0)*0.6), 3)
            apron = (drock[ez, ex] <= 4) & (slopeL[ez, ex] >= 0.25)
            nC = take(fs+0.6*apron, fr_ok | apron, wantV-nR, 2)
            new[(cur == 4) & free] = 4                                     # VT에서 눈은 중립: 그대로
            short.append(dict(p=round(pm, 3), N=N, 목표=[round(v*100)], 화산재질_부족=int(max(0, round(wantV)-nR-nC))))
        newph[ez, ex] = new
    SHORT[t] = short
log('배분')
D7 = disk(3)
def cleanup(newph, rounds=2):
    for _ in range(rounds):
        # 폭 8 미만 띠·반점: 바뀐 재질 덩어리를 지름 7 원으로 열기 → 열기에서 빠진 바뀐 칸은 되돌림
        for k in (1, 2, 3, 4):
            chg = newph != ph
            m = (newph == k) & ANY
            op = ndi.binary_opening(m, structure=D7)
            r = m & ~op & chg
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
    return newph
newph = cleanup(newph)
newph = np.where(FADE_OK, newph, ph)
newph = cleanup(newph)
# 길쭉한 직선형 새 재질 덩어리(곧은 둔덕·절개 사면을 따라 생긴 띠): 장단축비 5 초과·장축 길이 60 이상이면 만들지 않는다
def straight_revert(newph):
    nrev = 0
    for k in (2, 3, 4):
        chg_ = (newph != ph) & ANY
        lab, n = ndi.label((newph == k) & chg_, structure=np.ones((3, 3)))
        objs = ndi.find_objects(lab)
        for i, s in enumerate(objs):
            mm = lab[s] == i+1
            if mm.sum() < 50: continue
            zz, xx = np.nonzero(mm)
            c = np.cov(np.stack([zz, xx]).astype(np.float64))
            ev = np.sort(np.linalg.eigvalsh(c))
            if ev[0] <= 0: ev[0] = 1e-3
            ratio = np.sqrt(ev[1]/ev[0]); length = 4*np.sqrt(ev[1])
            if ratio > 5 and length > 60:
                sub = newph[s]; sub[mm] = ph[s][mm]; nrev += int(mm.sum())
    return nrev
NSTRAIGHT = straight_revert(newph)
newph = cleanup(newph)
log('직선형 덩어리 되돌림', NSTRAIGHT)
CHG = (newph != ph) & ANY
log('바뀌는 열', int(CHG.sum()))
# 새 자갈 여부(측정용)
isgrav_n = isgrav.copy()
# ---------------- 블록 지정 ----------------
KEYS = ['', 'AIR']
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
def qmix(mask, vals, cuts):
    q = NB[mask]; r = np.argsort(np.argsort(q))/max(len(q), 1)
    out = np.full(len(q), vals[-1], np.uint8)
    acc = 0
    for v, c in zip(vals[:-1], cuts):
        acc += c; out[(r < acc) & (out == vals[-1])] = v
    return out
TYPEMAP = np.zeros((H, W), np.uint8)
for i, t in enumerate(TYPES): TYPEMAP[DOM[t]] = i+1
vt = TYPEMAP == 3
m = CHG & (newph == 1); NEWTOP[m] = GR
m = CHG & (newph == 2) & can_s & ~vt; NEWTOP[m] = POD
m = CHG & (newph == 2) & ~(can_s & ~vt); NEWTOP[m] = qmix(m, [CD, GRV], [0.8 if False else 0.65])
m = CHG & (newph == 3) & ~vt; NEWTOP[m] = qmix(m, [STN, AND, COB], [0.50, 0.35])     # 자갈은 암반 덩어리 안 얼룩이 되므로 넣지 않음
m = CHG & (newph == 3) & vt; NEWTOP[m] = qmix(m, [STN, TUF, SMB, BAS, BLK], [0.50, 0.20, 0.15, 0.10])
snewm = newph == 4
margin = snewm & ndi.binary_dilation(~snewm, iterations=2)
m = CHG & snewm & margin; NEWTOP[m] = GRS
m = CHG & snewm & ~margin; NEWTOP[m] = SB
isgrav_n[CHG] = NEWTOP[CHG] == GRV
# 덮개
cov_plant = PLANTN[cov]; cov_air = cov == 0
m = CHG & snewm & (cov_air | cov_plant); NEWCOV[m] = SN1
mm = CHG & snewm & ~margin & (cov_air | cov_plant) & (NB < 0.0); NEWCOV[mm] = 1      # 눈 블록 안쪽 절반은 덮개 없음
m = CHG & np.isin(newph, (2, 3)) & cov_plant; NEWCOV[m] = 1
melt = CHG & (newph == 1) & (ph == 4)
m = melt & (cov == NI.get('snow', -1)); NEWCOV[m] = 1
gq = melt & (NZ > 1.0) & (cov_air | (cov == NI.get('snow', -1))); NEWCOV[gq] = np.where(TYPEMAP[gq] == 1, FERN, SG)
# 낙엽 깔개: 활엽 수관 아래 잔디(TT 황혼 쪽, VT 황혼 쪽), 덮개 비어 있는 칸의 30%(군락)
litm = can_b & ANY & ~locked & ((ph == 1) & (newph == 1)) & cov_air & (((TYPEMAP == 1) & (p < 0.5)) | ((TYPEMAP == 3) & (p > 0.5))) & FADE_OK
q = NB[litm]; r_ = np.argsort(np.argsort(-q))/max(len(q), 1)
lz, lx = np.nonzero(litm); sel_ = r_ < 0.3
NEWCOV[lz[sel_], lx[sel_]] = LIT
log('블록 지정', 'top', int((NEWTOP > 0).sum()), 'cov', int((NEWCOV > 0).sum()))
# ---------------- 바이옴(4×4) ----------------
bn = np.array(bnames, dtype=object)
B4 = bio[2::4, 2::4]; P4 = p[2::4, 2::4]; T4 = TYPEMAP[2::4, 2::4]; N4 = NZ[2::4, 2::4]
lock4 = (core | (own > 0) | sea | ~AM)[2::4, 2::4] | ~FADE_OK[2::4, 2::4]
cur4 = bn[B4]
istw = np.isin(cur4, TW_BIO); issn = np.isin(cur4, SNOWY)
_, ind = ndi.distance_transform_edt(~istw, return_indices=True)
# 가장 가까운 단풍 바이옴을 그대로 쓰면 보로노이 직선 경계가 생긴다 → 좌표를 큰 노이즈(±12칸=48블록)로 휘어서 뽑는다
wz4 = np.clip(np.arange(B4.shape[0])[:, None]+np.round(12*noise4(8.0)[2::4, 2::4][:B4.shape[0], :B4.shape[1]]).astype(int), 0, B4.shape[0]-1)
wx4 = np.clip(np.arange(B4.shape[1])[None, :]+np.round(12*noise4(8.0)[2::4, 2::4][:B4.shape[0], :B4.shape[1]]).astype(int), 0, B4.shape[1]-1)
near_tw = cur4[ind[0][wz4, wx4], ind[1][wz4, wx4]]
BT = np.full(B4.shape, '', dtype=object)
NL4 = NZL[2::4, 2::4]
q4 = P4+0.06*N4+0.07*NL4                # 큰 흔들림(약 30블록 상관): 지역 본체 곧은 테두리와 나란한 직선 바이옴 경계를 굽힌다(1차 그림·직선 수치)
m = T4 == 1
q4 = np.where(m, P4+0.09*N4+0.07*NL4, q4)   # TT: 작은 흔들림도 키움(재질–바이옴 겹침 64 해소)
# TT 경계: 1차 검수에서 재질 전환선(p0.575)과 64블록 겹쳐 0.05 앞당김(타이가 띠 0.40–0.56, 식생 중앙 0.575와 0.1 안)
# 단풍(따뜻한) 바이옴은 눈밭 가장자리에서 32블록 이상 떨어진 곳만(재질·바이옴 전환선이 붙어 겹치지 않게, 그 사이는 타이가)
dsn4 = ndi.distance_transform_edt(~(newph == 4)[2::4, 2::4][:B4.shape[0], :B4.shape[1]])*4
BT[m & (q4 < 0.40) & (dsn4 <= 32)] = np.where(istw, cur4, 'taiga')[m & (q4 < 0.40) & (dsn4 <= 32)]
m_tw = m & (q4 < 0.40) & (dsn4 > 32)
BT[m_tw] = np.where(istw, cur4, near_tw)[m_tw]
BT[m & (q4 >= 0.40) & (q4 < 0.62)] = 'taiga'                               # 3차: 눈 덮인 타이가 시작을 0.62로(눈 사면 가장자리 p0.5–0.55와 떼어 놓음)
BT[m & (q4 >= 0.62)] = np.where(issn, cur4, 'snowy_taiga')[m & (q4 >= 0.62)]
m = T4 == 2
BT[m & (q4 < 0.39)] = np.where(issn, cur4, 'snowy_plains')[m & (q4 < 0.39)]
BT[m & (q4 >= 0.39) & (q4 < 0.55)] = 'windswept_hills'
BT[m & (q4 >= 0.55)] = 'forest'
m = T4 == 3
BT[m & (q4 < 0.5)] = 'pale_garden'
BT[m & (q4 >= 0.5)] = np.where(istw, cur4, near_tw)[m & (q4 >= 0.5)]
# 남은 활엽 군락(TT 타이가·설원 쪽): 수관 둘레 3×3칸을 이웃 황혼 단풍 바이옴으로(잎이 붉게)
kb = crowned & (newkind == 1) & (TYPEMAP[tz, tx] == 1)
for k in np.nonzero(kb)[0] if False else []:     # 4차: 12블록 사각 바이옴 조각이 반점으로 보여 쓰지 않음
    a, b = tz[k]//4, tx[k]//4
    if q4[a, b] >= 0.40:
        sl = np.s_[max(a-1, 0):a+2, max(b-1, 0):b+2]
        BT[sl] = np.where(T4[sl] == 1, near_tw[a, b], BT[sl])
BCH = (BT != '') & (BT != cur4) & ~lock4 & (T4 > 0)
# 새로 생기는 바이옴 섬 정리: 같은 계열(단풍 5종 = 한 계열, 눈 계열 = 한 계열) 덩어리 중 48칸(약 28×28블록) 미만이면서 전부 새로 바뀌는 것은 만들지 않음
def fam(a):
    out = np.array(a, dtype=object).copy()
    out[np.isin(out, TW_BIO)] = 'TW'; out[np.isin(out, SNOWY)] = 'SN'
    return out
FB = fam(np.where(BCH, BT, cur4))
for fv in np.unique(FB[T4 > 0]):
    lab, n = ndi.label((FB == fv) & (T4 > 0))
    if n == 0: continue
    sz = np.bincount(lab.ravel()); allnew = np.bincount(lab.ravel(), weights=(~BCH).ravel()) == 0
    isl = (sz < 48) & allnew; isl[0] = False
    BCH &= ~isl[lab]
# 덩어리 4칸(2×2) 미만 바뀜 되돌림
lab, n = ndi.label(BCH); sz = np.bincount(lab.ravel()); smallb = (sz < 4); smallb[0] = False
BCH &= ~smallb[lab]
BNAMES = sorted(set(BT[BCH].tolist()))
BIOT = np.full(B4.shape, -1, np.int16)
for i, nm in enumerate(BNAMES): BIOT[BCH & (BT == nm)] = i
FULLB = {nm: ('beartycoon:'+nm if nm in TW_BIO else 'minecraft:'+nm) for nm in BNAMES}
log('바이옴 바뀌는 4×4칸', int(BCH.sum()), {nm: int((BIOT == i).sum()) for i, nm in enumerate(BNAMES)})
# ---------------- 관문 지형 ----------------
GATES = [dict(번호=1, 이름='W3 툰드라 남동 진입 앞', 범위=[4640, 1286, 4685, 1306]),
         dict(번호=2, 이름='W11 툰드라 동쪽 캔버스선', 범위=[4827, 1262, 4836, 1296])]
GH = np.zeros((H, W), np.int16); GM = np.zeros((H, W), bool)
for gt in GATES:
    x0, z0, x1, z1 = gt['범위']
    pad = 8
    X0, Z0, X1, Z1 = x0-pad, z0-pad, x1+pad, z1+pad
    s = np.s_[Z0:Z1+1, X0:X1+1]
    gg = gf[s].copy()
    fixed = np.zeros_like(gg, bool); fixed[:3] = fixed[-3:] = True; fixed[:, :3] = fixed[:, -3:] = True
    fixed |= path2[s] | chg9[s] | near_water[s] | (own[s] > 0) | core[s] | ~AM[s] | EXCN[gid[s]]
    hh = gg.copy()
    for _ in range(600):
        nb_ = 0.25*(np.roll(hh, 1, 0)+np.roll(hh, -1, 0)+np.roll(hh, 1, 1)+np.roll(hh, -1, 1))
        hh = np.where(fixed, gg, nb_)
        hh = np.clip(hh, gg-6, gg+6)
    hr = np.round(hh)
    # 1:2 완화: 이웃 단차 2 이상인 자유 칸을 이웃 쪽으로 1씩(±6 안에서) 반복
    for _ in range(80):
        mx = np.maximum.reduce([np.roll(hr, sh, ax) for sh in (1, -1) for ax in (0, 1)])
        mn = np.minimum.reduce([np.roll(hr, sh, ax) for sh in (1, -1) for ax in (0, 1)])
        up = ~fixed & (mx-hr >= 2) & (hr+1 <= gg+6); dn = ~fixed & (hr-mn >= 2) & (hr-1 >= gg-6)
        if not (up | dn).any(): break
        hr = np.where(up & ~dn, hr+1, np.where(dn & ~up, hr-1, hr))
    hr = np.where(fixed, gg, hr)
    dif = hr-gg
    inner = np.zeros_like(fixed); inner[3:-3, 3:-3] = True
    def maxstep(a):
        return int(max(np.abs(np.diff(a, axis=0))[inner[1:] & inner[:-1]].max(), np.abs(np.diff(a, axis=1))[inner[:, 1:] & inner[:, :-1]].max()))
    def slope2(a):     # 2칸 거리 단차(1:2 = 2칸에 1)
        d0 = np.abs(a[2:]-a[:-2])[inner[2:] & inner[:-2]]; d1 = np.abs(a[:, 2:]-a[:, :-2])[inner[:, 2:] & inner[:, :-2]]
        return float(np.mean(np.concatenate([d0, d1]) > 1)*100)
    def walls(a):      # 03-2A 정의: 이웃 단차 4 이상이 같은 선을 따라 16칸 이상
        ex_ = (np.abs(np.diff(a, axis=1)) >= 4); ez_ = (np.abs(np.diff(a, axis=0)) >= 4)
        st = ndi.label(ex_, structure=np.array([[0, 1, 0], [0, 1, 0], [0, 1, 0]]))[0]; l1 = np.bincount(st.ravel())[1:]
        sh_ = ndi.label(ez_, structure=np.array([[0, 0, 0], [1, 1, 1], [0, 0, 0]]))[0]; l2 = np.bincount(sh_.ravel())[1:]
        return int((l1 >= 16).sum()+(l2 >= 16).sum()), int(l1[l1 >= 16].sum()+l2[l2 >= 16].sum())
    gt.update(전_직선단_줄·칸=walls(gg), 후_직선단_줄·칸=walls(hr))
    gt.update(상자=[X0, Z0, X1, Z1], 바뀌는열=int((dif != 0).sum()), 최대올림=int(dif.max()), 최대깎음=int(-dif.min()),
              전_최대이웃단차=maxstep(gg), 후_최대이웃단차=maxstep(hr), 전_1대2보다가파른비율=round(slope2(gg), 1), 후_1대2보다가파른비율=round(slope2(hr), 1),
              고정칸=int(fixed.sum()), 흙길칸=int(path[s].sum()), 구차열=int(chg9[s].sum()), 핵심층칸=int(core[s].sum()))
    ch = dif != 0
    GH[s] = np.where(ch, hr, 0).astype(np.int16); GM[s] |= ch
    log('관문', gt['번호'], {k: v for k, v in gt.items() if k not in ('이름',)})
# 관문 바뀐 칸 재질: 단차 2 이상 = 낙석(조약돌·자갈·돌), 나머지 = 잔디(원래 눈이면 눈 블록 유지)
GH_full = np.where(GM, GH, g)
dmax = np.zeros((H, W), np.int16)
for sh in ((1, 0), (-1, 0), (0, 1), (0, -1)):
    dmax = np.maximum(dmax, (GH_full-np.roll(GH_full, sh, (0, 1))).astype(np.int16))
GTOP = np.zeros((H, W), np.uint8)
gm2 = GM & (dmax >= 2); GTOP[gm2] = qmix(gm2, [COB, GRV, STN], [0.4, 0.35])
gm1 = GM & ~gm2; GTOP[gm1] = np.where(ph[gm1] == 4, SB, GR)
# ---------------- 리전 ----------------
def regions_of(mask):
    zz, xx = np.nonzero(mask); return set((xx//512).tolist()) and {f'r.{a}.{b}.mca' for a, b in set(zip((xx//512).tolist(), (zz//512).tolist()))}
touch = (NEWTOP > 0) | (NEWCOV > 0) | GM
tb = np.zeros((H, W), bool)
for s_ in SWAP: tb[max(s_['z']-8, 0):s_['z']+9, max(s_['x']-8, 0):s_['x']+9] = True
bfull = np.repeat(np.repeat(BIOT >= 0, 4, 0), 4, 1)[:H, :W]
REGS = sorted(regions_of(touch | tb | bfull))
bad = [r for r in REGS if r[:-4] not in ALLOW]
assert not bad, bad
log('리전', len(REGS))
# ---------------- 시뮬레이션 비율 ----------------
den = land & ~locked | (land & (ph > 0))
SIM = {}
for t in TYPES:
    dom = DOM[t] & land
    c0 = meas_cls(t, ph, isgrav); c1 = meas_cls(t, newph, isgrav_n)
    SIM[t] = dict(현재=zone_table(t, c0, dom, p, land), 설계후=zone_table(t, c1, dom, p, land),
                  바뀌는열=int((CHG & DOM[t]).sum()), 잠긴열비율={zn: round(float((dom & locked & (zone_of(p) == zi)).sum()/max(int((dom & (zone_of(p) == zi)).sum()), 1)*100), 1)
                                                         for zi, zn in ((1, '예고대'), (2, '혼합대'), (3, '진입대'))},
                  나무교체=sum(1 for s_ in SWAP if s_['유형'] == t), 부족=SHORT[t])
    # 나무 비율
    sel = DOM[t][tz, tx] & crowned & (tkind > 0); z_ = zone_of(p[tz, tx])
    tr = {}
    for zi, zn in ((1, '예고대'), (2, '혼합대'), (3, '진입대')):
        ss = sel & (z_ == zi); kk = 1 if t in ('TT', 'TW') else 2
        tr[zn] = dict(그루=int(ss.sum()), 현재=round(float((tkind[ss] == kk).mean()*100) if ss.any() else 0, 1), 설계후=round(float((newkind[ss] == kk).mean()*100) if ss.any() else 0, 1),
                      목표=TREE_T[t][zi-1])
    SIM[t]['나무_' + ('활엽비율' if t != 'VT' else '화산가문비비율')] = tr
# 반점 수(설계 후, 바뀐 칸이 든 50칸 미만 덩어리)
spots = {}
for k, nm in ((2, '서리토양'), (3, '암반'), (4, '눈')):
    lab, n = ndi.label((newph == k) & ANY, structure=np.ones((3, 3)))
    sz = np.bincount(lab.ravel()); hc = np.bincount(lab.ravel(), weights=CHG.ravel()) > 0
    spots[nm] = int(((sz < 50) & hc)[1:].sum())
    lab0, n0 = ndi.label((ph == k) & ANY, structure=np.ones((3, 3))); sz0 = np.bincount(lab0.ravel())
    spots[nm+'_기존50미만'] = int((sz0[1:] < 50).sum())
# 평지 반점 검사: 경사 0.3 미만 평지에서 새로 생긴 암반 칸
flat_new_rock = int((CHG & (newph == 3) & (slope < 0.3)).sum())
flat_new = {nm: int((CHG & (newph == k) & (ph == 1) & (slope < 0.2)).sum()) for k, nm in ((2, '서리토양'), (3, '암반'), (4, '눈'))}
R = dict(유형=TNAME, 시뮬레이션=SIM, 반점=spots, 새암반중_경사03미만=flat_new_rock, 평지0_2미만_잔디에서바뀐칸=flat_new, 바이옴={nm: int((BIOT == i).sum()) for i, nm in enumerate(BNAMES)},
         관문=GATES, 리전=REGS, 나무교체=len(SWAP), 덮개=dict(낙엽깔개=int((NEWCOV == LIT).sum()), 눈층=int((NEWCOV == SN1).sum()), 지움=int((NEWCOV == 1).sum())))
(QA/'03-2B1_설계수치.json').write_text(json.dumps(R, ensure_ascii=False, indent=1, default=int), encoding='utf8')
np.savez_compressed(ED/'03-2B1_설계.npz', newph=newph, ph=ph, chg=CHG, newtop=NEWTOP, newcov=NEWCOV, gh=GH, gm=GM, gtop=GTOP, biot=BIOT, typemap=TYPEMAP, fade=S_.astype(np.float16), locked=locked)
(ED/'03-2B1_설계.json').write_text(json.dumps(dict(KEYS=KEYS, 바이옴=[FULLB[n] for n in BNAMES], 교체=SWAP, 리전=REGS), ensure_ascii=False), encoding='utf8')
for t in TYPES:
    print(t, TNAME[t])
    for zn in ('예고대', '혼합대', '진입대'):
        print('  ', zn, '현재', SIM[t]['현재'][zn]['값'], '설계', SIM[t]['설계후'][zn]['값'], '목표', SIM[t]['설계후'][zn]['목표'], '잠김%', SIM[t]['잠긴열비율'][zn])
    print('   나무', SIM[t].get('나무_활엽비율', SIM[t].get('나무_화산가문비비율')))
print('반점', spots, '평지 새 암반', flat_new_rock, flat_new)
print('덮개', R['덮개'])
# ---------------- 미리보기 ----------------
from PIL import Image
COL = {0: (90, 90, 90), 1: (96, 160, 64), 2: (130, 98, 62), 3: (128, 128, 132), 4: (240, 244, 250)}
def render(phm, box, chg=None, step=2):
    x0, z0, x1, z1 = box
    a = phm[z0:z1:step, x0:x1:step]
    img = np.zeros(a.shape+(3,), np.uint8)
    for k, c in COL.items(): img[a == k] = c
    wat = water[z0:z1:step, x0:x1:step]; img[wat] = (52, 90, 170)
    hs = gf[z0:z1:step, x0:x1:step]; sh = np.clip(1+0.06*(np.roll(hs, 1, 0)-hs)+0.06*(np.roll(hs, 1, 1)-hs), 0.7, 1.25)
    img = np.clip(img*sh[..., None], 0, 255).astype(np.uint8)
    out_ = ~ANY[z0:z1:step, x0:x1:step]; img[out_] = (img[out_]*0.45).astype(np.uint8)
    if chg is not None:
        c = chg[z0:z1:step, x0:x1:step] & ~ndi.binary_erosion(chg[z0:z1:step, x0:x1:step])
        img[c] = (255, 60, 200)
    return Image.fromarray(img)
BOX = {'TT': (2700, 60, 4300, 1960), 'TW': (3860, 60, 5900, 2000), 'VT': (380, 80, 2800, 2400)}
for t, box in BOX.items():
    st = 2 if t == 'TT' else 3
    a = render(ph, box, step=st); b = render(newph, box, CHG & DOM[t], step=st)
    canvas = Image.new('RGB', (a.width*2+10, a.height), (20, 20, 20)); canvas.paste(a, (0, 0)); canvas.paste(b, (a.width+10, 0))
    canvas.save(PV/f'03-2B1_설계미리보기_{t}.png')
# 평지 확대(반점 확인용): 각 유형에서 바뀐 칸이 가장 많은 256 상자
for t in TYPES:
    cm = (CHG & DOM[t])[:5888, :5888].reshape(23, 256, 23, 256).sum((1, 3))
    a_, b_ = np.unravel_index(np.argmax(cm), cm.shape)
    box = (b_*256, a_*256, b_*256+256, a_*256+256)
    A = render(ph, box, step=1).resize((512, 512), Image.NEAREST); B = render(newph, box, CHG, step=1).resize((512, 512), Image.NEAREST)
    canvas = Image.new('RGB', (1034, 512), (20, 20, 20)); canvas.paste(A, (0, 0)); canvas.paste(B, (522, 0))
    canvas.save(PV/f'03-2B1_설계미리보기_확대_{t}_{box[0]}_{box[1]}.png')
log('끝')
