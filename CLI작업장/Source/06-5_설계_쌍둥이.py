"""06-5 설계 ②: 쌍둥이산 보스 공간 고리 벽 — 고리를 바닥 위 12–25칸(Y79–92, 굽은 노이즈 꼭대기)만 남기고, 그 위는 두 산 사면으로 이어지게 깎는다.
협곡 입구 위 아치(두 산을 잇던 북쪽 고리)·남쪽 고리 아치를 걷어 협곡 상부를 V/U로 연다. 깎기만 한다(메움 없음).
잠금: 보스 바닥·해자(반지름 53 안), 두 정상 둘레 16칸(28칸까지 서서히), 인공 블록+3칸, 물+1칸, 원래 지면 Y79 아래.
월드 쓰기 없음 → Editing/06-5_편집_쌍둥이.npz, QA/06-5_쌍둥이산_설계.json
실행: python -I Source/06-5_설계_쌍둥이.py"""
import sys, json, math, time
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_lib import *
from b41e import protect_mask
from b41_restore import ground
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
ED = WS/'Editing'; QA = WS/'QA'
C = (1768.2, 3851.9); RF = 53.0; FLOOR = 67
PEAKS = [(1748, 3792, 248), (1841, 3789, 235)]
BOX = (1660, 3730, 1900, 3970, 55, 256)
b = Box('쌍둥이', *BOX, src=WS/'백업/06-5')
P = props()
OUT = dict(바닥중심=C, 바닥반지름=RF, 바닥높이=FLOOR)
X2, Z2 = np.meshgrid(b.X, b.Z)
r = np.hypot(X2-C[0], Z2-C[1])
# 지면(지형 맨 위, 아치 포함 = 맨 위 고체), 실제 바닥(아래에서 첫 열린 칸 아래 지면)
terr = P['solid'][b.V] & ~P['plant'][b.V] & ~P['art'][b.V]
H = ground(b)
# 목표 높이
n1 = noise2(b.X, b.Z, 18, 6501); n2 = noise2(b.X, b.Z, 6, 6502); n3 = noise2(b.X, b.Z, 30, 6503); n4 = noise2(b.X, b.Z, 25, 6504)
crest = np.clip(FLOOR+18+6*n1+2*n2, FLOOR+12, FLOOR+25)
rn = r+9*n4+3*n2
k = 1.55+0.5*n3
Tc = crest+k*np.maximum(rn-RF, 0)
Tc = np.minimum(Tc, crest+3+2.0*np.maximum(r-58, 0))      # 바닥 둘레 고리(반지름 58 안)는 바닥 위 25칸 넘지 않게
def ss(t): t = np.clip(t, 0, 1); return t*t*(3-2*t)
fade = ss((rn-70)/25)
T = Tc+np.maximum(H-Tc, 0)*fade
dpk = np.min([np.hypot(X2-px, Z2-pz) for px, pz, _ in PEAKS], axis=0)
wpk = ss((dpk-16)/12)
T = H-np.maximum(H-T, 0)*wpk
T[r < RF] = 999
T = np.maximum(T, FLOOR+12)
# 길(흙길·돌계단 등 인공 블록, Y70 위) 밑은 깎지 않음: 길 열 + 3칸은 길 높이 아래로 안 깎고, 그 밖 6칸은 1:1.2로 내려감
ARTM = (P['art'][b.V] | np.isin(b.V, [REG.get('dirt_path')])) & (b.Y[:, None, None] >= 70)
pathY = np.where(ARTM.any(0), b.ny-1-np.argmax(ARTM[::-1], 0)+b.y0, -999)
haspath = pathY > -999
if haspath.any():
    dpth, (iz_, ix_) = nd.distance_transform_edt(~haspath, return_indices=True)
    pY = pathY[iz_, ix_].astype(float)
    floorT = np.where(dpth <= 3, pY, pY-(dpth-3)*1.2)
    floorT[dpth > 12] = -999
    T = np.maximum(T, floorT)
OUT['길보호열'] = int((haspath).sum())
Ti = np.floor(T).astype(np.int32)
# 잠금
lock = protect_mask(b) | nd.binary_dilation(P['water'][b.V], iterations=1)
b.lock = lock
OUT['잠금칸'] = int(lock.sum())
# 깎기
Y = b.Y[:, None, None]
cutm = (Y > Ti[None]) & (P['solid'][b.V] | P['plant'][b.V]) & ~lock
# 나무 줄기·잎은 나무 단계에서 통째로
LOGm = P['log'][b.V]; LEAFm = P['leaf'][b.V]
cutm &= ~LOGm & ~LEAFm
b.V[cutm] = AIR; b.tag[cutm] = 1
OUT['깎은칸'] = int(cutm.sum()); OUT['깎은열'] = int(cutm.any(0).sum())
log('깎음', OUT['깎은칸'], OUT['깎은열'])
# 처마·아치(밑이 3칸 넘게 빈 바위 토막) — 깎은 열에서 걷음: 협곡 입구 위에 남은 고리 아치를 없애 위를 하늘로 연다
sol = P['solid'][b.V] & ~P['plant'][b.V]
arch = np.zeros(b.V.shape, bool)
zz, xx = np.nonzero(cutm.any(0))
for z, x in zip(zz, xx):
    col = sol[:, z, x]
    y = b.ny-1
    while y > 0 and not col[y]: y -= 1
    top = y
    while y > 0 and col[y]: y -= 1
    bot = y+1                      # 맨 위 토막 밑면
    gap = 0
    while y > 0 and not col[y]: y -= 1; gap += 1
    if gap >= 3 and bot+b.y0 > FLOOR+4 and y > 0:
        arch[bot:top+1, z, x] = True
arch &= ~lock & ~P['log'][b.V] & ~P['leaf'][b.V]
b.V[arch] = AIR; b.tag[arch] = 1
OUT['처마아치걷음'] = dict(칸=int(arch.sum()), 열=int(arch.any(0).sum()))
log('처마·아치', OUT['처마아치걷음'])
# 뜬 바위 덩어리(바닥과 끊긴 고체) — 깎은 열 둘레에서 걷음
sol = P['solid'][b.V] & ~P['plant'][b.V]
lab, n = nd.label(sol)
keep = np.zeros(n+1, bool); keep[np.unique(lab[0])] = True
for sl in (lab[:, 0], lab[:, -1], lab[:, :, 0], lab[:, :, -1]): keep[np.unique(sl)] = True
keep[0] = True
fl = ~keep[lab] & nd.binary_dilation(cutm.any(0), iterations=4)[None] & ~lock
OUT['뜬바위걷음'] = int(fl.sum())
b.V[fl] = AIR; b.tag[fl] = 1
# 나무: 깎은 열(+2) 위 통나무 덩어리 중 밑동이 받쳐지지 않거나 깎은 높이 위에 있는 것
P = props()
LOGm = P['log'][b.V]; LEAFm = P['leaf'][b.V]
lab3, nt = nd.label(LOGm, structure=np.ones((3, 3, 3), bool))
zone2 = nd.binary_dilation(cutm.any(0) | fl.any(0), iterations=2)
trees = []
objs = nd.find_objects(lab3)
for t_, slc in enumerate(objs, start=1):
    if slc is None: continue
    sub = lab3[slc] == t_
    yy, zz, xx = np.nonzero(sub)
    yy = yy+slc[0].start; zz = zz+slc[1].start; xx = xx+slc[2].start
    if not zone2[zz, xx].any(): continue
    kk = int(np.argmin(yy)); by, bz, bx = yy[kk], zz[kk], xx[kk]
    under = b.V[by-1, bz, bx]
    if P['solid'][under] and not P['leaf'][under] and by+b.y0 <= Ti[bz, bx]+1: continue
    if P['solid'][under] and not P['leaf'][under] and not cutm[:, bz, bx].any(): continue
    y0_, z0_, x0_ = max(0, by-2), max(0, bz-8), max(0, bx-8)
    box3 = (slice(y0_, by+32), slice(z0_, bz+9), slice(x0_, bx+9))
    comp = np.zeros(b.V.shape, bool); comp[yy, zz, xx] = True
    d_ = nd.distance_transform_edt(~comp[box3])
    lf = LEAFm[box3] & (d_ <= 6)
    V3 = b.V[box3]; V3[lf] = AIR; b.V[box3] = V3
    b.V[comp] = AIR
    trees.append(dict(밑동=[int(bx+b.x0), int(by+b.y0), int(bz+b.z0)], 통나무=int(len(yy)), 잎=int(lf.sum())))
OUT['걷은나무'] = trees
log('나무', len(trees))
# 뜬 풀·덮개
P = props()
pl = P['plant'][b.V] & ~P['log'][b.V] & ~P['leaf'][b.V]
ua = np.zeros_like(pl); ua[1:] = ~P['solid'][b.V[:-1]] | P['plant'][b.V[:-1]]
fp = pl & ua & zone2[None]
b.V[fp] = AIR; OUT['뜬풀걷음'] = int(fp.sum())
# 지면 다시 칠하기(B1 방식 근사): 깎은 열의 새 맨 위 — 경사 0.5↑ 바위 무리(돌·안산암 0.6↑·응회암·자갈), 아래는 잔디+흙 3, 짧은 풀 30%
P = props()
cols = cutm.any(0) | fl.any(0)
terr = P['solid'][b.V] & ~P['plant'][b.V]
Hn = np.where(terr.any(0), b.ny-1-np.argmax(terr[::-1], 0), -1)+b.y0
Hs = nd.gaussian_filter(Hn.astype(float), 3)
gz_, gx_ = np.gradient(Hs); slope = np.hypot(gx_, gz_)
N1 = noise3(b.X, b.Y, b.Z, 6, 6511); N2 = noise3(b.X, b.Y, b.Z, 2.5, 6512)
ST_ = dict(stone=S('stone'), andesite=S('andesite'), tuff=S('tuff'), gravel=S('gravel'), grass=S('grass_block', snowy='false'), dirt=S('dirt'), sg=S('short_grass'))
paint = dict(바위=0, 잔디=0)
zz, xx = np.nonzero(cols)
for z, x in zip(zz, xx):
    y = int(Hn[z, x])-b.y0
    if y < 0 or lock[y, z, x]: continue
    if Hn[z, x] <= FLOOR+1: continue
    if slope[z, x] >= 0.5:
        for k_ in range(0, 3):
            yy_ = y-k_
            if yy_ < 0 or lock[yy_, z, x] or not terr[yy_, z, x]: continue
            v = N1[yy_, z, x]
            m = ST_['stone']
            if slope[z, x] >= 0.6 and v > 0.35: m = ST_['andesite']
            elif v < -0.45: m = ST_['tuff']
            elif N2[yy_, z, x] > 0.72: m = ST_['gravel']
            b.V[yy_, z, x] = m
        paint['바위'] += 1
    else:
        b.V[y, z, x] = ST_['grass']
        for k_ in (1, 2, 3):
            if y-k_ >= 0 and terr[y-k_, z, x] and not lock[y-k_, z, x]: b.V[y-k_, z, x] = ST_['dirt']
        if y+1 < b.ny and P['air'][b.V[y+1, z, x]] and ((x*73856093 ^ z*19349663) % 100) < 30: b.V[y+1, z, x] = ST_['sg']
        paint['잔디'] += 1
OUT['지면칠'] = paint
# 손대지 않는 곳 되돌림(뜬 바위·나무 정리가 넘어간 칸): 바닥 반지름 안, 잠금, 정상 둘레 16, Y79 아래
keepm = (r < RF)[None] | lock | (dpk <= 16)[None] | (Y < FLOOR+12)
rv = keepm & (b.V != b.V0)
OUT['되돌린칸'] = int(rv.sum())
b.V[rv] = b.V0[rv]
# 되돌린 뒤 다시: 바닥과 끊긴 바위 덩어리·밑이 빈 나무 — 잠금 밖이면 걷고, 잠금 안이면 받침을 되돌림
P = props()
def floating_mask(V):
    sol = P['solid'][V] & ~P['plant'][V]
    lab, n = nd.label(sol)
    keep = np.zeros(n+1, bool); keep[0] = True
    for sl in (lab[0], lab[:, 0], lab[:, -1], lab[:, :, 0], lab[:, :, -1]): keep[np.unique(sl)] = True
    return ~keep[lab] & (lab > 0), lab
flt0, _ = floating_mask(b.V0)
OUT['뒤정리_뜬덩어리걷음'] = 0; OUT['뒤정리_받침되돌린열'] = 0
for it in range(4):
    P = props()
    flt, lab = floating_mask(b.V)
    new = flt & ~flt0
    labs = np.unique(lab[new])
    if len(labs) == 0: break
    m = np.isin(lab, labs)
    lockedc = np.unique(lab[m & (keepm | (b.V == b.V0) & ARTM)])
    # 잠금·길이 든 덩어리 → 그 덩어리 열(+1)에서 깎은 칸을 모두 되돌려 받침
    for k_ in lockedc:
        cm = nd.binary_dilation((lab == k_).any(0), iterations=1)
        zz2, xx2 = np.nonzero(cm)
        for z, x in zip(zz2, xx2):
            d_ = np.nonzero(b.V[:, z, x] != b.V0[:, z, x])[0]
            if len(d_): b.V[d_, z, x] = b.V0[d_, z, x]; OUT['뒤정리_받침되돌린열'] += 1
    m2 = m & ~np.isin(lab, lockedc) & ~keepm
    OUT['뒤정리_뜬덩어리걷음'] += int(m2.sum())
    b.V[m2] = AIR
# 마지막 처마·얇은 띠 정리: 깎은 구역(+3) 열의 맨 위 토막이 밑 3칸↑ 비고 Y71 위면 걷음(길·잠금 든 토막 제외), 그 뒤 뜬 덩어리 다시
P = props()
zoneC = nd.binary_dilation((b.V != b.V0).any(0), iterations=3)
nfin = 0
for it in range(3):
    sol = P['solid'][b.V] & ~P['plant'][b.V]
    rm = np.zeros(b.V.shape, bool)
    zz, xx = np.nonzero(zoneC)
    for z, x in zip(zz, xx):
        col = sol[:, z, x]
        ys = np.nonzero(col)[0]
        if len(ys) == 0: continue
        y = ys.max(); top = y
        while y > 0 and col[y]: y -= 1
        bot = y+1; gap = 0
        while y > 0 and not col[y]: y -= 1; gap += 1
        if gap >= 3 and bot+b.y0 > FLOOR+4 and y > 0:
            seg = slice(bot, top+1)
            if (keepm[seg, z, x]).any() or ARTM[seg, z, x].any(): continue
            rm[seg, z, x] = True
    if not rm.any(): break
    b.V[rm] = AIR; nfin += int(rm.sum())
    flt, lab = floating_mask(b.V)
    new = flt & ~flt0
    labs = np.unique(lab[new]); m = np.isin(lab, labs) & (lab > 0)
    lockedc = np.unique(lab[m & (keepm | ARTM)])
    m2 = m & ~np.isin(lab, lockedc) & ~keepm
    b.V[m2] = AIR; nfin += int(m2.sum())
OUT['마지막처마띠걷음'] = nfin
# 마지막: 새로 뜬 바위 덩어리(길·인공 블록·바닥 반지름·Y79 아래가 든 것만 빼고) 걷기
flt, lab = floating_mask(b.V)
new = flt & ~flt0
labs = np.unique(lab[new]); m = np.isin(lab, labs) & (lab > 0)
hard = ARTM | ((r < RF)[None] & (Y < FLOOR+26)) | (Y < FLOOR+12)      # 바닥 반지름 안이라도 바닥 위 26칸↑ 공중 바위 토막은 걷음
bad_c = np.unique(lab[m & hard])
m2 = m & ~np.isin(lab, bad_c)
OUT['마지막_뜬바위걷음'] = int(m2.sum()); OUT['마지막_못걷은뜬덩어리'] = int(len(bad_c))
b.V[m2] = AIR
# 밑이 빈 통나무(새로 생긴 것) → 나무째 걷기
P = props()
lg = P['log'][b.V]; sup = np.zeros_like(lg); sup[1:] = (P['solid'][b.V[:-1]] & ~P['plant'][b.V[:-1]]) | lg[:-1]
lg0 = P['log'][b.V0]; sup0 = np.zeros_like(lg0); sup0[1:] = (P['solid'][b.V0[:-1]] & ~P['plant'][b.V0[:-1]]) | lg0[:-1]
lab3, _ = nd.label(lg, structure=np.ones((3, 3, 3), bool))
fl_t = 0
for k_ in np.unique(lab3[lg & ~sup & ~(lg0 & ~sup0)]):
    if k_ == 0: continue
    comp = lab3 == k_
    keep_nolock = (r < RF)[None] | (dpk <= 16)[None] | (Y < FLOOR+12)      # 나무는 자연물이라 인공 잠금(통나무 포함)은 보지 않음
    if (comp & keep_nolock).any(): continue
    dd = nd.distance_transform_edt(~comp)
    lf = P['leaf'][b.V] & (dd <= 6) & ~keep_nolock
    b.V[comp] = AIR; b.V[lf] = AIR; fl_t += 1
OUT['뒤정리_뜬나무걷음'] = fl_t
P = props()
terr = P['solid'][b.V] & ~P['plant'][b.V]
Hn = np.where(terr.any(0), b.ny-1-np.argmax(terr[::-1], 0), -1)+b.y0
# 검사 수치
def minimax(G):
    p1, p2 = PEAKS[0], PEAKS[1]
    for thr in range(min(p1[2], p2[2]), 60, -1):
        l2, _ = nd.label(G >= thr)
        a_ = l2[p1[1]-b.z0, p1[0]-b.x0]
        if a_ and a_ == l2[p2[1]-b.z0, p2[0]-b.x0]: return thr
    return None
H0 = H; H1 = Hn
OUT['안부높이_minimax'] = dict(전=minimax(H0), 후=minimax(H1))
# 고리 꼭대기(반지름 53–66) 방위별 최고
ring = {}
for a in range(0, 360, 10):
    m = (r >= 53) & (r <= 58) & (np.abs(((np.degrees(np.arctan2(X2-C[0], -(Z2-C[1])))-a+180) % 360)-180) <= 5)
    ring[a] = dict(전=int(H0[m].max()), 후=int(H1[m].max()))
OUT['고리최고_방위별'] = ring
d = b.V != b.V0
OUT['바닥반지름안_변경칸'] = int((d & (r < RF)[None]).sum())
OUT['바닥반지름안_바닥위25칸아래_변경칸'] = int((d & (r < RF)[None] & (Y < FLOOR+26)).sum())
OUT['잠금칸_변경'] = int((d & lock).sum())
OUT['잠금칸_변경_나무제외'] = int((d & lock & ~P['log'][b.V0] & ~P['leaf'][b.V0]).sum())
OUT['정상둘레16_변경칸'] = int((d & (dpk <= 16)[None]).sum())
OUT['Y79아래_변경칸'] = int(d[:79-b.y0].sum())
OUT['물칸변경'] = int((P['water'][b.V0] != P['water'][b.V]).sum()) if True else 0
OUT['정상높이'] = {f'{px},{pz}': dict(전=int(H0[pz-b.z0, px-b.x0]), 후=int(H1[pz-b.z0, px-b.x0])) for px, pz, _ in PEAKS}
OUT['편집칸'] = save_edits(b, ED/'06-5_편집_쌍둥이.npz', extra=dict(H0=H0.astype(np.int16), H1=H1.astype(np.int16)))
OUT['바뀐열'] = int(d.any(0).sum())
(QA/'06-5_쌍둥이산_설계.json').write_text(json.dumps(OUT, ensure_ascii=False, indent=1, default=int), encoding='utf8')
log({k: v for k, v in OUT.items() if k not in ('걷은나무', '고리최고_방위별')})
print('나무', len(trees), '고리', {a: (v['전'], v['후']) for a, v in ring.items()})
