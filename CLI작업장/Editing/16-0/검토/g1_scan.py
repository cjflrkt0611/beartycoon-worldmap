"""길정리 자리 5곳 판독(지금 / 길정리 쓰기 전) → g1_<자리>.npz + 뜬 덩어리·받침 없는 풀·자갈."""
import sys, json, time
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\검토')
import numpy as np
from multiprocessing import Pool
from common import *
import tilescan
SITES = {'진입로_서': (2360, 3240, 2620, 3380), '진입로_북동': (3500, 2720, 3700, 2900), '황혼': (2820, 1560, 2960, 1700), '늪북': (1830, 4040, 1970, 4310), '동북': (3800, 1360, 3940, 1480)}
if __name__ == '__main__':
    keys = json.load(open(HERE/'d1_keys.json', encoding='utf8'))
    for k in keys: norm(k)
    p = np.load(HERE/'d1_16-0_길정리.npz'); ch = np.stack([p['x'], p['y'], p['z']], 1)
    jobs = []; tl = {}
    for nm_, (x0, z0, x1, z1) in SITES.items():
        T = [(tx, tz) for tx in range(x0//128, x1//128+1) for tz in range(z0//128, z1//128+1)]; tl[nm_] = T
        for st in ('now', '16-0_길정리'):
            for tx, tz in T:
                m = (ch[:, 0] >= tx*128-16) & (ch[:, 0] < tx*128+144) & (ch[:, 2] >= tz*128-16) & (ch[:, 2] < tz*128+144)
                jobs.append((st, tx, tz, ch[m] if m.any() else None))
    res = {}
    with Pool(10) as P:
        for out in P.imap_unordered(tilescan.scan, jobs):
            remap = np.array([norm(k) for k in out['keys']], np.int32)
            for k in ('TOP', 'STOP'): out[k] = remap[out[k]]
            res[(out['stage'], out['tx'], out['tz'])] = out
    chk = {}
    for nm_, T in tl.items():
        txs = [t[0] for t in T]; tzs = [t[1] for t in T]; OX, OZ = min(txs)*128, min(tzs)*128
        NX, NZ = (max(txs)-min(txs)+1)*128, (max(tzs)-min(tzs)+1)*128
        arrs = {}
        for st, tag in (('now', 'now'), ('16-0_길정리', 'pre')):
            for k in ('H', 'TOP', 'S', 'STOP', 'WC'):
                A = np.zeros((NZ, NX), np.int32)
                for tx, tz in T: A[(tz*128-OZ):(tz*128-OZ+128), (tx*128-OX):(tx*128-OX+128)] = res[(st, tx, tz)][k]
                arrs[f'{k}_{tag}'] = A
            chk[f'{nm_}_{tag}'] = {k: sum((res[(st, tx, tz)][k] for tx, tz in T), []) for k in ('floating', 'unsup_plant', 'unsup_grav')}
        np.savez_compressed(HERE/f'g1_{nm_}.npz', OX=OX, OZ=OZ, **arrs)
    json.dump(io.REG.keys, open(HERE/'g1_keys.json', 'w', encoding='utf8'), ensure_ascii=False)
    json.dump(chk, open(HERE/'g1_검사.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
    for k, v in chk.items(): print(k, {kk: len(vv) for kk, vv in v.items()}, v['floating'][:3], v['unsup_plant'][:3], v['unsup_grav'][:3])
