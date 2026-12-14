import sys, os, struct, json
from pathlib import Path
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b31_io as io
NEW = Path(os.environ['APPDATA'])/'.minecraft'/'saves'/'BearTycoon_W07_건축배치'
OLD = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\백업\높이낮춤_전\BearTycoon_W07_건축배치')
FMT = {1:'>b',2:'>h',3:'>i',4:'>q',5:'>f',6:'>d'}
def plain(t, v):
    if t in FMT: return struct.unpack(FMT[t], v)[0]
    if t == 8: return v
    if t == 7: return list(struct.unpack(f'>{len(v)}b', v))
    if t == 11: return list(struct.unpack(f'>{len(v)//4}i', v))
    if t == 12: return list(struct.unpack(f'>{len(v)//8}q', v))
    if t == 9: et, it = v; return [plain(et, x) for x in it]
    if t == 10: return {k: plain(*vv) for k, vv in v.items()}
def chunks(path):
    raw = path.read_bytes()
    for i in range(1024):
        p = io.payload(raw, i)
        if p is None: continue
        yield i, io.parse(p)[1]
