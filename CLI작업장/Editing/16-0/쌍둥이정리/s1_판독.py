"""16-0 쌍둥이정리 2번(흙길 조각): 지금 정본 전체 판독(읽기만). 길정리/scan2.py 를 이 폴더 출력으로 옮긴 것.
출력: 판독3.npz (G, GB, W, LV, TR, TK, ART, BI, gnames, bnames, origin)
실행: python -I -X utf8 s1_판독.py"""
import sys, time, subprocess
sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'길정리'))
import scanlib as S
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b94_lib as L
from multiprocessing import Pool
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:6.1f}s]', *a, flush=True)
if __name__ == '__main__':
    if b'javaw.exe' in subprocess.run(['tasklist', '/FI', 'IMAGENAME eq javaw.exe', '/NH'], capture_output=True).stdout.lower(): sys.exit('게임이 켜져 있어 읽지 않음')
    regs = sorted((int(f.stem.split('.')[1]), int(f.stem.split('.')[2])) for f in L.AR.glob('r.*.*.mca'))
    rxs = [a for a, b in regs]; rzs = [b for a, b in regs]
    RX0, RZ0 = min(rxs), min(rzs); NX, NZ = (max(rxs)-RX0+1)*512, (max(rzs)-RZ0+1)*512
    OX, OZ = RX0*512, RZ0*512
    G = np.full((NZ, NX), -999, np.int16); GB = np.full((NZ, NX), -1, np.int16); W = np.full((NZ, NX), -999, np.int16)
    LV = np.zeros((NZ, NX), bool); TR = np.zeros((NZ, NX), bool); TK = np.zeros((NZ, NX), bool); ART = np.zeros((NZ, NX), bool)
    BI = np.full((NZ, NX), -1, np.int16)
    gnames = {}; bnames = {}
    with Pool(10) as pool:
        for k, r in enumerate(pool.imap_unordered(S.scan_region, [(str(L.AR), a, b) for a, b in regs])):
            if not r['ok']: continue
            z0, x0 = (r['rz']-RZ0)*512, (r['rx']-RX0)*512; sl = (slice(z0, z0+512), slice(x0, x0+512))
            gm = np.full(max(r['GBn'])+2, -1, np.int32)
            for i_, n_ in r['GBn'].items():
                if i_ >= 0: gm[i_] = gnames.setdefault(n_, len(gnames))
            bm = np.full(max(r['BIn'])+2, -1, np.int32)
            for i_, n_ in r['BIn'].items():
                if i_ >= 0: bm[i_] = bnames.setdefault(n_, len(bnames))
            G[sl] = r['G']; GB[sl] = gm[r['GB']]; W[sl] = r['W']; LV[sl] = r['LV']; TR[sl] = r['TR']; TK[sl] = r['TK']; ART[sl] = r['ART']; BI[sl] = bm[r['BI']]
            if k % 20 == 0: log('리전', k+1, '/', len(regs))
    gl = [n for n, _ in sorted(gnames.items(), key=lambda t: t[1])]; bl = [n for n, _ in sorted(bnames.items(), key=lambda t: t[1])]
    np.savez_compressed(HERE/'판독3.npz', G=G, GB=GB, W=W, LV=LV, TR=TR, TK=TK, ART=ART, BI=BI, gnames=np.array(gl), bnames=np.array(bl), origin=np.array([OX, OZ]))
    log('끝', '크기', NX, NZ, '원점', OX, OZ)
