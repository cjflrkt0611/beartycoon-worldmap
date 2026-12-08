"""재검토-4: 고칠칸_나무_<단계>.json '뜬칸_걷기'를 26-이웃 무리로 묶어 크기·범위·맨밑 아래 6칸·블록 종류를 적음. python r4_뜬무리.py 단계"""
import sys, json, collections
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent)); import h_read as H
OUT = Path(__file__).parent; st = sys.argv[1]
r = json.load(open(OUT/f'고칠칸_나무_{st}.json', encoding='utf8'))['뜬칸_걷기']
kind = {(e[0], e[1], e[2]): e[3].split('[')[0].split(':')[1] for e in r}
s = set(kind); seen = set(); groups = []
for p in s:
    if p in seen: continue
    stck = [p]; g = []; seen.add(p)
    while stck:
        q = stck.pop(); g.append(q)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    n = (q[0]+dx, q[1]+dy, q[2]+dz)
                    if n in s and n not in seen: seen.add(n); stck.append(n)
    groups.append(g)
out = []
for g in sorted(groups, key=len, reverse=True):
    a = np.array(g); ymin = a[:, 1].min(); low = a[a[:, 1] == ymin][0]
    A = H.read_crop(low[0], low[2], low[0], low[2], ymin-6, ymin-1); K = H.keys()
    below = [K[A[i, 0, 0]].split('[')[0].split(':')[1] for i in range(5, -1, -1)]
    out.append(dict(칸=len(g), x=[int(a[:, 0].min()), int(a[:, 0].max())], z=[int(a[:, 2].min()), int(a[:, 2].max())], y=[int(ymin), int(a[:, 1].max())],
                    맨밑=[int(v) for v in low], 밑6칸=below, 종류=dict(collections.Counter(kind[tuple(p)] for p in g).most_common(4))))
for o in out: print(o)
json.dump(out, open(OUT/f'r4_뜬무리_{st}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
