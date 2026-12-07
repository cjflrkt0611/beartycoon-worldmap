"""정본 설치 기록 목록: 번호 이름 id x1 z1 x2 z2 y1 y2. 실행: python -I -X utf8 설치기록보기.py [x0 z0 x1 z1] (상자와 겹치는 것만)"""
import sys, gzip
from pathlib import Path
WS = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
AW = Path(L.AR).parents[3]
name, root = io.parse(gzip.decompress((AW/'data/bt_place/command_storage.dat').read_bytes()))
et, arr = root['data'][1]['contents'][1]['s'][1]['log'][1]
def val(v):
    t, x = v
    if isinstance(x, dict): return {k: val(w) for k, w in x.items()}
    if isinstance(x, tuple) and len(x) == 2 and isinstance(x[1], list): return [val((x[0], w)) for w in x[1]]
    if isinstance(x, bytes) and len(x) in (1, 2, 4, 8): return int.from_bytes(x, 'big', signed=True)
    return x
q = list(map(int, sys.argv[1:5])) if len(sys.argv) >= 5 else None
for i, e in enumerate(arr):
    d = val((et, e)); b = d.get('box') or {}
    if not b: continue
    if q and (b['x2'] < q[0] or b['x1'] > q[2] or b['z2'] < q[1] or b['z1'] > q[3]): continue
    print(i, d.get('label'), d.get('n'), b['x1'], b['z1'], b['x2'], b['z2'], b['y1'], b['y2'])
