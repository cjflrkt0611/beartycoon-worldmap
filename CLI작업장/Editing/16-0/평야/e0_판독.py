# -*- coding: utf-8 -*-
"""16-0 평야 13절: 정본 사본(snap_1212d, 12/12 22:22) 전체 겉면 판독. d5/e3 와 같은 블록 분류(s3.luts)를 써서 '땅높이'가 칸 만들기와 똑같다.
G 땅 y, GB 윗면, BL 밑, W 물·용암 꼭대기, TR 나무 덮임, HOL 땅 밑 1–12칸에 빈칸·물·용암, ART 땅 위 12칸 안 인공 블록, BI 바이옴
python -I -X utf8 e0_판독.py <사본 폴더> → 판독_1212d.npz (origin 0,0, 6000×6000)"""
import sys, time, importlib.util
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; WS = HERE.parents[2]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io
spec = importlib.util.spec_from_file_location('s3', WS/'Editing/15-2/나무/s3_배정.py'); s3 = importlib.util.module_from_spec(spec); spec.loader.exec_module(s3)
def scan(a):
    base, rx, rz = a; raw = (Path(base)/f'r.{rx}.{rz}.mca').read_bytes(); S = 512
    o = {k: np.full((S, S), -999, np.int16) for k in ('G', 'W')}; o.update({k: np.full((S, S), -1, np.int32) for k in ('GB', 'BL', 'BI')}); o.update({k: np.zeros((S, S), bool) for k in ('TR', 'HOL', 'ART')})
    yy = np.arange(384)[:, None, None]
    for i in range(1024):
        p = io.payload(raw, i)
        if not p: continue
        cz, cx = divmod(i, 32); r = io.parse(p)[1]; v = io.chunk_volume(r); bio = io.chunk_biomes(r); K = s3.luts(); so = K['G'][v]; any_ = so.any(0); g = 383-np.argmax(so[::-1], 0); g[~any_] = 0; sl = (slice(cz*16, cz*16+16), slice(cx*16, cx*16+16)); up = yy > g; lavaI = np.array([n == 'lava' for n in io.REG.names])
        o['G'][sl] = np.where(any_, g-64, -999); o['GB'][sl] = np.take_along_axis(v, g[None], 0)[0]; o['BL'][sl] = np.take_along_axis(v, np.maximum(g-1, 0)[None], 0)[0]
        w = (K['WAT'][v] & up) | lavaI[v]&(yy >= g); t = 383-np.argmax(w[::-1], 0); o['W'][sl] = np.where(w.any(0), t-64, -999)
        o['TR'][sl] = ((K['LOG'][v] | K['LF'][v] | K['EX'][v]) & up).any(0); o['HOL'][sl] = ((~so | lavaI[v]) & (yy < g) & (yy >= g-12)).any(0)
        bad = ~(K['A'] | K['LOG'] | K['LF'] | K['EX'] | K['SOFT'] | K['NATL'] | K['WAT'])
        o['ART'][sl] = (bad[v] & (yy > g-3) & (yy < g+13)).any(0); zl, xl = np.mgrid[0:16, 0:16]; o['BI'][sl] = bio[g//16, (((g % 16)//4) << 4) | ((zl//4) << 2) | (xl//4)]
    nm = {int(u): io.REG.names[u] for u in np.unique(np.concatenate([np.unique(o['GB']), np.unique(o['BL'])])) if u >= 0}; bn = {int(u): io.BIO.names[u] for u in np.unique(o['BI']) if u >= 0}
    return rx, rz, o, nm, bn
if __name__ == '__main__':
    from multiprocessing import Pool
    base = Path(sys.argv[1])/'region'; regs = [(str(base), x, z) for x in range(12) for z in range(12) if (base/f'r.{x}.{z}.mca').exists()]; F = {}; nms, bns = {}, {}; t0 = time.time()
    for k, (f, d) in dict(G=(-999, np.int16), W=(-999, np.int16), GB=(-1, np.int16), BL=(-1, np.int16), BI=(-1, np.int16), TR=(0, bool), HOL=(0, bool), ART=(0, bool)).items(): F[k] = np.full((6144, 6144), f, d)
    with Pool(8) as pool:
        for rx, rz, o, nm, bn in pool.imap_unordered(scan, regs):
            sl = (slice(rz*512, rz*512+512), slice(rx*512, rx*512+512)); m = np.full(max(list(nm)+[0])+2, -1, np.int32); mb = np.full(max(list(bn)+[0])+2, -1, np.int32)
            for i, n in nm.items(): m[i] = nms.setdefault(n, len(nms))
            for i, n in bn.items(): mb[i] = bns.setdefault(n, len(bns))
            for k in ('G', 'W', 'TR', 'HOL', 'ART'): F[k][sl] = o[k]
            F['GB'][sl] = m[o['GB']]; F['BL'][sl] = m[o['BL']]; F['BI'][sl] = mb[o['BI']]
    np.savez_compressed(HERE/'판독_1212d.npz', **{k: v[:6000, :6000] for k, v in F.items()}, names=np.array(list(nms)), bnames=np.array(list(bns)), when='사본 snap_1212d 2026-12-12 22:22'); print('끝', len(regs), '리전', round(time.time()-t0), '초', len(nms))
