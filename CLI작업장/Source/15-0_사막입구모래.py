"""15-0 (12/07 사용자 "사막지역 입구쪽 바닥에 직각형태의 모래도 수정"): 북서 입구 남쪽 ㄱ자 모래 띠(세로 x4200–4240 z2800–2985,
가로 z2940–2985 x4200–4390, 가장자리 주황·색 테라코타 선, 가로 구간 3–4칸 꺼진 골)를 둘레와 이어지게 풀기.
구역 = 다각형 (4190,2788)(4248,2788)(4248,2824)(4402,2916)(4412,3010)(4190,3010) 안(경계는 ±7칸 잡음으로 굽게) & 인공 둘레 3칸 밖.
① 높이: 구역 칸을 비우고 구역 밖 높이로 메운(정규화 흐림) 뒤 σ5 흐림 + 잡음, 한 열 ±5칸. 가장자리 6칸에서 서서히.
② 재질: 구역 밖 가장 가까운 칸 재질을 뒤튼 좌표(±9칸 잡음)로 가져옴 + 모래 얼룩(잡음 무리 약 30%). 곧은 선·색 테라코타 테두리 없앰.
실행: python -I -X utf8 CLI작업장/Source/15-0_사막입구모래.py [plan|write]"""
import sys, json, subprocess, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'
if MODE == 'write' and 'javaw.exe' in subprocess.run(['tasklist'], capture_output=True, text=True, errors='replace').stdout.lower(): sys.exit('게임이 켜져 있음')
st = collections.Counter()
V, (X0, Z0) = L.read_box(4150, 2760, 4440, 3030); V0 = V.copy()
R = io.REG
for n in ('sand', 'terracotta', 'coarse_dirt', 'red_sand', 'grass_block', 'dirt', 'short_grass', 'dead_bush'): R.get(n) if n != 'grass_block' else R.get(n, snowy='false')
N = R.names; nm = [n.split('[')[0].split(':')[-1] for n in N]
lut = lambda f: np.array([bool(f(n)) for n in nm])
NATN = ('grass_block', 'dirt', 'coarse_dirt', 'stone', 'andesite', 'gravel', 'sand', 'red_sand', 'sandstone', 'red_sandstone', 'clay', 'podzol', 'rooted_dirt', 'tuff', 'diorite', 'granite')
nat = lut(lambda n: n in NATN or (n.endswith('terracotta') and 'glazed' not in n) or n.endswith('_ore'))
air = lut(lambda n: n in ('air', 'cave_air')); wat = lut(lambda n: n == 'water')
thin = lut(lambda n: n in ('short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'dead_bush', 'leaf_litter', 'firefly_bush', 'short_dry_grass', 'tall_dry_grass', 'dandelion', 'poppy', 'wildflowers', 'cactus', 'cactus_flower') or n.endswith(('tulip', '_sapling')))
tree = lut(lambda n: n.endswith(('_leaves', '_log', '_wood')))
ART = ~(nat | air | wat | thin | tree)[V]; ART[:64 + 55] = False
SZ, SX = V.shape[1:]
S = nat[V]; G = (V.shape[0] - 1 - np.argmax(S[::-1], 0)).astype(int)
TOP = np.take_along_axis(V, G[None], 0)[0]
zz, xx = np.mgrid[Z0:Z0 + SZ, X0:X0 + SX]
poly = [(4190, 2788), (4248, 2788), (4248, 2824), (4402, 2916), (4412, 3010), (4190, 3010)]
img = Image.new('L', (SX, SZ), 0); ImageDraw.Draw(img).polygon([(x - X0, z - Z0) for x, z in poly], fill=1)
def nz0(sig, seed):
    a = nd.gaussian_filter(np.random.default_rng(seed).standard_normal((SZ, SX)), sig); return a / (a.std() + 1e-9)
inside = np.array(img) > 0
sd = nd.distance_transform_edt(inside) - nd.distance_transform_edt(~inside)
ZN = (sd + 7 * nz0(6, 710) > 0) & ~nd.binary_dilation(ART.any(0), iterations=3) & ~wat[V][np.clip(G + 1, 0, 383), np.arange(SZ)[:, None], np.arange(SX)[None]]
logcol = nd.binary_dilation((tree[V] & lut(lambda n: n.endswith(('_log', '_wood')))[V]).any(0), iterations=2)
ZN &= ~logcol
st['구역열'] = int(ZN.sum())
def nz(sig, seed):
    a = nd.gaussian_filter(np.random.default_rng(seed).standard_normal((SZ, SX)), sig); return a / (a.std() + 1e-9)
# ① 높이
Gf = G.astype(float); wgt = (~ZN).astype(float); Hf = Gf.copy(); done = ~ZN
for sg in (3, 6, 12, 24):
    num = nd.gaussian_filter(Gf * wgt, sg); den = nd.gaussian_filter(wgt, sg); m = ~done & (den > 0.03)
    Hf = np.where(m, num / np.maximum(den, 1e-6), Hf); done |= m
w = np.clip(nd.distance_transform_edt(ZN) / 6.0, 0, 1)
Hs = nd.gaussian_filter(Hf, 5)
Hn = np.round(Gf * (1 - w) + (Hs + 0.5 * nz(5, 711)) * w).astype(int)
Hn = np.clip(Hn, G - 5, G + 5); Hn = np.where(ZN, Hn, G)
# ② 재질: 구역 밖 가장 가까운 칸(뒤튼 좌표)
_, (iz, ix) = nd.distance_transform_edt(ZN, return_indices=True)
wz = np.clip(np.round(np.arange(SZ)[:, None] + 9 * nz(7, 712)), 0, SZ - 1).astype(int)
wx = np.clip(np.round(np.arange(SX)[None, :] + 9 * nz(7, 713)), 0, SX - 1).astype(int)
src = TOP[iz[wz, wx], ix[wz, wx]]
SAND, TERRA, CD, RS = R.get('sand'), R.get('terracotta'), R.get('coarse_dirt'), R.get('red_sand')
GRASS = R.get('grass_block', snowy='false'); DIRT = R.get('dirt')
coloured = lut(lambda n: n.endswith('terracotta') and n != 'terracotta' and 'glazed' not in n)
srcok = np.where(coloured[src] | ~nat[src], TERRA, src)
sandblob = (nz(6, 714) + 0.4 * nz(2.5, 715)) > 0.55
NEWT = np.where(sandblob, SAND, srcok)
# 작은 무리 흡수
for _ in range(2):
    for b in np.unique(NEWT[ZN]):
        mm = (NEWT == b) & ZN; lb, n = nd.label(mm); sz = nd.sum(mm, lb, range(1, n + 1))
        small = np.isin(lb, np.nonzero(sz < 12)[0] + 1)
        if small.any():
            md = nd.median_filter(np.where(ZN, NEWT, srcok), size=7); NEWT = np.where(small, md, NEWT)
rng = np.random.default_rng(716)
grassy = lut(lambda n: n in ('grass_block', 'podzol'))
for z, x in zip(*np.nonzero(ZN)):
    col = V[:, z, x]; g = int(G[z, x]); h = int(Hn[z, x]); top = int(NEWT[z, x])
    stk = []
    for y in range(g + 1, g + 3):
        if thin[col[y]]: stk.append(int(col[y])); col[y] = io.AIR
        else: break
    if h > g:
        for y in range(g + 1, h + 1):
            if not (air[col[y]] or thin[col[y]]): h = y - 1; break
            col[y] = TERRA
    elif h < g:
        for y in range(g, h, -1):
            if nat[col[y]]: col[y] = io.AIR
            else: h = y; break
    under = DIRT if grassy[top] else (SAND if nm[top] in ('sand', 'red_sand') else TERRA)
    col[h] = top
    for y in range(h - 1, h - 4, -1):
        if nat[col[y]]: col[y] = under if nm[top] not in ('sand', 'red_sand') or y > h - 3 else TERRA
    if nm[top] in ('sand', 'red_sand') and not nat[col[h - 1]]: col[h] = TERRA
    if grassy[top]:
        if air[col[h + 1]] and rng.random() < 0.35: col[h + 1] = R.get('short_grass')
    elif air[col[h + 1]] and rng.random() < 0.02: col[h + 1] = R.get('dead_bush')
    st['바뀐열'] += 1
st['바뀐칸'] = int((V != V0).sum()); st['인공칸변경'] = int(((V != V0) & ART).sum())
dd = lambda A: np.maximum.reduce([np.abs(A - np.roll(A, s, a)) for a in (0, 1) for s in (1, -1)])
S2 = nat[V]; G2 = (V.shape[0] - 1 - np.argmax(S2[::-1], 0)).astype(int)
zr = nd.binary_dilation(ZN, iterations=2)
st['구역 3칸↑단차 전/후'] = [int(((dd(G) >= 3) & zr).sum()), int(((dd(G2) >= 3) & zr).sum())]
T2 = np.take_along_axis(V, G2[None], 0)[0]
c = collections.Counter(nm[t] for t in T2[ZN]); s = sum(c.values()); st['구역 재질 후'] = {a: round(100 * b / s, 1) for a, b in c.most_common(6)}
c = collections.Counter(nm[t] for t in TOP[ZN]); s = sum(c.values()); st['구역 재질 전'] = {a: round(100 * b / s, 1) for a, b in c.most_common(6)}
col_ = {'terracotta': (170, 95, 65), 'grass_block': (80, 150, 60), 'coarse_dirt': (90, 60, 40), 'gravel': (140, 140, 140), 'red_sand': (220, 120, 50), 'sand': (240, 225, 160), 'dirt': (120, 85, 60), 'sandstone': (215, 200, 140), 'stone': (120, 120, 120)}
def paint(TT, GG):
    im = np.full(TT.shape + (3,), 255.0); im[...] = (255, 0, 255)
    nn = np.array(nm, dtype=object)[TT]
    for n, c_ in col_.items(): im[nn == n] = c_
    im[coloured[TT]] = (200, 170, 120)
    gy, gx = np.gradient(GG.astype(float)); im *= np.clip(0.8 - 0.2 * gx - 0.2 * gy, 0.3, 1.3)[..., None]
    return im.clip(0, 255).astype(np.uint8)
a, b = paint(TOP, G), paint(T2, G2)
im = np.concatenate([a, np.zeros((SZ, 6, 3), np.uint8), b], 1)
Image.fromarray(im).resize((im.shape[1] * 2, im.shape[0] * 2), Image.NEAREST).save(WS/'Preview/15-0/사막입구모래_전후.png')
if MODE == 'write': st['쓴청크'] = L.write_box(V, V0, (X0, Z0), log=lambda *a: None)
print(json.dumps(st, ensure_ascii=False))
json.dump(st, open(WS/f'QA/15-0/사막입구모래{"" if MODE == "write" else "_시험"}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
