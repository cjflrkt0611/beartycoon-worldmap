"""15-0 2번(12/07 사용자 "레아 루카리아를 설치한 인근 지역도 건축물을 설치한 티가 나지 않도록 지형을 재조정"):
학원은 늪(Y66–68)보다 10–20칸 높은 대지 위에 있고 대지 둘레가 1–3칸 만에 떨어지는 벽이다(설치 흔적).
- 대지 가장자리(발자국 둘레 8칸 안, 자연 지면 Y70 이상)를 근원으로, 바깥으로 기울기 0.45–0.85(잡음)로 내려가는 언덕 자락 봉투를 만든다.
- 자연 지면이 봉투보다 낮은 곳만 메운다(깎지 않음). 늪 물 칸도 봉투가 Y66 이상이면 땅이 된다(물가가 언덕 발치로 물러남).
- 겉: Y68 이하 진흙·잔디 섞음, 그 위 잔디(풀 25%), 속 흙 3칸, 그 아래 돌. 나무 줄기는 메움 높이까지 흙으로 묻음(4칸 넘게 메우는 나무 열은 건너뜀).
- 지킬 것: 인공 블록이 있는 열(+1칸), 석교·길(인공), 발자국 안.
실행: python -I CLI작업장/Source/15-0_레아둘레.py [plan|write]"""
import sys, json, subprocess, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'
if MODE == 'write' and 'javaw.exe' in subprocess.run(['tasklist'], capture_output=True, text=True, errors='replace').stdout.lower(): sys.exit('게임이 켜져 있음')
st = collections.Counter()
V, (X0, Z0) = L.read_box(1640, 4440, 1930, 4980); V0 = V.copy(); N = io.REG.names
nm = [n.split('[')[0].split(':')[-1] for n in N]
NATS = {'grass_block', 'mud', 'dirt', 'coarse_dirt', 'podzol', 'stone', 'andesite', 'diorite', 'granite', 'gravel', 'clay', 'sand', 'moss_block', 'rooted_dirt', 'packed_mud', 'tuff', 'deepslate', 'cobblestone', 'mossy_cobblestone', 'muddy_mangrove_roots'}
nat = np.array([n in NATS or n.endswith('_ore') for n in nm]); air = np.array([n in ('air', 'cave_air') for n in nm]); wat = np.array([n == 'water' for n in nm])
plant = np.array([n in ('short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'leaf_litter', 'firefly_bush', 'moss_carpet', 'lily_pad', 'seagrass', 'tall_seagrass', 'sugar_cane', 'wildflowers', 'dandelion', 'poppy', 'blue_orchid', 'pink_petals') or n.endswith(('tulip', '_sapling')) for n in nm])
tree = np.array([n.endswith(('_leaves', '_log', '_wood')) or n in ('mangrove_roots',) for n in nm])
A = nat[V]; ART = ~(nat | air | wat | plant | tree)[V]; ART[:64+50] = False
artcol = ART.any(0)
G = (V.shape[0] - 1 - np.argmax(A[::-1], 0)).astype(int) - 64
watcol = wat[V][64+60:64+70].any(0) & ~artcol
F = nd.binary_fill_holes(nd.binary_closing(artcol, iterations=4)); lab, n = nd.label(F); s = nd.sum(F, lab, range(1, n + 1)); F = np.isin(lab, np.nonzero(s > 1500)[0] + 1)
d = nd.distance_transform_edt(~F)
SZ, SX = G.shape
# 근원: 발자국 둘레 8칸 안(발자국 안 포함) 자연 지면 Y70 이상, 인공 열 아님
di = nd.distance_transform_edt(F)
SRC = (((d > 0) & (d <= 8)) | (F & (di <= 4))) & (G >= 70) & (G <= 86) & ~artcol & ~watcol
Gl = np.where(watcol, 64, G)
drop = np.zeros_like(G)
for dz, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
    drop = np.maximum(drop, Gl - np.roll(np.roll(Gl, dz, 0), dx, 1))
cliff = nd.binary_dilation((drop >= 4) & (G >= 70) & ~artcol, iterations=3)
SRC &= cliff
rng = np.random.default_rng(1502)
def nz(sig, seed):
    a = nd.gaussian_filter(np.random.default_rng(seed).standard_normal((SZ, SX)), sig); return a / (a.std() + 1e-9)
K = np.clip(0.75 + 0.45 * nz(14, 31) + 0.1 * nz(3, 32), 0.3, 1.4)   # 칸당 내려가는 높이
T = np.where(SRC, G, -99).astype(float)
for _ in range(80):
    best = T.copy()
    for dz, dx, w in ((0, 1, 1), (0, -1, 1), (1, 0, 1), (-1, 0, 1), (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414)):
        sh = np.full_like(T, -99);
        zs, ze = max(dz, 0), SZ + min(dz, 0); xs, xe = max(dx, 0), SX + min(dx, 0)
        sh[zs:ze, xs:xe] = T[zs-dz:ze-dz, xs-dx:xe-dx]
        best = np.maximum(best, sh - K * w)
    if np.array_equal(best, T): break
    T = best
T = T + 1.2 * nz(7, 33) + 0.5 * nz(3, 35)
NH = np.floor(T + 0.5).astype(int)
zone = (d > 0) & (d <= 40) & ~nd.binary_dilation(artcol, iterations=1)
fill = zone & (NH > G) & (NH >= 66)
fill &= ~watcol | (NH >= 66)
# 메움 높이 상한: 지면 +16
NH = np.minimum(NH, np.where(watcol, 66, G) + np.floor(np.maximum(40 - d, 0) * 0.7).astype(int))
# 작은 조각(8칸 미만) 빼기
lab2, n2 = nd.label(fill); s2 = nd.sum(fill, lab2, range(1, n2 + 1)); fill &= ~np.isin(lab2, np.nonzero(s2 < 8)[0] + 1)
st['메울열'] = int(fill.sum()); st['그중_물열'] = int((fill & watcol).sum()); st['근원칸'] = int(SRC.sum())
st['메움높이_분포'] = {str(k): int(((NH - G) == k)[fill].sum()) for k in range(1, 25) if ((NH - G) == k)[fill].any()}
# 그림
def shade(Hm, ac, wc):
    g = np.clip((Hm - 60) / 26, 0, 1); im = np.stack([g * 255, g * 200 + 40, (1 - g) * 120], -1).astype(np.uint8); im[wc] = (40, 90, 200); im[ac] = (110, 110, 110)
    dd = np.maximum(np.abs(np.diff(Hm, axis=0, append=Hm[-1:])), np.abs(np.diff(Hm, axis=1, append=Hm[:, -1:])))
    im[(dd >= 3) & ~ac & ~wc & (d <= 40)] = (255, 0, 0)
    return im
G2 = np.where(fill, NH, G); W2 = watcol & ~fill
ims = [shade(G, artcol, watcol), shade(G2, artcol, W2)]
dm = np.full((SZ, SX, 3), 235, np.uint8); dlt = np.where(fill, G2 - G, 0); dm[fill] = np.stack([np.full(fill.sum(), 230), np.clip(200 - 12 * dlt[fill], 40, 200), np.full(fill.sum(), 60)], -1).astype(np.uint8); dm[artcol] = (120, 120, 120); dm[W2] = (150, 180, 230)
ims.append(dm)
ft = ImageFont.truetype('malgun.ttf', 18); sc = 2
cv = Image.new('RGB', (SX * sc * 3 + 40, SZ * sc + 32), (250, 250, 250)); dr = ImageDraw.Draw(cv)
for k, (tt, im) in enumerate(zip(('전(지면 높이, 빨강=3칸↑ 단차)', '후', '메운 곳(진할수록 높이)'), ims)):
    cv.paste(Image.fromarray(im).resize((SX * sc, SZ * sc), Image.NEAREST), (k * (SX * sc + 20), 32)); dr.text((k * (SX * sc + 20) + 4, 6), tt, fill=0, font=ft)
cv.save(WS/'Preview/15-0/레아둘레_시안.png')
dd0 = np.maximum(np.abs(np.diff(G, axis=0, append=G[-1:])), np.abs(np.diff(G, axis=1, append=G[:, -1:])))
dd1 = np.maximum(np.abs(np.diff(G2, axis=0, append=G2[-1:])), np.abs(np.diff(G2, axis=1, append=G2[:, -1:])))
rz = (d > 0) & (d <= 40) & ~artcol
st['차3이상_전'] = int(((dd0 >= 3) & rz & ~watcol).sum()); st['차3이상_후'] = int(((dd1 >= 3) & rz & ~W2).sum())
# 쓰기
S = lambda n_, **p: io.REG.get(n_, **p)
GR, DI, MUD, ST, SG = S('grass_block', snowy='false'), S('dirt'), S('mud'), S('stone'), S('short_grass')
NZm = nz(5, 34)
for z, x in zip(*np.nonzero(fill)):
    col = V[:, z, x]; g = int(G[z, x]); h = int(NH[z, x])
    trees = tree[col[64+g+1:64+h+1]]
    if trees.any() and h - g > 4: st['나무열_건너뜀'] += 1; continue
    for y in range(64 + g + 1, 64 + h + 1):
        if not (air[col[y]] or wat[col[y]] or plant[col[y]] or tree[col[y]]): st['막힘'] += 1; break
        col[y] = ST if y < 64 + h - 3 else DI
    else:
        top = MUD if (h <= 68 and NZm[z, x] > 0.2) else GR
        col[64 + h] = top
        if not (tree[col[64 + h + 1]]):
            if top == GR and rng.random() < 0.25 and air[col[64 + h + 1]]: col[64 + h + 1] = SG
        # 위 남은 물(언덕 위로 올라온 물)은 걷기
        for y in range(64 + h + 1, 64 + h + 4):
            if wat[col[y]]: col[y] = io.AIR
        V[:, z, x] = col; st['쓴열'] += 1
# 물 샘: 남은 물 칸 옆이 빈칸이고 그 아래도 빈칸이면 진흙으로 막기
watm = wat[V]; airm = air[V] | plant[V]
for y in range(64 + 62, 64 + 67):
    for dz, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        m = watm[y] & np.roll(np.roll(airm[y], -dz, 0), -dx, 1) & np.roll(np.roll(airm[y - 1], -dz, 0), -dx, 1)
        m[[0, -1], :] = False; m[:, [0, -1]] = False
        for zz, xx in zip(*np.nonzero(m)):
            V[y, zz + dz, xx + dx] = MUD; st['물샘_막음'] += 1
st['바뀐칸'] = int((V != V0).sum())
if MODE == 'write': L.write_box(V, V0, (X0, Z0), log=lambda *a: None)
print(json.dumps(st, ensure_ascii=False, default=int))
(WS/'QA/15-0').mkdir(parents=True, exist_ok=True)
json.dump(st, open(WS/f'QA/15-0/레아둘레{"" if MODE == "write" else "_시험"}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=int)
