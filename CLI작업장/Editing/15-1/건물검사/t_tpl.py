import sys, gzip
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b31_io as io, b94_lib as L
from pathlib import Path
P = Path(L.AW)/'datapacks/bt_place/data/bt_place/structure'
name, r = io.parse(gzip.decompress((P/'b048_t00.nbt').read_bytes()))
print(list(r.keys()))
print(r['size'])
t, bl = r['blocks'][1]; print(t, len(bl), bl[0])
t, pal = r['palette'][1]; print(len(pal), pal[0])
