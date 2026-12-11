# 설치 기록(command_storage.dat, 읽기만)에서 바다 섬 해역(x2600–4300, z3950–5550)에 걸친 항목을 뽑는다.
import sys, json, os
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from importlib import import_module
r2 = import_module('r2_기록보기') if False else None
import gzip, struct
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
b = (W/'data/bt_place/command_storage.dat').read_bytes()
try: b = gzip.decompress(b)
except Exception: pass
cs = val(10, io.parse(b)[1])
S = cs['data']['contents']
print('저장 이름들', list(S))
for k, v in S.items():
    print('==', k, type(v).__name__, list(v)[:30] if isinstance(v, dict) else len(v))
s = S['s']
for k, v in s.items():
    if k != 'log': print('s.', k, json.dumps(v, ensure_ascii=False)[:400])
log = s['log']; print('기록 수', len(log))
keys = set()
for e in log: keys |= set(e)
print('항목 키', sorted(keys))
out = []
for i, e in enumerate(log):
    bx = e.get('ex') or e.get('box')
    if bx['x2'] >= 2600 and bx['x1'] <= 4300 and bx['z2'] >= 3950 and bx['z1'] <= 5550:
        out.append(dict(i=i, **e))
print('섬 해역 기록', len(out))
for e in out:
    print(e['i'], e['label'], e['n'], 'r', e.get('r'), 'xyz', e['x'], e['y'], e['z'], 'box', [e['box'][k] for k in ('x1', 'z1', 'x2', 'z2', 'y1', 'y2')], 'u', e.get('u'), 'm', e.get('m'), 'blended', e.get('blended'), 'gd', e.get('gd'))
json.dump(dict(섬기록=out, 저장키=list(S), s키=list(s)), open(HERE/'설치기록_섬해역.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
