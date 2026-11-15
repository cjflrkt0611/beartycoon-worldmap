"""05-0A2 적용 뒤 재판독(읽기만): 바뀐 9리전만 03-2A 판독기로 다시 읽고, 나머지는 05-0A 전 판독(05-0A_판독.npz)을 그대로 쓴다(이름 번호 공유).
r.9.3(0017 작업 중)은 읽지 않는다. 출력: Editing/05-0A2_적용후판독.npz, _블록이름.json, _바이옴이름.json
실행: python -I Source/05-0A2_판독.py"""
import sys, json, time, importlib.util
from pathlib import Path
import numpy as np
from multiprocessing import Pool
WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'
RS = ['r.1.4', 'r.2.4', 'r.3.4', 'r.3.5', 'r.7.2', 'r.7.3', 'r.8.3', 'r.9.5', 'r.10.5']
_pan = None
def scan(args):
    global _pan
    if _pan is None:
        spec = importlib.util.spec_from_file_location('pan', WS/'Source/03-2A_판독.py'); _pan = importlib.util.module_from_spec(spec); spec.loader.exec_module(_pan)
    return _pan.scan_region(args)
def main():
    t0 = time.time()
    S = np.load(ED/'05-0A_판독.npz'); A = {k: S[k].copy() for k in S.files}
    names = json.loads((ED/'05-0A_블록이름.json').read_text(encoding='utf8')); bn = json.loads((ED/'05-0A_바이옴이름.json').read_text(encoding='utf8'))
    nidx = {n: i for i, n in enumerate(names)}; bidx = {n: i for i, n in enumerate(bn)}
    jobs = [tuple(map(int, r.split('.')[1:3])) for r in RS]
    with Pool(5) as pool:
        for rx, rz, res in pool.imap_unordered(scan, jobs):
            g, gid, cov, fl, flv, top, tid, bio, ln, lb = res
            lut = np.array([nidx.setdefault(n, len(nidx)) for n in ln], np.uint16); blut = np.array([bidx.setdefault(n, len(bidx)) for n in lb], np.uint8)
            sz, sx = slice(rz*512, rz*512+512), slice(rx*512, rx*512+512)
            A['g'][sz, sx] = g; A['gid'][sz, sx] = lut[gid]; A['cov'][sz, sx] = lut[cov]; A['fl'][sz, sx] = fl; A['flv'][sz, sx] = flv
            A['top'][sz, sx] = top; A['tid'][sz, sx] = lut[tid]; A['bio'][sz, sx] = blut[bio]
    np.savez_compressed(ED/'05-0A2_적용후판독.npz', **A)
    (ED/'05-0A2_적용후블록이름.json').write_text(json.dumps(sorted(nidx, key=nidx.get), ensure_ascii=False), encoding='utf8')
    (ED/'05-0A2_적용후바이옴이름.json').write_text(json.dumps(sorted(bidx, key=bidx.get), ensure_ascii=False), encoding='utf8')
    print('끝', f'{time.time()-t0:.0f}s', len(nidx), len(bidx))
if __name__ == '__main__':
    main()
