"""15-0 가운데 들 확인 /tp: 자리마다 입구 앞(기계는 깨진 판 입구 쪽) 설치 범위 밖 6칸 땅 위, 정본에서 읽은 설 수 있는 높이(읽기만)."""
import sys, json, importlib.util
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
spec = importlib.util.spec_from_file_location('inst', WS/'Source/15-0_가운데들설치.py'); sys.argv = ['x', 'none', '__n__']
inst = importlib.util.module_from_spec(spec); spec.loader.exec_module(inst)
R = json.load(open(WS/'QA/15-0/가운데들설치.json', encoding='utf8')); out = []
for rec in R['자리']:
    tag = rec['자리']; key = tag.rsplit('_', 1)[0] if tag[-1].isdigit() else tag
    cells = inst.design(key, rec['돌림']); fx, fz = inst.rot(-1, 0, rec['돌림']) if key == 'cen_machine' else inst.rot(0, 1, rec['돌림'])
    reach = max((c[0] * fx + c[2] * fz) for c in cells if c[1] >= -1 and c[3] not in ('air', 'cave_air'))
    if key == 'cen_machine': reach = 20
    x, z = rec['x'] + fx * (reach + 6), rec['z'] + fz * (reach + 6)
    V, (X0, Z0) = L.read_box(x - 1, z - 1, x + 1, z + 1); nm = [n.split('[')[0].replace('minecraft:', '') for n in io.REG.names]
    soft = np.array([n in ('air', 'cave_air') or n in inst.THINN or n.endswith(('_leaves', 'tulip', '_flower')) for n in nm])
    col = V[:, z - Z0, x - X0]; y = 383 - int(np.argmax(~soft[col][::-1]))
    out.append(dict(자리=tag, tp=f'/tp {x} {y - 64 + 1} {z}', 바라볼곳=[rec['x'], rec['z']], 발밑=nm[col[y]]))
    print(out[-1], flush=True)
json.dump(out, open(WS/'QA/15-0/가운데들_tp.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
