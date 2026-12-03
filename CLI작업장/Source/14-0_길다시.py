"""14-0 수정(12/03 게임 확인 1·2·3·5·7번):
 - 지울 길(경유지·탑 본채 가지, 길_남김.npz REMOVE) → 잔디(+풀 35%), 그 자리 반블록·계단·쌓은 돌은 걷음
 - 남길 길(KEEP) 다시 칠하기: 마을 안(마을 건물 둘레 30칸 + 중앙 40칸) = 돌벽돌, 한 칸 오르는 곳 = 돌벽돌 계단(낮은 칸 위, 높은 쪽을 봄)
                              마을 밖 = 흙길. 희미함(풀 틈)은 그대로, 닳은 땅 섞임은 없앰(재질 2종·1종)
 - 길 높이: 이웃 길 칸 차 2 이상이면 낮은 칸을 올려 1로, 한 칸 구덩이(이웃 길 칸이 모두 더 높음)는 메움
 - 지면 한 칸 구덩이(로비 고원, 건물 상자·물·밭·길 밖, 네 이웃이 모두 1칸↑ 높음) → 메움(잔디)
 - 길 위 머리 공간(1–3칸) 잎·울타리 걷음
실행: python -I CLI작업장/Source/14-0_길다시.py [plan|write]"""
import sys, json, gzip, math, subprocess, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'
if MODE == 'write' and 'javaw.exe' in subprocess.run(['tasklist'], capture_output=True, text=True, errors='replace').stdout.lower(): sys.exit('게임이 켜져 있음')
R = np.load(WS/'Editing/14-0/길.npz'); RX0, RZ0 = [int(v) for v in R['origin']]
K = np.load(WS/'Editing/14-0/길_남김.npz'); KEEP, REMOVE = K['KEEP'].copy(), K['REMOVE']
RH = R['RH'].astype(np.int32).copy(); G = R['G']; BOXM, wet, farm, RING = R['BOXM'], R['wet'], R['farm'], R['RING']
SZ, SX = KEEP.shape
CX, CZ = 3070, 3219
spec_rd = WS/'Source/14-0_길시안.py'
import importlib.util
spec = importlib.util.spec_from_file_location('rd', spec_rd); rd = importlib.util.module_from_spec(spec); spec.loader.exec_module(rd)
GAP = rd.GAP | False
st = collections.Counter()
# ---------------------------------------------------------------- 마을 안 범위
QB = json.load(open(WS/'QA/14-0/조사.json', encoding='utf8'))['건물']
OUTERW = ('진입로', '거석', '야영지', '마굿간', '아치', '우물')
VB = np.zeros((SZ, SX), bool)
for b_ in QB:
    bb = b_['box']
    if any(w in b_['label'] for w in OUTERW) or b_['label'] == '탑 본채': continue
    if math.hypot((bb['x1']+bb['x2'])/2 - CX, (bb['z1']+bb['z2'])/2 - CZ) > 260: continue
    VB[max(bb['z1']-RZ0, 0):bb['z2']-RZ0+1, max(bb['x1']-RX0, 0):bb['x2']-RX0+1] = True
zz, xx = np.mgrid[0:SZ, 0:SX]
VZ = (nd.distance_transform_edt(~VB) <= 30) | (np.hypot(xx + RX0 - CX, zz + RZ0 - CZ) <= 40)
st['마을안_길칸'] = int((KEEP & VZ).sum()); st['마을밖_길칸'] = int((KEEP & ~VZ).sum())
# ---------------------------------------------------------------- 길 높이 다듬기(차 2↑, 한 칸 구덩이)
extra = KEEP & (RH == 0)
for it in range(30):
    ch = 0
    for dz, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
        nb = np.roll(np.roll(RH, -dz, 0), -dx, 1); nk = np.roll(np.roll(KEEP, -dz, 0), -dx, 1)
        low = KEEP & nk & (nb - RH >= 2)
        RH[low] += 1; ch += int(low.sum())
    if not ch: break
    st['길_차2_올린칸'] += ch
for it in range(5):
    nbs = []; cnt = np.zeros((SZ, SX), np.int32); mn = np.full((SZ, SX), 10**6, np.int64)
    for dz, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
        nb = np.roll(np.roll(RH, -dz, 0), -dx, 1); nk = np.roll(np.roll(KEEP, -dz, 0), -dx, 1)
        cnt += (nk & (nb > RH)); mn = np.where(nk, np.minimum(mn, nb), mn)
        cnt -= 0
    nkc = sum(np.roll(np.roll(KEEP, -dz, 0), -dx, 1).astype(int) for dz, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)))
    pit = KEEP & (cnt == nkc) & (nkc >= 2)
    if not pit.any(): break
    RH[pit] = mn[pit]; st['길_한칸구덩이_메움'] += int(pit.sum())
# ---------------------------------------------------------------- 칠하기(타일)
S = lambda n, **p: io.REG.get(n, **p)
SB, DP, GR, DI = S('stone_bricks'), S('dirt_path'), S('grass_block', snowy='false'), S('dirt')
STAIR = lambda f: S('stone_brick_stairs', facing=f, half='bottom', shape='straight', waterlogged='false')
DIRS = {'east': (0, 1), 'west': (0, -1), 'south': (1, 0), 'north': (-1, 0)}
ROADBLK = ('stone_bricks', 'cracked_stone_bricks', 'mossy_stone_bricks', 'cobblestone', 'mossy_cobblestone', 'gravel', 'coarse_dirt', 'rooted_dirt', 'dirt_path', 'andesite', 'moss_block')
rr = np.random.default_rng(1406).random((SZ, SX))
PLANTS = ['short_grass'] * 5 + ['fern', 'dandelion', 'poppy']
for tz in range(RZ0, RZ0+SZ, 512):
    for tx in range(RX0, RX0+SX, 512):
        x1, z1 = min(tx+511, RX0+SX-1), min(tz+511, RZ0+SZ-1)
        V, (X0, Z0) = L.read_box(tx, tz, x1, z1); V0 = V.copy(); N = io.REG.names
        zi, xi = Z0 - RZ0, X0 - RX0; hh, ww = min(V.shape[1], SZ-zi), min(V.shape[2], SX-xi)
        def gl(a): o = np.zeros(V.shape[1:], a.dtype); o[:hh, :ww] = a[zi:zi+hh, xi:xi+ww]; return o
        keep, rem, rh, vz, gap, box = gl(KEEP), gl(REMOVE), gl(RH), gl(VZ), gl(GAP), gl(BOXM)
        N = io.REG.names
        isroadish = np.array([n in ROADBLK or n.endswith(('_slab', '_stairs')) for n in N])
        soft = np.array([n in ('air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'bush', 'dandelion', 'poppy', 'cornflower', 'oxeye_daisy', 'azure_bluet', 'wildflowers', 'leaf_litter') or n.endswith(('_leaves', '_fence', 'tulip')) for n in N])
        solidl = np.array([not (n in ('air', 'cave_air', 'water', 'short_grass', 'tall_grass', 'fern', 'bush', 'dandelion', 'poppy', 'wildflowers', 'leaf_litter', 'cornflower', 'oxeye_daisy')
                               or n.endswith(('_leaves', 'tulip', '_fence'))) for n in N])
        # 1) 지울 길 → 잔디
        zs, xs = np.nonzero(rem & ~box)
        for z, x in zip(zs.tolist(), xs.tolist()):
            col = V[:, z, x]
            top = 383 - int(np.argmax(solidl[col][::-1]))
            # 위쪽 길 덧블록(반블록·계단·쌓은 조약돌) 걷기: 맨 위부터 길 재질이면 내려감(최대 3)
            y = top
            for _ in range(3):
                if N[col[y]].endswith(('_slab', '_stairs')) or (N[col[y]] in ('cobblestone',) and N[col[y-1]] in ROADBLK + ('cobblestone',)):
                    col[y] = io.AIR; y -= 1
                else: break
            if isroadish[col[y]] or N[col[y]] in ('dirt', 'grass_block'):
                col[y] = GR
                if rr[z + zi, x + xi] < 0.35 and col[y+1] == io.AIR: col[y+1] = S(PLANTS[int(rr[z + zi, x + xi] * 100) % len(PLANTS)])
                st['지운길_잔디칸'] += 1
            V[:, z, x] = col
        # 2) 남길 길
        zs, xs = np.nonzero(keep & ~box)
        for z, x in zip(zs.tolist(), xs.tolist()):
            col = V[:, z, x]; y = int(rh[z, x]) + 64
            if rh[z, x] == 0:                                     # 보정2로 이은 칸: 지금 땅 높이
                y = 383 - int(np.argmax(solidl[col][::-1]))
                while isroadish[col[y]] and N[col[y]].endswith(('_slab', '_stairs')): y -= 1
                rh[z, x] = y - 64
            for k in range(1, 6):                                  # 위 덧블록·풀·잎 걷음
                if isroadish[col[y+k]] or soft[col[y+k]] or N[col[y+k]] in ('cobblestone', 'dirt', 'grass_block'): col[y+k] = io.AIR
                else: break
            below = col[y-3:y]
            col[y-3:y] = np.where(soft[below], DI, below)
            if gap[z, x]: col[y] = GR
            else: col[y] = SB if vz[z, x] else DP
            V[:, z, x] = col; st['다시칠한칸'] += 1
        # 3) 마을 안 계단(낮은 칸 위, 높은 이웃 쪽을 봄)
        for z, x in zip(zs.tolist(), xs.tolist()):
            if not vz[z, x]: continue
            for f, (dz, dx) in DIRS.items():
                z2, x2 = z+dz, x+dx
                if 0 <= z2 < V.shape[1] and 0 <= x2 < V.shape[2] and keep[z2, x2] and rh[z2, x2] == rh[z, x] + 1:
                    V[int(rh[z, x]) + 65, z, x] = STAIR(f); st['돌벽돌계단'] += 1; break
        # 4) 지면 한 칸 구덩이(로비 고원 길 밖)
        g2 = 383 - np.argmax(solidl[V][::-1], 0)
        nb = [np.roll(np.roll(g2, -dz, 0), -dx, 1) for dz, dx in ((0, 1), (1, 0), (0, -1), (-1, 0))]
        mnn = np.minimum.reduce(nb)
        pit = (mnn - g2 >= 1) & ~keep & ~gl(wet) & ~gl(farm) & ~box & ~nd.binary_dilation(box, iterations=2) & (g2 >= 160 + 64)
        pit[[0, -1], :] = False; pit[:, [0, -1]] = False
        topn = np.array(N)[np.take_along_axis(V, g2[None].astype(np.int64), 0)[0]]
        pit &= np.isin(topn, ['grass_block', 'dirt', 'coarse_dirt', 'podzol', 'stone', 'andesite', 'moss_block'])
        zs, xs = np.nonzero(pit)
        for z, x in zip(zs.tolist(), xs.tolist()):
            col = V[:, z, x]; a, b = int(g2[z, x]), int(mnn[z, x])
            col[a] = DI; col[a+1:b] = DI; col[b] = GR
            if col[b+1] != io.AIR and soft[col[b+1]]: pass
            V[:, z, x] = col; st['지면_한칸구덩이_메움'] += 1
        # 5) 길 위 머리 공간
        zs, xs = np.nonzero(keep)
        for z, x in zip(zs.tolist(), xs.tolist()):
            y = int(rh[z, x]) + 64
            for k in range(2, 5):
                if N[V[y+k, z, x]].endswith(('_leaves', '_fence')): V[y+k, z, x] = io.AIR; st['머리공간_걷음'] += 1
        D = V != V0; st['바뀐칸'] += int(D.sum())
        if MODE == 'write' and D.any(): L.write_box(V, V0, (X0, Z0), log=lambda *a: None)
print(dict(st), MODE)
import json as _j
_j.dump(dict(st), open(WS/f'QA/14-0/수정_길다시{"" if MODE == "write" else "_시험"}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
if MODE == 'write':
    out = dict(R); out['ROAD'] = KEEP; out['RH'] = RH; out['VZ'] = VZ
    np.savez_compressed(WS/'Editing/14-0/길.npz', **out)
