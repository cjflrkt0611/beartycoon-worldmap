"""14-2 나무 검사(읽기만): 심은 줄기 자리에 원목이 있는지, 길 칸 위 길+5 아래 잎·원목 칸, 종류별 수. 실행: python -I -X utf8 Source/14-2_나무검사.py [base=리전]"""
import sys, json, collections
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
ARG = dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a); BASE = Path(ARG['base']) if 'base' in ARG else L.AR
P = json.load(open(WS/f'QA/14-2/나무_{ARG.get("plan", "write")}.json', encoding='utf8'))['심은나무']
C = np.load(WS/'Editing/14-2/길칸.npz'); X0, Z0 = [int(v) for v in C['origin']]; ROAD, RH = C['ROAD'], C['RH']
st = collections.Counter(); TILE = 512
by = collections.defaultdict(list)
for t in P: by[(t['x'] // TILE, t['z'] // TILE)].append(t)
for (a, b), lst in by.items():
    V, (vx, vz) = L.read_box(a * TILE, b * TILE, a * TILE + TILE - 1, b * TILE + TILE - 1, base=BASE); N = io.REG.names
    for t in lst:
        sub = V[t['y'] + 64:t['y'] + 67, t['z'] - vz - 3:t['z'] - vz + 4, t['x'] - vx - 3:t['x'] - vx + 4]
        lg = [N[v] for v in np.unique(sub) if N[v].endswith(('_log', '_wood'))]
        n = lg[0] if lg else 'air'
        st['줄기있음' if lg else '줄기없음'] += 1
        st[f'{t["area"]}_{n.replace("_log", "").replace("_wood", "")}'] += 1
    tr = np.array([n.endswith(('_leaves', '_log', '_wood')) for n in N])[V]
    sub = ROAD[max(b * TILE - Z0, 0):b * TILE - Z0 + V.shape[1], max(a * TILE - X0, 0):a * TILE - X0 + V.shape[2]]
    zs, xs = np.nonzero(sub)
    for z, x in zip(zs.tolist(), xs.tolist()):
        wz, wx = z + max(b * TILE - Z0, 0) + Z0, x + max(a * TILE - X0, 0) + X0
        if not (vz <= wz < vz + V.shape[1] and vx <= wx < vx + V.shape[2]): continue
        y = int(RH[wz - Z0, wx - X0]) + 64
        if tr[y + 1:y + 6, wz - vz, wx - vx].any(): st['길위_머리높이_나무칸열'] += 1
    del V
print(json.dumps(dict(st), ensure_ascii=False))
json.dump(dict(st), open(WS/f'QA/14-2/나무검사{"_" + ARG["tag"] if "tag" in ARG else ""}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
