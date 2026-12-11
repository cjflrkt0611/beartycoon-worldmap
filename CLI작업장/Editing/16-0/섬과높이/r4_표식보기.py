# 아칼라 호수의 marker 엔티티 NBT 전체를 본다(읽기만).
import sys, os, json, struct
from pathlib import Path
ROOT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵'); sys.path.insert(0, str(ROOT/'CLI작업장'/'Source'))
import b31_io as io
OW = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치\dimensions\minecraft\overworld'))
def val(t, v):
    if t in (1, 2, 3, 4): return struct.unpack('>'+{1: 'b', 2: 'h', 3: 'i', 4: 'q'}[t], v)[0]
    if t in (5, 6): return struct.unpack('>'+{5: 'f', 6: 'd'}[t], v)[0]
    if t == 8: return v
    if t == 10: return {k: val(tt, vv) for k, (tt, vv) in v.items()}
    if t == 9: return [val(v[0], x) for x in v[1]]
    if t == 11: return list(struct.unpack('>%di' % (len(v)//4), v))
    return '<bytes>'
raw = (OW/'entities/r.7.8.mca').read_bytes()
for x, z in ((3760, 4190), (3698, 4203), (3707, 4246), (3697, 4251)):
    cx, cz = x//16, z//16; p = io.payload(raw, (cz & 31)*32+(cx & 31))
    _, root = io.parse(p)
    for e in root['Entities'][1][1]:
        v = val(10, e)
        if v['id'] == 'minecraft:marker': print(json.dumps(v, ensure_ascii=False))
