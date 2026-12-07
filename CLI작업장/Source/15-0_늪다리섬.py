"""15-0 (12/07 사용자 그림 2 "늪지대 다리를 지우고 섬의 형태로 늪지대의 통일성"):
① 돌다리(x1882–1947, z4426–4434, 돌벽돌·조약돌)를 걷음: 수면 Y66 위는 빈칸, 아래는 물.
② 다리에서 동쪽으로 이어진 곧은 둑(윗면 Y72 평평, 폭 약 20칸, x1950–2250)을 늪 섬 사슬로: 낮은 잡음 덩이로
   섬 4–6개(높이 Y67–70, 가장자리 진흙)로 나누고 사이를 물(바닥 Y63–65)로. 섬 덩이는 둑 밖 얕은 물(깊이 3 이하)로 조금 번질 수 있음.
③ 둑 위 길·풀·나무는 낮춘 열에서 걷음.
실행: python -I CLI작업장/Source/15-0_늪다리섬.py [plan|write]"""
import sys, json, subprocess, collections, importlib.util
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'
if MODE == 'write' and 'javaw.exe' in subprocess.run(['tasklist'], capture_output=True, text=True, errors='replace').stdout.lower(): sys.exit('게임이 켜져 있음')
st = collections.Counter()
BX = (1860, 4350, 2300, 4480)
V, (X0, Z0) = L.read_box(*BX); V0 = V.copy()
WATER = io.REG.get('water', level='0'); AIR = io.AIR
GR, DI, MUD, CL = io.REG.get('grass_block', snowy='false'), io.REG.get('dirt'), io.REG.get('mud'), io.REG.get('clay')
N = io.REG.names
nm = [n.split('[')[0].split(':')[-1] for n in N]
lut = lambda f: np.array([bool(f(n)) for n in nm])
NATS = {'grass_block', 'mud', 'dirt', 'coarse_dirt', 'stone', 'andesite', 'sand', 'gravel', 'clay', 'moss_block', 'podzol', 'rooted_dirt', 'muddy_mangrove_roots', 'packed_mud', 'deepslate', 'tuff', 'diorite', 'granite', 'sandstone', 'dirt_path'}
nat = lut(lambda n: n in NATS or n.endswith('_ore')); air = lut(lambda n: n in ('air', 'cave_air')); wat = lut(lambda n: n in ('water',))
plant = lut(lambda n: n in ('short_grass', 'tall_grass', 'fern', 'large_fern', 'lily_pad', 'seagrass', 'tall_seagrass', 'sugar_cane', 'vine', 'bush', 'leaf_litter', 'firefly_bush', 'moss_carpet', 'mangrove_propagule', 'blue_orchid', 'dandelion', 'poppy', 'wildflowers', 'pink_petals') or n.endswith(('tulip', '_sapling')))
tree = lut(lambda n: n.endswith(('_leaves', '_log', '_wood')) or n == 'mangrove_roots')
brg = lut(lambda n: n in ('stone_bricks', 'cobblestone', 'mossy_stone_bricks', 'stone_brick_slab', 'stone_brick_stairs', 'stone_brick_wall', 'cobblestone_wall', 'mossy_stone_brick_slab'))
ART = ~(nat | air | wat | plant | tree)[V]; ART[:64 + 55] = False
SZ, SX = V.shape[1:]
zz, xx = np.mgrid[Z0:Z0 + SZ, X0:X0 + SX]
# ① 다리
BR = (xx >= 1880) & (xx <= 1949) & (zz >= 4424) & (zz <= 4436)
for z, x in zip(*np.nonzero(BR)):
    col = V[:, z, x]
    for y in range(64 + 55, 64 + 90):
        if brg[col[y]]:
            col[y] = WATER if y <= 64 + 66 and (wat[col[y - 1]] or brg[col[y - 1]] or wat[V[y, max(z - 3, 0), x]] or wat[V[y, min(z + 3, SZ - 1), x]]) else AIR
            st['다리칸'] += 1
# 다리 밑 물기둥 채움 검사: 다리 아래 빈칸이 물 높이 아래면 물로
for z, x in zip(*np.nonzero(BR)):
    col = V[:, z, x]
    for y in range(64 + 55, 64 + 67):
        if air[col[y]] and any(wat[V[y, z + dz, x + dx]] for dz, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)) if 0 <= z + dz < SZ and 0 <= x + dx < SX):
            col[y] = WATER; st['다리밑물'] += 1
# ② 둑
S = nat[V]; G = (V.shape[0] - 1 - np.argmax(S[::-1], 0)).astype(int) - 64
wcol = wat[V][64 + 66]
land = ~wcol
zone = (xx >= 1966) & (xx <= 2250) & (zz >= 4378) & (zz <= 4458)
top_ = zone & land & (G >= 71) & (G <= 76)
lab, n = nd.label(top_); s_ = nd.sum(top_, lab, range(1, n + 1)); top_ = np.isin(lab, np.nonzero(s_ >= 300)[0] + 1)
dike = zone & land & nd.binary_dilation(top_, iterations=4) & (G >= 68)
def nz(sig, seed):
    a = nd.gaussian_filter(np.random.default_rng(seed).standard_normal((SZ, SX)), sig); return a / (a.std() + 1e-9)
g1 = nd.gaussian_filter1d(np.random.default_rng(84).standard_normal(SX), 13); g1 /= g1.std()
xi = np.clip(np.round(np.arange(SX)[None, :] + 22 * nz(14, 85)), 0, SX - 1).astype(int)
F = 1.1 * g1[xi] + 0.55 * nz(6, 82)
wW = np.clip((xx - 1966 + 12 * nz(9, 86)) / 28.0, 0, 1)
dWat = nd.distance_transform_edt(~wcol)
bed = np.zeros((SZ, SX), int)
core = nd.binary_dilation(dike, iterations=6)
for z, x in zip(*np.nonzero(core & wcol)):
    col = V[:, z, x]; y = 64 + 66
    while wat[col[y]] and y > 64 + 40: y -= 1
    bed[z, x] = y - 64
shallow = core & wcol & (bed >= 63)
isl = (dike & ((F > 0.05) | (wW < 1))) | (shallow & (F > 1.1) & (wW >= 1))
isl = nd.binary_opening(isl, iterations=2)
lab, n = nd.label(isl); s_ = nd.sum(isl, lab, range(1, n + 1)); isl = np.isin(lab, np.nonzero(s_ >= 40)[0] + 1)
dE = nd.distance_transform_edt(isl | (land & ~dike & ~zone))
Hn = np.where(isl, 66 + np.clip(np.round(1 + 0.9 * dE ** 0.6 + 0.7 * nz(5, 83)), 1, 4).astype(int), 0)
lower = dike & ~isl & (dWat <= 12)     # 물에 가까운 틈 → 물
flat = dike & ~isl & ~lower            # 물에서 먼 틈 → 낮은 진흙땅 Y67
reshape = dike & isl
grow = isl & ~dike
st['둑열'] = int(dike.sum()); st['섬열'] = int(isl.sum()); st['물로'] = int(lower.sum()); st['새땅'] = int(grow.sum())
st['섬수'] = int(nd.label(isl)[1]); st['낮은땅'] = int(flat.sum())
def clear_above(col, y0):
    for y in range(y0, 64 + 110):
        if not air[col[y]]:
            if plant[col[y]] or tree[col[y]] or nat[col[y]] or wat[col[y]]: col[y] = AIR
        # 인공은 건드리지 않음
for z, x in zip(*np.nonzero(lower | reshape | grow | flat)):
    col = V[:, z, x]
    if ART[:, z, x].any(): st['인공열_건너뜀'] += 1; continue
    if lower[z, x]:
        b = 63 + (1 if F[z, x] > -0.9 else 0)
        for y in range(64 + 50, 64 + b + 1):
            if not nat[col[y]]: col[y] = DI
        col[64 + b] = MUD if F[z, x] > -0.8 else CL
        for y in range(64 + b + 1, 64 + 67): col[y] = WATER
        clear_above(col, 64 + 67)
    else:
        h = int(Hn[z, x]) if isl[z, x] else 67
        h = int(round(G[z, x] * (1 - wW[z, x]) + h * wW[z, x]))
        for y in range(64 + 50, 64 + h): col[y] = DI if y > 64 + h - 4 else (col[y] if nat[col[y]] else DI)
        edge = (dE[z, x] <= 2.2 + 0.8 * F[z, x]) or not isl[z, x]
        col[64 + h] = MUD if edge else GR
        clear_above(col, 64 + h + 1)
# 물 옆 빈칸 막기: 바뀐 열 둘레에서 Y≤66 빈칸이 물과 닿으면 물로
chg = (V != V0).any(0)
for z, x in zip(*np.nonzero(nd.binary_dilation(chg, iterations=1))):
    for y in range(64 + 60, 64 + 67):
        if air[V[y, z, x]] and any(wat[V[y, z + dz, x + dx]] for dz, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)) if 0 <= z + dz < SZ and 0 <= x + dx < SX):
            V[y, z, x] = WATER; st['막은빈칸'] += 1
# 줄기 없는 잎 걷기(바뀐 열 둘레 8칸): 잎 아래 6칸 안에 줄기·잎·땅 없으면
leaf = lut(lambda n: n.endswith('_leaves')); logm = lut(lambda n: n.endswith(('_log', '_wood')))
for z, x in zip(*np.nonzero(nd.binary_dilation(chg, iterations=8))):
    col = V[:, z, x]
    for y in range(64 + 67, 64 + 100):
        if leaf[col[y]] and not any(logm[V[yy, z, x]] or nat[V[yy, z, x]] for yy in range(y - 1, y - 8, -1)):
            if not any(logm[V[yy, zz_, xx_]] for yy in range(y - 4, y + 2) for zz_ in range(max(z - 4, 0), min(z + 5, SZ)) for xx_ in range(max(x - 4, 0), min(x + 5, SX))):
                col[y] = AIR; st['뜬잎'] += 1
st['바뀐칸'] = int((V != V0).sum()); st['인공칸변경_다리외'] = int(((V != V0) & ART & ~brg[V0]).sum())
G2 = (V.shape[0] - 1 - np.argmax(nat[V][::-1], 0)).astype(int) - 64
W2 = wat[V][64 + 66]
lab2, n2 = nd.label(W2); st['물조각수_전'] = int(nd.label(wcol)[1]); st['물조각수_후'] = int(n2)
def top(Gm, Wm):
    im = np.zeros((SZ, SX, 3), np.uint8)
    sh = np.clip((Gm - 60) * 6, 0, 255).astype(np.uint8)
    im[..., 0] = sh // 3; im[..., 1] = 90 + sh // 2; im[..., 2] = sh // 4
    im[Wm] = (50, 110, 210)
    return im
Tm0 = V0[np.clip(G + 64, 0, V.shape[0] - 1), zz - Z0, xx - X0]; Tm1 = V[np.clip(G2 + 64, 0, V.shape[0] - 1), zz - Z0, xx - X0]
a = top(G, wcol); b = top(G2, W2)
a[np.isin(Tm0, [i for i, n_ in enumerate(nm) if n_ == 'mud']) & ~wcol] = (70, 60, 65); b[np.isin(Tm1, [i for i, n_ in enumerate(nm) if n_ == 'mud']) & ~W2] = (70, 60, 65)
a[ART.any(0)] = (150, 150, 150); b[(ART & (V == V0)).any(0) & ~BR] = (150, 150, 150)
im = np.concatenate([a, np.zeros((6, SX, 3), np.uint8), b], 0)
Image.fromarray(im).resize((SX * 2, im.shape[0] * 2), Image.NEAREST).save(WS/'Preview/15-0/늪다리섬_전후.png')
if MODE == 'write': L.write_box(V, V0, (X0, Z0), log=lambda *a: None)
print(json.dumps(st, ensure_ascii=False))
json.dump(st, open(WS/f'QA/15-0/늪다리섬{"" if MODE == "write" else "_시험"}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
