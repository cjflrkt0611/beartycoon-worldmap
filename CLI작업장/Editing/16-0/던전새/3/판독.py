r"""3호 새 자리 '나' 판독(정본 읽기만). 새 자리 상자 x3712–3887, z640–815 와 옛 자리 x4496–4559, z880–943.
→ 판독_새.npz(V, X0, Z0), 판독_옛.npz, names.json(블록 키 목록), 그리고 요약을 찍음.
python -I -X utf8 판독.py"""
import sys, json, gzip, collections
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; WS = HERE.parents[3]; sys.path.insert(0, str(WS / 'Source'))
import b31_io as io, b94_lib as L
print('읽는 곳', L.AR)
V, (X0, Z0) = L.read_box(3712, 640, 3887, 815)
np.savez_compressed(HERE / '판독_새.npz', V=V, X0=X0, Z0=Z0)
V2, (X2, Z2) = L.read_box(4496, 880, 4559, 943)
np.savez_compressed(HERE / '판독_옛.npz', V=V2, X0=X2, Z0=Z2)
json.dump([str(k) for k in io.REG.keys], open(HERE / 'names.json', 'w', encoding='utf8'))
# 설치 기록 상자(건물)
_, root = io.parse(gzip.decompress((L.AW / 'data/bt_place/command_storage.dat').read_bytes())); BX = []
for e in root['data'][1]['contents'][1]['s'][1]['log'][1][1]:
    for q in ('box', 'ex'):
        if q in e:
            g = [io.gint(e[q][1], k) for k in ('x1', 'z1', 'x2', 'z2')]
            BX.append((q, e['label'][1] if 'label' in e else '', min(g[0], g[2]), min(g[1], g[3]), max(g[0], g[2]), max(g[1], g[3])))
near = [b for b in BX if b[4] >= 3640 and b[2] <= 3960 and b[5] >= 560 and b[3] <= 900]
json.dump(near, open(HERE / '가까운설치.json', 'w', encoding='utf8'), ensure_ascii=False)
print('가까운 설치 상자', near)
