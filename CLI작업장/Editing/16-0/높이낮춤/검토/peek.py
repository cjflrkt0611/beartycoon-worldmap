import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import sys
rel = sys.argv[1]; want = int(sys.argv[2]) if len(sys.argv)>2 else None
for W in (OLD, NEW):
    for i, r in chunks(W/rel):
        if want is not None and i != want: continue
        d = plain(10, r)
        def short(x, depth=0):
            if isinstance(x, dict): return {k: short(v, depth+1) for k, v in x.items()}
            if isinstance(x, list): return [short(v, depth+1) for v in x[:3]] + (['...%d' % len(x)] if len(x)>3 else [])
            return x
        if 'sections' in d: d['sections'] = [{k:(v if k=='Y' else '...') for k,v in s.items()} for s in d['sections']]
        print(W.name, i, json.dumps(short(d), ensure_ascii=False)[:3000]); break
