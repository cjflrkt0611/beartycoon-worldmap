"""15-0 2번 레아 둘레 보정(독립 검토 review/claude/15-0_레아둘레_검토.md):
① 메운 언덕과 건물 벽 사이 골·구멍(폭 1–2칸, 깊이 4–25): 메운 자리 둘레 3칸 안, 인공 열이 아닌 칸을 이웃 높이 −1(기울기 1 봉투)까지 채움. 나무 줄기·잎은 묻히는 만큼 흙으로.
② 남쪽 끝선이 메움 거리 상한(40칸)을 따라 활 모양: 상한을 40+15×잡음으로 흔들어 바깥으로 기울기 0.7 봉투를 늘림(올리기만).
③ 물가 발치 진흙: 메운 칸 중 물에서 6칸 안, 높이 Y69 이하는 잡음 따라 맨 위 진흙.
④ 풀 솎기: 메운 칸 위 짧은 풀 55% 걷음.
실행: python -I CLI작업장/Source/15-0_레아보정.py [plan|write]"""
import sys, json, subprocess, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'
if MODE == 'write' and 'javaw.exe' in subprocess.run(['tasklist'], capture_output=True, text=True, errors='replace').stdout.lower(): sys.exit('게임이 켜져 있음')
st = collections.Counter()
BOXA = (1630, 4430, 1945, 4995)
V, (X0, Z0) = L.read_box(*BOXA); V0 = V.copy(); N = io.REG.names
B0, _ = L.read_box(*BOXA, base=WS/'백업/15-0/레아_전/region'); N = io.REG.names
nm = [n.split('[')[0].split(':')[-1] for n in N]
NATS = {'grass_block', 'mud', 'dirt', 'coarse_dirt', 'podzol', 'stone', 'andesite', 'diorite', 'granite', 'gravel', 'clay', 'sand', 'moss_block', 'rooted_dirt', 'packed_mud', 'tuff', 'deepslate', 'cobblestone', 'mossy_cobblestone', 'muddy_mangrove_roots'}
lut = lambda f: np.array([bool(f(n)) for n in nm])
nat = lut(lambda n: n in NATS or n.endswith('_ore')); air = lut(lambda n: n in ('air', 'cave_air')); wat = lut(lambda n: n == 'water')
plant = lut(lambda n: n in ('short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'leaf_litter', 'firefly_bush', 'moss_carpet', 'lily_pad', 'seagrass', 'tall_seagrass', 'sugar_cane', 'wildflowers', 'dandelion', 'poppy', 'blue_orchid', 'pink_petals', 'vine') or n.endswith(('tulip', '_sapling')))
tree = lut(lambda n: n.endswith(('_leaves', '_log', '_wood')) or n == 'mangrove_roots')
def ground(A):
    s = nat[A]; return (A.shape[0] - 1 - np.argmax(s[::-1], 0)).astype(int) - 64
ART = ~(nat | air | wat | plant | tree)[V]; ART[:64+50] = False
artcol = ART.any(0)
G = ground(V); G0 = ground(B0)
watcol = wat[V][64+60:64+70].any(0) & ~artcol
F = nd.binary_fill_holes(nd.binary_closing(artcol, iterations=4)); lab, n = nd.label(F); s = nd.sum(F, lab, range(1, n + 1)); F = np.isin(lab, np.nonzero(s > 1500)[0] + 1)
d = nd.distance_transform_edt(~F)
fm = (G > G0) & ~artcol
SZ, SX = G.shape
def nz(sig, seed):
    a = nd.gaussian_filter(np.random.default_rng(seed).standard_normal((SZ, SX)), sig); return a / (a.std() + 1e-9)
src = np.where(~artcol & ~watcol & (G <= 86), G, -99).astype(float)
def env(E, K, cand, it=80):
    E = E.copy()
    for _ in range(it):
        E2 = np.where(cand, np.maximum(E, nd.maximum_filter(E, size=3) - K), E)
        if np.array_equal(E2, E): break
        E = E2
    return E
C1 = nd.binary_dilation(fm, iterations=3) & ~artcol & ~watcol & (d <= 42)
T1 = np.floor(env(src, 1.0, C1) + 1e-6).astype(int)
lim = 40 + 15 * nz(18, 51)
C2 = (d > 30) & (d <= 60) & ~artcol & ~watcol
E2 = env(np.where(fm | ~C2, src, -99).astype(float) if False else src, 0.7, C2)
T2 = np.minimum(np.floor(E2 + 0.5).astype(int), G + np.floor(np.maximum(lim - d, 0) * 0.7).astype(int))
TT = G.copy()
TT = np.where(C1, np.maximum(TT, T1), TT)
TT = np.where(C2 & (d > 36), np.maximum(TT, T2), TT)
TT = np.where(TT > G, np.minimum(TT, np.maximum(86, G)), TT)
up = TT > G
st['채울열_골'] = int((up & C1).sum()); st['채울열_남쪽'] = int((up & ~C1).sum())
st['채움높이_분포'] = {str(k): int(((TT - G) == k).sum()) for k in range(1, 26) if ((TT - G) == k).any()}
dW = nd.distance_transform_edt(~watcol)
NZm = nz(5, 52); rng = np.random.default_rng(1504)
S = lambda n_, **p: io.REG.get(n_, **p)
GR, DI, MUD, ST = S('grass_block', snowy='false'), S('dirt'), S('mud'), S('stone')
newfill = up | fm
for z, x in zip(*np.nonzero(newfill)):
    col = V[:, z, x]; g = int(G[z, x]); h = int(TT[z, x])
    if h > g:
        ok = True
        for y in range(64 + g + 1, 64 + h + 1):
            if not (air[col[y]] or wat[col[y]] or plant[col[y]] or tree[col[y]]): ok = False; st['막힘'] += 1; break
            col[y] = ST if y < 64 + h - 3 else DI
        if not ok: continue
        col[64 + g] = DI if nm[col[64 + g]] in ('grass_block', 'mud') else col[64 + g]
        col[64 + h] = GR
        for y in range(64 + h + 1, 64 + h + 3):
            if wat[col[y]] or plant[col[y]]: col[y] = io.AIR
        st['채운열'] += 1
    h = int(TT[z, x])
    if dW[z, x] <= 6 and h <= 69 and NZm[z, x] > -0.2 and nm[col[64 + h]] == 'grass_block':
        col[64 + h] = MUD; st['진흙발치'] += 1
        if plant[col[64 + h + 1]]: col[64 + h + 1] = io.AIR
    if fm[z, x] and nm[col[64 + h + 1]] == 'short_grass' and rng.random() < 0.55:
        col[64 + h + 1] = io.AIR; st['풀솎음'] += 1
    V[:, z, x] = col
# 다시 재기: 골(이웃 최대보다 4칸 이상 낮은 칸, 메운 자리 둘레 3칸 안, 인공 열 아님)
G2 = ground(V)
pit = (nd.maximum_filter(np.where(artcol, -99, G2), size=3) - G2 >= 4) & nd.binary_dilation(fm, iterations=3) & ~artcol & ~watcol
pit0 = (nd.maximum_filter(np.where(artcol, -99, G), size=3) - G >= 4) & nd.binary_dilation(fm, iterations=3) & ~artcol & ~watcol
st['골칸_전'] = int(pit0.sum()); st['골칸_후'] = int(pit.sum())
dd = lambda A: np.maximum(np.abs(np.diff(A, axis=0, append=A[-1:])), np.abs(np.diff(A, axis=1, append=A[:, -1:])))
rz = (d > 0) & (d <= 45) & ~artcol & ~watcol
st['차3이상_보정전'] = int(((dd(G) >= 3) & rz).sum()); st['차3이상_보정후'] = int(((dd(G2) >= 3) & rz).sum()); st['차3이상_레아전'] = int(((dd(G0) >= 3) & rz).sum())
st['바뀐칸'] = int((V != V0).sum())
if MODE == 'write': L.write_box(V, V0, (X0, Z0), log=lambda *a: None)
print(json.dumps(st, ensure_ascii=False, default=int))
json.dump(st, open(WS/f'QA/15-0/레아보정{"" if MODE == "write" else "_시험"}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=int)
