"""06-6 설계(읽기만 → Editing/06-6_설계.npz, QA/06-6_설계.json). 창 X2048–6144 Z0–4096(배열 [z, x-2048]), 출발 = 06-6_전판독(= 백업/06-6).
지역마다(툰드라·바람·로비) 잠금(06-6_고정잠금 KEEP) 밖 땅만:
 A 절벽(절벽 칸 12칸 안): 절벽선 휨(돌출·홈, 출처 열 옮김) → 위 가장자리 둥글게 → 면 선반·튀어나온 바위 → 발치 낙석 산록(애추)·무너진 바위 → 면 지층 띠(적용 단계 3D, STRATA)
 B 사면(σ3 경사 0.08–1.2, 절벽 4칸 밖): σ4 바탕 + 16·48·128 노이즈(오목·볼록) + 경사 방향 배수 홈 → 1칸 단 간격 불규칙
 C 03-1 계단식 턱(툰드라, 03-1 변경 범위): 턱 높이 낮은 주파 흔들기 + 턱 줄 굽힘(간격 변화) + 군데군데 턱을 비탈로 풀기
 D 바람 고원 몸체: 2D 높이는 바꾸지 않음(적용 단계 3D 면 다듬기: 지층 띠·홈·선반·처마)
 E 마지막: 남은 곧은 절벽 24↑ 자리 휨(06-3 cliff_fix 방식)
제한: 절벽 칸(12칸 띠) ±12, 사면 ±6. 03-1 정상 반지름 24 밖은 236 이하(정상 Y238 유지). SOFT ×0.35·휨 없음. 나무 밑동 2칸 안은 거의 그대로.
윗면 TOPK: 0 출처 그대로, 2 튀어나온 바위(돌·안산암), 10 마른 낙석, 11 바위 규칙(05-0B 층 1: 돌·안산암·응회암·자갈), 12 흙으로 되돌림(경사가 0.5 아래로 내려간 옛 바위 칸)
실행: python -I Source/06-6_설계.py"""
import sys, json, time
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from scipy.special import ndtr
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_lib import noise2
from b61 import straight_cliffs
from b66 import cliff_mask, nbr, run_mask, region_metrics
ED = WS/'Editing'; QA = WS/'QA'
X0, Z0 = 2048, 0
SEA = 62
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
A = np.load(ED/'06-6_전판독.npz'); NM = json.loads((ED/'06-6_전이름.json').read_text(encoding='utf8'))
L = np.load(ED/'06-6_잠금.npz'); F = np.load(ED/'06-6_고정잠금.npz')
g = A['g'].astype(np.int32); fl = A['fl'].astype(np.int32)
H, W = g.shape
water = (fl > g) & ~A['flv']; land = ~water & (g > -64)
KEEP = F['KEEP']; REG = F['REGION']; SOFT = F['SOFT']; R31 = F['R31']
gname = np.array(NM['블록'])[A['gid']]
TRUNK = L['trunk']; LOGLOW = L['loglow'].astype(np.int32)
# 03-1 변경 범위(9차 설계 ≠ 현황 이전)
cur31 = np.load(ED/'03-1A_현황.npz')['ground']; d9 = np.load(ED/'03-1A_설계높이_9차.npy')
CH31 = np.zeros((H, W), bool); CH31[:2048, 3500-X0:6000-X0] = (d9.astype(np.int32) != cur31.astype(np.int32))[:, 3500:6000]
NG = g.astype(np.float64).copy()
DX = np.zeros((H, W), np.int16); DZ = np.zeros((H, W), np.int16)
ITEM = np.zeros((H, W), np.uint8); TOPK = np.zeros((H, W), np.uint8); STRATA = np.zeros((H, W), bool); CLIFFZ = np.zeros((H, W), bool)
ITN = {1: '절벽선휨', 2: '위가장자리', 3: '선반·바위', 4: '낙석산록', 5: '사면', 6: '03-1턱', 7: '마지막곧은절벽'}
OUT = dict(항목={}, 지역={})
def ss(t): t = np.clip(t, 0, 1); return t*t*(3-2*t)
def dist(m): return nd.distance_transform_edt(~m) if m.any() else np.full(m.shape, 1e9)
def Nn(x0, z0, x1, z1, scale, seed, sx=1.0, sz=1.0):
    return noise2(np.arange(x0, x1, dtype=float)/sx, np.arange(z0, z1, dtype=float)/sz, scale, seed).astype(np.float64)/0.51

def region_pass(k, nm, seed0):
    m = REG == k
    zz_, xx_ = np.nonzero(m)
    za, zb, xa, xb = max(0, zz_.min()-16), min(H, zz_.max()+17), max(0, xx_.min()-16), min(W, xx_.max()+17)
    sl = (slice(za, zb), slice(xa, xb)); x0, z0, x1, z1 = xa+X0, za+Z0, xb+X0, zb+Z0
    h0 = np.where(land[sl], g[sl], np.minimum(g[sl], SEA)).astype(np.float64)
    sel = m[sl] & land[sl] & ~KEEP[sl]
    lk = ~sel
    soft = SOFT[sl] & sel
    zz, xx = np.mgrid[z0:z1, x0:x1]
    outR = ~m[sl].copy(); outR[0, :] = outR[-1, :] = True; outR[:, 0] = outR[:, -1] = True     # 지역 상자·창 끝
    lkK = lk & ~outR
    dR = dist(outR)
    fR = ss((dR-2+9*Nn(x0, z0, x1, z1, 40, seed0+90)+3*Nn(x0, z0, x1, z1, 13, seed0+91))/34.0)   # 지역 경계는 넓고 굽은 감쇠(곧은 이음매 없게)
    fade = ss(dist(lkK)/10.0)*fR*ss((dist(TRUNK[sl])-1)/3.0)            # 잠금·나무 둘레로 서서히(나무는 밑동 1칸 안만 그대로, 나머지는 옮김)
    fade[lk] = 0
    st = {}
    # ---------------- A 절벽 ----------------
    cm = cliff_mask(h0) & land[sl]
    dC = dist(cm)
    wc = ss(1-dC/12.0)*fade*np.where(soft, 0.0, 1.0)
    s15m = nd.maximum_filter(np.hypot(*np.gradient(nd.gaussian_filter(h0, 1.5))), 9)
    wcw = wc*np.minimum(1.0, 11.0/np.maximum(s15m*9.5, 1e-3))     # 휨 칸 이동 × 경사 ≲ 11(±12 안에서 잘리지 않게)
    # A1 절벽선 휨: 출처 열 옮김(돌출·홈)
    vx = 7*Nn(x0, z0, x1, z1, 48, seed0+1)+2.5*Nn(x0, z0, x1, z1, 14, seed0+2)
    vz = 7*Nn(x0, z0, x1, z1, 48, seed0+3)+2.5*Nn(x0, z0, x1, z1, 14, seed0+4)
    sz_ = np.clip(np.round(zz-wcw*vz).astype(int), z0, z1-1); sx_ = np.clip(np.round(xx-wcw*vx).astype(int), x0, x1-1)
    srcok = sel[sz_-z0, sx_-x0] | (h0[sz_-z0, sx_-x0] == h0)
    mW = ((sz_ != zz) | (sx_ != xx)) & (wcw > 0) & srcok
    h1 = np.where(mW, h0[sz_-z0, sx_-x0], h0)
    st['절벽선휨_열'] = int((mW & (h1 != h0)).sum())
    # A2 위 가장자리 둥글게 (높은 쪽, 낙차 6↑ 절벽만)
    gi = np.round(h1).astype(np.int32)
    lo4 = np.min(np.stack([nbr(gi, dz, dx) for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1))]), 0)
    hi4 = np.max(np.stack([nbr(gi, dz, dx) for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1))]), 0)
    relief = nd.maximum_filter(h1, 9)-nd.minimum_filter(h1, 9)
    topE = ((gi-lo4) >= 4) & (relief >= 6)
    dT, (iz, ix) = nd.distance_transform_edt(~topE, return_indices=True)
    hT = h1[iz, ix]
    Rr = 3+4*ss(0.5+0.5*Nn(x0, z0, x1, z1, 40, seed0+5))
    Ar = 1.0+3.0*ss(0.5+0.5*Nn(x0, z0, x1, z1, 30, seed0+6))
    upper = (h1 >= hT-1) & (dT <= Rr)
    drim = np.where(upper, -Ar*(1-dT/np.maximum(Rr, 1))**2, 0)
    h2 = h1+drim*wc
    # A3 면 선반·튀어나온 바위(절벽 면 칸, 노이즈 무리)
    s15 = np.hypot(*np.gradient(nd.gaussian_filter(h2, 1.5)))
    face = (s15 >= 1.2) & (wc > 0.3)
    nL = Nn(x0, z0, x1, z1, 22, seed0+7)+0.4*Nn(x0, z0, x1, z1, 7, seed0+8)
    shelf = face & (nL > 0.95)
    h3 = h2+np.where(shelf, np.round(1+1.5*np.clip(nL-0.95, 0, 1)), 0)*wc
    # A4 발치 낙석 산록 + 무너진 바위
    gi3 = np.round(h3).astype(np.int32)
    hi4b = np.max(np.stack([nbr(gi3, dz, dx) for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1))]), 0)
    footE = ((hi4b-gi3) >= 4) & (relief >= 6)
    dF, (fz, fx) = nd.distance_transform_edt(~footE, return_indices=True)
    hF = h3[fz, fx]
    Wt = 4+5*ss(0.5+0.5*Nn(x0, z0, x1, z1, 30, seed0+9))
    lower = (h3 <= hF+1) & (dF <= Wt) & ~face
    add = np.where(lower, np.clip((Wt-dF)*0.55+0.8*Nn(x0, z0, x1, z1, 8, seed0+10), 0, 4), 0)*wc
    nb_ = Nn(x0, z0, x1, z1, 5, seed0+11)
    boulder = lower & (nb_ > 1.25) & (dF <= Wt+3)
    h4 = h3+add+np.where(boulder, 1+(nb_ > 1.6), 0)*wc
    newA = h0+11.0*np.tanh((h4-h0)/11.0)
    # ---------------- B 사면 ----------------
    s3 = np.hypot(*np.gradient(nd.gaussian_filter(h0, 3.0)))
    ws = ss((s3-0.06)/0.06)*ss((1.3-s3)/0.2)*ss((dC-3)/4.0)*fade*np.where(soft, 0.35, 1.0)
    base = newA+(nd.gaussian_filter(newA, 4.0)-newA)*ss((s3-0.15)/0.15)   # 완만한 비탈(0.15↓)은 흐리지 않고 노이즈만(긴 곧은 단이 생기지 않게)
    n16 = Nn(x0, z0, x1, z1, 16, seed0+21); n48 = Nn(x0, z0, x1, z1, 48, seed0+22); n128 = Nn(x0, z0, x1, z1, 128, seed0+23)
    # 배수 홈: 경사 방향을 따라 길쭉한 능선 노이즈(경사 방향 좌표로 돌려 표본)
    gzs, gxs = np.gradient(nd.gaussian_filter(h0, 16.0)); th = np.arctan2(gzs, gxs)
    u = (xx*np.cos(th)+zz*np.sin(th)); v = (-xx*np.sin(th)+zz*np.cos(th))
    U0, V0 = u.min(), v.min()
    nu = int((u.max()-U0)/1)+4; nv = int((v.max()-V0)/1)+4
    gimg = noise2(np.arange(0, nu, 4, dtype=float)/9.0, np.arange(0, nv, 1, dtype=float), 4.4, seed0+24).astype(np.float64)/0.51   # 경사 방향 길이 약 40, 가로 약 4.4
    gn = nd.map_coordinates(gimg, [(v-V0), (u-U0)/4.0], order=1, mode='reflect')
    groove = np.clip(1-np.abs(gn)/0.28, 0, 1)**2*(0.6+0.4*ss(0.5+0.5*n48))
    gdep = 2.2*groove*ss((s3-0.15)/0.15)
    gent = 0.35+0.65*ss((s3-0.12)/0.25)                         # 완만한 비탈(0.12↓)은 노이즈 0.35배(작은 울퉁불퉁이 늘지 않게, 경사 분포 유지)
    tgt = base+(0.6*n16+1.2*n48)*gent+1.9*n128*np.maximum(gent, 0.6)-gdep
    newB = newA+5.0*np.tanh((tgt-newA)/5.0)*ws                   # 부드러운 제한(딱 잘린 같은 높이 판이 생기지 않게)
    st['배수홈칸'] = int(((gdep*ws) >= 0.8).sum())
    # ---------------- C 03-1 계단식 턱(툰드라) ----------------
    newC = newB
    if nm == '툰드라':
        c31 = CH31[sl] & sel
        w31 = ss(dist(~c31)/10.0)*fade
        # 턱 면(높이차 3–10)
        gb = np.round(newB).astype(np.int32)
        lo4c = np.min(np.stack([nbr(gb, dz, dx) for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1))]), 0)
        ledge = ((gb-lo4c) >= 3) & c31
        # C2 턱 줄 굽힘(간격이 곳곳에서 넓어지고 좁아짐)
        vx2 = 8*Nn(x0, z0, x1, z1, 60, seed0+31)+3*Nn(x0, z0, x1, z1, 18, seed0+32)
        vz2 = 8*Nn(x0, z0, x1, z1, 60, seed0+33)+3*Nn(x0, z0, x1, z1, 18, seed0+34)
        szc = np.clip(np.round(zz-w31*vz2).astype(int), z0, z1-1); sxc = np.clip(np.round(xx-w31*vx2).astype(int), x0, x1-1)
        okc = sel[szc-z0, sxc-x0] & CH31[sl][szc-z0, sxc-x0]
        mC = ((szc != zz) | (sxc != xx)) & (w31 > 0) & okc
        hc = np.where(mC, newB[szc-z0, sxc-x0], newB)
        # C1 턱 높이 흔들기(낮은 주파): 턱마다 높이·간격 달라짐
        hc = hc+(3.5*Nn(x0, z0, x1, z1, 90, seed0+35)+2.0*Nn(x0, z0, x1, z1, 37, seed0+36))*w31
        # C3 턱을 군데군데 비탈로 풂(턱 면 둘레 σ3 흐림)
        rmp = ss((Nn(x0, z0, x1, z1, 35, seed0+37)-0.55)/0.35)*w31
        ledgeZ = nd.binary_dilation(ledge, iterations=4)
        hs_ = nd.gaussian_filter(hc, 3.0)
        hc = np.where(ledgeZ, hc+(hs_-hc)*rmp, hc)
        newC = newB+5.0*np.tanh((hc-newB)/5.0)
        mC2 = mC & (np.round(newC) != np.round(newB))
        DXc = np.where(mC2, sxc-xx, 0); DZc = np.where(mC2, szc-zz, 0)
        st['03-1턱'] = dict(턱면칸_전=int(ledge.sum()), 굽힘열=int(mC2.sum()), 풀기가중합=round(float(rmp[ledgeZ].sum()), 0))
        # 정상 Y238 유지: 정상 반지름 24 밖은 236 이하(원래 더 높으면 그대로)
        cap = np.where(R31[sl], 999, np.maximum(236, h0))
        newC = np.minimum(newC, cap)
    else:
        DXc = np.zeros(h0.shape, int); DZc = DXc
    # ---------------- 합치기·제한 ----------------
    inA = (dC <= 12)
    lim = np.where(inA, 12, 6)
    new = np.round(h0+np.clip(newC-h0, -lim, lim))
    new = np.where(sel, new, h0)
    new = np.where((h0 >= SEA+1) & (new < SEA+1), h0, new)          # 바닷가로 내려가지 않게
    ch = new != h0
    gsl = NG[sl]
    NG[sl] = np.where(ch, new, gsl)
    dxw = np.where(mW, sx_-xx, 0); dzw = np.where(mW, sz_-zz, 0)
    dxw = np.where(DXc != 0, DXc, dxw); dzw = np.where(DZc != 0, DZc, dzw)
    DX[sl] = np.where(ch, dxw, DX[sl]); DZ[sl] = np.where(ch, dzw, DZ[sl])
    it = np.zeros(h0.shape, np.uint8)
    it[ch & (ws > 0.05)] = 5
    if nm == '툰드라': it[ch & CH31[sl]] = 6
    it[ch & lower & (add > 0.4)] = 4
    it[ch & (shelf | boulder)] = 3
    it[ch & upper & (drim*wc < -0.4)] = 2
    it[ch & mW & (h1 != h0)] = 1
    ITEM[sl] = np.where(ch, it, ITEM[sl])
    tk = TOPK[sl]
    tk[ch & lower & (add >= 1)] = 10
    tk[ch & (shelf | boulder)] = 2
    TOPK[sl] = tk
    CLIFFZ[sl] |= (inA & sel)
    st.update(바뀐열=int(ch.sum()), 높이변화_분포={int(a): int(b) for a, b in zip(*np.unique(np.clip(new-h0, -12, 12)[ch], return_counts=True))},
              절벽띠칸=int((inA & sel).sum()), 사면가중칸=int((ws > 0.05).sum()), 위가장자리열=int((ch & upper & (drim*wc < -0.4)).sum()),
              선반바위열=int((ch & (shelf | boulder)).sum()), 낙석산록열=int((ch & lower & (add >= 1)).sum()), 상자=[x0, z0, x1, z1])
    OUT['지역'][nm] = st
    log(nm, {k_: v for k_, v in st.items() if k_ != '높이변화_분포'})

for k, nm, sd in ((1, '툰드라', 61000), (2, '바람', 62000), (3, '로비', 63000)):
    region_pass(k, nm, sd)

# ---------------- E 마지막: 남은 곧은 절벽 24↑ ----------------
def cliff_fix(cx, cz_, seed):
    x0, z0, x1, z1 = max(X0, cx-70), max(Z0, cz_-70), min(X0+W, cx+70), min(Z0+H, cz_+70)
    sl = (slice(z0-Z0, z1-Z0), slice(x0-X0, x1-X0))
    gg = NG[sl].copy(); gi = np.round(gg).astype(np.int32); sel = land[sl] & ~KEEP[sl] & (REG[sl] > 0)
    SCm = np.zeros(gi.shape, bool)
    for (dz, dx, rz, rx) in ((1, 0, 0, 1), (-1, 0, 0, 1), (0, 1, 1, 0), (0, -1, 1, 0), (1, 1, 1, -1), (-1, -1, 1, -1), (1, -1, 1, 1), (-1, 1, 1, 1)):
        SCm |= run_mask(((gi-nbr(gi, dz, dx)) >= 4) & sel, rz, rx) >= 14
    zz, xx = np.mgrid[z0:z1, x0:x1]
    al = ss(1-dist(SCm)/16.0)*ss(dist(~sel)/6.0); al[~sel] = 0
    vx = 9*Nn(x0, z0, x1, z1, 48, seed)+2.5*Nn(x0, z0, x1, z1, 14, seed+1); vz = 9*Nn(x0, z0, x1, z1, 48, seed+2)+2.5*Nn(x0, z0, x1, z1, 14, seed+3)
    sz_ = np.clip(np.round(zz-al*vz).astype(int), z0, z1-1); sx_ = np.clip(np.round(xx-al*vx).astype(int), x0, x1-1)
    mm = ((sz_ != zz) | (sx_ != xx)) & (al > 0) & sel[sz_-z0, sx_-x0]
    new = np.where(mm, NG[sz_-Z0, sx_-X0], gg)
    g0 = g[sl].astype(np.float64)
    new = np.round(g0+np.clip(new-g0, -12, 12))
    ch = (new != gg) & sel
    b_ = straight_cliffs(gi, sel, 4, 24, X0=x0, Z0=z0)
    NG[sl] = np.where(ch, new, NG[sl])
    DX[sl] = np.where(ch & mm, sx_-xx, DX[sl]); DZ[sl] = np.where(ch & mm, sz_-zz, DZ[sl])
    ITEM[sl] = np.where(ch, 7, ITEM[sl]); CLIFFZ[sl] |= ch
    a_ = straight_cliffs(np.round(NG[sl]).astype(np.int32), sel, 4, 24, X0=x0, Z0=z0)
    return dict(자리=[cx, cz_], 전=len(b_), 후=len(a_), 바뀐열=int(ch.sum()))
OUT['항목']['마지막곧은절벽'] = []
for rnd in range(3):
    hs = np.where(land, np.round(NG), np.minimum(np.round(NG), SEA)).astype(np.int32)
    selall = land & ~KEEP & (REG > 0)
    lst = straight_cliffs(hs, selall, 4, 24, X0=X0, Z0=Z0)
    if not lst: break
    done_ = []
    for kk, (Ln, dr_, (cx_, cz2)) in enumerate(lst):
        if any(abs(cx_-a) < 30 and abs(cz2-b) < 30 for a, b in done_): continue
        done_.append((cx_, cz2))
        OUT['항목']['마지막곧은절벽'].append(dict(라운드=rnd, 길이=Ln, 종류=dr_, **cliff_fix(cx_, cz2, 64100+97*rnd+11*kk)))
log('마지막 곧은 절벽', OUT['항목']['마지막곧은절벽'])

# ---------------- F 도장 테두리 24↑ 녹이기(06-3 melt 방식, 지역 안·잠금 밖, 원래 높이 ±6 안) ----------------
from b61 import stamp_edges
def stamp_mask(gg, sel, minlen):
    M = np.zeros(gg.shape, bool)
    for (dz, dx, rz, rx) in ((1, 0, 0, 1), (-1, 0, 0, 1), (0, 1, 1, 0), (0, -1, 1, 0)):
        d = gg-nbr(gg, dz, dx); e = (d >= 1) & (d <= 3) & sel & (np.abs(gg-nbr(gg, -dz, -dx)) <= 1)
        M |= run_mask(e, rz, rx) >= minlen
    return M
def melt(cx, cz_, seed):
    x0, z0, x1, z1 = max(X0, cx-60), max(Z0, cz_-60), min(X0+W, cx+60), min(Z0+H, cz_+60)
    sl = (slice(z0-Z0, z1-Z0), slice(x0-X0, x1-X0))
    gg = np.round(NG[sl]).astype(np.int32); sel = land[sl] & ~KEEP[sl] & (REG[sl] > 0) & (gg >= SEA+1)
    E = stamp_mask(gg, sel, 20)
    if not E.any(): return 0
    gs_ = nd.gaussian_filter(gg.astype(np.float64), 3.0)
    zz, xx = np.mgrid[z0:z1, x0:x1]
    vx = 4*Nn(x0, z0, x1, z1, 24, seed)+1.6*Nn(x0, z0, x1, z1, 9, seed+1); vz = 4*Nn(x0, z0, x1, z1, 24, seed+2)+1.6*Nn(x0, z0, x1, z1, 9, seed+3)
    gw = nd.map_coordinates(gs_, [np.clip(zz-z0+vz, 0, z1-z0-1), np.clip(xx-x0+vx, 0, x1-x0-1)], order=1)+0.6*Nn(x0, z0, x1, z1, 7, seed+4)
    fe = ss(np.minimum.reduce([zz-z0, z1-1-zz, xx-x0, x1-1-xx])/12.0)
    a = ss(1-dist(E)/10.0)*ss((dist(TRUNK[sl])-4)/3.0)*ss(dist(~sel)/6.0)*fe
    a[~sel] = 0
    new = np.round(gg+np.clip(gw-gg, -3, 3)*a)
    g0 = g[sl]
    new = np.clip(new, g0-6-6*CLIFFZ[sl], g0+6+6*CLIFFZ[sl])
    ch = (new != gg) & sel
    NG[sl] = np.where(ch, new, NG[sl]); ITEM[sl] = np.where(ch & (ITEM[sl] == 0), 5, ITEM[sl])
    return int(ch.sum())
OUT['항목']['도장녹이기'] = []
for rnd in range(2):
    hs = np.where(land, np.round(NG), np.minimum(np.round(NG), SEA)).astype(np.int32)
    lst = stamp_edges(hs, land & ~KEEP & (REG > 0), 1, 3, 24, X0=X0, Z0=Z0)
    done_ = []; cnt = 0
    for kk, (Ln, dr_, (cx_, cz2)) in enumerate(lst):
        if any(abs(cx_-a) < 40 and abs(cz2-b) < 40 for a, b in done_): continue
        done_.append((cx_, cz2)); cnt += melt(cx_, cz2, 65100+131*rnd+7*kk)
    OUT['항목']['도장녹이기'].append(dict(라운드=rnd, 줄=len(lst), 자리=len(done_), 바뀐열=cnt))
log('도장 녹이기', OUT['항목']['도장녹이기'])

# ---------------- 마무리: 나무·물·제한 ----------------
NGi = np.round(NG).astype(np.int32)
bury = (NGi >= LOGLOW) & (LOGLOW < 999) & (NGi != g)
OUT['통나무밑까지만_낮춘열'] = int(bury.sum())
NGi = np.where(bury, np.maximum(np.minimum(NGi, LOGLOW-1), np.minimum(g, LOGLOW-1)), NGi)
MOD = ((NGi != g) | (DX != 0) | (DZ != 0)) & land & ~KEEP & (REG > 0)
NGi = np.where(MOD, NGi, g)
DX = np.where(MOD, DX, 0).astype(np.int16); DZ = np.where(MOD, DZ, 0).astype(np.int16)
# 출처 열이 잠금·물·다른 지역이면 제 열(높이만)
sxz = np.clip(np.arange(W)[None, :]+DX, 0, W-1); szz = np.clip(np.arange(H)[:, None]+DZ, 0, H-1)
badsrc = MOD & (KEEP[szz, sxz] & ~(np.abs(g[szz, sxz]-g) <= 0) | water[szz, sxz] | ~land[szz, sxz])
DX[badsrc] = 0; DZ[badsrc] = 0
OUT['출처바꿈_제열'] = int(badsrc.sum())
# ---------------- 다시 칠하기(05-0B 층 1 규칙: 바뀐 칸 + 둘레 16칸에서 규칙 결과가 바뀐 칸만) ----------------
RP = (dist(MOD) <= 16) & land & ~KEEP & (REG > 0)
def rock_class(h, seedu):
    hf = h.astype(np.float64)
    slope = np.hypot(*np.gradient(nd.gaussian_filter(hf, 3.0))); slope15 = np.hypot(*np.gradient(nd.gaussian_filter(hf, 1.5)))
    return slope, slope15
rng = np.random.default_rng(66066)
u2 = ndtr(0.5*nd.zoom(rng.standard_normal((H//4+2, W//4+2)), 4, order=1)[:H, :W]+0.9*rng.standard_normal((H, W))).astype(np.float32)
hb = np.where(land, g, np.minimum(g, SEA)); ha = np.where(land, NGi, np.minimum(NGi, SEA))
sB, s15B = rock_class(hb, 0); sA, s15A = rock_class(ha, 0)
def isrock(s, s15): return (s >= 0.5) & (s15 >= 0.3) & (u2 < np.clip((s-0.5)/0.3, 0, 1))
rB = isrock(sB, s15B); rA = isrock(sA, s15A)
soilnames = ['grass_block', 'podzol', 'moss_block', 'coarse_dirt', 'snow_block', 'dirt']
rocknames = ['stone', 'andesite', 'tuff', 'gravel', 'cobblestone']
soilT = np.isin(gname, soilnames); rockT = np.isin(gname, rocknames)
cov = np.array(NM['블록'])[A['cov']]
covok = ~np.isin(cov, [n for n in NM['블록'] if 'flower' in n or n in ('poppy', 'dandelion', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'allium', 'lily_of_the_valley')])
to_rock = RP & rA & ~rB & soilT & covok & (TOPK == 0)
to_soil = RP & ~rA & rB & rockT & (sA < 0.45) & (TOPK == 0)
TOPK[to_rock] = 11; TOPK[to_soil] = 12
RPMOD = (to_rock | to_soil) & ~MOD          # 높이는 그대로, 윗면만 다시 칠하는 둘레 칸
OUT['다시칠하기'] = dict(범위칸=int(RP.sum()), 바위로=int(to_rock.sum()), 흙으로=int(to_soil.sum()), 높이그대로_윗면만=int(RPMOD.sum()))
log('다시 칠하기', OUT['다시칠하기'])
# 절벽 면 지층 띠(적용 단계에서 노출된 면 블록을 비스듬한 띠 재질로): 절벽 띠 안, 새 높이 − 4방 최저 ≥ 3
lo4n = np.min(np.stack([nbr(NGi, dz, dx) for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1))]), 0)
STRATA = CLIFFZ & MOD & ((NGi-lo4n) >= 3)
OUT['지층띠열'] = int(STRATA.sum())
# ---------------- 합계·지표 ----------------
OUT['합계'] = dict(바뀐열=int(MOD.sum()), 윗면만=int(RPMOD.sum()), 항목별={ITN[k]: int((MOD & (ITEM == k)).sum()) for k in ITN},
                 윗면=dict(바위2=int((MOD & (TOPK == 2)).sum()), 마른낙석10=int((MOD & (TOPK == 10)).sum()), 바위규칙11=int((TOPK == 11).sum()), 흙12=int((TOPK == 12).sum())),
                 최고높이_바뀐열=int(NGi[MOD].max()) if MOD.any() else None,
                 최고높이_자리=[int(np.nonzero(MOD & (NGi == NGi[MOD].max()))[1][0]+X0), int(np.nonzero(MOD & (NGi == NGi[MOD].max()))[0][0]+Z0)] if MOD.any() else None,
                 툰드라_최고=int(NGi[MOD & (REG == 1)].max()), 툰드라_옛최고=int(g[MOD & (REG == 1)].max()), 최대올림=int((NGi-g)[MOD].max()), 최대내림=int((NGi-g)[MOD].min()),
                 높이변화_분포={int(k): int(v) for k, v in zip(*np.unique(np.clip(NGi-g, -12, 12)[MOD], return_counts=True))},
                 절벽띠밖_6초과=int((MOD & ~CLIFFZ & (np.abs(NGi-g) > 6)).sum()), 절벽띠_12초과=int((MOD & (np.abs(NGi-g) > 12)).sum()))
# 지역 지표(설계 단계, 저장 월드 검사는 06-6_검사.py)
for k, nm in ((1, '툰드라'), (2, '바람'), (3, '로비')):
    m = REG == k; zz_, xx_ = np.nonzero(m); sl = (slice(zz_.min(), zz_.max()+1), slice(xx_.min(), xx_.max()+1))
    sel = m[sl] & land[sl] & ~KEEP[sl]
    OUT['지역'][nm]['지표_후(설계)'] = region_metrics(ha[sl], sel, xx_.min()+X0, zz_.min()+Z0)
    from b61 import stamp_edges
    sb = stamp_edges(hb[sl], sel, 1, 3, 24, X0=xx_.min()+X0, Z0=zz_.min()+Z0); sa = stamp_edges(ha[sl], sel, 1, 3, 24, X0=xx_.min()+X0, Z0=zz_.min()+Z0)
    OUT['지역'][nm]['도장24_새로생김'] = [dict(길이=a, 종류=b, 자리=c) for a, b, c in sa if not any(abs(c[0]-q[2][0]) < 20 and abs(c[1]-q[2][1]) < 20 for q in sb)]
    b16 = straight_cliffs(hb[sl], sel, 4, 16, X0=xx_.min()+X0, Z0=zz_.min()+Z0); a16 = straight_cliffs(ha[sl], sel, 4, 16, X0=xx_.min()+X0, Z0=zz_.min()+Z0)
    OUT['지역'][nm]['곧은절벽16_새로생김'] = [dict(길이=a, 종류=b, 자리=c) for a, b, c in a16 if not any(abs(c[0]-q[2][0]) < 20 and abs(c[1]-q[2][1]) < 20 for q in b16)]
    log(nm, '지표', {a: b for a, b in OUT['지역'][nm]['지표_후(설계)'].items() if a != '경사'})
regs = sorted({f'r.{(x+X0)//512}.{(z+Z0)//512}' for z, x in zip(*np.nonzero(MOD | RPMOD))})
OUT['쓸리전'] = regs
log('합계', OUT['합계'], regs)
np.savez_compressed(ED/'06-6_설계.npz', 창=np.array([X0, Z0, X0+W, Z0+H]), MOD=MOD, RPMOD=RPMOD, NG=NGi.astype(np.int16), DX=DX, DZ=DZ, ITEM=ITEM, TOPK=TOPK,
                    STRATA=STRATA, CLIFFZ=CLIFFZ, TRUNK=TRUNK)
(QA/'06-6_설계.json').write_text(json.dumps(OUT, ensure_ascii=False, indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o)), encoding='utf8')
log('끝')
