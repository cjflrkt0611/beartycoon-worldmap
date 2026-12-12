import sys; sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b31_io as io, b94_lib as L
for (x, y, z) in ((2192, 60, 2722), (2165, 60, 2717)):
    raw = (L.AR/f'r.{x>>9}.{z>>9}.mca').read_bytes(); _, r = io.parse(io.payload(raw, ((z & 511) >> 4)*32+((x & 511) >> 4)))
    for e in r['block_entities'][1][1]:
        if (io.gint(e, 'x'), io.gint(e, 'y'), io.gint(e, 'z')) == (x, y, z): print(e)
