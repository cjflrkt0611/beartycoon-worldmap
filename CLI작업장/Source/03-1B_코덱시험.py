"""b31_io 왕복 시험(읽기 전용). 실행: python -I Source/03-1B_코덱시험.py"""
import sys, struct
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import numpy as np
from b31_io import *
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
for rn in ('r.10.2.mca', 'r.1.1.mca'):
    raw = (REGION/rn).read_bytes(); ok = 0; tot = 0
    for i in range(0, 1024, 37):
        b = payload(raw, i)
        if b is None: continue
        name, root = parse(b); tot += 1
        assert serialize(name, root) == b, ('nbt 왕복', rn, i)
        v = chunk_volume(root)
        for s in root['sections'][1][1]:
            if 'block_states' not in s: continue
            a = unpack_states(s['block_states'][1]); p = pack_states(a)
            assert (unpack_states(p) == a).all()
        ok += 1
    print(rn, '왕복 OK', ok, '/', tot)
name, root = parse(payload((REGION/'r.10.2.mca').read_bytes(), 300))
print('root keys', {k: v[0] for k, v in root.items()})
s0 = root['sections'][1][1][5]; print('section keys', {k: v[0] for k, v in s0.items()})
print('Heightmaps', list(root['Heightmaps'][1]), 'isLightOn' in root, root.get('isLightOn'), 'DataVersion', gint(root, 'DataVersion'), 'Status', root['Status'][1])
print('ys', [struct.unpack('>b', s['Y'][1])[0] for s in root['sections'][1][1]])
print('block_entities', len(root['block_entities'][1][1]), 'fluid_ticks', len(root['fluid_ticks'][1][1]), 'block_ticks', len(root['block_ticks'][1][1]))
print('palette sample', REG.keys[:40])
