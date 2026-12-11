# 세계 기록 파일(설치 기록·level.dat·world_gen_settings)을 읽기만 해서 구조를 보인다.
import sys, gzip, struct, os, json
from pathlib import Path
ROOT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵'); sys.path.insert(0, str(ROOT/'CLI작업장'/'Source'))
import b31_io as io
W = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치'))
def val(t, v):
    if t in (1, 2, 3, 4): return struct.unpack('>'+{1: 'b', 2: 'h', 3: 'i', 4: 'q'}[t], v)[0]
    if t in (5, 6): return struct.unpack('>'+{5: 'f', 6: 'd'}[t], v)[0]
    if t == 8: return v
    if t == 10: return {k: val(tt, vv) for k, (tt, vv) in v.items()}
    if t == 9: return [val(v[0], x) for x in v[1]]
    if t == 11: return list(struct.unpack('>%di' % (len(v)//4), v))
    if t == 12: return list(struct.unpack('>%dq' % (len(v)//8), v))
    if t == 7: return '<bytes %d>' % len(v)
    return v
def load(p):
    b = p.read_bytes()
    try: b = gzip.decompress(b)
    except Exception: pass
    return val(10, io.parse(b)[1])
for f in ('level.dat', 'data/minecraft/world_gen_settings.dat', 'data/minecraft/game_rules.dat'):
    print('==', f); print(json.dumps(load(W/f), ensure_ascii=False)[:2500])
cs = load(W/'data/bt_place/command_storage.dat')
s = json.dumps(cs, ensure_ascii=False)
print('== command_storage 길이', len(s)); print(s[:3000])
