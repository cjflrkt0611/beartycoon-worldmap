import sys
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\QA\12-1_독립검토')
from rv import *
b = gzip.decompress((BASE/'data'/'bt_place'/'command_storage.dat').read_bytes())
name, root = io.parse(b)
log = root['data'][1]['contents'][1]['s'][1]['log'][1][1]
print(len(log)); e = log[0]
for k, (t, v) in e.items(): print(k, t, repr(v)[:300])
