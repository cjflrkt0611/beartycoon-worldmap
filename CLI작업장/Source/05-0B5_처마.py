"""05-0B5 처마 판독(읽기만): 42리전(백업/05-0B5)에서 지면(판독 g) 아래 1–30칸 안에 공기(공기·동굴 공기) 3칸 이상이 이어지는 열 = 땅이 걸친 열(아치·처마·동굴 천장).
사막 침식 아치·포니 자연 아치 잠금에 씀. 출력 Editing/05-0B5_처마.npz (OHK 6000×6000 bool). 실행: python -I Source/05-0B5_처마.py"""
import sys, json, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from multiprocessing import Pool
WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'
RS = json.loads((WS/'QA/05-0B5_백업.json').read_text(encoding='utf8'))['허용리전']
def job(args):
    rn, g = args
    from b31_io import payload, parse, chunk_volume, REG
    raw = (WS/'백업/05-0B5'/(rn+'.mca')).read_bytes()
    airs = np.zeros(len(REG.names) + 4096, bool)
    out = np.zeros((512, 512), bool)
    for i in range(1024):
        cxl, czl = i % 32, i//32
        pl = payload(raw, i)
        if pl is None: continue
        _, root = parse(pl); v = chunk_volume(root)
        for k, n in enumerate(REG.names):
            if n in ('air', 'cave_air'): airs[k] = True
        A = airs[v]                                  # (384,16,16)
        gg = g[czl*16:czl*16+16, cxl*16:cxl*16+16].astype(np.int32) + 64
        for lz in range(16):
            for lx in range(16):
                y = gg[lz, lx]
                if y <= 4: continue
                col = A[max(0, y-30):y, lz, lx]
                run = 0; best = 0
                for a in col:
                    run = run+1 if a else 0; best = max(best, run)
                out[czl*16+lz, cxl*16+lx] = best >= 3
    return rn, out
def main():
    t0 = time.time()
    S = np.load(ED/'05-0B5_전판독.npz'); g = np.pad(S['g'], ((0, 144), (0, 144)), mode='edge')
    O = np.zeros((6144, 6144), bool)
    jobs = []
    for rn in RS:
        rx, rz = map(int, rn.split('.')[1:3]); jobs.append((rn, g[rz*512:rz*512+512, rx*512:rx*512+512]))
    with Pool(8) as p:
        for rn, o in p.imap_unordered(job, jobs):
            rx, rz = map(int, rn.split('.')[1:3]); O[rz*512:rz*512+512, rx*512:rx*512+512] = o
    np.savez_compressed(ED/'05-0B5_처마.npz', OHK=O[:6000, :6000])
    print('끝', f'{time.time()-t0:.0f}s', int(O.sum()))
if __name__ == '__main__':
    main()
