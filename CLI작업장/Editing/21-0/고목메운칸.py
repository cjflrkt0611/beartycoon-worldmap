"""18-0 고목 뿌리 메움 칸을 백업↔지금 대조로 되찾음(목록 파일이 0으로 덮였음). → QA/21-0/고목메운칸.json"""
import sys, json; from pathlib import Path
WS = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WS/'Source'))
import numpy as np, b31_io as io, b94_lib as L
B = WS/'백업/15-1/18-0_고목뿌리_전/region'; out = []
for f in sorted(B.glob('*.mca')):
    a, b = f.read_bytes(), (L.AR/f.name).read_bytes(); _, rx, rz, _ = f.name.split('.')
    for i in range(1024):
        p, q = io.payload(a, i), io.payload(b, i)
        if p == q: continue
        v0, v1 = io.chunk_volume(io.parse(p)[1]), io.chunk_volume(io.parse(q)[1])
        for y, z, x in zip(*np.nonzero(v0 != v1)): out.append(dict(x=int(x)+int(rx)*512+i % 32*16, y=int(y)-64, z=int(z)+int(rz)*512+i//32*16, 전=io.REG.keys[v0[y, z, x]], 후=io.REG.keys[v1[y, z, x]]))
json.dump(out, open(WS/'QA/21-0/고목메운칸.json', 'w', encoding='utf8'), ensure_ascii=False)
import collections; print(len(out), collections.Counter(o['후'].split('[')[0] for o in out).most_common(5), [f(o[k] for o in out) for k in 'xzy' for f in (min, max)])
