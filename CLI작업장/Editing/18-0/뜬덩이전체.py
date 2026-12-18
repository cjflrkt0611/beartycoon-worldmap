"""18-0 맵 전체 뜬 덩이 검사(읽기만, 눈에 보이는 기준).
받침 = 공기·풀·꽃 아닌 모든 블록(잎·줄기·물·맹그로브 뿌리 포함). 26방(모서리 닿음 포함)으로 묶어 맵 바닥(Y-64)에 닿지 않는 덩이 = 뜬 덩이.
타일 256칸 + 둘레 32칸을 읽고, 둘레에 닿는 덩이는 판정하지 않는다(타일 가운데 칸이 든 덩이만 적음).
python -I -X utf8 뜬덩이전체.py → QA/18-0/뜬덩이.json"""
import os, sys, json, time, collections
from pathlib import Path
WS = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WS/'Source'))
import numpy as np
from scipy import ndimage as ndi
M = 32
def work(t):
    import scan151, b31_io as io, b94_lib as L
    tx, tz = t; x0, z0, w = tx-M, tz-M, 256+2*M
    V, B, have = scan151.load(str(L.AR), x0, z0, w); T = scan151.tables()
    ROOTS = np.array([n in ('mangrove_roots', 'muddy_mangrove_roots') for n in io.REG.names])
    solid = ~(T['air'][V] | T['plant'][V]) | ROOTS[V]
    lab, n = ndi.label(solid, np.ones((3, 3, 3)), output=np.int32)
    bad = np.zeros(n+1, bool)
    for s in (lab[0], lab[:, 0], lab[:, -1], lab[:, :, 0], lab[:, :, -1]): bad[np.unique(s)] = True
    bad[0] = True
    keep = ~bad[lab] ; idx = np.nonzero(keep)
    out = []
    if len(idx[0]):
        objs = ndi.find_objects(np.where(keep, lab, 0))
        names = np.array(io.REG.names)
        for c, sl in enumerate(objs, 1):
            if sl is None: continue
            m = lab[sl] == c; ys, zs, xs = [a + s.start for a, s in zip(np.nonzero(m), sl)]
            cx, cz = xs.min()+x0, zs.min()+z0
            if not (tx <= cx < tx+256 and tz <= cz < tz+256): continue
            bl = collections.Counter(names[V[ys, zs, xs]]); k = lambda f: int(sum(v for b, v in bl.items() if f(b)))
            out.append(dict(x=int(xs[0]+x0), y=int(ys[0]-64), z=int(zs[0]+z0), n=int(m.sum()), bbox=[int(xs.min()+x0), int(ys.min()-64), int(zs.min()+z0), int(xs.max()+x0), int(ys.max()-64), int(zs.max()+z0)],
                            잎=k(lambda b: b.endswith('leaves')), 줄기=k(lambda b: b.endswith(('_log', '_wood', '_stem', '_hyphae'))), 물=k(lambda b: b in ('water', 'lava', 'bubble_column')),
                            블록=dict(bl.most_common(5))))
    return t, out
if __name__ == '__main__':
    from multiprocessing import Pool
    tiles = [(x, z) for x in range(0, 6000, 256) for z in range(0, 6000, 256)]
    if '--시험' in sys.argv: tiles = [(3328, 3840), (3328, 4096), (4352, 1792)]
    res = []; t0 = time.time()
    with Pool(3) as p:
        for i, (t, o) in enumerate(p.imap_unordered(work, tiles), 1):
            res += o
            if i % 48 == 0: print(i, len(tiles), f'{(time.time()-t0)/60:.1f}분', len(res), flush=True)
    Q = WS/'QA/18-0'; Q.mkdir(parents=True, exist_ok=True)
    json.dump(res, open(Q/('뜬덩이_시험.json' if '--시험' in sys.argv else '뜬덩이.json'), 'w', encoding='utf8'), ensure_ascii=False)
    print('뜬 덩이', len(res), '칸', sum(r['n'] for r in res))
