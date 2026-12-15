"""정본·백업에서 맵(0..6000) 안 Y-64 층이 기반암이 아닌 칸 수(읽기만)."""
import sys, struct
from pathlib import Path
from multiprocessing import Pool
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import numpy as np, b31_io as io
sys.path.insert(0, str(Path(__file__).resolve().parent)); import gk
BED = io.REG.get('bedrock')
def one(a):
    W, fn = a; raw = (Path(W)/'dimensions/minecraft/overworld/region'/fn).read_bytes(); rx, rz = map(int, fn.split('.')[1:3])
    n = 0; ex = None
    for i in range(1024):
        cx = rx*32 + i % 32; cz = rz*32 + i//32
        if not (0 <= cx*16 < 6000 and 0 <= cz*16 < 6000): continue
        p = io.payload(raw, i)
        if not p: continue
        r = io.parse(p)[1]
        for s in r['sections'][1][1]:
            if struct.unpack('>b', s['Y'][1])[0] == -4 and 'block_states' in s:
                v = io.unpack_states(s['block_states'][1]).reshape(16, 16, 16)[0]
                k = int((v != BED).sum()); n += k
                if k and ex is None:
                    zz, xx = np.argwhere(v != BED)[0]; ex = (cx*16+int(xx), cz*16+int(zz))
    return fn, n, ex
if __name__ == '__main__':
    for W in (gk.S, gk.B):
        fns = sorted(f.name for f in (W/'dimensions/minecraft/overworld/region').glob('*.mca') if f.stat().st_size >= 8192)
        with Pool(10) as pool: R = pool.map(one, [(str(W), f) for f in fns])
        tot = sum(r[1] for r in R); print(W.parent.name, 'Y-64 기반암 아닌 칸', tot, '리전', [(r[0], r[1], r[2]) for r in R if r[1]][:12])
