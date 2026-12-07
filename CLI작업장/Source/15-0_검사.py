"""15-0 공통 검사(읽기만): 정본을 백업과 비교.
건물 상자별 바뀐 칸, 물 샘 후보(물 옆 빈칸 + 그 아래도 빈칸), 바뀐 열 중 뜬 블록, 바뀐 열 이웃 높이 차 4 이상, 자작.
실행: python -I CLI작업장/Source/15-0_검사.py <백업폴더(백업/15-0/아래)> x0 z0 x1 z1 → QA/15-0/<백업폴더>_검사.json"""
import sys, json, gzip, collections
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
name = sys.argv[1]; BK = WS/'백업/15-0'/name/'region'
gx0, gz0, gx1, gz1 = map(int, sys.argv[2:6])
_, root = io.parse(gzip.decompress((L.AW/'data/bt_place/command_storage.dat').read_bytes()))
BOX = []
for e in root['data'][1]['contents'][1]['s'][1]['log'][1][1]:
    if 'box' in e: BOX.append((e['label'][1], {k: io.gint(e['box'][1], k) for k in ('x1', 'y1', 'z1', 'x2', 'y2', 'z2')}))
st = collections.Counter(); boxch = collections.Counter(); spots = collections.defaultdict(list)
for tz in range(gz0, gz1 + 1, 256):
    for tx in range(gx0, gx1 + 1, 256):
        x1, z1 = min(tx + 255, gx1), min(tz + 255, gz1)
        V, (X0, Z0) = L.read_box(tx, tz, x1, z1); B, _ = L.read_box(tx, tz, x1, z1, base=BK); N = io.REG.names
        D = V != B
        if not D.any(): continue
        st['바뀐칸'] += int(D.sum())
        for lab, b in BOX:
            a1, a2, c1, c2 = max(b['x1'], X0) - X0, min(b['x2'], X0 + V.shape[2] - 1) - X0, max(b['z1'], Z0) - Z0, min(b['z2'], Z0 + V.shape[1] - 1) - Z0
            if a1 > a2 or c1 > c2: continue
            n = int(D[b['y1'] + 64:b['y2'] + 65, c1:c2 + 1, a1:a2 + 1].sum())
            if n: boxch[lab] += n
        air = np.array([n in ('air', 'cave_air') for n in N])[V]
        wat = np.array([n == 'water' for n in N])[V]
        plant = np.array([n in ('short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'lily_pad', 'seagrass', 'tall_seagrass', 'leaf_litter', 'wildflowers', 'sugar_cane', 'kelp', 'kelp_plant') or n.endswith(('_leaves', '_log', 'tulip', 'flower', 'orchid')) for n in N])[V]
        solid = ~air & ~wat & ~plant
        col = D.any(0)
        # 물 샘: 바뀐 열 둘레의 물 칸 옆이 빈칸이고 그 아래도 빈칸
        for dz, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            nb_air = np.roll(np.roll(air, -dz, 1), -dx, 2)
            nb_below = np.roll(np.roll(np.roll(air, 1, 0), -dz, 1), -dx, 2)
            m = wat & nb_air & nb_below
            m[:, [0, -1], :] = False; m[:, :, [0, -1]] = False
            m &= np.roll(np.roll(col, -dz, 0), -dx, 1)[None] | col[None]
            st['물샘_후보'] += int(m.sum())
            for y, z, x in list(zip(*np.nonzero(m)))[:3]: spots['물샘'].append((int(X0 + x), int(y - 64), int(Z0 + z)))
        # 뜬 블록: 바뀐 열에서 아래·위가 빈칸인 고체(지상 Y60 이상)
        fl = solid & np.roll(air, 1, 0) & np.roll(air, -1, 0) & col[None]
        fl[:124] = False
        st['뜬블록'] += int(fl.sum())
        for y, z, x in list(zip(*np.nonzero(fl)))[:3]: spots['뜬블록'].append((int(X0 + x), int(y - 64), int(Z0 + z)))
        # 땅 높이(맨 위 고체·물 아님)
        top = (solid.shape[0] - 1 - np.argmax(solid[::-1], 0)).astype(int)
        for ax in (0, 1):
            dd = np.abs(np.diff(top, axis=ax)); cc = col[1:, :] | col[:-1, :] if ax == 0 else col[:, 1:] | col[:, :-1]
            st['이웃차4이상_바뀐열'] += int(((dd >= 4) & cc).sum())
        bt = np.array([n.startswith('birch_') for n in N])
        st['자작_새로'] += int((bt[V] & ~bt[B]).sum())
        st['물칸_전후차'] += int(wat.sum()) - int(np.array([n == 'water' for n in N])[B].sum())
out = dict(st=st, 건물상자_바뀐칸=boxch, 자리=spots)
print(json.dumps(out, ensure_ascii=False))
(WS/'QA/15-0').mkdir(parents=True, exist_ok=True)
json.dump(out, open(WS/f'QA/15-0/{name}_검사.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
