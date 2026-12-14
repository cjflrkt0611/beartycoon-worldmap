"""리전 외 파일(level.dat, players, data, essentialcommands 등): 같은지, 다르면 무엇이 얼마나 바뀌었는지, 안 바뀐 위치형 값은 없는지."""
import sys, os, gzip, re, hashlib; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from ow import ddiff
def load(p):
    b = p.read_bytes()
    try: b = gzip.decompress(b)
    except Exception: pass
    try: return plain(10, io.parse(b)[1])
    except Exception: return None
YK = re.compile(r'(^|\.)(y|Y|y1|y2|ay|SpawnY|PosY|TileY|.*_y|.*Y)$')
def scan(v, p, out):
    if isinstance(v, dict):
        for k, x in v.items(): scan(x, p+'.'+k, out)
    elif isinstance(v, list):
        if len(v) == 3 and all(isinstance(q, (int, float)) for q in v): out.append((p, v)); return
        for i, x in enumerate(v): scan(x, f'{p}[{i}]', out)
    elif isinstance(v, (int, float)) and YK.search(p): out.append((p, v))
for po in sorted(OLD.rglob('*')):
    if not po.is_file() or po.suffix == '.mca' or 'datapacks' in po.parts or po.suffix in ('.png',): continue
    rel = po.relative_to(OLD); pn = NEW/rel
    if not pn.exists(): print('새에 없음', rel); continue
    same = po.read_bytes() == pn.read_bytes()
    a, b = load(po), load(pn)
    if a is None:
        print('같음' if same else '다름(비NBT)', rel)
        if not same: print('   ', po.read_text('utf-8', 'replace')[:300], '\n => ', pn.read_text('utf-8','replace')[:300])
        continue
    if same:
        out = []; scan(a, '', out)
        print('같음', rel, '위치형값', len(out), json.dumps(out[:15], ensure_ascii=False)[:800]); continue
    out = []; ddiff(a, b, '', out)
    print('다름', rel, '차이', len(out))
    for p_, x, y in out[:40]: print('    ', p_, str(x)[:150], '=>', str(y)[:150])
    o2 = []; scan(b, '', o2)
    print('    새 위치형값', len(o2), json.dumps(o2[:30], ensure_ascii=False)[:1500])
for pn in sorted(NEW.rglob('*')):
    if pn.is_file() and pn.suffix != '.mca' and 'datapacks' not in pn.parts and not (OLD/pn.relative_to(NEW)).exists(): print('새에만', pn.relative_to(NEW))
