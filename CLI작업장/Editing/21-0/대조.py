"""python 대조.py <항목> <목록.json>: 백업 ↔ 지금 세계 전 청크 대조, 바뀐 칸이 목록과 정확히 같은지(읽기만)."""
import sys, json; from pathlib import Path
WS = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WS/'Source')); B = WS/f'백업/15-1/{sys.argv[1]}_전/region'
def work(fn):
    import b31_io as io, b94_lib as L, numpy as np
    a, b = (B/fn).read_bytes(), (L.AR/fn).read_bytes(); _, rx, rz, _ = fn.split('.'); out = []; be = []
    for i in range(1024):
        p, q = io.payload(a, i), io.payload(b, i)
        if p == q: continue
        r0, r1 = io.parse(p)[1], io.parse(q)[1]; v0, v1 = io.chunk_volume(r0), io.chunk_volume(r1)
        n = [len(r['block_entities'][1][1]) if 'block_entities' in r else 0 for r in (r0, r1)]
        if n[0] != n[1]: be.append((fn, i, n))
        for y, z, x in zip(*np.nonzero(v0 != v1)): out.append((int(x)+int(rx)*512+i % 32*16, int(y)-64, int(z)+int(rz)*512+i//32*16, io.REG.keys[v1[y, z, x]]))
    return out, be
if __name__ == '__main__':
    from multiprocessing import Pool
    F = {(f['x'], f['y'], f['z']): f['후'] for f in json.load(open(WS/sys.argv[2], encoding='utf8'))}; D = {}; E = []
    with Pool(4) as p:
        for o, e in p.imap_unordered(work, sorted(q.name for q in B.glob('*.mca'))): D.update({c[:3]: c[3] for c in o}); E += e
    print('바뀐 칸', len(D), '목록', len(F), '목록 밖', len(D.keys()-F.keys()), '빠짐', len(F.keys()-D.keys()), '블록 다름', sum(D.get(k, '').split('[')[0] != v.split('[')[0] for k, v in F.items()), '블록 엔티티 수 다름', E)
