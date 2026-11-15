"""05-0B3 판독(읽기만): B3 35리전(r.4.1–4.7, r.5.1–5.7, r.6.1–6.7, r.7.3–7.6, r.3.0–3.9)만 03-2A 판독기로 다시 읽고, 나머지는 05-0B1b 적용 후 판독을 그대로 쓴다.
r.9.3 은 읽지 않는다. 인자: 전 → Editing/05-0B3_전판독.npz / 후 → Editing/05-0B3_적용후판독.npz. 실행: python -I Source/05-0B3_판독.py 전|후"""
import sys, json, time, importlib.util
from pathlib import Path
import numpy as np
from multiprocessing import Pool
WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'
RS = [f'r.4.{z}' for z in range(1, 8)] + [f'r.5.{z}' for z in range(1, 8)] + [f'r.6.{z}' for z in range(1, 8)] + [f'r.7.{z}' for z in range(3, 7)] + [f'r.3.{z}' for z in range(10)]
_pan = None
def scan(args):
    global _pan
    if _pan is None:
        spec = importlib.util.spec_from_file_location('pan', WS/'Source/03-2A_판독.py'); _pan = importlib.util.module_from_spec(spec); spec.loader.exec_module(_pan)
    return _pan.scan_region(args)
def main():
    tag = sys.argv[1]; assert tag in ('전', '후')
    out = '05-0B3_전' if tag == '전' else '05-0B3_적용후'
    src = '05-0B1b_적용후' if tag == '전' else '05-0B3_전'
    t0 = time.time()
    S = np.load(ED/f'{src}판독.npz'); A = {k: S[k].copy() for k in S.files}
    names = json.loads((ED/f'{src}블록이름.json').read_text(encoding='utf8')); bn = json.loads((ED/f'{src}바이옴이름.json').read_text(encoding='utf8'))
    nidx = {n: i for i, n in enumerate(names)}; bidx = {n: i for i, n in enumerate(bn)}
    jobs = [tuple(map(int, r.split('.')[1:3])) for r in RS]
    assert (9, 3) not in jobs
    with Pool(8) as pool:
        for rx, rz, res in pool.imap_unordered(scan, jobs):
            g, gid, cov, fl, flv, top, tid, bio, ln, lb = res
            lut = np.array([nidx.setdefault(n, len(nidx)) for n in ln], np.uint16); blut = np.array([bidx.setdefault(n, len(bidx)) for n in lb], np.uint8)
            sz, sx = slice(rz*512, rz*512+512), slice(rx*512, rx*512+512)
            A['g'][sz, sx] = g; A['gid'][sz, sx] = lut[gid]; A['cov'][sz, sx] = lut[cov]; A['fl'][sz, sx] = fl; A['flv'][sz, sx] = flv
            A['top'][sz, sx] = top; A['tid'][sz, sx] = lut[tid]; A['bio'][sz, sx] = blut[bio]
    np.savez_compressed(ED/f'{out}판독.npz', **A)
    (ED/f'{out}블록이름.json').write_text(json.dumps(sorted(nidx, key=nidx.get), ensure_ascii=False), encoding='utf8')
    (ED/f'{out}바이옴이름.json').write_text(json.dumps(sorted(bidx, key=bidx.get), ensure_ascii=False), encoding='utf8')
    print('끝', out, f'{time.time()-t0:.0f}s', len(nidx), len(bidx))
if __name__ == '__main__':
    main()
