"""화산 상자(x128–2047, z128–2175) 판독: 지금(now)과 화산 쓰기 전(16-0_화산물 전) 두 판. → v1_판독.npz, v1_검사.json"""
import sys, json, time
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\검토')
import numpy as np
from multiprocessing import Pool
from common import *
import tilescan
ST = ('now', '16-0_화산물')
if __name__ == '__main__':
    t0 = time.time()
    keys = json.load(open(HERE/'d1_keys.json', encoding='utf8'))
    for k in keys: norm(k)
    ch = []
    for t in ('16-0_화산물', '16-0_화산지형', '16-0_화산길'):
        p = np.load(HERE/f'd1_{t}.npz'); ch.append(np.stack([p['x'], p['y'], p['z']], 1))
    ch = np.concatenate(ch)
    TX = range(1, 16); TZ = range(1, 17)
    jobs = []
    for stage in ST:
        for tx in TX:
            for tz in TZ:
                m = (ch[:, 0] >= tx*128-16) & (ch[:, 0] < tx*128+144) & (ch[:, 2] >= tz*128-16) & (ch[:, 2] < tz*128+144)
                jobs.append((stage, tx, tz, ch[m] if m.any() else None))
    NX, NZ = len(TX)*128, len(TZ)*128; OX, OZ = 128, 128
    maps = {s: {k: np.zeros((NZ, NX), np.int32) for k in ('H', 'TOP', 'WC', 'WT', 'LC', 'S', 'STOP')} for s in ST}
    res = {s: dict(wl=[], floating=[], unsup_plant=[], unsup_grav=[]) for s in ST}
    with Pool(10) as P:
        for out in P.imap_unordered(tilescan.scan, jobs):
            s = out['stage']; remap = np.array([norm(k) for k in out['keys']], np.int32)
            zs, xs = out['tz']*128-OZ, out['tx']*128-OX
            for k in maps[s]:
                a = out[k]
                if k in ('TOP', 'STOP'): a = remap[a]
                maps[s][k][zs:zs+128, xs:xs+128] = a
            for k in res[s]: res[s][k] += out[k]
    np.savez_compressed(HERE/'v1_판독.npz', **{f'{k}_{"now" if s == "now" else "pre"}': v for s in ST for k, v in maps[s].items()}, OX=OX, OZ=OZ)
    json.dump(io.REG.keys, open(HERE/'v1_keys.json', 'w', encoding='utf8'), ensure_ascii=False)
    json.dump({("now" if s == "now" else "pre"): v for s, v in res.items()}, open(HERE/'v1_검사.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
    for s in ST:
        print(s, {k: len(v) for k, v in res[s].items()})
    print('시간', round(time.time()-t0))
