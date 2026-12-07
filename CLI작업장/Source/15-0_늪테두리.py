"""15-0 1번(12/07 사용자 "늪지대 지형이 원형의 틀이 눈에 띄게 보여 → 다듬고 하나의 지형처럼"):
늪 물(수면 Y66) 전체가 지름 약 1,100칸 원호로 둘러싸이고, 남서쪽에 그 원을 따라 도는 가는 물길이 있다.
- 늪 덩어리 바깥 경계에서 안쪽 90칸·바깥쪽 45칸 띠 안의 물가 경계를 잡음으로 밀고 당긴다(물 ↔ 땅, 진폭 최대 18칸, 굵은 잡음 + 잔 잡음).
- 땅 → 물: 땅 높이 Y69 이하에만, 바닥 진흙 Y64(가장자리 Y65), 물 Y65–66. 땅 위 풀은 걷는다. 나무가 선 열은 건너뛴다.
- 물 → 땅: 진흙/흙으로 Y66까지 메우고 Y67 잔디(잡음 따라 진흙 섞음, 풀 30%).
- 지킬 것: 설치 건물 상자 +12칸, 사람이 놓은 블록(석재 벽돌·판자·계단 등) +4칸, 바다(수면 Y62) +6칸.
- 다 쓴 뒤 물 샘 검사: 물(Y66) 옆 칸이 빈칸인데 그 아래 땅이 Y66보다 낮으면 진흙으로 막는다.
실행: python -I CLI작업장/Source/15-0_늪테두리.py [plan|write]  (먼저 15-0_위지도.py 늪 1100 3900 2400 5300 2)"""
import sys, json, gzip, subprocess, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'
if MODE == 'write' and 'javaw.exe' in subprocess.run(['tasklist'], capture_output=True, text=True, errors='replace').stdout.lower(): sys.exit('게임이 켜져 있음')
st = collections.Counter()
D = np.load(WS/'Editing/15-0/늪_지도.npz'); H, HW, W, T = D['H'].astype(int), D['HW'].astype(int), D['W'], D['T']; x0, z0 = [int(v) for v in D['origin']]
keys = [str(k) for k in D['keys']]; nm = np.array([k.split('[')[0].split(':')[-1] for k in keys])
SZ, SX = H.shape
SW = W & (HW == 66)
OCEAN = W & (HW <= 63)
# 원형 틀: 늪 남쪽 물 경계·남서 물길이 맞는 원(중심 1802,4429 반지름 433, Editing/15-0/늪_원.npy)
cx, cz, rr0 = np.load(WS/'Editing/15-0/늪_원.npy')
Zg, Xg = np.mgrid[0:SZ, 0:SX]
dc = np.hypot(Xg + x0 - cx, Zg + z0 - cz) - rr0
A = 30 * np.clip(1 - np.abs(dc - 10) / 80, 0, 1)
CH = W & (HW <= 63) & ~nd.binary_dilation(nd.binary_erosion(W & (HW <= 63), iterations=20), iterations=22) & (np.abs(dc) < 60)
# 지킬 곳
NATN = {'grass_block', 'mud', 'dirt', 'coarse_dirt', 'podzol', 'stone', 'andesite', 'diorite', 'granite', 'gravel', 'clay', 'sand', 'moss_block', 'rooted_dirt', 'packed_mud', 'muddy_mangrove_roots', 'tuff', 'water'}
art = ~np.isin(nm[T], list(NATN)) & ~W
PROT = nd.binary_dilation(art, iterations=6)
_, root = io.parse(gzip.decompress((L.AW/'data/bt_place/command_storage.dat').read_bytes()))
for e in root['data'][1]['contents'][1]['s'][1]['log'][1][1]:
    if 'box' not in e: continue
    b = {k: io.gint(e['box'][1], k) for k in ('x1', 'z1', 'x2', 'z2')}
    a1, a2, c1, c2 = b['x1']-12-x0, b['x2']+12-x0, b['z1']-12-z0, b['z2']+12-z0
    if a2 < 0 or c2 < 0 or a1 >= SX or c1 >= SZ: continue
    if b['x2'] - b['x1'] > 120 and b['z2'] - b['z1'] > 120: st['큰상자_인공블록만'] += 1; continue  # 레아 루카리아처럼 큰 상자는 인공 블록 둘레(+6)와 열 검사로 지킴
    PROT[max(c1, 0):c2+1, max(a1, 0):a2+1] = True
PROT |= nd.binary_dilation(OCEAN & ~CH, iterations=6)
# 새 물가
rng = np.random.default_rng(1501)
def nz(sig, seed):
    a = nd.gaussian_filter(np.random.default_rng(seed).standard_normal((SZ, SX)), sig); return a / (a.std() + 1e-9)
NZ = nz(20, 11) + 0.3 * nz(5, 12)
sd = nd.distance_transform_edt(SW) - nd.distance_transform_edt(~SW)
NEW = sd + A * NZ > 0
band = A > 0.5
NEW = np.where(band, NEW, SW)
NEW = nd.binary_opening(NEW, iterations=1) | (SW & ~band)
NEW = nd.binary_closing(NEW, iterations=1)
# 원호 물길(수면 Y62)을 굽이치게: 각도별 중심선 c(θ) + 잡음 오프셋 M(θ), 폭 h(θ)
th = np.degrees(np.arctan2(Zg + z0 - cz, Xg + x0 - cx))
bins = np.arange(100, 180.01, 0.25); tb = np.clip(((th - 100) / 0.25).astype(int), 0, len(bins) - 1)
cmed = np.full(len(bins), np.nan)
for i in range(len(bins)):
    m = CH & (tb == i)
    if m.sum() > 3: cmed[i] = np.median(dc[m])
ok = ~np.isnan(cmed); cmed = np.interp(np.arange(len(bins)), np.nonzero(ok)[0], cmed[ok]); cmed = nd.gaussian_filter1d(cmed, 8)
r1 = nd.gaussian_filter1d(np.random.default_rng(21).standard_normal(len(bins)), 22); r1 /= r1.std()
r2 = nd.gaussian_filter1d(np.random.default_rng(22).standard_normal(len(bins)), 10); r2 /= r2.std()
taper = np.clip((bins - 103) / 4, 0, 1) * np.clip((175 - bins) / 8, 0, 1)
Mo = (24 * r1 + 12 * np.sin(np.arange(len(bins)) * 2 * np.pi / 55)) * taper; Hw = np.clip(4.5 + 1.5 * r2, 2.5, 7)
thok = (th >= 101) & (th <= 178)
E = np.where(thok, np.abs(dc - cmed[tb] - Mo[tb]) - Hw[tb], 99)   # <0 = 새 물길 안, 그 밖은 물길에서 떨어진 거리
E = np.where(np.abs(dc) < 110, E, 99)
landH = np.where(~W, H, 0).astype(float); wl = (~W).astype(float)
Hs = np.clip(np.round(nd.gaussian_filter(landH, 6) / np.maximum(nd.gaussian_filter(wl, 6), 1e-3)), 63, 67).astype(int)
NC = (E < 0) & ~PROT & (nd.distance_transform_edt(~SW) >= 0)  # 물길
ZONE = (E < 14) | CH
ACT = np.zeros((SZ, SX), np.int8); HT = np.zeros((SZ, SX), np.int16)
# 3 = 물길 물(수면 62, 바닥 HT)
m = ZONE & (E < 0) & ~PROT
ACT[m] = 3; HT[m] = 62 - np.clip(1 + np.floor(-E[m]), 1, 3).astype(int)
# 2 = 땅(높이 HT): 둑 비탈(62+E), 옛 물길·늪 물은 둘레 높이까지, 높은 땅은 깎음
tgt = 62 + np.ceil(np.maximum(E, 0.5)).astype(int)
cap = np.where(W, Hs, H)
want = np.minimum(tgt, cap)
mL = ZONE & (E >= 0) & ~PROT & ~W & (H > want) & (H <= 74)   # 물길 둑 비탈: 높은 땅 깎기
ACT[mL] = 2; HT[mL] = want[mL]
# 옛 원호 띠(옛 물길 중심선 ±25칸)의 낮은 홈을 바깥 땅 높이로 메움(정규화 흐림), 새 물길 쪽은 비탈 62+E 아래로
band2 = thok & (np.abs(dc - cmed[tb]) < 25) & (np.abs(dc) < 110)
src = (~W & ~band2 & ~art).astype(float)
Hf = nd.gaussian_filter(np.where(src > 0, H, 0).astype(float), 9) / np.maximum(nd.gaussian_filter(src, 9), 1e-3)
want2 = np.clip(np.minimum(np.round(Hf), 62 + np.ceil(np.maximum(E, 0.5))), 63, 68).astype(int)
cur = np.where(W, 0, H)
mR = band2 & (E >= 0) & ~PROT & (want2 > cur) & (ACT == 0) & (CH | ~W | (SW & (E < 7)))
mR |= (CH | (SW & (E < 7)) | (band2 & W & ~SW & ~OCEAN)) & (E >= 0) & ~PROT & (ACT == 0)
capR = np.clip(62 + np.ceil(np.maximum(E, 0.5)), 63, 68).astype(int)
ACT[mR] = 2; HT[mR] = np.where(SW[mR], np.minimum(66, capR[mR]), want2[mR])
mL = mL | mR
# 메운 칸 홈 없애기: 이웃 최종 높이 -1 아래로 내려가지 않게(물길 비탈 62+E, 68 넘지 않게)
for _ in range(10):
    NH = np.where(ACT == 2, HT, np.where(ACT == 3, 62, np.where(W, -99, H))).astype(int)
    env = nd.maximum_filter(NH, 3) - 1
    up = mR & (env > HT)
    if not up.any(): break
    HT[up] = np.minimum(env[up], capR[up])
# 늪 물가 잡음(물길 둘레 10칸 밖)
far = E >= 8
toW = NEW & ~SW & band & ~PROT & ~W & (H <= 67) & (nd.maximum_filter(np.where(W, 0, H), 3) <= 68) & far & (ACT == 0)
toL = ~NEW & SW & band & ~PROT & (ACT == 0)
ACT[toW] = 1; ACT[toL] = 2; HT[toL] = np.where(Hs[toL] >= 67, 67, 66)
st['땅→늪물'] = int(toW.sum()); st['늪물→땅'] = int(toL.sum()); st['물길_새물'] = int((ACT == 3).sum()); st['물길쪽_땅'] = int(mL.sum()); st['옛물길_칸'] = int(CH.sum()); st['옛물길_남은물'] = int((CH & (ACT == 3)).sum())
# 진흙 얼룩 모서리: 원 둘레 90칸 안 맨 위 진흙/잔디 경계를 잡음으로
MUDT = (nm[T] == 'mud') & ~W; GRT = (nm[T] == 'grass_block') & ~W
sdm = nd.distance_transform_edt(MUDT) - nd.distance_transform_edt(~MUDT)
bandm = (np.abs(dc) < 90) & ~PROT & (MUDT | GRT) & (ACT == 0)
newm = (sdm + 9 * nz(6, 14) + 1.5 * nz(2, 15)) > 0
def _small(m, k=12):
    lab, n = nd.label(m); s = nd.sum(m, lab, range(1, n + 1)); return np.isin(lab, np.nonzero(s < k)[0] + 1)
newm = (newm & ~_small(newm)) | _small(~newm)
toMud = bandm & newm & GRT; toGr = bandm & ~newm & MUDT
ACT[toMud] = 4; ACT[toGr] = 5
st['잔디→진흙'] = int(toMud.sum()); st['진흙→잔디'] = int(toGr.sum())
# 둥근 정도: 늪 덩어리 경계의 반지름 편차(중심 기준) — 전후
def rnd(m):
    m = nd.binary_fill_holes(nd.binary_erosion(nd.binary_fill_holes(nd.binary_dilation(m, iterations=30)), iterations=30))
    zz, xx = np.nonzero(m); cz, cx = zz.mean(), xx.mean()
    e = m & ~nd.binary_erosion(m)
    ez, ex = np.nonzero(e); r = np.hypot(ez - cz, ex - cx)
    # 각도별 매끈함: 인접 경계점 반지름 2차 차분
    ang = np.arctan2(ez - cz, ex - cx); o = np.argsort(ang); rr = r[o]
    rough = float(np.abs(np.diff(rr, 2)).mean())
    return dict(반지름편차비=round(float(r.std() / r.mean()), 3), 경계거칠기=round(rough, 2))
NEWW = (SW & (ACT != 2)) | (ACT == 1)
NOC = (OCEAN & ~(ACT == 2)) | (ACT == 3)
st['둥근정도_전'] = rnd(SW); st['둥근정도_후'] = rnd(NEWW)
# 미리보기
def img(m, oc):
    c = np.full((SZ, SX, 3), (95, 150, 60), np.uint8); c[m] = (40, 110, 200); c[oc] = (20, 60, 150); c[art] = (90, 90, 90)
    return Image.fromarray(c).resize((SX // 2, SZ // 2), Image.NEAREST)
diff = np.full((SZ, SX, 3), 235, np.uint8); diff[OCEAN] = (210, 220, 235); diff[SW & (ACT != 2)] = (150, 180, 230); diff[ACT == 1] = (30, 90, 220); diff[ACT == 3] = (10, 40, 140); diff[(ACT == 2)] = (200, 90, 40); diff[ACT == 4] = (120, 90, 60); diff[ACT == 5] = (120, 190, 90)
ims = [img(SW, OCEAN), img(NEWW, NOC), Image.fromarray(diff).resize((SX // 2, SZ // 2), Image.NEAREST)]
ft = ImageFont.truetype('malgun.ttf', 18)
cv = Image.new('RGB', (ims[0].width * 3 + 40, ims[0].height + 34), (250, 250, 250)); d = ImageDraw.Draw(cv)
for k, (tt, im) in enumerate(zip(('늪 물 전', '늪 물 후', '바뀜(파랑=새 늪물, 남색=물길, 주황=땅 높이 바뀜)'), ims)): cv.paste(im, (k * (im.width + 20), 34)); d.text((k * (im.width + 20) + 6, 6), tt, fill=0, font=ft)
cv.save(WS/'Preview/15-0/늪테두리_시안.png')
# 쓰기
S = lambda n_, **p: io.REG.get(n_, **p)
WAT, MUD, DI, GR, SG, AIR = S('water', level='0'), S('mud'), S('dirt'), S('grass_block', snowy='false'), S('short_grass'), io.AIR
NZ2 = nz(3, 13)
edgeW = (ACT == 1) & nd.binary_dilation(~NEWW, iterations=1)
if MODE == 'write' or 'tiles' in sys.argv:
    for tz in range(0, SZ, 256):
        for tx in range(0, SX, 256):
            sub = (ACT != 0)[tz:tz+256, tx:tx+256]
            if not sub.any(): continue
            V, (X0, Z0) = L.read_box(x0+tx, z0+tz, x0+min(tx+255, SX-1), z0+min(tz+255, SZ-1)); V0 = V.copy(); N = io.REG.names
            soft = np.array([n_ in ('air', 'cave_air', 'water', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'lily_pad', 'seagrass', 'tall_seagrass', 'sugar_cane', 'blue_orchid', 'dandelion', 'poppy', 'leaf_litter', 'wildflowers', 'vine', 'glow_lichen', 'kelp', 'kelp_plant') or n_.endswith('tulip') for n_ in N])
            tree = np.array([n_.endswith(('_log', '_wood', '_leaves')) for n_ in N])
            natc = np.array([n_ in NATN or n_ in ('sand', 'gravel', 'clay', 'coal_ore', 'iron_ore', 'copper_ore', 'deepslate', 'cobblestone') for n_ in N])
            for z, x in zip(*np.nonzero(sub)):
                gz_, gx_ = tz + z, tx + x; lz, lx = z0 + gz_ - Z0, x0 + gx_ - X0
                col = V[:, lz, lx]; ac = ACT[gz_, gx_]
                if tree[col[64+56:64+110]].any(): st['나무열_건너뜀'] += 1; continue
                if (~(soft | natc | tree))[col[64+int(H[gz_, gx_])-2:64+int(H[gz_, gx_])+40]].any(): st['인공열_건너뜀'] += 1; continue
                if ac in (4, 5):
                    y = 64 + int(H[gz_, gx_])
                    if N[col[y]] in ('mud', 'grass_block'):
                        col[y] = MUD if ac == 4 else GR; st['겉재질_바꾼열'] += 1
                        if ac == 4 and N[col[y+1]] in ('short_grass', 'tall_grass', 'fern'):
                            col[y+1] = AIR
                            if N[col[y+2]] == 'tall_grass': col[y+2] = AIR
                    V[:, lz, lx] = col; continue
                # 위쪽 자연 블록·풀·물 걷기 한도
                def clear(y0):
                    for y in range(y0, 64+90):
                        if soft[col[y]] or natc[col[y]]: col[y] = AIR
                        else: break
                if ac == 1:
                    fl = 65 if edgeW[gz_, gx_] else 64
                    clear(64+fl+1)
                    for y in range(64+fl+1, 64+67): col[y] = WAT
                    col[64+fl] = MUD; st['늪물로_쓴열'] += 1
                elif ac == 3:
                    fl = int(HT[gz_, gx_])
                    for y in range(64+fl-2, 64+fl+1):
                        if soft[col[y]]: col[y] = MUD
                    col[64+fl] = MUD if NZ2[gz_, gx_] > -0.3 else S('gravel')
                    clear(64+fl+1)
                    for y in range(64+fl+1, 64+63): col[y] = WAT
                    st['물길로_쓴열'] += 1
                else:
                    h = int(HT[gz_, gx_]); f = int(H[gz_, gx_])
                    topm = MUD if (NZ2[gz_, gx_] > 0.9 or (nm[T[gz_, gx_]] == 'mud' and not W[gz_, gx_])) else GR
                    for y in range(64+min(f, h)-3, 64+h):
                        if soft[col[y]] or y > 64+f-1: col[y] = MUD if NZ2[gz_, gx_] > 0.6 else DI
                    col[64+h] = topm
                    clear(64+h+1)
                    if topm == GR and rng.random() < 0.3: col[64+h+1] = SG
                    st['땅으로_쓴열'] += 1
                V[:, lz, lx] = col
            # 물 샘 막기
            wat = np.array([n_ == 'water' for n_ in N])[V]; air_ = np.array([n_ in ('air', 'cave_air') or soft_ for n_, soft_ in zip(N, soft) if True])[V] & ~wat
            y = 64 + 66
            for dz, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                m = wat[y] & np.roll(np.roll(air_[y], -dz, 0), -dx, 1) & np.roll(np.roll(air_[y-1], -dz, 0), -dx, 1)
                m[[0, -1], :] = False; m[:, [0, -1]] = False
                for zz_, xx_ in zip(*np.nonzero(m)):
                    V[y, zz_+dz, xx_+dx] = MUD; V[y-1, zz_+dz, xx_+dx] = MUD if air_[y-1, zz_+dz, xx_+dx] else V[y-1, zz_+dz, xx_+dx]; st['물샘_막음'] += 1
            st['바뀐칸'] += int((V != V0).sum())
            if MODE == 'write': L.write_box(V, V0, (X0, Z0), log=lambda *a: None)
            del V, V0
print(json.dumps(st, ensure_ascii=False, default=str))
json.dump(st, open(WS/f'QA/15-0/늪테두리{"" if MODE == "write" else "_시험"}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
