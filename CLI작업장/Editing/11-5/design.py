r"""11-5 바람 고원 지형 설계(2D, 세계 안 씀) → Editing/11-5/design.npz, QA/11-5/설계.json, Preview/11-5/설계_위.png
 ① 가운데 고원 호수(수면 Y_W) + 섬(사원 자리 230×170 + 마당, 원래 높이) + 호숫가 비탈 + 둑길 자리 4(축 정렬, 물 위 1칸 둑)
 ② 호숫가 얕은 띠(남동 치남파 자리 깊이 1, 북서 뗏목 자리 깊이 2)
 ③ 계단밭 2(남쪽 고원·남동 고원 꼭대기의 완만한 비탈, 동굴② 위 잠금)
 ④ 하늘기둥 돌기둥 자리(북동 고원) — 3D는 적용 단계
 ⑤ 폭포 물길 2(호수 → 고원 가장자리) — 낙차·물기둥은 적용 단계(3D)
python -I -X utf8 -B design.py"""
import json, math, numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
WS = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'
A = np.load(WS + r'\Editing\11-5\wind.npz'); N = json.load(open(WS + r'\Editing\11-5\wind_names.json', encoding='utf8'))['블록']
M = np.load(WS + r'\Editing\11-5\measure.npz')
X0, Z0 = 4096, 1024
g = A['g'].astype(int); fl = A['fl'].astype(int); art = M['art']
H_, W_ = g.shape
Zg, Xg = np.mgrid[0:H_, 0:W_]; XW, ZW = Xg + X0, Zg + Z0
def noise(scale, seed):
    r = np.random.default_rng(seed).standard_normal((H_ // scale + 3, W_ // scale + 3))
    return nd.zoom(r, scale, order=3)[:H_, :W_]
nA, nB, nC = noise(24, 1101), noise(9, 1102), noise(48, 1103)
ST = {}
# ---------------------------------------------------------------- 몸체·잠금
body = nd.binary_opening(g >= 205, iterations=6)
lab, _ = nd.label(body)
C = lab == lab[1790 - Z0, 5045 - X0]
dr = nd.distance_transform_edt(C)
ARTD = nd.distance_transform_edt(~art)                      # 인공(다리·길·판자)에서 거리
bridge = art & np.isin(np.array(N)[A['gid']], ['minecraft:spruce_planks', 'minecraft:spruce_slab']) | art & np.isin(np.array(N)[A['tid']], ['minecraft:spruce_planks', 'minecraft:spruce_slab', 'minecraft:spruce_fence'])
BRD = nd.distance_transform_edt(~nd.binary_dilation(bridge, iterations=1))
CAVE = ((XW >= 4270) & (XW <= 4540) & (ZW >= 1850) & (ZW <= 2070)) | ((XW >= 5300) & (XW <= 5620) & (ZW >= 2100) & (ZW <= 2300))
CAVED = nd.distance_transform_edt(~CAVE)
# ---------------------------------------------------------------- ① 호수·섬
CX, CZ = 5045, 1790
u, v = (XW - CX).astype(float), (ZW - CZ).astype(float)
th = np.arctan2(v, u)
def supe(a, b, p): return (np.abs(u) / a) ** p + (np.abs(v) / b) ** p
WAV = 1 + 0.045 * np.sin(3 * th + 0.7) + 0.03 * np.sin(5 * th + 2.1) + 0.035 * nA
island = supe(150 * WAV, 116 * WAV, 4.0) <= 1.0                       # 섬: 둥근 네모(사원 230×170 + 마당 25)
TEMPLE = (np.abs(u) <= 115) & (np.abs(v) <= 85)
ST['사원자리_섬밖칸'] = int((TEMPLE & ~island).sum())
# 호수는 섬과 중심을 비껴(서남서로 45칸) 물 폭이 방향마다 크게 다르게 + 만 2–3개
LX, LZ = CX - 42, CZ + 18
ul, vl = (XW - LX).astype(float), (ZW - LZ).astype(float); thl = np.arctan2(vl, ul)
bays = 0.16 * np.exp(-((np.angle(np.exp(1j * (thl - 2.6)))) / 0.22) ** 2) + 0.12 * np.exp(-((np.angle(np.exp(1j * (thl - 0.9)))) / 0.18) ** 2) + 0.10 * np.exp(-((np.angle(np.exp(1j * (thl + 1.2)))) / 0.25) ** 2)
RL = (1 + 0.07 * np.sin(2 * thl + 1.3) + 0.05 * np.sin(3 * thl + 0.4) + 0.06 * nA + 0.025 * nB + bays)
lakeF = 1 - ((np.abs(ul) / (238 * RL)) ** 2.2 + (np.abs(vl) / (168 * RL)) ** 2.2)
rimF = (dr - 38 - 6 * nC) / 40.0
lake = (np.minimum(lakeF * 2.2, rimF) > 0) & C & ~island
lake = nd.binary_opening(lake, iterations=2) & ~island
lab2, n2 = nd.label(lake); sz = np.bincount(lab2.ravel()); sz[0] = 0; lake = lab2 == np.argmax(sz)
# 섬 둘레 물 폭 최소 12(가장자리 잠금 안에서만): 좁은 곳을 물가 쪽으로 넓힘
isl_d = nd.distance_transform_edt(~island)
lake |= (isl_d <= 12 + 3 * nB) & ~island & C & (dr > 30)
# 물 안에 갇힌 작은 땅 조각(섬 아님) → 물
land = ~lake & ~island
lab5, n5 = nd.label(land); s5 = np.bincount(lab5.ravel()); s5[0] = 0
small = np.isin(lab5, np.nonzero(s5 < 3000)[0]) & (lab5 > 0) & nd.binary_dilation(lake, iterations=3)
lake |= small & C
lake = nd.binary_closing(lake, iterations=2) & ~island & C
YW = 236                                                                # 수면
ring_w = nd.distance_transform_edt(~island)                            # 섬에서 거리
shore_d = nd.distance_transform_edt(lake)                              # 물 안: 물가에서 거리
# 고리 검사: 섬 둘레 각도별 물 폭(섬 끝 → 물 끝) 표준편차/평균 — 0.15 이상이어야 같은 폭 고리가 아님
wid = []
for a in np.linspace(-math.pi, math.pi, 72, endpoint=False):
    r0 = r1 = None
    for r in range(60, 330):
        x_, z_ = int(round(CX + r * math.cos(a))) - X0, int(round(CZ + r * math.sin(a))) - Z0
        if lake[z_, x_] and r0 is None: r0 = r
        if r0 is not None and not lake[z_, x_]: r1 = r; break
    if r0 is not None and r1 is not None: wid.append(r1 - r0)
wid = np.array(wid); ST['물폭_각도별_최소평균최대'] = [int(wid.min()), round(float(wid.mean()), 1), int(wid.max())]; ST['물폭_표준편차/평균(≥0.15)'] = round(float(wid.std() / wid.mean()), 2)
ST['물칸'] = int(lake.sum()); ST['물띠폭_최소'] = float(np.percentile(ring_w[lake & nd.binary_dilation(~lake & ~island, iterations=1)], 2))
# 깊이: 물가 1 → 가운데 4–5, 남동 치남파 띠 1, 북서 뗏목 띠 2
deep = np.clip(1 + shore_d / 5.0, 1, 5) + 0.6 * nB
deep = np.minimum(deep, 1 + ring_w / 6.0)                               # 섬 쪽도 얕게 시작
chin = lake & (th > 0.15) & (th < 1.35) & (shore_d <= 16)              # 남동(+x,+z) 호숫가
raft = lake & (th < -1.9) & (th > -2.9) & (shore_d <= 22)              # 북서 호숫가
deep = np.where(chin, 1, np.where(raft, np.minimum(deep, 2), deep))
NG = np.full(g.shape, -999, int); KIND = np.zeros(g.shape, np.uint8)
NG[lake] = (YW - np.round(deep[lake])).astype(int); KIND[lake] = 1
# 둑길 4(축 정렬): 섬 가장자리 → 물가, 폭 7(물 위 1칸 둑 = 수면+1 흙 둑, 건물(둑길 다리)은 나중에 설치 도구로)
CW = []
for (dx, dz) in ((0, 1), (0, -1), (1, 0), (-1, 0)):
    m = np.zeros(g.shape, bool)
    if dx == 0: m = (np.abs(u) <= 3) & (np.sign(v) == dz)
    else: m = (np.abs(v) <= 3) & (np.sign(u) == dx)
    m &= lake
    CW.append(m)
causeway = np.any(CW, 0)
NG[causeway] = YW + 1; KIND[causeway] = 5
# 호숫가 비탈: 물 밖 10칸 안에서 원래 땅을 수면+1로 부드럽게 내림(높으면 깎고, 낮으면 수면+1까지 둑)
outd = nd.distance_transform_edt(~lake)
bank = (outd > 0) & (outd <= 12) & C & ~island & ~causeway
w = np.clip(outd / 12.0, 0, 1); s_ = w * w * (3 - 2 * w)
tgt = (YW + 1) + (g - (YW + 1)) * s_
bank_t = np.where(g > YW + 1, np.round(tgt), np.maximum(g, YW + 1)).astype(int)
bank &= (bank_t != g)                                                   # 흙길도 함께 내림(윗면은 적용에서 흙길 그대로 → 길이 물가까지 이어짐)
NG[bank] = bank_t[bank]; KIND[bank] = 2
# 섬 둘레 비탈(섬 → 물): 섬 가장자리 8칸
isl_e = island & (nd.distance_transform_edt(island) <= 8)
d_in = nd.distance_transform_edt(island)
w2 = np.clip(d_in / 8.0, 0, 1); s2 = w2 * w2 * (3 - 2 * w2)
isl_t = np.round((YW + 1) + (g - (YW + 1)) * s2).astype(int)
m_isl = isl_e & (isl_t != g)
NG[m_isl] = isl_t[m_isl]; KIND[m_isl] = 6
ST['호숫가비탈칸'] = int((KIND == 2).sum()); ST['섬비탈칸'] = int((KIND == 6).sum()); ST['둑길칸'] = int(causeway.sum())
ST['둑칸(원래 수면 이하라 쌓음)'] = int((bank & (g <= YW)).sum())
ST['물 둘레 고체 확인(물가 바깥 이웃의 새 높이 ≥ 수면+1)'] = int(((nd.binary_dilation(lake) & ~lake & ~causeway) & (np.where(NG > -999, NG, g) < YW + 1)).sum())
# ---------------------------------------------------------------- ⑤ 폭포 물길 2
FALLS = []
for nm_, (ex, ez) in (('북', (5136, 1568)), ('남서', (4755, 1975))):          # fallfind.py: 수직 절벽(물이 허공으로 130칸 떨어지는 곳)
    # 호수에서 가장 가까운 물 칸 → 가장자리 점, 굽은 물길(폭 4)
    lz, lx = np.nonzero(lake)
    k = np.argmin((lx + X0 - ex) ** 2 + (lz + Z0 - ez) ** 2); sx, sz_ = lx[k] + X0, lz[k] + Z0
    L = int(math.hypot(ex - sx, ez - sz_)); pts = []
    for i in range(L + 1):
        t = i / max(L, 1)
        px = sx + (ex - sx) * t; pz = sz_ + (ez - sz_) * t
        nx, nz = -(ez - sz_) / L, (ex - sx) / L
        off = 5 * math.sin(t * math.pi * 2.3 + (1 if nm_ == '서' else 2)) * math.sin(t * math.pi)
        pts.append((px + nx * off, pz + nz * off))
    chm = np.zeros(g.shape, bool)
    for (px, pz) in pts:
        z0_, x0_ = int(round(pz)) - Z0, int(round(px)) - X0
        chm[max(0, z0_ - 2):z0_ + 3, max(0, x0_ - 2):x0_ + 3] = True
    chm &= ~lake & C
    NG[chm] = YW - 2; KIND[chm] = 4
    FALLS.append(dict(이름=nm_, 시작=[int(sx), int(sz_)], 가장자리=[ex, ez], 길이=L, 길점=[[round(a, 1), round(b, 1)] for a, b in pts[::4]]))
    # 물길 양옆 1칸: 수면+1 미만이면 둑
    sides = nd.binary_dilation(chm, iterations=1) & ~chm & ~lake
    lowside = sides & (np.where(NG > -999, NG, g) < YW + 1)
    NG[lowside] = YW + 1; KIND[lowside] = np.where(KIND[lowside] == 0, 7, KIND[lowside])
ST['폭포'] = FALLS
ST['물길칸'] = int((KIND == 4).sum())
# ---------------------------------------------------------------- ③ 계단밭 2
body2 = nd.binary_opening(g >= 175, iterations=5)
lab3, _ = nd.label(body2)
gs = nd.gaussian_filter(g.astype(float), 4); slope = np.hypot(*np.gradient(gs))
TER = []
for nm_, (px, pz) in (('남쪽 고원', (5050, 2220)), ('북서 고원', (4690, 1500))):          # 남동 고원은 동굴② 잠금으로 완만한 비탈이 없어 북서 고원으로
    c = lab3[pz - Z0, px - X0]
    print(nm_, '땅높이', int(g[pz - Z0, px - X0]), '몸체', int(c))
    if c == 0:
        TER.append(dict(이름=nm_, 결과='몸체 아님')); continue
    m = (lab3 == c)
    dm = nd.distance_transform_edt(m)
    ok = m & (dm > 18) & (slope > 0.12) & (slope < 0.6) & (CAVED > 40) & (ARTD > 6) & (BRD > 20)
    okz, okx = np.nonzero(ok)
    if not len(okz): TER.append(dict(이름=nm_, 결과='완만한 비탈 없음')); continue
    # 비탈 점 중 고원 가운데 쪽 무리: 가장 큰 덩어리
    l4, n4 = nd.label(nd.binary_closing(ok, iterations=3)); s4 = np.bincount(l4.ravel()); s4[0] = 0; big = l4 == np.argmax(s4)
    bz, bx = np.nonzero(big); cxx, czz = int(bx.mean()), int(bz.mean())
    blob = big & (((Xg - cxx) / 55.0) ** 2 + ((Zg - czz) / 42.0) ** 2 + 0.25 * noise(16, 1200 + len(TER)) <= 1)
    blob = nd.binary_opening(blob, iterations=2)
    if blob.sum() < 400: TER.append(dict(이름=nm_, 결과=f'자리 작음 {int(blob.sum())}')); continue
    STEP = 3
    sm = nd.gaussian_filter(g.astype(float), 6)
    q = np.floor((sm + 0.8 * noise(20, 1300 + len(TER))) / STEP) * STEP
    # 단 높이를 원래 땅에 가깝게: 원래 땅과 단 차가 3 넘으면 원래 쪽으로
    tq = np.clip(q, g - 3, g + 2)
    # 가장자리 8칸은 원래 땅으로 섞음(곧은 경계 없음)
    bd = nd.distance_transform_edt(blob); wb = np.clip(bd / 8.0, 0, 1)
    tt = np.round(g + (tq - g) * wb).astype(int)
    mm = blob & (tt != g) & (KIND == 0)
    NG[mm] = tt[mm]; KIND[mm] = 3
    # 밭 줄: 단 윗면 중 가장자리(단 끝)에서 1칸 뗀 곳
    TER.append(dict(이름=nm_, 가운데=[int(cxx + X0), int(czz + Z0)], 칸=int(blob.sum()), 바뀐칸=int(mm.sum()), 단수=int(len(np.unique(tt[blob])))))
ST['계단밭'] = TER
# ---------------------------------------------------------------- ④ 돌기둥 자리(북동 고원)
NEc = lab3[1486 - Z0, 5426 - X0]
mNE = lab3 == NEc; dNE = nd.distance_transform_edt(mNE)
cand = mNE & (dNE > 32) & (ARTD > 20) & (BRD > 30)
cz_, cx_ = np.nonzero(cand)
k = np.argmin((cx_ + X0 - 5460) ** 2 + (cz_ + Z0 - 1470) ** 2)
SP = dict(가운데=[int(cx_[k] + X0), int(cz_[k] + Z0)], 땅높이=int(g[cz_[k], cx_[k]]), 가장자리거리=float(dNE[cz_[k], cx_[k]]), 꼭대기=300)
ST['돌기둥'] = SP
# ---------------------------------------------------------------- 잠금 확인
mod = KIND > 0
ST['바뀌는열'] = int(mod.sum())
ST['동굴잠금_안_바뀌는열'] = int((mod & (CAVED < 25)).sum())
ST['다리_8칸안_바뀌는열'] = int((mod & (BRD < 8)).sum())
ST['고원몸체밖_바뀌는열'] = int((mod & ~C & (KIND != 3)).sum())
ST['리전'] = sorted({f'r.{(x) // 512}.{(z) // 512}' for z, x in zip(*[a[mod] for a in (ZW, XW)])} | {f'r.{SP["가운데"][0] // 512}.{SP["가운데"][1] // 512}'})
ST['최고높이(바뀐 열)'] = int(NG[mod].max())
np.savez_compressed(WS + r'\Editing\11-5\design.npz', NG=NG.astype(np.int16), KIND=KIND, YW=YW, island=island, lake=lake, temple=TEMPLE, CX=CX, CZ=CZ)
json.dump(ST, open(WS + r'\QA\11-5\설계.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
print(json.dumps({k: v for k, v in ST.items() if k != '폭포'}, ensure_ascii=False, default=str))
# ---------------------------------------------------------------- 그림(위에서, 전·후)
xa, xb, za, zb = 4650, 5600, 1380, 2330
def shade(h, wat):
    hs = nd.gaussian_filter(h.astype(float), 0.8); gz, gx = np.gradient(hs)
    L = np.clip(0.55 + (-gx * 0.6 - gz * 0.6) / np.sqrt(1 + gx * gx + gz * gz), 0, 1)
    t = np.clip((h - 150) / 110, 0, 1)
    rgb = np.stack([90 + 80 * t, 130 + 60 * t, 70 + 50 * t], -1) * (0.5 + 0.7 * L[..., None])
    rgb *= np.where(h.astype(int) % 2 == 0, 1.0, 0.93)[..., None]
    rgb[wat] = (60, 100, 200)
    return np.clip(rgb, 0, 255).astype(np.uint8)
sl = (slice(za - Z0, zb - Z0), slice(xa - X0, xb - X0))
h0 = g[sl]; h1 = np.where(NG[sl] > -999, NG[sl], g[sl])
w0 = (fl > g)[sl]; w1 = w0 | lake[sl] | (KIND[sl] == 4)
a_ = shade(h0, w0); b_ = shade(h1, w1)
b_[TEMPLE[sl] & (np.abs(u[sl]) >= 113) | TEMPLE[sl] & (np.abs(v[sl]) >= 83)] = (150, 20, 20)
b_[KIND[sl] == 5] = (230, 220, 190); b_[KIND[sl] == 3] = (b_[KIND[sl] == 3] * 0.6 + np.array([200, 170, 60]) * 0.4).astype(np.uint8)
spx, spz = SP['가운데']; yy, xx = np.ogrid[za - Z0:zb - Z0, xa - X0:xb - X0]
b_[((xx + X0 - spx) ** 2 + (yy + Z0 - spz) ** 2) <= 20 ** 2] = (70, 100, 80)
can = Image.new('RGB', (a_.shape[1] * 2 + 20, a_.shape[0] + 40), 'white')
can.paste(Image.fromarray(a_), (0, 40)); can.paste(Image.fromarray(b_), (a_.shape[1] + 20, 40))
d = ImageDraw.Draw(can)
try: F = ImageFont.truetype('malgun.ttf', 18)
except Exception: F = None
d.text((6, 8), f'전(작업장 월드 지금)  X{xa}–{xb} Z{za}–{zb}, 1칸=1px', fill='black', font=F)
d.text((a_.shape[1] + 26, 8), f'후(설계): 호수 수면 Y{YW}·섬·둑길 4·물길 2·계단밭·돌기둥 자리, 빨간 테 = 사원 230×170', fill='black', font=F)
can.save(WS + r'\Preview\11-5\설계_위.png'); print('그림')
