"""05-0A 실측 판독(읽기만): 03-2A 판독기(Source/03-2A_판독.py)로 작업장 월드 144리전을 읽는다.
인자 'test' 면 시험 구역 적용 뒤 재판독(Editing/05-0A_적용후판독.npz).
출력: Editing/05-0A_판독.npz, Editing/05-0A_블록이름.json, Editing/05-0A_바이옴이름.json
실행: python -I Source/05-0A_판독.py [test]"""
import sys, json, time, importlib.util
from pathlib import Path
import numpy as np
from multiprocessing import Pool
WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'
_pan = None
def scan(args):
    global _pan
    if _pan is None:
        spec = importlib.util.spec_from_file_location('pan', WS/'Source/03-2A_판독.py'); _pan = importlib.util.module_from_spec(spec); spec.loader.exec_module(_pan)
    return _pan.scan_region(args)
def main():
    tag = '05-0A_적용후' if len(sys.argv) > 1 and sys.argv[1] == 'test' else '05-0A_'
    t0 = time.time(); W = H = 6000
    G = np.full((6144, 6144), -64, np.int16); GID = np.zeros((6144, 6144), np.uint16); COV = GID.copy(); FL = G.copy(); FLV = np.zeros((6144, 6144), bool)
    TOP = G.copy(); TID = GID.copy(); BIO = np.zeros((6144, 6144), np.uint8)
    nidx = {'air': 0}; bidx = {'?': 0}
    with Pool(8) as pool:
        for rx, rz, res in pool.imap_unordered(scan, [(rx, rz) for rz in range(12) for rx in range(12)]):
            if res is None: continue
            g, gid, cov, fl, flv, top, tid, bio, ln, lb = res
            lut = np.array([nidx.setdefault(n, len(nidx)) for n in ln], np.uint16); blut = np.array([bidx.setdefault(n, len(bidx)) for n in lb], np.uint8)
            sz, sx = slice(rz*512, rz*512+512), slice(rx*512, rx*512+512)
            G[sz, sx] = g; GID[sz, sx] = lut[gid]; COV[sz, sx] = lut[cov]; FL[sz, sx] = fl; FLV[sz, sx] = flv; TOP[sz, sx] = top; TID[sz, sx] = lut[tid]; BIO[sz, sx] = blut[bio]
    np.savez_compressed(ED/f'{tag}판독.npz', g=G[:H, :W], gid=GID[:H, :W], cov=COV[:H, :W], fl=FL[:H, :W], flv=FLV[:H, :W], top=TOP[:H, :W], tid=TID[:H, :W], bio=BIO[:H, :W])
    (ED/f'{tag}블록이름.json').write_text(json.dumps(sorted(nidx, key=nidx.get), ensure_ascii=False), encoding='utf8')
    (ED/f'{tag}바이옴이름.json').write_text(json.dumps(sorted(bidx, key=bidx.get), ensure_ascii=False), encoding='utf8')
    print('끝', f'{time.time()-t0:.0f}s', len(nidx))
if __name__ == '__main__':
    main()
