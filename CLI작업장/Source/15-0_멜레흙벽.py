"""15-0 7번(12/07 사용자 그림 1 "멜레멜레 흙뭉치"): 발전소 섬 북쪽 대지 끝에 옛 설치 바닥이 남긴 네모 흙벽(옆이 드러난 흙, 높이 약 20칸)을
둘레 악지 층(테라코타 띠) 비탈로 바꿈.
① 드러난 흙 열 둘레 16칸 안(인공 열·길 2칸 밖)에서 기울기 봉투(내려가는 기울기 1.0–2.2, 잡음)로 메움. 올리기만.
② 메운 칸과 드러난 흙·잔디 옆면은 같은 Y의 둘레 테라코타 띠 색으로. 대지 윗면(옆이 안 드러난 잔디)은 그대로.
실행: python -I CLI작업장/Source/15-0_멜레흙벽.py [plan|write]"""
import sys, json, subprocess, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'
if MODE == 'write' and 'javaw.exe' in subprocess.run(['tasklist'], capture_output=True, text=True, errors='replace').stdout.lower(): sys.exit('게임이 켜져 있음')
st = collections.Counter()
V, (X0, Z0) = L.read_box(2900, 4930, 3250, 5050); V0 = V.copy(); N = io.REG.names
nm = [n.split('[')[0].split(':')[-1] for n in N]
lut = lambda f: np.array([bool(f(n)) for n in nm])
TER = lut(lambda n: n.endswith('terracotta') and 'glazed' not in n)
nat = lut(lambda n: n in ('grass_block', 'dirt', 'coarse_dirt', 'stone', 'andesite', 'diorite', 'granite', 'sand', 'red_sand', 'sandstone', 'red_sandstone', 'gravel', 'moss_block', 'podzol', 'rooted_dirt', 'tuff', 'deepslate', 'clay') or n.endswith('_ore')) | TER
air = lut(lambda n: n in ('air', 'cave_air')); wat = lut(lambda n: n == 'water')
plant = lut(lambda n: n in ('short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'dead_bush', 'leaf_litter', 'firefly_bush', 'moss_carpet', 'wildflowers', 'dandelion', 'poppy', 'cactus', 'short_dry_grass', 'tall_dry_grass') or n.endswith(('tulip', '_sapling')))
tree = lut(lambda n: n.endswith(('_leaves', '_log', '_wood')))
dirt = lut(lambda n: n in ('dirt', 'coarse_dirt', 'grass_block', 'rooted_dirt'))
ART = ~(nat | air | wat | plant | tree)[V]; ART[:64 + 60] = False
artcol = nd.binary_dilation(ART.any(0), iterations=2)
S = nat[V]; G = (V.shape[0] - 1 - np.argmax(S[::-1], 0)).astype(int) - 64
# 드러난 흙: 흙 칸인데 옆(4방)이 빈칸
D = dirt[V]; A = air[V] | plant[V]
ex = np.zeros_like(D)
for ax, sh in ((1, 1), (1, -1), (2, 1), (2, -1)): ex |= D & np.roll(A, sh, axis=ax)
excnt = ex.sum(0); excol = (excnt >= 6) & ~artcol; lb, nb = nd.label(nd.binary_dilation(excol, iterations=2)); sz = nd.sum(excol, lb, range(1, nb + 1)); excol &= np.isin(lb, np.nonzero(sz >= 15)[0] + 1)
st['드러난흙열'] = int(excol.sum())
R = nd.binary_dilation(excol, iterations=16) & ~artcol
SZ, SX = G.shape
def nz(sig, seed):
    a = nd.gaussian_filter(np.random.default_rng(seed).standard_normal((SZ, SX)), sig); return a / (a.std() + 1e-9)
K = np.clip(1.5 + 0.6 * nz(7, 71), 1.0, 2.2)
E = G.astype(float)
for _ in range(60):
    E2 = np.where(R, np.maximum(E, nd.maximum_filter(E, size=3) - K), E)
    if np.array_equal(E2, E): break
    E = E2
T = np.where(R, np.floor(E + 0.3 * nz(3, 72)).astype(int), G); T = np.maximum(T, G)
# 테라코타 띠: Y별 둘레 자연 테라코타 최빈값
TV = TER[V]; band = {}
for y in range(64 + 60, 64 + 120):
    ids, c = np.unique(V[y][TV[y]], return_counts=True)
    band[y] = int(ids[np.argmax(c)]) if len(ids) else io.REG.get('terracotta')
TERRA = io.REG.get('terracotta')
bandf = lambda y: band.get(y, TERRA)
ch = np.zeros((SZ, SX), bool)
for z, x in zip(*np.nonzero(R)):
    col = V[:, z, x]; g = int(G[z, x]); h = int(T[z, x])
    for y in range(64 + g + 1, 64 + h + 1):
        if not (air[col[y]] or plant[col[y]]): break
        col[y] = bandf(y); st['메운칸'] += 1; ch[z, x] = True
    for y in range(64 + max(g, h) + 1, 64 + max(g, h) + 3):
        if plant[col[y]]: col[y] = io.AIR
# 드러난 흙·잔디 옆면 → 띠 색 (R 안, 맨 위 잔디라도 옆이 드러나면)
D = dirt[V]; A = air[V] | plant[V]
ex = np.zeros_like(D)
for ax, sh in ((1, 1), (1, -1), (2, 1), (2, -1)): ex |= D & np.roll(A, sh, axis=ax)
ex &= R[None]
for y, z, x in zip(*np.nonzero(ex)):
    V[y, z, x] = bandf(y); st['옆면흙→띠'] += 1; ch[z, x] = True
    # 그 아래 흙 3칸도 띠로(얇은 흙 껍질 남기지 않게)
    for yy in range(y - 1, y - 4, -1):
        if dirt[V[yy, z, x]]: V[yy, z, x] = bandf(yy)
# 맨 위가 흙(잔디 아님)으로 드러난 칸 → 띠
G2 = (V.shape[0] - 1 - np.argmax(nat[V][::-1], 0)).astype(int)
for z, x in zip(*np.nonzero(R)):
    y = G2[z, x]
    if nm[V[y, z, x]] in ('dirt', 'coarse_dirt'): V[y, z, x] = bandf(y); st['윗면흙→띠'] += 1
st['바뀐열'] = int(ch.sum()); st['바뀐칸'] = int((V != V0).sum())
st['인공칸변경'] = int(((V != V0) & ART).sum())
Gn = G2 - 64
dd = lambda A_: np.maximum(np.abs(np.diff(A_, axis=0, append=A_[-1:])), np.abs(np.diff(A_, axis=1, append=A_[:, -1:])))
st['R안_5칸이상단차_전'] = int(((dd(G) >= 5) & R).sum()); st['R안_5칸이상단차_후'] = int(((dd(Gn) >= 5) & R).sum())
D = dirt[V]; A = air[V] | plant[V]; ex = np.zeros_like(D)
for ax, sh in ((1, 1), (1, -1), (2, 1), (2, -1)): ex |= D & np.roll(A, sh, axis=ax)
st['드러난흙칸_후'] = int((ex & ~nd.binary_dilation(ART.any(0), iterations=2)[None]).sum())
np.savez_compressed(WS/'Editing/15-0/멜레흙벽_GT.npz', G=G, T=Gn, R=R, origin=(X0, Z0))
import importlib.util
from PIL import Image
sp = importlib.util.spec_from_file_location('og', WS/'Source/15-0_옆그림.py'); og = importlib.util.module_from_spec(sp); sp.loader.exec_module(og)
ims = []
for VV in (V0, V):
    a = og.side(VV, N, X0, Z0, 2930, 3040, 4960, 5045, 64, 110)
    b = og.side(VV, N, X0, Z0, 3180, 3235, 4935, 5020, 64, 110)
    ims.append(np.concatenate([a, np.zeros((a.shape[0], 6, 3), np.uint8), b], 1))
im = np.concatenate([ims[0], np.zeros((4, ims[0].shape[1], 3), np.uint8), ims[1]], 0)
Image.fromarray(im).resize((im.shape[1] * 5, im.shape[0] * 5), Image.NEAREST).save(WS/'Preview/15-0/멜레흙벽_전후.png')
if MODE == 'write': L.write_box(V, V0, (X0, Z0), log=lambda *a: None)
print(json.dumps(st, ensure_ascii=False))
json.dump(st, open(WS/f'QA/15-0/멜레흙벽{"" if MODE == "write" else "_시험"}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
