"""06-2 설계: ① 포니 북동 새 모래사장(네 섬 중앙을 바라보는 만) ② 옛 서쪽 해변 걷기(녹색 절벽 발치·바위 해안·자갈 작은 만) ③ 아칼라 윤곽 비대칭(T8).
입력: Editing/06-2_전판독.npz (백업/06-2 판독). 출력: Editing/06-2_설계.npz, QA/06-2_설계.json, Preview/06-2_설계_*.png
배열(창 X 2560–4096, Z 4096–5632, [z,x]):
 MOD 바뀌는 열, NG 새 지면 Y, DX/DZ 출처 열 오프셋, TOPK 윗면 종류, NWAT 새 지면 위를 바다(수면 Y62)로 채움, NBIO 4칸 바이옴(255 = 그대로), BIOCOPY 출처 바이옴 기둥 복사, ITEM 1 포니 해변 2 옛 해변 3 아칼라
TOPK: 0 출처 그대로, 1 낙석, 2 암벽, 4 모래 해변, 5 자갈, 6 잔디, 7 바위 해안, 8 물속 모래, 9 녹색 절벽 발치
실행: python -I Source/06-2_설계.py"""
import sys, json, math
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_lib import noise2
ED = WS/'Editing'; QA = WS/'QA'; PV = WS/'Preview'
A = np.load(ED/'06-2_전판독.npz'); NM = json.loads((ED/'06-2_전이름.json').read_text(encoding='utf8'))
BN, BIOS = NM['블록'], NM['바이옴']
X0, Z0 = 2560, 4096
H, W = A['g'].shape
XS = np.arange(X0, X0+W, dtype=float); ZS = np.arange(Z0, Z0+H, dtype=float)
g = A['g'].astype(np.int32); fl = A['fl'].astype(np.int32); gid = A['gid']; cov = A['cov']; tid = A['tid']; bio = A['bio']
water = fl > g
land = (~water) & (g >= 62)
SEA = 62
OUT = {}
def ss(t): t = np.clip(t, 0, 1); return t*t*(3-2*t)
def N2(scale, seed): return noise2(XS, ZS, scale, seed)
def idx(*names): return [i for i, n in enumerate(BN) if n in names]

# ------------------------------------------------------------------ 섬 덩어리·중앙
lab, n = nd.label(land)
sz = nd.sum(land, lab, range(1, n+1))
ids = [int(i)+1 for i in np.argsort(-sz)[:4]]
ISL = {}
for i in ids:
    zz, xx = np.nonzero(lab == i); cx, cz = xx.mean()+X0, zz.mean()+Z0
    nm = ('포니' if cz > 4750 and cx < 3450 else '멜레멜레' if cz > 4750 else '버려진 섬' if cx < 3400 else '아칼라')
    ISL[nm] = dict(id=i, 중심=[round(cx, 1), round(cz, 1)], 면적=int(len(zz)))
CX = float(np.mean([v['중심'][0] for v in ISL.values()])); CZ = float(np.mean([v['중심'][1] for v in ISL.values()]))
OUT['섬'] = ISL; OUT['중앙'] = [round(CX, 1), round(CZ, 1)]
print('중앙', OUT['중앙'], {k: v['중심'] for k, v in ISL.items()})
PONI = lab == ISL['포니']['id']; AKA = lab == ISL['아칼라']['id']

# ------------------------------------------------------------------ 잠금
ART_N = [i for i, nm_ in enumerate(BN) if any(k in nm_ for k in ('planks', 'fence', 'stairs', 'brick', 'dirt_path', 'slab', 'door', 'lantern', 'torch'))]
art = np.isin(gid, ART_N) | np.isin(tid, ART_N) | np.isin(cov, ART_N)
pier = np.isin(gid, idx('spruce_planks')) | np.isin(tid, idx('spruce_planks', 'spruce_fence'))
TERRA = idx('terracotta', 'red_terracotta', 'orange_terracotta', 'brown_terracotta', 'white_terracotta', 'yellow_terracotta', 'light_gray_terracotta')
terra = np.isin(gid, TERRA)
LOCK_P = nd.binary_dilation(art, iterations=3) | nd.binary_dilation(pier, iterations=6) | nd.binary_dilation(terra & PONI, iterations=3)
trunk = np.array([n_.endswith('_log') for n_ in BN])[cov]
YX, YZ = np.meshgrid(XS, ZS)
RR = np.hypot(YX-CX, YZ-CZ); TH = np.degrees(np.arctan2(YZ-CZ, YX-CX))

MOD = np.zeros((H, W), bool); NG = g.copy(); DX = np.zeros((H, W), np.int16); DZ = np.zeros((H, W), np.int16)
TOPK = np.zeros((H, W), np.uint8); NWAT = np.zeros((H, W), bool); BIOCOPY = np.zeros((H, W), bool); ITEM = np.zeros((H, W), np.uint8)
NBIO = np.full((H//4, W//4), 255, np.uint8)
BI = {b: i for i, b in enumerate(BIOS)}

# ================================================================== ① 포니 북동 새 해변
TA0, TB0 = 124.0, 100.0          # 해변 각 범위(중앙 기준 극좌표, 도)
thg = np.arange(96.0, 130.01, 0.1)
rg = np.arange(150.0, 330.0, 0.25)
def first_hit(mask, th):
    t = np.radians(th)[:, None]
    xs = np.round(CX+rg[None, :]*np.cos(t)).astype(int)-X0; zs = np.round(CZ+rg[None, :]*np.sin(t)).astype(int)-Z0
    hit = mask[zs, xs]
    k = np.argmax(hit, 1); k[~hit.any(1)] = len(rg)-1
    return rg[k]
r_old = first_hit(PONI & ~pier, thg)
def rold(th): return np.interp(th, thg, r_old)
# 만 곡선: 해변 A(북서, 돌계단 길에서 떨어진 곳)–B(남동, 고원 절벽 발치) 사이 완만한 초승달.
#  현 AB 의 바깥 법선이 중앙과 약 27°, 초승달 깊이 SAG 가 작아 해변 모든 지점 법선이 중앙과 약 22–32° 안.
from PIL import Image as _Img, ImageDraw as _IDraw
from scipy.spatial import cKDTree
PA = np.array([3310.0, 4948.0]); PB = np.array([3387.0, 5033.0]); SAG = 8.0; PEAK = 0.45
F0 = np.array([3331.0, 4925.0])                      # 북서 옆면이 옛 해안과 만나는 곳(돌계단 발치 남동 9칸)
ab = PB-PA; L_ab = float(np.hypot(*ab)); tdir = ab/L_ab; nin = np.array([-tdir[1], tdir[0]])   # nin: 땅 쪽(남서)
if nin @ (np.array([CX, CZ])-PA) > 0: nin = -nin
ts = np.linspace(0, 1, 600)
bump = SAG*np.sin(np.pi*np.clip(ts/PEAK*0.5, 0, 0.5)+np.pi*np.clip((ts-PEAK)/(1-PEAK)*0.5, 0, 0.5))
cn = noise2(ts*L_ab*4, [0.0], 4*26.0, 6201)[0]*2.0+noise2(ts*L_ab*4, [0.0], 4*11.0, 6202)[0]*0.8
cn *= ss(ts/0.08)*ss((1-ts)/0.08)
curve = PA[None, :]+ts[:, None]*ab[None, :]+(bump+cn)[:, None]*nin[None, :]
# 북서 옆면: F0 → A, 땅 쪽으로 둥글게 굽힘
tf = np.linspace(0, 1, 120)
mid = PA-tdir*15.0                                  # 해변 접선과 이어지게(V자 꺾임 없음)
flank = ((1-tf)**2)[:, None]*F0+(2*(1-tf)*tf)[:, None]*mid+(tf**2)[:, None]*PA
sea = -nin
poly = np.vstack([flank, curve[1:], PB+sea*12+tdir*6, PB+sea*90, F0+sea*90, F0+sea*10-tdir*4])
_im = _Img.new('L', (W, H), 0); _IDraw.Draw(_im).polygon([(float(x-X0), float(z-Z0)) for x, z in poly], fill=1); inside = np.array(_im).astype(bool)
CUT = inside & PONI & ~LOCK_P
CUT = (nd.gaussian_filter(CUT.astype(float), 2.5) > 0.5) & PONI & ~LOCK_P
_l, _n = nd.label(PONI & ~CUT); _s = nd.sum(PONI & ~CUT, _l, range(1, _n+1))
CUT |= np.isin(_l, [i+1 for i, v in enumerate(_s) if v < 50]) & ~LOCK_P          # 깎고 남은 1–49칸 땅 조각은 함께 깎음
NL = land & ~CUT                                   # 새 땅(전체)
din = nd.distance_transform_edt(NL); dout = nd.distance_transform_edt(~NL)
D = np.where(NL, din-1.0, -dout)                    # 물가 0, 안쪽 +, 물 −
# 해변을 따라가는 위치 t(가장 가까운 곡선점)
tree = cKDTree(curve); near = (np.abs(YX-3345) < 140) & (np.abs(YZ-4985) < 140)
dq, iq = tree.query(np.c_[YX[near], YZ[near]])
TT = np.full((H, W), -1.0); TT[near] = ts[iq]; DQ = np.full((H, W), 999.0); DQ[near] = dq
pv = np.c_[YX[near], YZ[near]]-curve[iq]; side = pv @ nin
endp = (iq == 0) | (iq == len(ts)-1)
ONB = np.zeros((H, W), bool); ONB[near] = ~endp            # 해변 구간 옆(끝 바깥이 아님)
def tnoise(scale, seed): return np.interp(TT, ts, noise2(ts*L_ab*4, [0.0], 4*scale, seed)[0])
WB = np.clip(15+(18+5*tnoise(70, 6203))*np.sin(np.pi*np.clip(TT, 0, 1))**0.7, 15, 35)
SLP = 1/np.clip(8.0+1.5*tnoise(50, 6204)+0.6*N2(19, 6205), 6.0, 9.8)
WSH = np.clip(14+5*tnoise(60, 6206)+1.5*N2(23, 6207), 8, 20)
KB = np.clip(1.0+0.35*N2(26, 6208)+0.25*N2(11, 6209), 0.55, 1.6)
dlock = nd.distance_transform_edt(~LOCK_P)
allow = np.maximum(0, dlock-1.0)*2.0               # 잠금에서 멀수록 더 깎을 수 있음(2:1, 길 옆은 작은 바위 둔덕)
# 해변 단면: 물가 쪽이 조금 가파르고 뒤(둔덕 앞)는 평평(1−(1−D/WB)^q), 굽은 노이즈로 단 선이 같은 간격 평행선이 되지 않게
QB = np.clip(1.5+0.35*N2(37, 6212), 1.1, 1.9)
HB = WB*SLP
uD = np.clip(np.clip(D, 0, None)/WB, 0, 1)
gbeach = SEA+np.floor(HB*(1-(1-uD)**QB)+0.75*N2(17, 6213)+0.35*N2(7, 6214)+0.2)
gbeach = np.maximum(gbeach, SEA+(D >= 1.5))
gbank = SEA+np.floor(WB*SLP+0.15)+np.maximum(0, D-WB)*KB+1.2*N2(9, 6210)
gland = np.where(ONB, np.where(D < WB, gbeach, np.maximum(gbeach, gbank)), SEA+1+np.maximum(0, D)*np.maximum(KB, 0.9))
dep = np.where(-D <= WSH, 1+(-D)*(2.0/WSH), 3+(-D-WSH)*0.38)
gsea = SEA-np.round(dep)
gdes = np.where(D >= 0, gland, gsea).astype(np.int32)
dcut = nd.distance_transform_edt(~CUT)
P_area = (dcut < 60) & (np.abs(YX-3345) < 140) & (np.abs(YZ-4985) < 140)
# 땅: 깎기만(채우지 않음). 해변 끝 바깥과 깎인 곳에서 먼 곳은 원래 높이로 서서히
wl = np.where(CUT, 1.0, ss((52-dcut)/30)*np.where(ONB, 1.0, ss((22-dcut)/14)))
newg = g.copy()
lz = P_area & NL
cand = np.maximum(gdes, g-allow)
cand = np.round(g+(np.minimum(cand, g)-g)*wl).astype(np.int32)
newg[lz] = np.minimum(g[lz], cand[lz])
# 바다: 깎인 칸은 설계, 원래 물 칸은 설계보다 얕을 때만 깊게(채우지 않음). 만에서 멀어질수록 원래대로
ws = np.where(CUT, 1.0, ss((40-dcut)/26)*ss((WSH+30+D)/14))
sz_ = P_area & ~NL
seac = np.where(CUT, np.minimum(gdes, 61), np.minimum(g, np.round(g+(gdes-g)*ws))).astype(np.int32)
newg[sz_] = seac[sz_]
newg = np.where(LOCK_P, g, newg)
chP = (newg != g) & P_area
beachP = chP & NL & ONB & (D >= 0) & (D < WB) & (newg <= gbeach+1) & (TT > 0.0) & (TT < 1.0)
seaP = chP & ~NL
bankP = chP & NL & ~beachP
gyy, gxx = np.gradient(newg.astype(float)); slope = np.hypot(gxx, gyy)
TOPK[beachP] = 4
TOPK[seaP & (-D <= WSH+6)] = 8
TOPK[seaP & (-D > WSH+6)] = 5
foot = bankP & ((D < WB+3.5+1.5*N2(7, 6211)) | ~ONB) & (D < np.where(ONB, 99, 5))
TOPK[bankP & (slope >= 1.25)] = 2
TOPK[foot] = 1
MOD |= chP; NG[chP] = newg[chP]; NWAT[seaP] = True; ITEM[chP] = 1
OUT['포니해변'] = dict(A=PA.tolist(), B=PB.tolist(), 초승달깊이=SAG, 옆면시작=F0.tolist(), 깎은칸=int(CUT.sum()), 바뀐열=int(chP.sum()), 모래열=int(beachP.sum()), 물열=int(seaP.sum()),
                   뒤둑열=int(bankP.sum()), 최대깎기=float(np.max(np.where(chP, g-newg, 0))))
print('포니 해변', OUT['포니해변'])

# ================================================================== ② 옛 서쪽 해변
SAND = idx('sand', 'sandstone')
wb_box = (YX < 2968) & (YZ > 4918) & (YZ < 5142)
sandl = PONI & np.isin(gid, SAND) & wb_box
sl, sn = nd.label(sandl); ssz = nd.sum(sandl, sl, range(1, sn+1))
OB = np.isin(sl, [i+1 for i, v in enumerate(ssz) if v > 400])
lockW = art | nd.binary_dilation(terra & PONI & ~wb_box, iterations=2)     # 길 칸만 뺌(길 둘레 5칸은 아래에서 높이 그대로, 재질만)
OBe = OB & ~lockW
dw = nd.distance_transform_edt(land)              # 물까지 거리(땅 칸)
dcl = nd.distance_transform_edt(~(terra & PONI))   # 붉은 절벽까지
n32 = N2(32, 6301); n12 = N2(12, 6302); n7 = N2(7, 6303); n5 = N2(5, 6304); n60 = N2(60, 6305)
rockband = OBe & (dw <= 3.5+3.5*(N2(17, 6306)+1)*0.5+1.4*n7)
# 자갈 작은 만 3곳(해안을 따라 굽은 간격): 해안 칸 중 Z 위치로 고름 + 길 끝(Z≈5008) 착지 만
coves = [(4957, 9), (5009, 11), (5098, 8)]
covem = np.zeros((H, W), bool)
shore = OB & (dw <= 1.5)
for cz_, rad in coves:
    zz, xx = np.nonzero(shore & (np.abs(YZ-cz_) < 3))
    if not len(zz): continue
    k = np.argmin(xx); px, pz = xx[k]+X0, zz[k]+Z0
    rr = np.hypot(YX-px, (YZ-pz)*0.8)+2.0*n7
    covem |= OBe & (rr < rad+1.5*n12) & (dw <= 10)
gW = g.copy()
# 옛 모래 물결 줄무늬를 펴기: 가로 8칸 평균 높이 + 작은 노이즈(변화 −2..+2)
gsm = nd.gaussian_filter(np.where(OB, g, g).astype(float), 4.0)
dhs = np.clip(np.round(gsm-g+1.2*n32+0.6*n12+0.4*n60), -2, 2).astype(np.int32)
gW[OBe] = g[OBe]+dhs[OBe]
boul = rockband & (n5 > 0.35)
gW[boul] += 1
gW[rockband & (n5 > 0.72)] += 1
gW[covem] = np.minimum(g[covem]-1, g[covem]+dhs[covem]-1)
gW = np.where(OBe, np.maximum(gW, SEA+np.where(dw <= 1.5, 0, 1)), gW)
gW[OBe & (dw <= 1.5) & ~boul] = np.minimum(gW[OBe & (dw <= 1.5) & ~boul], SEA+1)
# 길 둘레 2–5칸: 높이 그대로(재질만)
dpath = nd.distance_transform_edt(~art)
keeph = dpath <= 5
gW = np.where(keeph, g, gW)
chW = OBe
TOPK[chW] = 6
TOPK[chW & (dcl <= 3.2+1.8*(n7+1)*0.5)] = 9
TOPK[rockband] = 7
TOPK[covem] = 5
MOD |= chW; NG[chW] = gW[chW]; ITEM[chW] = 2
OUT['옛서쪽해변'] = dict(모래열=int(OB.sum()), 바꾼열=int(chW.sum()), 길둘레제외=int((OB & lockW).sum()), 바위해안=int(rockband.sum()), 자갈만=int(covem.sum()), 녹색발치=int((TOPK == 9).sum()),
                     높이변화분포={int(k): int(v) for k, v in zip(*np.unique((gW-g)[chW], return_counts=True))})
print('옛 해변', OUT['옛서쪽해변'])

# ================================================================== ③ 아칼라 비대칭
lake = water & np.isin(fl, (69, 77, 85))
outflow = np.hypot(YX-3662, YZ-4418) < 32
wf = water & (fl > SEA) & ~lake
thin = AKA & (nd.maximum_filter(nd.distance_transform_edt(AKA), 21) <= 8) & (YZ < 4250) & (YX > 3630) & (YX < 3770)   # 북쪽 두 뿔(가는 모래톱)
LOCK_K = nd.binary_dilation(lake | wf, iterations=14) | outflow | nd.binary_dilation(thin, iterations=3) | nd.binary_dilation(art, iterations=4) | nd.binary_dilation(pier, iterations=8)
sdi = nd.distance_transform_edt(AKA); sdo = nd.distance_transform_edt(~AKA)
SD = np.where(AKA, sdi, -sdo)
# 매끄러운 벡터 휨(법선 방향 아님: 얇은 띠 중심선에서 뒤집히지 않게). 출처 = p − D
def blob(x, z, s): return np.exp(-((YX-x)**2+(YZ-z)**2)/(2*s*s))
UX = 11.0*N2(170, 6401)+7.5*N2(64, 6402)+2.6*N2(24, 6403)
UZ = 11.0*N2(170, 6411)+7.5*N2(64, 6412)+2.6*N2(24, 6413)
# 곶·만(좌우가 다르게): (중심 x, z, 크기, 옮기는 양, 옮기는 방향) — 내용물이 방향 쪽으로 옮겨감
BLOBS = ((3948, 4352, 70, 30, 1, 0.1),       # 동쪽 큰 곶(위쪽)
         (3925, 4515, 60, -20, 1, 0),         # 동해안 아래쪽은 안으로(위·아래가 다르게 = 기울어진 윤곽)
         (3466, 4292, 64, -14, -1, 0.45),     # 서쪽 위 얕은 만(비스듬히: 위아래 대칭 피함). 서쪽 띠 가운데 남북 길(잠금)에서 100칸 떨어짐
         (3872, 4196, 62, -20, 0.6, -0.8),    # 북동 둥근 머리 낮춤
         (3515, 4185, 45, 12, -0.5, -0.85),   # 북서 머리 키움
         (3800, 4300, 65, 26, 1, 0.15),       # 안쪽 만 동쪽 기슭이 물러남(만이 동쪽으로 치우침)
         (3892, 4612, 48, 14, 0.5, 0.85),     # 남동 곶
         (3790, 4660, 46, -12, 0, 1),         # 남쪽 해안 얕은 만
         )
BF = []
for ib, (bx, bz, s_, amp, ux, uz) in enumerate(BLOBS):
    ang = 0.7+2.3*ib                                   # 덩어리마다 다른 쪽으로 치우치게(가우스 혹의 거울 대칭 피함)
    sk = np.tanh(((YX-bx)*np.cos(ang)+(YZ-bz)*np.sin(ang))/s_)
    b = blob(bx, bz, s_)*(1+0.35*sk)*abs(amp); BF.append((b*ux, b*uz, 1 if amp > 0 else -1))
# 고정 작은 곶·만(부호 고정): 길게 곧은 남북 해안(서해안 Z4270–4400, 안쪽 만 동쪽 기슭)을 굽힘
for bx, bz, s_, amp, ux, uz in ((3482, 4366, 26, 14, -1, 0.2), (3500, 4290, 22, -9, -1, 0), (3838, 4272, 26, 11, 1, -0.2), (3850, 4335, 22, -8, 1, 0)):
    b = blob(bx, bz, s_)*amp; UX += b*ux; UZ += b*uz
UXn, UZn = UX.copy(), UZ.copy()
band = ss((SD+135)/75)*ss((76-SD)/46)
dlk = nd.distance_transform_edt(~LOCK_K)
wlock = ss((dlk-3)/45)
chan = (YX > 3630) & (YX < 3760) & (YZ < 4255)
wK = band*wlock*np.where(chan, 0.75, 1.0)*ss((390-np.hypot(YX-3718, YZ-4430))/60)
from PIL import Image as _I2, ImageDraw as _D2
_q = _I2.new('L', (W, H), 0); _D2.Draw(_q).polygon([(ISL[k]['중심'][0]-X0, ISL[k]['중심'][1]-Z0) for k in ('버려진 섬', '아칼라', '멜레멜레', '포니')], fill=1)
CENTRAL = np.array(_q).astype(bool) & (nd.distance_transform_edt(~land) > 60)      # 중앙 해역(네 섬 중심 사각형 안, 모든 섬에서 60칸 넘게)
wK *= ss((nd.distance_transform_edt(~CENTRAL)-4)/50)
wK = nd.gaussian_filter(wK, 6)
# 이웃 섬과 가장 가까운 곳(서쪽 버려진 섬, 남쪽 멜레멜레)은 거리를 바꾸지 않게 0으로
BUR = lab == ISL['버려진 섬']['id']; MEL = lab == ISL['멜레멜레']['id']
near_pts = []
for other in (BUR, MEL):
    do = nd.distance_transform_edt(~other)
    cz_k = AKA & nd.binary_dilation(~AKA)
    zz, xx = np.nonzero(cz_k); k = np.argmin(do[zz, xx]); near_pts.append((int(xx[k]+X0), int(zz[k]+Z0), float(do[zz[k], xx[k]])))
for (px, pz, _) in near_pts:
    wK *= 1-ss((95-np.hypot(YX-px, YZ-pz))/45)
OUT['아칼라_이웃최근접'] = near_pts
# 곶·만 방향(부호) 조합 1024가지 중 윤곽 거울 IoU 가 가장 낮은 것(면적 ±4% 안)을 고름. 2칸 성긴 격자로 빠르게 잼
import itertools
cr = (slice(4140-Z0, 4690-Z0), slice(3440-X0, 3970-X0))
wc = wK[cr][::2, ::2]; AKc = AKA[cr]; inlc = (water & (fl > SEA))[cr]
zc_, xc_ = np.mgrid[0:AKc.shape[0]:2, 0:AKc.shape[1]:2]
BFc = [(fx[cr][::2, ::2], fz[cr][::2, ::2]) for fx, fz, _ in BF]; UXc0 = UXn[cr][::2, ::2]; UZc0 = UZn[cr][::2, ::2]
inl2 = inlc[::2, ::2]; a0 = AKc[::2, ::2].sum()
def iou2(m):
    best_ = 0
    for ax in range(126, 144):
        xs = np.arange(m.shape[1]); xf = 2*ax-xs; ok = (xf >= 0) & (xf < m.shape[1])
        f = np.zeros_like(m); f[:, ok] = m[:, xf[ok]]
        best_ = max(best_, (m & f).sum()/(m | f).sum())
    return best_
res = []
for signs in itertools.product((1, -1), repeat=len(BF)):
    ux = UXc0+sum(sg*b[0] for sg, b in zip(signs, BFc)); uz = UZc0+sum(sg*b[1] for sg, b in zip(signs, BFc))
    sx = np.clip(np.round(xc_-wc*ux).astype(int), 0, AKc.shape[1]-1); sz3 = np.clip(np.round(zc_-wc*uz).astype(int), 0, AKc.shape[0]-1)
    m = AKc[sz3, sx]
    ar = m.sum()/a0
    if abs(ar-1) > 0.04: continue
    res.append((iou2(m | inl2), signs, ar))
res.sort()
def jac_of(signs):
    ux = UXn+sum(sg*b[0] for sg, b in zip(signs, BF)); uz = UZn+sum(sg*b[1] for sg, b in zip(signs, BF))
    Dx_, Dz_ = wK*ux, wK*uz
    j_ = (1-np.gradient(Dx_, axis=1))*(1-np.gradient(Dz_, axis=0))-np.gradient(Dx_, axis=0)*np.gradient(Dz_, axis=1)
    return float(j_[wK > 0.01].min())
cands = [(r[0], r[1], r[2], jac_of(r[1])) for r in res[:30]]
okc = [c_ for c_ in cands if c_[3] >= 0.25]
pick = min(okc, key=lambda c_: c_[0]) if okc else max(cands, key=lambda c_: c_[3])
SIGNS = pick[1]
OUT['아칼라_후보'] = [(round(c_[0], 4), round(c_[3], 3)) for c_ in cands[:12]]
OUT['아칼라_부호선택'] = dict(조합수=len(res), 선택IoU_성긴=round(res[0][0], 4), 처음부호IoU_성긴=round([r[0] for r in res if r[1] == tuple(b[2] for b in BF)][0], 4) if any(r[1] == tuple(b[2] for b in BF) for r in res) else None,
                       부호=list(SIGNS))
print('부호 선택', OUT['아칼라_부호선택'], '후보(IoU,야코비안)', OUT.get('아칼라_후보'))
UX = UXn+sum(sg*b[0] for sg, b in zip(SIGNS, BF)); UZ = UZn+sum(sg*b[1] for sg, b in zip(SIGNS, BF))
RX_, RZ_ = YX-3718.5, YZ-4432.0; RN_ = np.hypot(RX_, RZ_)+1e-6
def warp(c, sc=1.0):
    Dx = wK*(sc*UX+c*RX_/RN_); Dz = wK*(sc*UZ+c*RZ_/RN_)
    return Dx, Dz, np.hypot(Dx, Dz)
def jacmin(Dx, Dz, m):
    jac_ = (1-np.gradient(Dx, axis=1))*(1-np.gradient(Dz, axis=0))-np.gradient(Dx, axis=0)*np.gradient(Dz, axis=1)
    return float(jac_[m].min())
sc = 1.0
while jacmin(*warp(0, sc)[:2], wK > 0.01) < 0.25 and sc > 0.3: sc -= 0.05
best = None
for c in np.arange(-6, 6.01, 0.5):
    Dx, Dz, dl = warp(c, sc)
    sx = np.clip(np.round(YX-Dx).astype(int)-X0, 0, W-1); sz2 = np.clip(np.round(YZ-Dz).astype(int)-Z0, 0, H-1)
    newA = AKA[sz2, sx]
    ratio = newA.sum()/AKA.sum()
    if best is None or abs(ratio-1.0) < abs(best[1]-1.0): best = (c, ratio)
c0 = best[0]; Dx, Dz, dl = warp(c0, sc)
OUT['아칼라_휨배율'] = sc
_D1 = warp(0, 1.0)[:2]; _j = (1-np.gradient(_D1[0], axis=1))*(1-np.gradient(_D1[1], axis=0))-np.gradient(_D1[0], axis=0)*np.gradient(_D1[1], axis=1)
_jj = np.where(wK > 0.01, _j, 9); _k = np.unravel_index(np.argmin(_jj), _jj.shape); print('휨배율', sc, '배율1 최소 야코비안', round(float(_jj.min()), 3), '자리', int(_k[1]+X0), int(_k[0]+Z0))
SX = np.clip(np.round(YX-Dx).astype(int)-X0, 0, W-1); SZ = np.clip(np.round(YZ-Dz).astype(int)-Z0, 0, H-1)
dxk = (SX+X0-YX).astype(np.int16); dzk = (SZ+Z0-YZ).astype(np.int16)
# 접힘 검사(사상 p → p−D 의 야코비안)
jxx = 1-np.gradient(Dx, axis=1); jzz = 1-np.gradient(Dz, axis=0); jxz = -np.gradient(Dx, axis=0); jzx = -np.gradient(Dz, axis=1)
jac = jxx*jzz-jxz*jzx
chK = ((dxk != 0) | (dzk != 0)) & (wK > 0.01) & ~LOCK_K
newAK = AKA.copy(); newAK[chK] = AKA[SZ, SX][chK]
# 작은 떨어진 땅 조각(새로 생긴 섬 조각) 검사
lk, nk = nd.label(newAK | (land & ~AKA & (np.hypot(YX-3718, YZ-4430) < 330)))
OUT['아칼라'] = dict(면적오프셋=float(c0), 면적_전=int(AKA.sum()), 면적_후=int(newAK.sum()), 면적비=round(float(newAK.sum()/AKA.sum()), 4), 바뀐열=int(chK.sum()),
                  야코비안_최소=round(float(jac[chK].min()), 3) if chK.any() else None, 최대이동=round(float(np.abs(dl[chK]).max()), 1),
                  땅덩어리수=int(nk))
MOD |= chK; DX[chK] = dxk[chK]; DZ[chK] = dzk[chK]; NG[chK] = g[SZ, SX][chK]; BIOCOPY |= chK; ITEM[chK] = 3
from b62 import mirror_global, sym4, sym4_summary, control_field
cr = (slice(4140-Z0, 4690-Z0), slice(3440-X0, 3970-X0))
m0 = AKA[cr]; m1 = newAK[cr]
inl = (water & (fl > SEA))[cr]                                       # 호수·폭포 물(바다 아님)
f0 = m0 | inl; f1 = m1 | inl                                          # 호수를 채운 윤곽(윤곽·만만 비교)
OUT['아칼라_거울'] = dict(윤곽IoU_전=mirror_global(f0, 180, 360), 윤곽IoU_후=mirror_global(f1, 180, 360),
                       전역IoU_전=mirror_global(m0, 180, 360), 전역IoU_후=mirror_global(m1, 180, 360),
                       sym4_전=sym4_summary(sym4(m0)), sym4_후=sym4_summary(sym4(m1)), sym4_대조=sym4_summary(sym4(control_field(m0.shape, m0.mean()))))
from b61 import mirror_score
gk = np.where(chK, g[SZ, SX], g); wk_ = np.where(chK, water[SZ, SX], water); gk = np.where(wk_, np.minimum(gk, 62), gk)
mirw = []
for z in range(4140-Z0, 4690-Z0-128, 32):
    for x in range(3440-X0, 3970-X0-128, 32):
        s_ = newAK[z:z+128, x:x+128]
        if s_.mean() < 0.6: continue
        h_ = gk[z:z+128, x:x+128]
        if h_.max()-h_.min() < 20: continue
        lr, ud = mirror_score(h_)
        if max(lr, ud) >= 0.85: mirw.append(([x+64+X0, z+64+Z0], round(lr, 3), round(ud, 3)))
mirw0 = []
gk0 = np.where(water, np.minimum(g, 62), g)
for z in range(4140-Z0, 4690-Z0-128, 32):
    for x in range(3440-X0, 3970-X0-128, 32):
        if AKA[z:z+128, x:x+128].mean() < 0.6: continue
        h_ = gk0[z:z+128, x:x+128]
        if h_.max()-h_.min() < 20: continue
        lr, ud = mirror_score(h_)
        if max(lr, ud) >= 0.85: mirw0.append(([x+64+X0, z+64+Z0], round(lr, 3), round(ud, 3)))
OUT['아칼라_거울창128_32간격'] = dict(전=mirw0, 후=mirw)
print('거울창 전', mirw0)
print('아칼라', OUT['아칼라'], OUT['아칼라_거울'], '거울창', mirw)

# ------------------------------------------------------------------ 바이옴(4칸): 새 해변 beach, 옛 해변 sparse_jungle, 깎여 바다가 된 칸 = 가까운 바다 바이옴
def cellmode(mask, val):
    m4 = mask.reshape(H//4, 4, W//4, 4).sum((1, 3)) >= 8
    NBIO[m4] = val
nearwb = bio.copy()
seab = water & np.isin(bio, [BI[b] for b in ('ocean', 'warm_ocean') if b in BI])
_, (iz, ix) = nd.distance_transform_edt(~seab, return_indices=True)
seabio = bio[iz, ix]
cellmode(seaP, 255)
sb4 = seabio.reshape(H//4, 4, W//4, 4)[:, 1, :, 1]
m4 = seaP.reshape(H//4, 4, W//4, 4).sum((1, 3)) >= 8
NBIO[m4] = sb4[m4]
cellmode(beachP | (bankP & (D < WB+6)), BI['beach'])
cellmode(chW, BI['sparse_jungle'])
OUT['바이옴칸'] = {BIOS[b]: int((NBIO == b).sum()) for b in np.unique(NBIO) if b != 255}

np.savez_compressed(ED/'06-2_설계.npz', CENTRAL=CENTRAL, MOD=MOD, NG=NG.astype(np.int16), DX=DX, DZ=DZ, TOPK=TOPK, NWAT=NWAT, NBIO=NBIO, BIOCOPY=BIOCOPY, ITEM=ITEM,
                    TRUNK=trunk, D=D.astype(np.float32), WB=WB.astype(np.float32), beachP=beachP, CUT=CUT, AKA_NEW=newAK, OB=OB, curve=curve, TT=TT.astype(np.float32))
(QA/'06-2_설계.json').write_text(json.dumps(OUT, ensure_ascii=False, indent=1, default=float), encoding='utf8')
print('바뀌는 열', int(MOD.sum()), '리전', sorted({f'r.{(x+X0)//512}.{(z+Z0)//512}' for z, x in zip(*np.nonzero(MOD))}))
