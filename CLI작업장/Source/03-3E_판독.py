"""03-3E 판독(읽기만): r.1.4–r.4.9 24리전을 03-2A 판독기로 읽어 창 배열로 저장.
창: X 512–2560, Z 2048–5120 (리전 r.1–r.4, r.4–r.9).
인자: 전 → Editing/03-3E_전판독.npz (작업장 월드 지금) / 후 → Editing/03-3E_후판독.npz / 백업 → 백업/03-3E 에서
실행: python -I Source/03-3E_판독.py 전|후"""
import sys, json, time, importlib.util
from pathlib import Path
import numpy as np
from multiprocessing import Pool
WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'
X0, Z0, X1, Z1 = 512, 2048, 2560, 5120
RS = [(rx, rz) for rx in range(1, 5) for rz in range(4, 10)]
_pan = None
def scan(args):
    global _pan
    if _pan is None:
        spec = importlib.util.spec_from_file_location('pan', WS/'Source/03-2A_판독.py'); _pan = importlib.util.module_from_spec(spec); spec.loader.exec_module(_pan)
        if len(sys.argv) > 2: _pan.REGION = Path(sys.argv[2])
    return _pan.scan_region(args)
def main():
    tag = sys.argv[1]
    t0 = time.time()
    h, w = Z1-Z0, X1-X0
    A = dict(g=np.full((h, w), -64, np.int16), gid=np.zeros((h, w), np.uint16), cov=np.zeros((h, w), np.uint16), fl=np.full((h, w), -64, np.int16),
             flv=np.zeros((h, w), bool), top=np.full((h, w), -64, np.int16), tid=np.zeros((h, w), np.uint16), bio=np.zeros((h, w), np.uint8))
    nidx = {}; bidx = {}
    with Pool(8) as pool:
        for rx, rz, res in pool.imap_unordered(scan, RS):
            if res is None: continue
            g, gid, cov, fl, flv, top, tid, bio, ln, lb = res
            lut = np.array([nidx.setdefault(n, len(nidx)) for n in ln], np.uint16); blut = np.array([bidx.setdefault(n, len(bidx)) for n in lb], np.uint8)
            sz, sx = slice(rz*512-Z0, rz*512+512-Z0), slice(rx*512-X0, rx*512+512-X0)
            A['g'][sz, sx] = g; A['gid'][sz, sx] = lut[gid]; A['cov'][sz, sx] = lut[cov]; A['fl'][sz, sx] = fl; A['flv'][sz, sx] = flv
            A['top'][sz, sx] = top; A['tid'][sz, sx] = lut[tid]; A['bio'][sz, sx] = blut[bio]
    np.savez_compressed(ED/f'03-3E_{tag}판독.npz', 창=np.array([X0, Z0, X1, Z1]), **A)
    (ED/f'03-3E_{tag}이름.json').write_text(json.dumps(dict(블록=sorted(nidx, key=nidx.get), 바이옴=sorted(bidx, key=bidx.get)), ensure_ascii=False), encoding='utf8')
    print('끝', tag, f'{time.time()-t0:.0f}s', len(nidx), len(bidx))
if __name__ == '__main__':
    main()
