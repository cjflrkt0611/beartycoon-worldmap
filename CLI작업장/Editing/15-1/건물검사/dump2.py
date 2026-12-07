import sys, gzip, json
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b31_io as io, b94_lib as L
from pathlib import Path
AW = Path(L.AR).parents[3]
name, root = io.parse(gzip.decompress((AW/'data/bt_place/command_storage.dat').read_bytes()))
et, arr = root['data'][1]['contents'][1]['s'][1]['log'][1]
def val(v):
    t, x = v
    if isinstance(x, dict): return {k: val(w) for k, w in x.items()}
    if isinstance(x, tuple) and len(x) == 2 and isinstance(x[1], list): return [val((x[0], w)) for w in x[1]]
    if isinstance(x, bytes) and len(x) in (1, 2, 4, 8): return int.from_bytes(x, 'big', signed=True)
    return x
out=[]
for i,e in enumerate(arr):
    d=val((et,e)); d['i']=i; out.append(d)
json.dump(out, open('log_raw.json','w',encoding='utf8'), ensure_ascii=False, indent=0)
import collections
print(collections.Counter(tuple(sorted(d.keys())) for d in out).most_common(10))
for d in out:
    b=d.get('box',{})
    print(d['i'], d.get('n'), d.get('label'), 'r',d.get('r'),'m',d.get('m'), d.get('x'),d.get('y'),d.get('z'), b.get('x1'),b.get('z1'),b.get('x2'),b.get('z2'),b.get('y1'),b.get('y2'), 's15' if d.get('s15') else '', d.get('v',''), d.get('gd',''))
