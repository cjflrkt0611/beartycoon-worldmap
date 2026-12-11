"""16-0 길정리 0단계: 정본 전체 판독(읽기만). 리전마다 땅 높이·윗면 재질·물·나무·인공·바이옴, 흙길 칸 전부.
출력: 판독.npz (G, GB, W, LV, TR, TK, ART, BI, gnames, bnames, origin), 흙길.npz (x,y,z,위,밑,땅y 이름번호)
실행: python -I -X utf8 scan.py [시험 rx rz]"""
import sys, time, json, subprocess
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import scanlib as S
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b94_lib as L
from multiprocessing import Pool
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:6.1f}s]', *a, flush=True)
if __name__ == '__main__':
    if b'javaw.exe' in subprocess.run(['tasklist', '/FI', 'IMAGENAME eq javaw.exe', '/NH'], capture_output=True).stdout.lower(): sys.exit('게임이 켜져 있어 읽지 않음')
    if len(sys.argv) > 1 and sys.argv[1] == '시험':
        r = S.scan_region((str(L.AR), int(sys.argv[2]), int(sys.argv[3])))
        log('시험 끝', r['ok'], len(r.get('P', [])), r['P'][:3] if r.get('P') else None); sys.exit()
    regs = sorted((int(f.stem.split('.')[1]), int(f.stem.split('.')[2])) for f in L.AR.glob('r.*.*.mca'))
    rxs = [a for a, b in regs]; rzs = [b for a, b in regs]
    RX0, RZ0 = min(rxs), min(rzs); NX, NZ = (max(rxs)-RX0+1)*512, (max(rzs)-RZ0+1)*512
    OX, OZ = RX0*512, RZ0*512
    G = np.full((NZ, NX), -999, np.int16); GB = np.full((NZ, NX), -1, np.int16); W = np.full((NZ, NX), -999, np.int16)
    LV = np.zeros((NZ, NX), bool); TR = np.zeros((NZ, NX), bool); TK = np.zeros((NZ, NX), bool); ART = np.zeros((NZ, NX), bool)
    BI = np.full((NZ, NX), -1, np.int16)
    gnames = {}; bnames = {}; PP = []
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
            PP += r['P']
            if k % 10 == 0: log('리전', k+1, '/', len(regs), '흙길 누계', len(PP))
    gl = [n for n, _ in sorted(gnames.items(), key=lambda t: t[1])]; bl = [n for n, _ in sorted(bnames.items(), key=lambda t: t[1])]
    np.savez_compressed(HERE/'판독2.npz', G=G, GB=GB, W=W, LV=LV, TR=TR, TK=TK, ART=ART, BI=BI, gnames=np.array(gl), bnames=np.array(bl), origin=np.array([OX, OZ]))
    nm = {}
    arr = np.array([(x, y, z, nm.setdefault(u, len(nm)), nm.setdefault(d, len(nm)), g) for x, y, z, u, d, g in PP], np.int32).reshape(-1, 6)
    np.savez_compressed(HERE/'흙길2.npz', P=arr, names=np.array([n for n, _ in sorted(nm.items(), key=lambda t: t[1])]))
    log('끝', '흙길 칸', len(PP), '크기', NX, NZ, '원점', OX, OZ)
