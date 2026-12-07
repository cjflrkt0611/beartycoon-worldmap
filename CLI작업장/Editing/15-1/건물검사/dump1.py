import sys, gzip
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b31_io as io, b94_lib as L
from pathlib import Path
AW = Path(L.AR).parents[3]
print(L.AR, AW)
name, root = io.parse(gzip.decompress((AW/'data/bt_place/command_storage.dat').read_bytes()))
s = root['data'][1]['contents'][1]['s'][1]
print(list(s.keys()))
et, arr = s['log'][1]
def val(v):
    t, x = v
    if isinstance(x, dict): return {k: val(w) for k, w in x.items()}
    if isinstance(x, tuple) and len(x) == 2 and isinstance(x[1], list): return [val((x[0], w)) for w in x[1]]
    if isinstance(x, bytes) and len(x) in (1, 2, 4, 8): return int.from_bytes(x, 'big', signed=True)
    return x
print(len(arr))
for i in (0,1,len(arr)-1):
    print(val((et,arr[i])))
for k in s:
    if k!='log': print(k, str(val(s[k]))[:300])
