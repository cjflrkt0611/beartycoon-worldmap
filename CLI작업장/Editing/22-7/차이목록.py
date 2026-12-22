"""지금 정본 → 새 목록 결과로 바꾸는 차이 목록. python 차이목록.py <구간> <백업리전> <출력이름>. 백업에서 바뀐 열만 되돌리고 새 목록을 얹음."""
import sys, json, importlib.util, numpy as np; from pathlib import Path
WS = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WS/'Source')); sp = importlib.util.spec_from_file_location('C', WS/'Source/12-13_공통.py'); C = importlib.util.module_from_spec(sp); sp.loader.exec_module(C)
import b94_lib as L, b31_io as io
nm, bk, out = sys.argv[1:4]; F = json.load(open(WS/f'QA/22-7/{nm}.json', encoding='utf8')); O = json.load(open(WS/f'QA/22-7/이전/{nm}_2판.json', encoding='utf8'))
P = np.array([(e['x'], e['z'], e['y']) for e in F+O]); (x0, z0, y0), (x1, z1, y1) = P.min(0), P.max(0)+1; a = (int(x0), int(x1), int(z0), int(z1), int(y0), int(y1))
A = C.load_box(Path(bk), *a); W = C.load_box(Path(L.AR), *a); N = A.copy(); ix = {k: i for i, k in enumerate(io.REG.keys)}
def g(k):
    if k not in ix:
        n = k.split('[')[0].split(':')[-1]; pr = dict(q.split('=') for q in k[:-1].split('[')[1].split(',')) if '[' in k else {}; ix[k] = io.REG.get(n, **pr)
    return ix[k]
for e in F: N[e['y']-y0, e['z']-z0, e['x']-x0] = g(e['후'])
K = io.REG.keys; D = np.argwhere(N != W); L_ = [dict(x=int(c+x0), y=int(d+y0), z=int(b+z0), 전=K[W[d, b, c]], 후=K[N[d, b, c]]) for d, b, c in D]
own = {(e['x'], e['y'], e['z']) for e in F+O}; print('차이', len(L_), '두 목록 밖', sum((e['x'], e['y'], e['z']) not in own for e in L_)); json.dump(L_, open(WS/f'QA/22-7/{out}.json', 'w', encoding='utf8'), ensure_ascii=False)
