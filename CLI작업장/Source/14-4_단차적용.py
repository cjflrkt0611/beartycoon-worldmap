"""14-4 고원 하단 잔물결 다듬기 적용: Editing/14-4/설계.npz 의 D(열마다 땅 높이 변화)를 리전에 얹음.
열마다: 윗땅 4층(풀·흙)을 통째로 D만큼 옮기고, 올릴 땐 그 밑을 원래 밑층 블록으로 메우고 내릴 땐 위를 비움.
땅 위 풀·눈·덤불은 같은 D로, 나무(줄기·잎)는 6칸 안 줄기가 있으면 그 줄기 열의 D로 통째로(없으면 자기 열 D).
실행: python -I -X utf8 Source/14-4_단차적용.py base=<리전폴더> [write]  (base 없이 쓰지 않음)"""
import sys, json, time, subprocess
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
ARG = dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a)
BASE = Path(ARG['base']); WRITE = 'write' in sys.argv
if WRITE and BASE.resolve() == Path(L.AR).resolve() and 'javaw.exe' in subprocess.run(['tasklist'], capture_output=True, text=True, errors='replace').stdout.lower():
    sys.exit('게임(javaw)이 켜져 있어 쓰지 않음')
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
s = np.load(WS/'Editing/14-4/설계.npz'); D = s['D'].astype(int); X0 = int(s['X0']); Z0 = int(s['Z0'])
h = np.load(WS/'Editing/14-4/높이.npz', allow_pickle=True); HG = h['H'].astype(int); TR = h['TRUNK']
dist, idx = nd.distance_transform_edt(~TR, return_indices=True)
DT = np.where(dist <= 6, D[idx[0], idx[1]], D)
todo = (D != 0) | (DT != 0)
SOFT = ('short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'snow', 'leaf_litter', 'wildflowers', 'firefly_bush', 'dandelion', 'poppy', 'cornflower', 'oxeye_daisy',
        'azure_bluet', 'allium', 'pink_petals', 'moss_carpet', 'short_dry_grass', 'tall_dry_grass', 'sweet_berry_bush', 'dead_bush', 'vine', 'glow_lichen', 'lily_of_the_valley', 'blue_orchid',
        'red_tulip', 'orange_tulip', 'white_tulip', 'pink_tulip', 'brown_mushroom', 'red_mushroom', 'open_eyeblossom', 'closed_eyeblossom', 'pale_moss_carpet', 'cactus_flower')
NAT = ('stone', 'dirt', 'grass_block', 'andesite', 'diorite', 'granite', 'tuff', 'gravel', 'coarse_dirt', 'calcite', 'podzol', 'rooted_dirt', 'deepslate',
       'snow_block', 'moss_block', 'clay', 'sand', 'mud', 'dirt_path', 'packed_mud', 'red_sand', 'sandstone', 'terracotta', 'mycelium', 'farmland', 'cobblestone', 'mossy_cobblestone', 'water',
       'powder_snow', 'ice', 'packed_ice', 'copper_ore', 'coal_ore', 'iron_ore', 'smooth_basalt', 'dripstone_block', 'cobbled_deepslate')
st = dict(열=0, 올림칸=0, 내림칸=0, 나무칸=0, 높이어긋남=0, 인공겹침=0); TS = 192
for tz in range(0, D.shape[0], TS):
    for tx in range(0, D.shape[1], TS):
        sub = todo[tz:tz + TS, tx:tx + TS]
        if not sub.any(): continue
        V, (vx, vz) = L.read_box(X0 + tx, Z0 + tz, X0 + tx + sub.shape[1] - 1, Z0 + tz + sub.shape[0] - 1, base=BASE); V0 = V.copy()
        N = io.REG.names; base_n = [n.split('[')[0] for n in N]
        soft = np.array([n in SOFT for n in base_n])
        nat = np.array([n in NAT for n in base_n]); tree = np.array([n.endswith(('_log', '_leaves', '_wood')) for n in base_n])
        AIR = io.AIR; DIRT = io.REG.get('dirt')
        for k, j in zip(*np.nonzero(sub)):
            gz, gx = tz + k, tx + j; d = int(D[gz, gx]); dt = int(DT[gz, gx]); h0 = int(HG[gz, gx])
            if h0 < -100: continue
            z, x = Z0 + gz - vz, X0 + gx - vx
            col = V0[:, z, x]; y0 = h0 + 64
            if not nat[col[y0]]: st['높이어긋남'] += 1; continue
            new = col.copy()
            if d:
                below = col[y0 - 4] if nat[col[y0 - 4]] else DIRT
                new[y0 + 1 + min(d, 0):] = AIR
                new[y0 - 3 + d:y0 + 1 + d] = col[y0 - 3:y0 + 1]
                if d > 0: new[y0 - 3:y0 - 3 + d] = below
                st['올림칸' if d > 0 else '내림칸'] += abs(d)
            else:
                new[y0 + 1:] = AIR
            top = y0 + d
            ab = np.nonzero(~(soft[col[y0 + 1:]] | tree[col[y0 + 1:]]) & (col[y0 + 1:] != AIR))[0]
            ya = (y0 + 1 + ab[0] - 3) if len(ab) else 999                      # 열에 인공 블록(다리 등)이 있으면 그 3칸 아래부터 위는 통째로 제자리(14-4 2차 검토: 다리 통나무)
            for y in np.nonzero(col[y0 + 1:] != AIR)[0] + y0 + 1:          # 풀·눈·덤불·나무만 옮김. 인공 블록(높이 뜬 다리 등)은 제자리(14-4 검토: 다리 8개가 물결)
                v = col[y]
                if y >= ya or not (soft[v] or tree[v]):
                    if y > top and new[y] == AIR: new[y] = v
                    else: st['인공겹침'] += 1
                    continue
                ny = y + (dt if tree[v] else d)
                if top < ny < 384 and new[ny] == AIR:
                    new[ny] = v; st['나무칸'] += int(tree[v] and dt != d)
            V[:, z, x] = new; st['열'] += 1
        if WRITE: L.write_box(V, V0, (vx, vz), base=BASE, log=lambda *a: None)
        log('타일', tz, tx, st)
json.dump(st, open(WS/'QA/14-4/적용.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
log('끝', st)
