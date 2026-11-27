import sys, os, glob
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
for pat in sys.argv[1:]:
    tot = Counter()
    ks = sorted(os.path.basename(p)[:-6] for d in (SCH, os.path.join(ED, '10-1', 'schem')) for p in glob.glob(os.path.join(d, pat + '.schem')))
    for k in ks:
        B = load(k)
        xs = [p[0] for p in B]; ys = [p[1] for p in B]; zs = [p[2] for p in B]
        c = Counter(schemlib.name_of(s) for s in B.values()); tot += c
        print(k, 'x', min(xs), max(xs), 'y', min(ys), max(ys), 'z', min(zs), max(zs), 'n', len(B))
    print(' 팔레트', [(a, b) for a, b in tot.most_common(60)])
