# 정본 세계 전체(리전 x −1..11, z −1..11)를 열 단위로 읽어 둔다(읽기만).
# 결과: 이 폴더 판독_전체.npz — ground(맨 위 지반 Y), top(맨 위 비공기 Y), fluid(지반 위 물·용암 맨 위 Y), gname·topname(이름 번호), biome(지반 칸 바이옴 번호)
# 사용: python -I -X utf8 r1_전체판독.py
import sys, os, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵')
os.environ['C12_REGION'] = os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치\dimensions\minecraft\overworld\region')
sys.path.insert(0, str(ROOT/'CLI작업장'/'Source')); sys.path.insert(0, str(ROOT/'CLI작업장'/'Editing'/'12-2'))
import numpy as np
import c12
X0, Z0, X1, Z1 = -512, -512, 6144, 6144
NONE = -64
def main():
    from multiprocessing import Pool
    H, W = Z1-Z0, X1-X0
    d = {k: np.full((H, W), NONE, np.int16) for k in ('ground', 'top', 'fluid')}
    d.update({k: np.full((H, W), -1, np.int32) for k in ('gname', 'topname', 'biome')})
    d['lava'] = np.zeros((H, W), bool); d['art'] = np.zeros((H, W), bool); d['tree'] = np.zeros((H, W), bool)
    names = {}; bnames = {}
    jobs = [(rx, rz, X0, Z0, X1, Z1) for rz in range(Z0//512, (Z1-1)//512+1) for rx in range(X0//512, (X1-1)//512+1)]
    t = time.time(); n = 0
    with Pool(10) as pool:
        for rx, rz, out, ids, fl, bio, nm, bn in pool.imap_unordered(c12._region_cols, jobs):
            n += 1
            ax0, az0 = max(X0, rx*512), max(Z0, rz*512); ax1, az1 = min(X1, rx*512+512), min(Z1, rz*512+512)
            src = (slice(az0-rz*512, az1-rz*512), slice(ax0-rx*512, ax1-rx*512)); dst = (slice(az0-Z0, az1-Z0), slice(ax0-X0, ax1-X0))
            for k in ('ground', 'top', 'fluid'): d[k][dst] = out[k][src]
            for k in ('lava', 'art', 'tree'): d[k][dst] = fl[k][src]
            lut = np.array([names.setdefault(x, len(names)) for x in nm]+[-1], np.int32)
            for k in ('gname', 'topname'): d[k][dst] = lut[ids[k][src]]
            bl = np.array([bnames.setdefault(x.split(':')[-1], len(bnames)) for x in bn]+[-1], np.int32)
            d['biome'][dst] = bl[bio[src]]
            if n % 10 == 0: print('리전', n, '/', len(jobs), round(time.time()-t), '초', flush=True)
    d['names'] = np.array(list(names)); d['biomes'] = np.array(list(bnames)); d['box'] = np.array([X0, Z0, X1, Z1])
    np.savez_compressed(HERE/'판독_전체.npz', **d)
    print('끝', round(time.time()-t), '초')
if __name__ == '__main__':
    main()
