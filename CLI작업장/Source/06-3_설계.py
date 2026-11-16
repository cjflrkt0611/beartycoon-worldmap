"""06-3 설계(읽기만 → Editing/06-3_설계.npz, QA/06-3_설계.json). 창 X3072–6144 Z0–4608(배열 [z, x-3072]), 출발 = 06-3_전판독(= 백업/06-3).
열마다: NG 새 지면 높이, (DX,DZ) 출처 열 오프셋(그 열의 블록 층을 윗면 맞춤으로 옮겨 씀), TOPK 윗면(0 출처 그대로, 1 낙석, 2 암벽, 10 마른 낙석: 조약돌·자갈·안산암·돌),
NWAT 새 물, NBIO(4칸 칸, 255 = 그대로) 땅↔바다가 바뀐 칸만 가까운 같은 종류 칸 바이옴.
항목: T2c 툰드라 북해안(서·동) · T6 산맥 동쪽 면 · T6 북동 계단 단 · T7 지형 막대 둔덕 · T9 아치 둘레(X5620·Z3545 곧은 절단)
더 찾기: 원뿔(4310,306) · 곧은 절벽 24↑ 4줄 · 동해안 Z2300–3300 같은 간격 물결 · 도장 24↑ · 같은 높이 띠(계단 단) 타일
실행: python -I Source/06-3_설계.py"""
import sys, json, time
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_lib import noise2
from b61 import straight_cliffs, stamp_edges, cone_metrics, coast_offset, coast_periodicity, flat_plates, _runs
ED = WS/'Editing'; QA = WS/'QA'
X0, Z0 = 3072, 0
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
A = np.load(ED/'06-3_전판독.npz'); NM = json.loads((ED/'06-3_전이름.json').read_text(encoding='utf8'))
L = np.load(ED/'06-3_잠금.npz'); F = np.load(ED/'06-3_고정잠금.npz')
g = A['g'].astype(np.int32); fl = A['fl'].astype(np.int32)
H, W = g.shape
water = (fl > g) & ~A['flv']; land = ~water & (g > -64)
OCEAN = F['OCEAN']; KEEP = F['KEEP']; NOBK = F['NOBK']; ROAD = F['ROAD']
ROAD3 = nd.binary_dilation(ROAD, iterations=3)
gname = np.array(NM['블록'])[A['gid']]
TRUNK = L['trunk']; LOGLOW = L['loglow'].astype(np.int32)
SEA = 62
# 항목 자리 공통 잠금(03-1 범위는 지시서가 이름으로 짚은 자리에서만 풂)
KP = F['ART6'] | F['STRUCT'] | ROAD3 | F['FEAT2'] | F['PLAT'] | F['OHK'] | NOBK | nd.binary_dilation(F['INLAND'], iterations=6)
dR = nd.distance_transform_edt(~ROAD)
RF = np.clip((dR-10)/6.0, 0, 1); RF = RF*RF*(3-2*RF)          # 길 10칸 안(길 둑)은 녹이기·계단띠·거울 풀기에서 손대지 않음
NG = g.astype(np.float64).copy()
DX = np.zeros((H, W), np.int16); DZ = np.zeros((H, W), np.int16)
ITEM = np.zeros((H, W), np.uint8); TOPK = np.zeros((H, W), np.uint8)
ITN = {1: 'T2c', 2: 'T6산맥', 3: 'T6북동', 4: 'T7', 5: 'T9', 6: '원뿔', 7: '곧은절벽', 8: '동해안', 9: '도장24', 10: '계단띠', 11: '거울창'}
OUT = dict(항목={})
XX, ZZ = np.meshgrid(np.arange(X0, X0+W), np.arange(Z0, Z0+H))
def ss(t): t = np.clip(t, 0, 1); return t*t*(3-2*t)
def S(x0, z0, x1, z1): return (slice(z0-Z0, z1-Z0), slice(x0-X0, x1-X0))
def N(x0, z0, x1, z1, scale, seed, sx=1.0, sz=1.0):
    return noise2(np.arange(x0, x1, dtype=float)/sx, np.arange(z0, z1, dtype=float)/sz, scale, seed).astype(np.float64)/0.51
def N1(a0, a1, scale, seed): return noise2(np.arange(a0, a1, dtype=float), [7777.0], scale, seed)[0].astype(np.float64)/0.51
def dist(m): return nd.distance_transform_edt(~m) if m.any() else np.full(m.shape, 1e9)
def run_mask(mask, rz, rx):
    f = _runs(mask, rz, rx); b = _runs(mask[::-1, ::-1], rz, rx)[::-1, ::-1]
    return np.where(mask, f+b-1, 0)
def edgefade(x0, z0, x1, z1, w):
    zz, xx = np.mgrid[z0:z1, x0:x1]
    return ss((xx-x0)/w)*ss((x1-1-xx)/w)*ss((zz-z0)/w)*ss((z1-1-zz)/w)
def setitem(sl, ch, it): ITEM[sl][ch & (ITEM[sl] == 0)] = it
def blobfade(x0, z0, x1, z1, seed, soft=0.4):
    """상자 안 굽은 타원 덩어리 가중치(네모 경계가 생기지 않게): 가운데 1, 노이즈로 흔든 타원 바깥으로 0."""
    zz, xx = np.mgrid[z0:z1, x0:x1]
    cx_, cz_ = (x0+x1-1)/2, (z0+z1-1)/2; hw, hh = (x1-x0)/2, (z1-z0)/2
    rr = np.sqrt(((xx-cx_)/hw)**2+((zz-cz_)/hh)**2)*(1+0.22*N(x0, z0, x1, z1, 70, seed)+0.08*N(x0, z0, x1, z1, 23, seed+1))
    return ss((1-rr)/soft)

# 주기성(행 잔차: 동서 줄마다 60칸 추세를 뺀 높이의 자기상관 봉우리)
def ac_peak(r, lo=30, hi=300):
    r = r-r.mean(); n_ = len(r)
    if r.std() < 1e-6: return 0.0
    ac = np.correlate(r, r, 'full')[n_-1:]/np.arange(n_, 0, -1); ac /= ac[0]
    fn = np.argmax(ac[1:] < 0)+1 if (ac[1:] < 0).any() else lo
    seg = ac[max(lo, fn):min(hi, n_//2)]; return round(float(seg.max()), 3) if len(seg) else 0.0
def rowper(h, wat, xa, xb, zs):
    out = []
    for z in zs:
        s = h[z-z0, xa-x0:xb-x0].astype(float)
        if wat[z-z0, xa-x0:xb-x0].mean() > 0.3: continue
        out.append(ac_peak(s-nd.gaussian_filter1d(s, 60)))
    return out

# ================================================================== T2c 툰드라 북해안: 같은 간격 물결 → 여러 크기 노이즈
x0, z0, x1, z1 = 3300, 0, 5000, 420
sl = S(x0, z0, x1, z1)
gg = g[sl].astype(np.float64); ww = water[sl]
gsea = np.where(ww, np.minimum(gg, SEA-1), gg)
# 서쪽(X3500–4460): 동서 추세(σ90, 서쪽 상자 안에서만) + 원래 잔차 40% + 여러 크기 노이즈
xs = np.arange(x0, x1); zr = np.arange(z0, z1)[:, None]
iw = 4470-x0
Tr = gsea.copy(); Tr[:, :iw] = nd.gaussian_filter1d(gsea[:, :iw], 90, axis=1, mode='reflect')
R = gsea-Tr
amp = np.minimum(np.sqrt(nd.gaussian_filter(R**2, 15))+0.5, 7.0)
def fbm(seed, octs=((96, 1.0), (52, 0.75), (29, 0.55), (16, 0.25), (9, 0.12))):
    v = 0
    for i, (s_, a_) in enumerate(octs):
        # 옥타브마다 좌표를 비틀어(굽은 노이즈) 같은 간격 무늬가 생기지 않게
        v = v+a_*N(x0, z0, x1, z1, s_, seed+11*i, sx=1.0+0.13*i, sz=1.0-0.07*i)
    return v/v.std()
# 해안선 z(열마다 가장 북쪽 땅)
cz = coast_offset(land[sl], 'N'); ok = ~np.isnan(cz); cz = np.interp(np.arange(len(cz)), np.nonzero(ok)[0], cz[ok])
cz = nd.gaussian_filter1d(cz, 20)
Zr = zr-cz[None, :]
wz = ss((Zr+45)/20)*ss((175-Zr)/45)                                  # 해안 바다쪽 45칸 ~ 땅쪽 130칸(끝 175)
wW = wz*(ss((xs-3500)/60)*ss((4460-xs)/25))[None, :]
# 동쪽(X4430–4830 Z140–345, 03-1 범위의 네모 설계 띠): 동서로 강하게(σ40) 남북은 약하게(σ8) 흐린 바탕 + 잔잔한 노이즈
wE = (ss((zr-140)/25)*ss((350-zr)/30))*(ss((xs-4420)/25)*ss((4910-xs)/45))[None, :]
w = np.maximum(wW, wE)
kp = KP[sl].copy()
# 산맥 북쪽 끝 능선(줄마다 X4600–4920 최고점 ±12, 능선 높이 −14 위)은 T2c에서도 그대로
gsm2 = nd.gaussian_filter(gsea, 2.0)
for i in range(250-z0, 420-z0):
    row = gsm2[i, 4600-x0:4920-x0]; k = int(np.argmax(row)); cx2 = 4600+k; ch2 = row[k]
    kp[i, max(0, cx2-12-x0):cx2+13-x0] = True
    kp[i, 4600-x0:4920-x0] |= gsm2[i, 4600-x0:4920-x0] >= ch2-14
CRL2 = kp & ~KP[sl]
w *= ss(dist(kp)/8.0); w[kp] = 0
baseE = nd.gaussian_filter(gsea, sigma=(8, 40), mode='reflect')
# 03-1 네모 경계 이음매(Z≈250 동서 직선·X≈4460 남북 직선 등): 이 상자 안 곧은 단 줄 둘레를 함께 녹임
gi_ = np.round(gsea).astype(np.int32); pad_ = np.pad(gi_, 1, mode='edge')
SEAM = np.zeros(gi_.shape, bool)
for (dz, dx, rz, rx) in ((1, 0, 0, 1), (-1, 0, 0, 1), (0, 1, 1, 0), (0, -1, 1, 0)):
    d_ = gi_-pad_[1+dz:1+dz+gi_.shape[0], 1+dx:1+dx+gi_.shape[1]]
    SEAM |= run_mask((d_ >= 1) & ~ww & ~kp, rz, rx) >= 40
SEAM &= (w > 0.2)
wS = ss(1-dist(SEAM)/18.0)*ss(dist(kp)/8.0); wS[kp] = 0
gsm_ = nd.gaussian_filter(gsea, 5.0)
best = None
for sd in (3101, 3211, 3307, 3413, 3517, 3623, 3719, 3821, 3923, 4027):
    nzW = fbm(sd); nzE = fbm(sd+50, ((40, 1.0), (22, 0.6), (12, 0.38), (7, 0.2)))
    hW = Tr+0.40*R+0.80*amp*nzW
    hE = baseE+3.2*nzE
    sE = wE/np.maximum(wW+wE, 1e-6)
    newh = (1-sE)*hW+sE*hE
    nsm = nd.gaussian_filter(newh, 5.0)
    newh = (1-wS)*newh+wS*(nsm+0.4*(newh-nsm))
    ww_ = np.maximum(w, wS)
    clipv = 14+12*sE                                      # 동쪽 네모 설계 띠는 물결 진폭(±20)만큼 허용
    cand = np.round(gg+np.clip(newh-gsea, -clipv, clipv)*ww_)
    # 바다 쪽 새 작은 땅 조각(본토와 안 이어짐) 없앰
    lab_, n_ = nd.label(cand >= SEA); szl = np.bincount(lab_.ravel()); szl[0] = 0
    main = np.isin(lab_, np.nonzero(szl >= 3000)[0]) | ((gg >= SEA) & ~ww)
    cand = np.where((cand >= SEA) & ~main, np.minimum(gsea, SEA-1), cand)
    hh = np.where(cand < SEA, SEA-1, cand)
    sc = max(rowper(hh, cand < SEA, 3550, 4450, range(160, 300, 20)))+max(rowper(hh, cand < SEA, 4450, 4800, range(200, 300, 20)))
    sc += max(0.0, coast_periodicity(coast_offset((cand >= SEA)[:, 3550-x0:4800-x0], 'N'), minlag=20, detrend=300)['봉우리'])
    if best is None or sc < best[0]: best = (sc, sd, cand)
_, T2SEED, new = best
# 바다와 이어지지 않는 새 웅덩이는 메움(Y62까지)
lowm = (new <= SEA-1)
lab, n = nd.label(lowm)
keep_ids = set(np.unique(lab[OCEAN[sl] & lowm]).tolist()) - {0}
pit = lowm & ~np.isin(lab, list(keep_ids))
new[pit & ~ww] = np.maximum(new[pit & ~ww], SEA)
la0 = int((~OCEAN[sl] & (np.abs(XX[sl]-4100) <= 600)).sum())
land_b = (gg >= SEA) | ~ww
land_a = (new >= SEA)
box_c = (XX[sl] >= 3500) & (XX[sl] < 4800)
A0 = int((land_b & box_c).sum()); A1 = int((land_a & box_c).sum())
ch = new != gg
NG[sl] = np.where(ch, new, NG[sl]); setitem(sl, ch, 1)
pb =rowper(gsea, ww, 3550, 4450, range(160, 300, 20)); pa = rowper(np.where(new < SEA, SEA-1, new), new < SEA, 3550, 4450, range(160, 300, 20))
pbE = rowper(gsea, ww, 4450, 4800, range(200, 300, 20)); paE = rowper(np.where(new < SEA, SEA-1, new), new < SEA, 4450, 4800, range(200, 300, 20))
cb = coast_periodicity(coast_offset(land_b[:, 3550-x0:4800-x0], 'N'), minlag=20, detrend=300)
ca = coast_periodicity(coast_offset(land_a[:, 3550-x0:4800-x0], 'N'), minlag=20, detrend=300)
OUT['항목']['T2c'] = dict(행주기성_서_전=pb, 행주기성_서_후=pa, 행주기성_동_전=pbE, 행주기성_동_후=paE, 해안선주기성_전=cb, 해안선주기성_후=ca,
                         육지면적_전=A0, 육지면적_후=A1, 육지면적_변화율=round((A1-A0)/A0, 4), 바뀐열=int(ch.sum()), 높이변화_최대=int(np.abs(new-gg).max()),
                         메운웅덩이열=int((pit & ~ww).sum()), 씨앗=T2SEED, 이음매칸=int(SEAM.sum()))
log('T2c', OUT['항목']['T2c'])

# ================================================================== 원뿔 (4310,306): 꼭대기 치우침 + 비대칭 능선
cx, cz_ = 4310, 306
R0 = 120
x0, z0, x1, z1 = cx-R0, max(0, cz_-R0), cx+R0, cz_+R0
sl = S(x0, z0, x1, z1)
before = cone_metrics(g, cx-X0, cz_-Z0, R=110)
gg = NG[sl].copy()
zz, xx = np.mgrid[z0:z1, x0:x1]
r = np.hypot(xx-cx, zz-cz_)
best = None
for k in range(10):
    rng = np.random.default_rng(6100+k)
    th = rng.uniform(0, 2*np.pi); off = rng.uniform(16, 26)
    # 반지름 방향 변위: 꼭대기를 th 쪽으로 off 만큼 옮김(가운데 크고 바깥 0)
    fall = ss(1-r/95)
    sx_ = xx-off*np.cos(th)*fall-7*N(x0, z0, x1, z1, 40, 6200+k)*fall
    sz_ = zz-off*np.sin(th)*fall-7*N(x0, z0, x1, z1, 40, 6300+k)*fall
    src = nd.map_coordinates(gg, [np.clip(sz_-z0, 0, z1-z0-1), np.clip(sx_-x0, 0, x1-x0-1)], order=1)
    # 비대칭 능선(한쪽으로 길게) + 한쪽 사면 깎기
    th2 = th+rng.choice([-1, 1])*rng.uniform(1.8, 2.6)
    u = (xx-cx)*np.cos(th2)+(zz-cz_)*np.sin(th2); v = -(xx-cx)*np.sin(th2)+(zz-cz_)*np.cos(th2)
    rid = 10*np.exp(-(v/14.0)**2)*ss(u/20)*ss(1-u/90)*(0.8+0.4*N(x0, z0, x1, z1, 24, 6400+k))
    cut = -8*ss((-u-10)/30)*ss(1-r/90)*(0.6+0.4*N(x0, z0, x1, z1, 30, 6500+k))
    newc = src+rid+cut+1.5*N(x0, z0, x1, z1, 12, 6600+k)*ss(1-r/90)
    al = ss((R0-8-r)/24)*ss(dist(KP[sl])/8.0); al[KP[sl]] = 0
    nn = np.round(gg+(newc-gg)*al)
    tmp = g.copy(); tmp[sl] = nn
    m = cone_metrics(tmp, cx-X0, cz_-Z0, R=110, base=before['바닥'])
    sc = m['방사대칭지수']-0.8*m['방향경사_변동계수']
    if best is None or sc < best[0]: best = (sc, k, nn, m)
_, kb, nn, after = best
ch = nn != gg
NG[sl] = nn; setitem(sl, ch, 6)
OUT['항목']['원뿔'] = dict(자리=[cx, cz_], 전=before, 후=after, 바뀐열=int(ch.sum()))
for d_ in (before, after): d_['꼭대기'] = [d_['꼭대기'][0]+X0, d_['꼭대기'][1]+Z0, d_['꼭대기'][2]]
log('원뿔', before['방사대칭지수'], before['방향경사_변동계수'], '→', after['방사대칭지수'], after['방향경사_변동계수'])

# ================================================================== T6 산맥 동쪽 면: 곧은 사면·절벽 → 굽은 암벽·돌출·홈·산록
x0, z0, x1, z1 = 4640, 290, 5160, 1240
sl = S(x0, z0, x1, z1)
gg = NG[sl].copy()
gsm = nd.gaussian_filter(gg, 2.0)
crest = np.zeros(z1-z0, int); crestH = np.zeros(z1-z0)
for i in range(z1-z0):
    row = gsm[i, :4920-x0]; k = int(np.argmax(row)); crest[i] = x0+k; crestH[i] = row[k]
crest = np.round(nd.median_filter(crest, 41)).astype(int)
crestH = nd.maximum_filter1d(crestH, 21)
zz, xx = np.mgrid[z0:z1, x0:x1]
dcr = xx-crest[:, None]
CRL = (np.abs(dcr) <= 12) | (gg >= crestH[:, None]-14)                 # 능선 잠금(경로 그대로)
gz, gx = np.gradient(gsm); slope = np.hypot(gz, gx)
face = (dcr > 10) & (slope >= 0.7) & ~CRL
wf = ss(1-dist(face)/14.0)*ss((dcr-12)/14.0)
lock6 = KP[sl] | CRL
wf *= ss(dist(lock6)/8.0); wf[lock6] = 0
wf *= edgefade(x0, z0, x1, z1, 20)
# 곧은 절벽 줄(24↑, 능선 양쪽)도 함께: 줄 둘레 18칸
c6b = straight_cliffs(np.round(gg), land[sl] & ~KP[sl], 4, 24, X0=x0, Z0=z0)
SC = np.zeros(gg.shape, bool)
gi = np.round(gg).astype(np.int32); pad = np.pad(gi, 1, mode='edge')
def nbf(a_pad, dz, dx, h, w_): return a_pad[1+dz:1+dz+h, 1+dx:1+dx+w_]
for (dz, dx, rz, rx) in ((1, 0, 0, 1), (-1, 0, 0, 1), (0, 1, 1, 0), (0, -1, 1, 0), (1, 1, 1, -1), (-1, -1, 1, -1), (1, -1, 1, 1), (-1, 1, 1, 1)):
    drop = (gi-nbf(pad, dz, dx, *gi.shape)) >= 4
    SC |= run_mask(drop & land[sl], rz, rx) >= 16
wsc = ss(1-dist(SC)/18.0)*ss(dist(lock6)/8.0); wsc[lock6] = 0
wt = np.maximum(wf, wsc)
vx = 12*N(x0, z0, x1, z1, 150, 6609)+13*N(x0, z0, x1, z1, 64, 6601)+4.5*N(x0, z0, x1, z1, 20, 6602)
vz = 8*N(x0, z0, x1, z1, 150, 6610)+13*N(x0, z0, x1, z1, 64, 6603)+4.5*N(x0, z0, x1, z1, 20, 6604)
szz = np.clip(np.round(zz-wt*vz).astype(int), z0, z1-1); sxx = np.clip(np.round(xx-wt*vx).astype(int), x0, x1-1)
srcok = ~KP[szz-Z0, sxx-X0] & land[szz-Z0, sxx-X0]
mW = ((szz != zz) | (sxx != xx)) & (wt > 0) & srcok
warped = np.where(mW, NG[szz-Z0, sxx-X0], gg)
# 돌출·홈: 사면 아래 방향(동서)으로 길쭉한 능 노이즈
rdg = 1-2*np.abs(N(x0, z0, x1, z1, 14, 6605, sx=2.8))
rdg = rdg-rdg.mean()
steep = np.clip(slope/2.0, 0, 1)
spur = 7*rdg*wf*steep+2.0*N(x0, z0, x1, z1, 9, 6606)*wf*steep
new = warped+spur
# 발치 산록: 가파른 면(경사 1.2↑) 바로 밖의 완만한 칸(동쪽)
st_ = nd.gaussian_filter(new, 1.5); gz2, gx2 = np.gradient(st_); s2 = np.hypot(gz2, gx2)
steep2 = (s2 >= 1.2) & (wt > 0.3)
dF = dist(steep2)
Wt = 6+4*N(x0, z0, x1, z1, 30, 6607)
tal = (dF > 0) & (dF < Wt) & (s2 < 0.9) & (wt > 0.1) & ~lock6
add = np.where(tal, np.round(np.clip((Wt-dF)*0.5+0.7*N(x0, z0, x1, z1, 8, 6608), 0, 4)), 0)
new = new+add
out6 = (rdg > 0.35) & (wf > 0.5) & (steep > 0.5)
new = np.round(np.clip(new, gg-40, gg+40))
ch = (new != gg)
NG[sl] = np.where(ch, new, NG[sl])
DX[sl] = np.where(ch & mW, sxx-xx, DX[sl]); DZ[sl] = np.where(ch & mW, szz-zz, DZ[sl])
TOPK[sl][ch & tal & (add > 0)] = 10; TOPK[sl][ch & out6 & (TOPK[sl] == 0)] = 2
setitem(sl, ch, 2)
c6a = straight_cliffs(np.round(NG[sl]), land[sl] & ~KP[sl], 4, 24, X0=x0, Z0=z0)
def planarity(h, m):
    """면 곧음: 동쪽 면 칸에서 경사 방향 표준편차(°)와 등고선 굽음(곡률 절댓값 평균). 곧은 평면 사면이면 작음."""
    h = nd.gaussian_filter(h, 1.5); gz_, gx_ = np.gradient(h); a = np.degrees(np.arctan2(gz_, gx_))[m]
    lap = np.abs(nd.laplace(h))[m]
    return dict(경사방향표준편차=round(float(np.std(a)), 1), 곡률평균=round(float(lap.mean()), 3))
OUT['항목']['T6산맥'] = dict(곧은절벽24_전=[dict(길이=a, 방향=b, 자리=c) for a, b, c in c6b], 곧은절벽24_후=[dict(길이=a, 방향=b, 자리=c) for a, b, c in c6a],
                           면곧음_전=planarity(gg, face), 면곧음_후=planarity(np.round(NG[sl]), face), 면칸=int(face.sum()), 바뀐열=int(ch.sum()),
                           산록열=int((ch & tal & (add > 0)).sum()), 돌출암벽열=int((ch & out6).sum()), 높이변화_최대=int(np.abs(new-gg).max()),
                           능선잠금열=int(CRL.sum()), 능선=[[int(crest[i]), int(z0+i), int(crestH[i])] for i in range(0, z1-z0, 50)])
log('T6산맥', len(c6b), '→', len(c6a), OUT['항목']['T6산맥']['면곧음_전'], '→', OUT['항목']['T6산맥']['면곧음_후'], '바뀐열', int(ch.sum()))

# ================================================================== 같은 높이 띠(계단 단) 풀기 — T6 북동 + 더 찾기 타일
def terrace_ratio(h, sel):
    h = h.astype(np.float64)
    mx = nd.maximum_filter(h, 5); mn = nd.minimum_filter(h, 5)
    sm = nd.gaussian_filter(h, 8); gz_, gx_ = np.gradient(sm); s_ = np.hypot(gz_, gx_)
    so = (s_ >= 0.25) & sel
    return float(((mx == mn) & so).sum()/max(so.sum(), 1)), so
def deterrace(nm, it, x0, z0, x1, z1, seed, lock, clip=4, ledge=False, smooth=False):
    sl = S(x0, z0, x1, z1)
    gg = NG[sl].copy()
    sel = land[sl] & ~lock[sl] & (gg >= SEA+1)
    tb, _ = terrace_ratio(gg, sel)
    gs_ = nd.gaussian_filter(gg, 4.0)
    if smooth:                                           # 매끈한 저지·사막: 큰 크기 노이즈만(둘레 결과 같은 결)
        tgt = gs_+1.0*N(x0, z0, x1, z1, 48, seed+1)+0.5*N(x0, z0, x1, z1, 24, seed)
    else:
        tgt = gs_+1.3*N(x0, z0, x1, z1, 16, seed)+2.2*N(x0, z0, x1, z1, 48, seed+1)+0.6*N(x0, z0, x1, z1, 7, seed+2)
    led = np.zeros(gg.shape, bool)
    if ledge:
        nL = N(x0, z0, x1, z1, 22, seed+3)
        led = nL > 1.15
        tgt = tgt+np.where(led, np.round(1+2*(nL-1.15)), 0)
    a = blobfade(x0, z0, x1, z1, seed+5)*ss(dist(lock[sl] | ~land[sl])/12.0)*RF[sl]
    a[~sel] = 0
    new = np.round(gg+np.clip(tgt-gg, -clip, clip)*a)
    new = np.where(new < SEA+1, gg, new)                 # 바닷가로 내려가지 않게
    ch = new != gg
    NG[sl] = new; setitem(sl, ch, it)
    if ledge: TOPK[sl][ch & led & (TOPK[sl] == 0)] = 2
    ta, _ = terrace_ratio(new, sel)
    return dict(상자=[x0, z0, x1, z1], 띠비율_전=round(tb, 4), 띠비율_후=round(ta, 4), 바뀐열=int(ch.sum()), 판9_전=int(flat_plates(gg, sel).sum()), 판9_후=int(flat_plates(new, sel).sum()),
                높이변화_최대=int(np.abs(new-gg).max()) if ch.any() else 0)
LOCK_NE = KP.copy()                      # 03-1 범위지만 T6 북동은 지시서가 짚은 자리
OUT['항목']['T6북동'] = deterrace('T6북동', 3, 4960, 910, 5440, 1260, 6701, LOCK_NE, clip=5, ledge=True)
log('T6북동', OUT['항목']['T6북동'])
# 더 찾기 타일(128칸, 띠 비율 0.3↑, 비탈 칸 2000↑) — 03-1·사막 지형물·고원 잠금 안은 뺌
SEL = land & ~KEEP
tiles = []
hsea = np.where(land, NG, np.minimum(NG, SEA))
_, soall = terrace_ratio(hsea, SEL)
mx_ = nd.maximum_filter(hsea, 5); mn_ = nd.minimum_filter(hsea, 5); tall = (mx_ == mn_) & soall
for tz in range(0, H, 128):
    for tx in range(0, W, 128):
        o = soall[tz:tz+128, tx:tx+128].sum()
        if o < 2000: continue
        rr = tall[tz:tz+128, tx:tx+128].sum()/o
        if rr >= 0.30: tiles.append((tx+X0, tz+Z0, round(float(rr), 3)))
OUT['항목']['계단띠'] = []
for k, (tx, tz, rr) in enumerate(tiles):
    xa, za = max(X0, tx-32), max(Z0, tz-32); xb, zb = min(X0+W, tx+160), min(Z0+H, tz+160)
    if (4960 <= tx < 5440) and (910 <= tz < 1260): continue
    d_ = deterrace('계단띠', 10, xa, za, xb, zb, 7000+k*7, KEEP, clip=3, smooth=True)
    d_['타일비율'] = rr; OUT['항목']['계단띠'].append(d_)
log('계단띠 타일', len(tiles), sum(d['바뀐열'] for d in OUT['항목']['계단띠']))

# ================================================================== T7 지형 막대 둔덕 → 낮은 둔덕·바위
T7 = json.loads((QA/'06-3_T7조사.json').read_text(encoding='utf8'))
OUT['항목']['T7'] = dict(구조물_그대로=[], 지형_녹임=[], 뺀것=[])
for d in T7:
    cxz = d['중심']
    if d['처마비율'] >= 0.5 or d['자연재질비율'] < 0.5:
        kind = '돌벽돌 구조물(성채 벽)' if 'stone_bricks' in d['블록'][0][0] and cxz[0] > 4300 else ('돌벽돌 다리' if 'stone_bricks' in d['블록'][0][0] else '얼음 조각(아래가 빈 얼음 기둥·쓰러진 얼음 탑)')
        OUT['항목']['T7']['구조물_그대로'].append(dict(중심=cxz, 길이=d['길이'], 폭=d['폭'], 판정=kind, 블록=d['블록'][:3], 처마비율=d['처마비율']))
        continue
    x0, z0, x1, z1 = d['상자']
    if z0 <= 452 or d['길이'] < 25:
        OUT['항목']['T7']['뺀것'].append(dict(중심=cxz, 사유='조사 상자 북쪽 끝(Z450)에 잘린 북쪽 바위 능선 발치 — 막대 아님' if z0 <= 452 else '25칸 미만')); continue
    m = 24
    xa, za, xb, zb = x0-m, z0-m, x1+m, z1+m
    sl = S(xa, za, xb, zb)
    gg = NG[sl].copy()
    base = nd.median_filter(gg, size=41)
    res = gg-base
    bump = (res >= 1.5)
    lab, n = nd.label(bump)
    ci = lab[cxz[1]-za, cxz[0]-xa] if 0 <= cxz[1]-za < gg.shape[0] and 0 <= cxz[0]-xa < gg.shape[1] else 0
    core = (lab == ci) if ci > 0 else (res >= 1.5) & (np.hypot(*np.mgrid[za:zb, xa:xb]-np.array([cxz[1], cxz[0]])[:, None, None]) < 30)
    sd7 = 7400+10*len(OUT['항목']['T7']['지형_녹임'])
    k = np.clip(0.33+0.15*N(xa, za, xb, zb, 18, sd7), 0.15, 0.55)
    # 둔덕을 낮추고(볼록 33% 안팎) 윤곽을 굽은 노이즈로 흐트림: 막대 축 방향 곧은 능을 없앰
    vx = 7*N(xa, za, xb, zb, 22, sd7+1); vz = 7*N(xa, za, xb, zb, 22, sd7+2)
    zz_, xx_ = np.mgrid[0:zb-za, 0:xb-xa]
    resw = nd.map_coordinates(np.clip(res, 0, None), [np.clip(zz_+vz, 0, zb-za-1), np.clip(xx_+vx, 0, xb-xa-1)], order=1)
    soft = base+nd.gaussian_filter(np.minimum(resw, np.clip(res, 0, None)+2)*k, 2.0)+0.7*N(xa, za, xb, zb, 9, sd7+3)
    corez = nd.binary_dilation(core, iterations=4)
    a = ss(1-dist(corez)/10.0)*edgefade(xa, za, xb, zb, 8)*ss(dist(KP[sl])/6.0); a[KP[sl] | ~land[sl]] = 0
    new = np.round(gg+np.minimum(soft-gg, 1.0)*a)          # 둘레는 거의 올리지 않음(녹이기)
    rocks = (N(xa, za, xb, zb, 7, sd7+4) > 1.35) & core & (a > 0.6)
    new = np.where(rocks, new+1+(N(xa, za, xb, zb, 5, sd7+5) > 0.8), new)
    ch = new != gg
    NG[sl] = new; setitem(sl, ch, 4); TOPK[sl][ch & rocks] = 2
    OUT['항목']['T7']['지형_녹임'].append(dict(중심=cxz, 길이=d['길이'], 폭=d['폭'], 블록=d['블록'][:3], 볼록최대_전=round(float(res[core].max()), 1) if core.any() else 0,
                                          볼록최대_후=round(float((new-base)[core].max()), 1) if core.any() else 0,
                                          볼록평균_전=round(float(res[core].mean()), 2) if core.any() else 0, 볼록평균_후=round(float((new-base)[core].mean()), 2) if core.any() else 0,
                                          잠금칸_둔덕안=int((core & KP[sl]).sum()), 바뀐열=int(ch.sum()), 바위열=int((ch & rocks).sum())))
log('T7', OUT['항목']['T7'])

# ================================================================== T9 아치 둘레: X5620 곧은 벽·Z3545 곧은 절단 → 굽은 비탈(부지·아치는 그대로)
x0, z0, x1, z1 = 5470, 3300, 5700, 3610
sl = S(x0, z0, x1, z1)
gg = NG[sl].copy()
zz, xx = np.mgrid[z0:z1, x0:x1]
OH = F['OHK'][sl]
lock9 = F['ART6'][sl] | ROAD3[sl] | F['STRUCT'][sl] | nd.binary_dilation(L['bone'][sl], iterations=6) | NOBK[sl]
gi = np.round(gg).astype(np.int32); pad = np.pad(gi, 1, mode='edge')
hb, wb = gi.shape
# 높은 쪽(아치 덱)에서 4칸↑ 떨어지는 낭떠러지 칸(동쪽·남쪽)
dropE = (gi-nbf(pad, 0, 1, hb, wb)) >= 4; dropS = (gi-nbf(pad, 1, 0, hb, wb)) >= 4
seam = (run_mask(dropE, 1, 0) >= 20) | (run_mask(dropS, 0, 1) >= 20)
seam &= ~lock9
c9b = straight_cliffs(gi, ~lock9, 4, 24, X0=x0, Z0=z0)
# ① 이음매 선 자체를 굽힘: 동쪽 낙차 이음매가 있는 줄마다 이음매 x 둘레 ±30칸을 노이즈 Dz만큼 동서로 옮김(처마·잠금 칸·출처는 제외)
okc = ~OH & ~lock9
xsz = np.full(hb, -1)
for i in range(hb):
    k = np.nonzero(seam[i] & dropE[i])[0]
    if len(k): xsz[i] = k.max()
rows = xsz >= 0
if rows.any():
    xsz = np.interp(np.arange(hb), np.nonzero(rows)[0], xsz[rows]).astype(int)
    rr = nd.binary_dilation(rows, iterations=12)
Dz_row = 10*N1(z0, z1, 64, 9111)+4*N1(z0, z1, 21, 9112)
dxs = np.abs((xx-x0)-xsz[:, None])
Dz = np.where(rr[:, None], Dz_row[:, None], 0)*ss(1-dxs/30.0)
srcx = np.clip(np.round((xx-x0)-Dz).astype(int), 0, wb-1)
ZI = np.arange(hb)[:, None]+0*srcx
okm = okc & okc[ZI, srcx] & (Dz != 0)
gsh = np.where(okm, gg[ZI, srcx], gg)
SHX = np.where(okm, srcx-(xx-x0), 0)
# ② 굽은 이음매(4칸↑ 낙차, 띠 안)에서 낮은 쪽에 비탈, 높은 쪽은 둥근 어깨
gi2 = np.round(gsh).astype(np.int32); pad2 = np.pad(gi2, 1, mode='edge')
band = (dxs <= 34) & rr[:, None]
seam2 = (((gi2-nbf(pad2, 0, 1, hb, wb)) >= 4) | ((gi2-nbf(pad2, 1, 0, hb, wb)) >= 4)) & band & okc
seam2 |= seam & ~band                                    # 남쪽 절단 등 띠 밖 이음매는 그대로 씀
dS, (iz, ix) = nd.distance_transform_edt(~seam2, return_indices=True)
deck = nd.uniform_filter(gsh[iz, ix], 9)
Wd = np.maximum(26+11*N(x0, z0, x1, z1, 44, 9101)+4*N(x0, z0, x1, z1, 13, 9102), 10)
u = np.clip(dS/Wd, 0, 1)
low = gsh < deck-2
lr = np.where(low & (dS <= 12) & (dS > 0), gsh, np.nan)
lowv = np.nanmedian(lr) if np.isfinite(lr).any() else float(np.median(gsh))
Sd = np.clip(0.45*(deck-lowv), 0, 12)
tgt = (deck-Sd)-(deck-Sd-gsh)*(u**1.6)-1.0*np.abs(N(x0, z0, x1, z1, 8, 9103))*u
a = ss(dist(lock9)/5.0)*edgefade(x0, z0, x1, z1, 10)*(u < 1)
a[lock9 | ~low | (dS == 0) | OH] = 0
hiS = (~low) & okc
dH, _ = nd.distance_transform_edt(~(seam2 | (low & (dS <= 1))), return_indices=True)
W2 = np.clip(15+13*N(x0, z0, x1, z1, 30, 9104)+3*N(x0, z0, x1, z1, 11, 9105), 3, 30)
v2 = np.clip(dH/W2, 0, 1)
hnew = gsh-Sd*(1-v2)**2
hmask = hiS & (v2 < 1) & (gsh >= deck-2)
new = np.round(np.maximum(gsh, gsh+(tgt-gsh)*a))
new = np.where(hmask, np.round(np.minimum(new, hnew)), new)
z3 = ((dS <= 3) | ((dH <= 3) & hiS)) & okc
new = np.where(z3, np.round(nd.gaussian_filter(new, 1.5)), new)
new = np.where(okc, new, gg)
ch = new != gg
# 재질: 비탈 칸은 가장 가까운 덱 칸 열, 옮기기만 한 칸은 같은 줄 출처 열(붉은 모래·테라코타 층이 따라감)
tal9 = ch & (a > 0)
NG[sl] = np.where(ch, new, NG[sl])
DX[sl] = np.where(tal9, ix-(xx-x0), np.where(ch, SHX, DX[sl])); DZ[sl] = np.where(tal9, iz-(zz-z0), np.where(ch, 0, DZ[sl]))
setitem(sl, ch, 5)
c9a = straight_cliffs(np.round(NG[sl]).astype(np.int32), ~lock9, 4, 24, X0=x0, Z0=z0)
OUT['항목']['T9'] = dict(판정='침식 아치(설정집 사막 아치 2 중 동쪽, 아래가 빈 처마 덩어리 X5408–5585 Z3318–3533 + 남쪽 다리 X5459–5605 Z3540–3579)와 외벽 꼭대기의 이음매. 아치·외벽 몸체는 그대로, 이음매 낮은 쪽에만 굽은 비탈',
                        자리_실측='지시서 Z3150–3330이 아니라 Z3330–3560(검토 그림 동남 px (1205–1310,170–290))', 곧은절벽24_전=[dict(길이=a, 방향=b, 자리=c) for a, b, c in c9b],
                        곧은절벽24_후=[dict(길이=a, 방향=b, 자리=c) for a, b, c in c9a], 이음매칸=int(seam.sum()), 이음매이동_최대=round(float(np.abs(Dz).max()), 1), 바뀐열=int(ch.sum()), 높이변화_최대=int(np.abs(new-gg).max()) if ch.any() else 0)
log('T9', len(c9b), '→', len(c9a), '바뀐열', int(ch.sum()))

# ================================================================== 곧은 절벽 24↑(더 찾기): 절벽선 휨 + 발치 산록
def cliff_fix(nm, cx, cz_, seed, desert=False, lock=None, it=7):
    lock = KEEP if lock is None else lock
    x0, z0, x1, z1 = max(X0, cx-70), max(Z0, cz_-70), min(X0+W, cx+70), min(Z0+H, cz_+70)
    sl = S(x0, z0, x1, z1)
    gg = NG[sl].copy(); gi = np.round(gg).astype(np.int32); lk = lock[sl]
    selc = land[sl] & ~lk
    b = straight_cliffs(gi, selc, 4, 24, X0=x0, Z0=z0)
    pad = np.pad(gi, 1, mode='edge'); hb, wb = gi.shape; SCm = np.zeros(gi.shape, bool)
    for (dz, dx, rz, rx) in ((1, 0, 0, 1), (-1, 0, 0, 1), (0, 1, 1, 0), (0, -1, 1, 0), (1, 1, 1, -1), (-1, -1, 1, -1), (1, -1, 1, 1), (-1, 1, 1, 1)):
        drop = (gi-nbf(pad, dz, dx, hb, wb)) >= 4
        SCm |= (run_mask(drop & selc, rz, rx) >= 14)
    al = ss(1-dist(SCm)/16.0)*ss(dist(lk)/6.0)*edgefade(x0, z0, x1, z1, 12); al[lk] = 0
    zz, xx = np.mgrid[z0:z1, x0:x1]
    vx = 9*N(x0, z0, x1, z1, 48, seed)+2.5*N(x0, z0, x1, z1, 14, seed+1); vz = 9*N(x0, z0, x1, z1, 48, seed+2)+2.5*N(x0, z0, x1, z1, 14, seed+3)
    sz_ = np.clip(np.round(zz-al*vz).astype(int), z0, z1-1); sx_ = np.clip(np.round(xx-al*vx).astype(int), x0, x1-1)
    m = ((sz_ != zz) | (sx_ != xx)) & (al > 0) & ~lock[sz_-Z0, sx_-X0] & land[sz_-Z0, sx_-X0]
    new = np.where(m, NG[sz_-Z0, sx_-X0], gg)
    gi2 = np.round(new).astype(np.int32); p2 = np.pad(gi2, 1, mode='edge')
    hi_nb = np.max(np.stack([nbf(p2, dz, dx, hb, wb) for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1))]), 0)
    lo_nb = np.min(np.stack([nbf(p2, dz, dx, hb, wb) for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1))]), 0)
    footc = ((hi_nb-gi2) >= 5) & (al > 0.3)
    dF = dist(footc); Wt = 4+3*N(x0, z0, x1, z1, 24, seed+4)
    tal = (dF < Wt) & (al > 0.2) & ~lk & land[sl] & ((gi2-lo_nb) < 4)
    add = np.where(tal, np.round(np.clip((Wt-dF)*0.55+0.6*N(x0, z0, x1, z1, 8, seed+5), 0, 4)), 0)
    new = new+add
    ch = np.round(new) != gg
    NG[sl] = np.where(ch, np.round(new), NG[sl])
    DX[sl] = np.where(ch & m, sx_-xx, DX[sl]); DZ[sl] = np.where(ch & m, sz_-zz, DZ[sl])
    if not desert: TOPK[sl][ch & (add > 0) & (TOPK[sl] == 0)] = 10
    setitem(sl, ch, it)
    a_ = straight_cliffs(np.round(NG[sl]).astype(np.int32), selc, 4, 24, X0=x0, Z0=z0)
    return dict(자리=[cx, cz_], 전=[dict(길이=a, 방향=b_, 자리=c) for a, b_, c in b], 후=[dict(길이=a, 방향=b_, 자리=c) for a, b_, c in a_], 바뀐열=int(ch.sum()))
OUT['항목']['곧은절벽'] = [cliff_fix('c1', 4094, 3614, 7101), cliff_fix('c2', 5381, 1908, 7111), cliff_fix('c3', 4568, 2133, 7121), cliff_fix('c4', 4367, 1805, 7131)]
# T6 산맥 상자에 남은 곧은 절벽(능선 잠금·구조물 밖)도 같은 방식으로(03-1 범위지만 지시서가 짚은 자리)
x0_, z0_, x1_, z1_ = 4640, 290, 5160, 1240
LK6 = KP.copy(); LK6[S(x0_, z0_, x1_, z1_)] |= CRL
rest = straight_cliffs(np.round(NG[S(x0_, z0_, x1_, z1_)]).astype(np.int32), land[S(x0_, z0_, x1_, z1_)] & ~LK6[S(x0_, z0_, x1_, z1_)], 4, 24, X0=x0_, Z0=z0_)
OUT['항목']['T6산맥']['남은줄_추가손질'] = []
for k_, (Ln, dr_, (cx_, cz2)) in enumerate(rest[:8]):
    OUT['항목']['T6산맥']['남은줄_추가손질'].append(cliff_fix('t6', cx_, cz2, 7201+10*k_, lock=LK6, it=2))
c6z = straight_cliffs(np.round(NG[S(x0_, z0_, x1_, z1_)]).astype(np.int32), land[S(x0_, z0_, x1_, z1_)] & ~KP[S(x0_, z0_, x1_, z1_)], 4, 24, X0=x0_, Z0=z0_)
OUT['항목']['T6산맥']['곧은절벽24_최종'] = [dict(길이=a, 방향=b, 자리=c) for a, b, c in c6z]
log('T6 남은 곧은 절벽', len(rest), '→', len(c6z))
log('곧은절벽', [(len(d['전']), len(d['후'])) for d in OUT['항목']['곧은절벽']])

# ================================================================== 동해안 Z2300–3300: 같은 간격 물결 → 여러 크기 노이즈 해안선(행마다 가장 동쪽 땅 x를 옮김)
def east_coast(nm, it, z0, z1, xa, xb, seeds):
    ext = 90; za, zb = z0-ext, z1+ext
    sl = S(xa, za, xb, zb)
    oc = OCEAN[sl]; gg = NG[sl].copy(); lk = KEEP[sl] & ~OCEAN[sl]
    rot = lambda a: a[:, ::-1].T                     # 행 = 동쪽에서 거리, 열 = z
    unrot = lambda b: b.T[:, ::-1]
    landr = rot(~oc)
    c = coast_offset(landr, 'N'); ok = ~np.isnan(c); c = np.interp(np.arange(len(c)), np.nonzero(ok)[0], c[ok])
    before = coast_periodicity(c[ext:-ext], minlag=20, detrend=300)
    Tn = nd.gaussian_filter1d(c, 110)
    zs_ = np.arange(za, zb); tx = ss((zs_-za)/80)*ss((zb-1-zs_)/80)
    best = None
    for sd in seeds:
        nz = 14*N1(za, zb, 150, sd)+6*N1(za, zb, 61, sd+1)+2.5*N1(za, zb, 23, sd+2)+1.0*N1(za, zb, 9, sd+3)
        D = (Tn+nz-c)*tx; D -= tx*(D.sum()/tx.sum())
        per = coast_periodicity((c+D)[ext:-ext], minlag=20, detrend=300)
        if best is None or per['봉우리'] < best[1]['봉우리']: best = (D, per, sd)
        if per['봉우리'] < 0.25: break
    D, per, sd = best
    nr = landr.shape[0]
    Zr = np.arange(nr)[:, None]
    dzc = Zr-c[None, :]
    lkr = rot(lk)
    lkw = 1-ss(1-dist(lkr)/40)
    def mapz(D):
        P = np.abs(D)[None, :]+12
        w = np.where(np.abs(dzc) <= P, 1.0, ss(1-(np.abs(dzc)-P)/np.where(dzc > 0, 110, 90)))*lkw
        Sh = D[None, :]*w
        q = np.clip((np.abs(dzc)-6)/30, 0, 1)
        Sh = (1-q)*Sh+q*nd.gaussian_filter1d(nd.gaussian_filter1d(Sh, 10, axis=1), 6, axis=1)
        zsrc = np.clip(np.round(Zr-Sh).astype(int), 0, nr-1)
        return zsrc
    ocr = rot(oc); ggr = rot(gg); wr = rot(water[sl])
    la0 = int((~ocr[:, ext:-ext]).sum())
    for _ in range(6):
        zsrc = mapz(D); CI = np.broadcast_to(np.arange(landr.shape[1])[None, :], zsrc.shape)
        la1 = int((~ocr[zsrc, CI])[:, ext:-ext].sum())
        if abs(la1-la0) <= 0.01*la0: break
        D = D+tx*(la1-la0)/tx[ext:-ext].sum()
    per = coast_periodicity((c+D)[ext:-ext], minlag=20, detrend=300)
    newr = ggr[zsrc, CI]; mr = zsrc != Zr
    new = unrot(newr); m = unrot(mr)
    # 원 좌표 출처 오프셋: 회전 행 r ↔ x = xb-1-r
    dxo = unrot(Zr-zsrc+0*CI)                           # x_src - x = (Z - zsrc)
    m &= ~lk
    NG[sl] = np.where(m, new, NG[sl]); DX[sl] = np.where(m, dxo, DX[sl])
    newwat = unrot(wr[zsrc, CI])
    setitem(sl, m, it)
    return dict(주기성_전=before, 주기성_후=per, 씨앗=sd, 육지면적_전=la0, 육지면적_후=la1, 육지면적_변화율=round((la1-la0)/max(la0, 1), 4), 바뀐열=int(m.sum()),
                해안이동_최대=round(float(np.abs(D).max()), 1)), (sl, m, newwat)
OUT['항목']['동해안'], EC = east_coast('동해안', 8, 2300, 3300, 5300, 6000, [8101, 8103, 8107, 8113, 8121, 8131, 8143, 8157])
log('동해안', OUT['항목']['동해안'])

# ================================================================== 도장 24↑(더 찾기, 길 둑 12칸 밖) — 06-1 녹이기
def stamp_mask(gg, sel, minlen):
    pad = np.pad(gg, 1, mode='edge'); M = np.zeros(gg.shape, bool)
    def nb(dz, dx): return pad[1+dz:1+dz+gg.shape[0], 1+dx:1+dx+gg.shape[1]]
    for (dz, dx, rz, rx) in ((1, 0, 0, 1), (-1, 0, 0, 1), (0, 1, 1, 0), (0, -1, 1, 0)):
        d = gg-nb(dz, dx); e = (d >= 1) & (d <= 3) & sel & (np.abs(gg-nb(-dz, -dx)) <= 1)
        M |= run_mask(e, rz, rx) >= minlen
    return M
def melt(x0, z0, x1, z1, minlen, seed, sig=3.0, zone=10):
    sl = S(x0, z0, x1, z1)
    gg = NG[sl].astype(np.int32)
    sel = land[sl] & ~KEEP[sl] & (gg >= SEA+1)
    E = stamp_mask(gg, sel, minlen)
    if not E.any(): return 0
    gs_ = nd.gaussian_filter(gg.astype(np.float64), sig)
    zz, xx = np.mgrid[z0:z1, x0:x1]
    vx = 4*N(x0, z0, x1, z1, 24, seed)+1.6*N(x0, z0, x1, z1, 9, seed+1); vz = 4*N(x0, z0, x1, z1, 24, seed+2)+1.6*N(x0, z0, x1, z1, 9, seed+3)
    gw = nd.map_coordinates(gs_, [np.clip(zz-z0+vz, 0, z1-z0-1), np.clip(xx-x0+vx, 0, x1-x0-1)], order=1)+0.6*N(x0, z0, x1, z1, 7, seed+4)
    a = ss(1-dist(E)/zone)*ss((dist(TRUNK[sl])-4)/3.0)*ss(dist(KEEP[sl])/6.0)*edgefade(x0, z0, x1, z1, 12)*RF[sl]
    a[KEEP[sl] | ~land[sl]] = 0
    new = np.round(gg+np.clip(gw-gg, -3, 3)*a)
    new = np.where(new < SEA+1, gg, new)
    ch = new != gg
    NG[sl] = new; setitem(sl, ch, 9)
    return int(ch.sum())
SELs = land & ~KEEP
hs = np.where(land, np.round(NG), np.minimum(np.round(NG), SEA)).astype(np.int32)
st_b = stamp_edges(hs, SELs, 1, 3, 24, X0=X0, Z0=Z0)
cnt = 0; spots = []
for (Ln, dr_, (x, z)) in st_b:
    if dR[z-Z0, x-X0] <= 12: continue
    if any(abs(x-a) < 40 and abs(z-b) < 40 for a, b in [s['자리'] for s in spots[-200:]]): continue
    bx0, bz0 = max(X0, x-60), max(Z0, z-60); bx1, bz1 = min(X0+W, x+60), min(Z0+H, z+60)
    n_ = melt(bx0, bz0, bx1, bz1, 20, 9800+len(spots)); cnt += n_
    spots.append(dict(자리=[x, z], 길이=Ln, 방향=dr_, 바뀐열=n_))
hs = np.where(land, np.round(NG), np.minimum(np.round(NG), SEA)).astype(np.int32)
st_a = stamp_edges(hs, SELs, 1, 3, 24, X0=X0, Z0=Z0)
OUT['항목']['도장24'] = dict(전=len(st_b), 후=len(st_a), 고친자리수=len(spots), 바뀐열=cnt, 길둑12칸안_뺀줄=sum(1 for (_, _, (x, z)) in st_b if dR[z-Z0, x-X0] <= 12))
log('도장24', OUT['항목']['도장24'])

# ================================================================== 거울 대칭 창(128칸, 좌우·상하 0.85↑) 풀기: 잠금 밖 칸에 비대칭 굽힘 + 여러 크기 노이즈
from b61 import mirror_score
def mirror_windows(h, sel):
    res = []
    for z in range(0, H-128, 64):
        for x in range(0, W-128, 64):
            s_ = sel[z:z+128, x:x+128]
            if s_.mean() < 0.6: continue
            hh = h[z:z+128, x:x+128]
            if hh.max()-hh.min() < 20: continue
            lr, ud = mirror_score(hh)
            if max(lr, ud) >= 0.85: res.append((x+X0, z+Z0, round(lr, 3), round(ud, 3)))
    return res
SELm = land & ~KEEP
hm = np.where(land, np.round(NG), np.minimum(np.round(NG), SEA))
mw_b = mirror_windows(hm, SELm)
OUT['항목']['거울창'] = dict(전=[list(v) for v in mw_b], 고친창=[])
for k, (wx, wz, lr, ud) in enumerate(mw_b):
    if KEEP[S(wx, wz, wx+128, wz+128)].mean() >= 0.25:
        OUT['항목']['거울창']['고친창'].append(dict(자리=[wx+64, wz+64], 전=[lr, ud], 뺌='잠금(사막 외벽·피라미드 등)이 창의 25% 이상 — 잠긴 지형물이 대칭을 만듦')); continue
    x0, z0, x1, z1 = wx-24, wz-24, min(X0+W, wx+152), min(Z0+H, wz+152)
    sl = S(x0, z0, x1, z1)
    for tr in range(4):
        gg = NG[sl].copy()
        amp = 2.0+1.2*tr
        sd = 11000+37*k+tr
        zz, xx = np.mgrid[z0:z1, x0:x1]
        vx = (5+3*tr)*N(x0, z0, x1, z1, 90, sd); vz = (5+3*tr)*N(x0, z0, x1, z1, 90, sd+1)
        src = nd.map_coordinates(gg, [np.clip(zz-z0+vz, 0, z1-z0-1), np.clip(xx-x0+vx, 0, x1-x0-1)], order=1)
        tgt = src+amp*(0.75*N(x0, z0, x1, z1, 64, sd+2)+0.25*N(x0, z0, x1, z1, 36, sd+3))
        # 한쪽으로 기우는 비대칭(창 안 무작위 방향 완만한 휨)
        th = (sd*0.618) % (2*np.pi)
        u_ = ((xx-wx-64)*np.cos(th)+(zz-wz-64)*np.sin(th))/64.0
        tgt = tgt+amp*0.8*np.clip(u_, -1, 1)**2*np.sign(u_)
        a = blobfade(x0, z0, x1, z1, sd+7, soft=0.5)*ss(dist(KEEP[sl] | ~land[sl])/14.0)*ss((dist(TRUNK[sl])-3)/3.0)*RF[sl]
        a[KEEP[sl] | ~land[sl]] = 0
        new = np.round(gg+np.clip(tgt-gg, -6, 6)*a)
        new = np.where(new < SEA+1, gg, new)
        hh = np.where(land[S(wx, wz, wx+128, wz+128)], new[24:152, 24:152], np.minimum(new[24:152, 24:152], SEA))
        lr2, ud2 = mirror_score(hh)
        if max(lr2, ud2) < 0.85 or tr == 3: break
    ch = new != gg
    NG[sl] = new; setitem(sl, ch, 11)
    OUT['항목']['거울창']['고친창'].append(dict(자리=[wx+64, wz+64], 전=[lr, ud], 후=[round(lr2, 3), round(ud2, 3)], 시도=tr+1, 바뀐열=int(ch.sum()),
                                           잠금비율=round(float(KEEP[S(wx, wz, wx+128, wz+128)].mean()), 2)))
hm = np.where(land, np.round(NG), np.minimum(np.round(NG), SEA))
OUT['항목']['거울창']['후'] = [list(v) for v in mirror_windows(hm, SELm)]
log('거울창', len(mw_b), '→', len(OUT['항목']['거울창']['후']))
# 거울 창 풀기 뒤 도장 24↑ 한 번 더 녹임(같은 방식)
hs = np.where(land, np.round(NG), np.minimum(np.round(NG), SEA)).astype(np.int32)
st_b2 = stamp_edges(hs, SELs, 1, 3, 24, X0=X0, Z0=Z0)
spots2 = []; cnt2 = 0
for (Ln, dr_, (x, z)) in st_b2:
    if dR[z-Z0, x-X0] <= 12: continue
    if any(abs(x-a_) < 40 and abs(z-b_) < 40 for a_, b_ in spots2[-200:]): continue
    bx0, bz0 = max(X0, x-60), max(Z0, z-60); bx1, bz1 = min(X0+W, x+60), min(Z0+H, z+60)
    cnt2 += melt(bx0, bz0, bx1, bz1, 20, 12800+len(spots2)); spots2.append((x, z))
hs = np.where(land, np.round(NG), np.minimum(np.round(NG), SEA)).astype(np.int32)
st_a2 = stamp_edges(hs, SELs, 1, 3, 24, X0=X0, Z0=Z0)
hm = np.where(land, np.round(NG), np.minimum(np.round(NG), SEA))
OUT['항목']['도장24']['둘째녹임'] = dict(전=len(st_b2), 후=len(st_a2), 고친자리수=len(spots2), 바뀐열=cnt2)
OUT['항목']['거울창']['후_둘째녹임뒤'] = [list(v) for v in mirror_windows(hm, SELm)]
log('도장24 둘째', len(st_b2), '→', len(st_a2), '거울', len(OUT['항목']['거울창']['후_둘째녹임뒤']))

# ================================================================== 마지막 확인: 남은 곧은 절벽 24↑(길 둑 10칸 안 제외)은 그 자리에서 절벽 휨 한 번 더
OUT['항목']['마지막곧은절벽'] = []
for rnd in range(2):
    hs = np.where(land, np.round(NG), np.minimum(np.round(NG), SEA)).astype(np.int32)
    lst = [c for c in straight_cliffs(hs, land & ~KEEP, 4, 24, X0=X0, Z0=Z0) if dR[c[2][1]-Z0, c[2][0]-X0] > 12]
    if not lst: break
    done_ = []
    for k_, (Ln, dr_, (cx_, cz2)) in enumerate(lst):
        if any(abs(cx_-a_) < 30 and abs(cz2-b_) < 30 for a_, b_ in done_): continue
        done_.append((cx_, cz2))
        OUT['항목']['마지막곧은절벽'].append(cliff_fix('끝', cx_, cz2, 13100+97*rnd+11*k_, desert=(cz2 > 2550 and cx_ > 3950)))
log('마지막 곧은 절벽', [(d['자리'], len(d['전']), len(d['후'])) for d in OUT['항목']['마지막곧은절벽']])

# ================================================================== 마무리
NGi = np.round(NG).astype(np.int32)
bury = (NGi >= LOGLOW) & (LOGLOW < 999) & (NGi != g)
OUT['통나무밑까지만_낮춘열'] = int(bury.sum())
NGi = np.where(bury, np.maximum(np.minimum(NGi, LOGLOW-1), np.minimum(g, LOGLOW-1)), NGi)
MOD = (NGi != g) | (DX != 0) | (DZ != 0)
MOD &= ~NOBK & ~F['ART6'] & ~F['STRUCT'] & ~ROAD3 & ~F['PLAT']
# 처마 덩어리: T9 외에는 바꾸지 않음
MOD &= ~(F['OHK'] & (ITEM != 5))
NGi = np.where(MOD, NGi, g)
DX = np.where(MOD, DX, 0).astype(np.int16); DZ = np.where(MOD, DZ, 0).astype(np.int16)
# 새 물: 낮아져 Y61 이하가 된 칸(바다와 이어짐) + 동해안·T2c 옮김
NWAT = water.copy()
esl, em, ew = EC
NWAT[esl] = np.where(em, ew, NWAT[esl])
_lab, _n = nd.label((MOD & (NGi <= SEA-1)) | OCEAN)
_con = np.isin(_lab, np.unique(_lab[OCEAN])) & (_lab > 0)
NWAT |= MOD & (NGi <= SEA-1) & _con
# 바다와 안 이어진 Y61 이하 새 웅덩이는 Y62까지 메움(물 만들지 않음)
_pit = MOD & (NGi <= SEA-1) & ~_con & ~water
NGi = np.where(_pit, SEA, NGi)
NWAT &= ~(MOD & (NGi >= SEA))
# 바이옴: 땅↔바다가 바뀐 4칸 칸만 가까운 같은 종류(안 바뀐) 칸 바이옴
NBIO = np.full((H//4, W//4), 255, np.uint8)
flip = MOD & (NWAT != water)
bio = A['bio']
landN = ~NWAT
for want_land in (True, False):
    src = (~MOD) & (landN if want_land else NWAT) & (g > -64)
    _, (iz, ix) = nd.distance_transform_edt(~src, return_indices=True)
    fl_ = flip & (landN if want_land else NWAT)
    cz4, cx4 = np.nonzero(fl_[::1, ::1])
    for z_, x_ in zip(cz4.tolist(), cx4.tolist()):
        NBIO[z_//4, x_//4] = bio[iz[z_, x_], ix[z_, x_]]
OUT['합계'] = dict(바뀐열=int(MOD.sum()), 항목별={ITN[k]: int((MOD & (ITEM == k)).sum()) for k in ITN}, 윗면=dict(낙석=int((MOD & (TOPK == 1)).sum()), 암벽=int((MOD & (TOPK == 2)).sum()), 마른낙석=int((MOD & (TOPK == 10)).sum())),
                 최고높이_바뀐열=int(NGi[MOD].max()) if MOD.any() else None, 땅바다바뀜열=int(flip.sum()), 바이옴지정칸=int((NBIO != 255).sum()),
                 높이변화_분포={int(k): int(v) for k, v in zip(*np.unique(np.clip(NGi-g, -20, 20)[MOD], return_counts=True))},
                 잠금03_1안_바뀐열=int((MOD & F['SNOW31']).sum()), 잠금03_1안_항목=sorted({ITN[int(k)] for k in np.unique(ITEM[MOD & F['SNOW31']]) if k}))
mz, mx = np.nonzero(MOD)
regs = sorted({f'r.{(x+X0)//512}.{(z+Z0)//512}' for x, z in zip(mx.tolist(), mz.tolist())})
OUT['쓸리전'] = regs
log('합계', OUT['합계'], regs)
np.savez_compressed(ED/'06-3_설계.npz', 창=np.array([X0, Z0, X0+W, Z0+H]), MOD=MOD, NG=NGi.astype(np.int16), DX=DX, DZ=DZ, ITEM=ITEM, TOPK=TOPK, NWAT=NWAT, NBIO=NBIO,
                    BIOCOPY=np.zeros((H, W), bool), TRUNK=TRUNK)
(QA/'06-3_설계.json').write_text(json.dumps(OUT, ensure_ascii=False, indent=1, default=str), encoding='utf8')
log('끝')
