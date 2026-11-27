import sys, gzip, struct, json
from pathlib import Path
ROOT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장')
sys.path.insert(0, str(ROOT/'Source'))
import b31_io as io
W = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\output\월드정본\BearTycoon_W07_건축배치_정본_20261127_1429')
import os
for p in (W/'data').rglob('*'):
    print(p.relative_to(W), p.stat().st_size if p.is_file() else '')
b = gzip.decompress((W/'data/bt_place/command_storage.dat').read_bytes())
name, root = io.parse(b)
def show(v, t, d=0, k=''):
    if d > 6: return
    if t == 10:
        for kk, (tt, vv) in v.items():
            if tt in (9, 10):
                print(' '*d + kk, tt, (len(vv[1]) if tt == 9 else ''))
                if tt == 10: show(vv, 10, d+1)
                elif vv[1] and d < 5: show(vv[1][0], vv[0], d+1)
            else:
                print(' '*d + kk, tt, vv if tt == 8 else (vv.hex() if len(vv) < 12 else len(vv)))
    elif t in (11,):
        print(' '*d, 'intarr', struct.unpack('>%di' % (len(v)//4), v))
show(root, 10)
log = root['data'][1]['contents'][1]['s'][1]['log'][1][1]
out = []
for e in log:
    t, v = e['box']
    if t == 11: bx = struct.unpack('>%di' % (len(v)//4), v)
    elif t == 9: bx = [struct.unpack('>i', x)[0] if isinstance(x, bytes) and len(x)==4 else x for x in v[1]]
    else: bx = str(v)
    out.append(bx)
    print(bx, {k: (vv if tt == 8 else '') for k, (tt, vv) in e.items() if tt == 8})
print(len(out))
json.dump([list(map(int, b)) for b in out], open(ROOT/'Editing/12-1/건물상자.json', 'w'))
