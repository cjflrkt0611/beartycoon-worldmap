import sys
from pathlib import Path
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장')
sys.path.insert(0, str(WS / 'Source')); sys.path.insert(0, str(WS / 'Editing/22-0'))
import b31_io as io, b94_lib as L, 건물대조 as G
for (x,y,z) in [(4497,-6,3016),(5008,-12,3945),(5402,-4,3467)]:
    raw = (L.AR / f'r.{x >> 9}.{z >> 9}.mca').read_bytes(); i = ((z & 511) >> 4) * 32 + ((x & 511) >> 4)
    for b in io.parse(io.payload(raw, i))[1]['block_entities'][1][1]:
        if (io.gint(b,'x'),io.gint(b,'y'),io.gint(b,'z'))==(x,y,z): print((x,y,z), G.val((10,b)))
