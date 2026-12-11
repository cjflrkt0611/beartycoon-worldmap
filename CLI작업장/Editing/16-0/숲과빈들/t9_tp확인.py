"""보고서 /tp 자리 판독(읽기만): 정본에 칸 목록을 얹은 상태에서 설 수 있는 Y와 발밑 블록."""
import sys, json
from pathlib import Path
import numpy as np
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE)); import c0_공통 as C
io, L = C.io, C.L
def pstate(s):
    if '[' in s:
        nm, pr = s[:-1].split('[', 1); return io.REG.get(nm, **dict(kv.split('=') for kv in pr.split(',') if kv))
    return io.REG.get(s)
PTS = {'고원밑숲': [(4560, 2390), (5660, 1760), (5000, 1330), (4705, 2338), (5600, 1470)],
       '빈3': [(1470, 1945), (1430, 1700), (1800, 1800), (1345, 1600)],
       '빈4': [(1775, 2680), (1900, 2760), (1985, 2450), (1840, 2600)]}
FILES = {'고원밑숲': ['고원밑숲_칸.json'], '빈3': ['빈3_칸.json'], '빈4': ['빈4_칸.json']}
out = {}
for k, pts in PTS.items():
    cells = []
    for f in FILES[k]: cells += json.load(open(HERE/f, encoding='utf8'))['칸']
    for (x, z) in pts:
        V, (X0, Z0) = L.read_box(x-2, z-2, x+2, z+2)
        for c in cells:
            if abs(c['x']-x) <= 2 and abs(c['z']-z) <= 2: V[c['y']+64, c['z']-Z0, c['x']-X0] = pstate(c['후'])
        col = V[:, z-Z0, x-X0]; N = io.REG.names
        soft = lambda n: n in ('air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'snow', 'leaf_litter', 'bush', 'dandelion', 'poppy', 'short_dry_grass', 'moss_carpet', 'pale_moss_carpet', 'wildflowers', 'firefly_bush')
        y = 383
        while y > 0 and (soft(N[col[y]]) or N[col[y]].endswith('_leaves')): y -= 1
        ok = soft(N[col[y+1]]) and soft(N[col[y+2]])
        out.setdefault(k, []).append(dict(x=x, z=z, 설Y=int(y+1-64), 발밑=N[col[y]], 설수있음=bool(ok)))
print(json.dumps(out, ensure_ascii=False, indent=1))
json.dump(out, open(HERE/'tp확인.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
