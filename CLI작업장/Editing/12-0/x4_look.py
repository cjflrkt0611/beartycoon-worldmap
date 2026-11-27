import gzip, os, sys
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b31_io as nbt, struct
p = os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치\data\bt_place\command_storage.dat')
n, r = nbt.parse(gzip.decompress(open(p, 'rb').read()))
s = r['data'][1]['contents'][1]['s'][1]
print('s 키', list(s.keys()))
log = s['log'][1][1]
def val(t):
    ty, v = t
    if ty == 3: return struct.unpack('>i', v)[0]
    if ty == 8: return v
    if ty == 10: return {k: val(x) for k, x in v.items()}
    return (ty, v if not isinstance(v, bytes) else v.hex())
for i, e in enumerate(log):
    d = {k: val(x) for k, x in e.items()}
    print(i, d.get('n'), d.get('label'), d.get('x'), d.get('y'), d.get('z'), d.get('box'))
for k in s:
    if k not in ('log',):
        t = s[k]
        print('==', k, t[0], (str(val(t))[:300] if t[0] in (3, 8, 10) else '(목록/기타)'))
