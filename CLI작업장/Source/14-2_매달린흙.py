"""14-2 보정: 바람 다시 놓기 때 넣은 받침 흙·돌 가운데 밑이 빈 줄(매달린 흙)을 백업 값으로 되돌림. 바람 건물 상자(ex) 안만.
실행: python -I -X utf8 Source/14-2_매달린흙.py [plan|write]"""
import sys, gzip, json, subprocess
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'
if MODE == 'write' and 'javaw.exe' in subprocess.run(['tasklist'], capture_output=True, text=True, errors='replace').stdout.lower(): sys.exit('게임 켜짐')
BK = WS/'백업/14-2/정본_바람길전/region'
_, root = io.parse(gzip.decompress((L.AW/'data/bt_place/command_storage.dat').read_bytes()))
src = (WS/'Source/14-2_바람다시놓기.py').read_text(encoding='utf8'); g = {'__file__': str(WS/'Source/14-2_바람다시놓기.py'), '__name__': 'x'}
exec(compile(src[:src.index('# ---------------------------------------------------------------- 설치 기록')], 'h', 'exec'), g)
import json
MENU = {m['n']: m['stem'] for m in json.load(open(WS/'Editing/08-0_설치팩/목록.json', encoding='utf8'))}
tot = 0; per = {}; fixed = 0
for i, e in enumerate(root['data'][1]['contents'][1]['s'][1]['log'][1][1]):
    if 's17' not in e: continue
    b = {k: int.from_bytes(v[1], 'big', signed=True) for k, v in e['ex'][1].items()}
    V, (vx, vz) = L.read_box(b['x1'], b['z1'], b['x2'], b['z2']); V0 = V.copy()
    B, _ = L.read_box(b['x1'], b['z1'], b['x2'], b['z2'], base=BK)
    nm = io.REG.names
    cells = g['cells_of'](g['SCH']/f"{MENU[e['n'][1]]}.schem", (io.gint(e, 'x'), io.gint(e, 'y'), io.gint(e, 'z')), io.gint(e, 'r') % 4, io.gint(e, 'm'))
    nm = io.REG.names
    design = np.zeros(V.shape, bool)
    for (x, y, z, v, a) in cells:
        if not a and 0 <= z - vz < V.shape[1] and 0 <= x - vx < V.shape[2]:
            design[y + 64, z - vz, x - vx] = True
            if V[y + 64, z - vz, x - vx] != v and nm[V[y + 64, z - vz, x - vx]] != nm[v]: V[y + 64, z - vz, x - vx] = v; fixed += 1   # 설계 칸 되살림
    nm = io.REG.names
    fillb = np.array([n in ('dirt', 'stone') for n in nm]); air = np.array([n in ('air', 'cave_air') for n in nm])
    new = fillb[V] & (V != B) & ~design                                   # 이번에 넣은 흙·돌(설계 칸 뺌)
    n = 0
    zs, xs = np.nonzero(new.any(0))
    for z, x in zip(zs.tolist(), xs.tolist()):
        col = V[:, z, x]; nc = new[:, z, x]
        ys = np.nonzero(nc)[0]
        # 아래에서부터 이어진 새 칸 묶음마다: 묶음 맨 밑 바로 아래가 빈칸이면 묶음 전체를 백업 값으로
        runs = np.split(ys, np.nonzero(np.diff(ys) != 1)[0] + 1)
        for r in runs:
            lo = r.min()
            if lo > 0 and air[col[lo - 1]]:
                col[r] = B[r, z, x]; n += len(r)
    if n or (V != V0).any():
        per[i] = n; tot += n
        if MODE == 'write': L.write_box(V, V0, (vx, vz), log=lambda *a: None)
print('되돌린 칸', tot, per, '되살린 설계 칸', fixed)
