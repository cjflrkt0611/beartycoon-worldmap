r"""11-5 바람 고원 판독(읽기만): 작업장 월드 r.8–11 × r.2–5 (X4096–6143, Z1024–3071) → Editing/11-5/wind.npz, wind_names.json
python -I -X utf8 -B wind_read.py"""
import sys, json, time, importlib.util
from pathlib import Path
import numpy as np
from multiprocessing import Pool
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS / 'Source'))
X0, Z0, X1, Z1 = 4096, 1024, 6144, 3072
RS = [(rx, rz) for rx in range(8, 12) for rz in range(2, 6)]
WORLD = WS / '월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
_pan = None
def scan(args):
    global _pan
    if _pan is None:
        spec = importlib.util.spec_from_file_location('pan', WS / 'Source/03-2A_판독.py'); _pan = importlib.util.module_from_spec(spec); spec.loader.exec_module(_pan)
    _pan.REGION = WORLD
    return _pan.scan_region(args)
def main():
    t0 = time.time(); h, w = Z1 - Z0, X1 - X0
    A = dict(g=np.full((h, w), -64, np.int16), gid=np.zeros((h, w), np.uint16), cov=np.zeros((h, w), np.uint16), fl=np.full((h, w), -64, np.int16),
             flv=np.zeros((h, w), bool), top=np.full((h, w), -64, np.int16), tid=np.zeros((h, w), np.uint16), bio=np.zeros((h, w), np.uint8))
    nidx = {}; bidx = {}
    with Pool(8) as pool:
        for rx, rz, res in pool.imap_unordered(scan, RS):
            if res is None: continue
            g, gid, cov, fl, flv, top, tid, bio, ln, lb = res
            lut = np.array([nidx.setdefault(n, len(nidx)) for n in ln], np.uint16); blut = np.array([bidx.setdefault(n, len(bidx)) for n in lb], np.uint8)
            sz, sx = slice(rz * 512 - Z0, rz * 512 + 512 - Z0), slice(rx * 512 - X0, rx * 512 + 512 - X0)
            A['g'][sz, sx] = g; A['gid'][sz, sx] = lut[gid]; A['cov'][sz, sx] = lut[cov]; A['fl'][sz, sx] = fl; A['flv'][sz, sx] = flv
            A['top'][sz, sx] = top; A['tid'][sz, sx] = lut[tid]; A['bio'][sz, sx] = blut[bio]
    out = WS / 'Editing/11-5'; tag = sys.argv[1] if len(sys.argv) > 1 else ''
    np.savez_compressed(out / f'wind{tag}.npz', 창=np.array([X0, Z0, X1, Z1]), **A)
    (out / f'wind{tag}_names.json').write_text(json.dumps(dict(블록=sorted(nidx, key=nidx.get), 바이옴=sorted(bidx, key=bidx.get)), ensure_ascii=False), encoding='utf8')
    print('판독 끝', f'{time.time() - t0:.0f}s', len(nidx), len(bidx))
if __name__ == '__main__':
    main()
