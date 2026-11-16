"""06-6 바람 고원 면 조사(읽기만): 몸체 가장자리 열(바깥 이웃이 12칸↑ 낮은 칸)에서 면에 드러난 블록 종류·면 높이 분포.
출력: QA/06-6_면조사.json
실행: python -I Source/06-6_면조사.py"""
import sys, json
from pathlib import Path
from collections import Counter
import numpy as np
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b31_io import REG, payload, parse, chunk_volume
ED = WS/'Editing'; QA = WS/'QA'; BK = WS/'백업/06-6'
X0, Z0 = 2048, 0
A = np.load(ED/'06-6_전판독.npz'); F = np.load(ED/'06-6_고정잠금.npz')
g = A['g'].astype(np.int32); BODY = F['BODY']; BODYL = F['BODYL']
H, W = g.shape
pad = np.pad(g, 1, mode='edge')
lo = np.min(np.stack([pad[1+dz:1+dz+H, 1+dx:1+dx+W] for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1))]), 0)
edge = BODY & ((g-lo) >= 12)
zz, xx = np.nonzero(edge)
rng = np.random.default_rng(1); pick = rng.choice(len(zz), min(3000, len(zz)), replace=False)
CH = {}
def col(x, z):
    cx, cz = x//16, z//16
    if (cx, cz) not in CH:
        rn = f'r.{cx//32}.{cz//32}.mca'
        p = BK/rn
        if not p.exists(): CH[(cx, cz)] = None
        else:
            pl = payload(p.read_bytes(), 32*(cz % 32)+cx % 32); CH[(cx, cz)] = None if pl is None else chunk_volume(parse(pl)[1])
    v = CH[(cx, cz)]
    return None if v is None else v[:, z % 16, x % 16]
cnt = Counter(); hts = []
for i in pick:
    x, z = int(xx[i])+X0, int(zz[i])+Z0
    c = col(x, z)
    if c is None: continue
    gb = g[zz[i], xx[i]]; gl = lo[zz[i], xx[i]]; hts.append(int(gb-gl))
    for y in range(gl+1, gb+1):
        cnt[REG.names[c[y+64]]] += 1
out = dict(가장자리열=int(edge.sum()), 표본=len(hts), 면높이_분위=[int(v) for v in np.percentile(hts, [10, 50, 90, 99])], 블록=cnt.most_common(25),
           몸체별가장자리={int(k): int((edge & (BODYL == k)).sum()) for k in range(1, int(BODYL.max())+1)})
(QA/'06-6_면조사.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
print(out)
