"""command_storage.dat의 bt_place:s log 목록(읽기만): readlog.py <command_storage.dat>"""
import sys, gzip, struct
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b31_io as io
raw = open(sys.argv[1], 'rb').read()
try: raw = gzip.decompress(raw)
except OSError: pass
name, r = io.parse(raw)
def val(t):
    tag, v = t
    if tag == 1: return struct.unpack('>b', v)[0]
    if tag == 3: return struct.unpack('>i', v)[0]
    if tag == 8: return v if isinstance(v, str) else v.decode('utf8', 'replace')
    if tag == 10: return {k: val(x) for k, x in v.items()}
    if tag == 9: return [val((v[0], e)) for e in v[1]]
    return v
d = val(('', r) if False else (10, r))
data = d.get('data', d)
cont = data.get('contents', data)
s = cont.get('s') or cont.get('bt_place:s') or cont
log = s.get('log', [])
print('기록', len(log), '키', sorted(s.keys())[:30])
for i, e in enumerate(log):
    print(i, e.get('label'), e.get('n'), 'r', e.get('r'), 'xyz', e.get('x'), e.get('y'), e.get('z'), 'slot', e.get('slot'), 'v', e.get('v'), 'ex', e.get('ex'))
