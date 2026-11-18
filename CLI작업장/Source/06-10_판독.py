"""06-10 판독(읽기만, 검토 세션이 실행기 없이 직접 작업): 창 X0–6144 Z0–6144(r.0–11 × r.0–11, 맵 전체)을 03-2A 판독기 + 06-3 잠금 조사기로 읽어 창 배열로 저장.
백업에 없는 리전은 작업장 월드에서 읽는다(읽기만).
인자: 전 → 백업/06-6 우선 → Editing/06-10_전판독.npz, 06-10_전이름.json, 06-10_잠금.npz
      후 → 작업장 월드 → Editing/06-10_후판독.npz, 06-10_후이름.json (잠금 조사는 하지 않음)
실행: python -I Source/06-10_판독.py 전|후"""
import sys, json, time, importlib.util
from pathlib import Path
import numpy as np
from multiprocessing import Pool
WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'
sys.path.insert(0, str(WS/'Source'))
X0, Z0, X1, Z1 = 0, 0, 6144, 6144
RS = [(rx, rz) for rx in range(0, 12) for rz in range(0, 12)]
WORLD = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
_pan = None; _lk = None
def scan(args):
    global _pan
    rx, rz, src = args
    if _pan is None:
        spec = importlib.util.spec_from_file_location('pan', WS/'Source/03-2A_판독.py'); _pan = importlib.util.module_from_spec(spec); spec.loader.exec_module(_pan)
    _pan.REGION = Path(src)
    return _pan.scan_region((rx, rz))
def lscan(args):
    global _lk
    rx, rz, src = args
    if _lk is None:
        spec = importlib.util.spec_from_file_location('lk', WS/'Source/06-3_잠금조사.py'); _lk = importlib.util.module_from_spec(spec); spec.loader.exec_module(_lk)
    _lk.WS = Path('__없음__')          # 06-3 백업 경로를 쓰지 않게
    _lk.WORLD = Path(src)
    return _lk.scan((rx, rz))
def main():
    tag = sys.argv[1]
    bk = WS/'백업/06-10'
    t0 = time.time()
    h, w = Z1-Z0, X1-X0
    A = dict(g=np.full((h, w), -64, np.int16), gid=np.zeros((h, w), np.uint16), cov=np.zeros((h, w), np.uint16), fl=np.full((h, w), -64, np.int16),
             flv=np.zeros((h, w), bool), top=np.full((h, w), -64, np.int16), tid=np.zeros((h, w), np.uint16), bio=np.zeros((h, w), np.uint8))
    nidx = {}; bidx = {}
    jobs = []
    for a, b in RS:
        rn = f'r.{a}.{b}.mca'
        src = bk if (tag == '전' and (bk/rn).exists()) else WORLD
        jobs.append((a, b, str(src)))
    with Pool(8) as pool:
        for rx, rz, res in pool.imap_unordered(scan, jobs):
            if res is None: continue
            g, gid, cov, fl, flv, top, tid, bio, ln, lb = res
            lut = np.array([nidx.setdefault(n, len(nidx)) for n in ln], np.uint16); blut = np.array([bidx.setdefault(n, len(bidx)) for n in lb], np.uint8)
            sz, sx = slice(rz*512-Z0, rz*512+512-Z0), slice(rx*512-X0, rx*512+512-X0)
            A['g'][sz, sx] = g; A['gid'][sz, sx] = lut[gid]; A['cov'][sz, sx] = lut[cov]; A['fl'][sz, sx] = fl; A['flv'][sz, sx] = flv
            A['top'][sz, sx] = top; A['tid'][sz, sx] = lut[tid]; A['bio'][sz, sx] = blut[bio]
    np.savez_compressed(ED/f'06-10_{tag}판독.npz', 창=np.array([X0, Z0, X1, Z1]), **A)
    (ED/f'06-10_{tag}이름.json').write_text(json.dumps(dict(블록=sorted(nidx, key=nidx.get), 바이옴=sorted(bidx, key=bidx.get)), ensure_ascii=False), encoding='utf8')
    print('판독 끝', tag, f'{time.time()-t0:.0f}s', len(nidx), len(bidx), flush=True)
    if tag != '전': return
    L = {k: np.zeros((h, w), bool) for k in ('art', 'hlog', 'mush', 'trunk', 'bone')}
    AY = np.full((h, w), -64, np.int16); LL = np.full((h, w), 999, np.int16); GT = np.full((h, w), -64, np.int16)
    with Pool(8) as pool:
        for rx, rz, o, ay, ll, gt in pool.imap_unordered(lscan, jobs):
            sz, sx = slice(rz*512-Z0, rz*512+512-Z0), slice(rx*512-X0, rx*512+512-X0)
            for k in L: L[k][sz, sx] = o[k]
            AY[sz, sx] = ay; LL[sz, sx] = ll; GT[sz, sx] = gt
    np.savez_compressed(ED/'06-10_잠금.npz', 창=np.array([X0, Z0, X1, Z1]), artY=AY, loglow=LL, gapTop=GT, **L)
    print('잠금 끝', f'{time.time()-t0:.0f}s', {k: int(v.sum()) for k, v in L.items()})
if __name__ == '__main__':
    main()
