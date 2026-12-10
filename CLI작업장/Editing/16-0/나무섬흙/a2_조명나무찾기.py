"""16-0 나무섬흙 1: 정본 세계 전체에서 발광석을 찾아 둘레(4칸) 색유리·잎·원목과 함께 조명 나무로 묶는다(읽기만).
python -I -X utf8 a2_조명나무찾기.py   → a2_발광석.npz(좌표·둘레 종류), a2_조명나무.json"""
import sys, os, json, struct, collections, time
from pathlib import Path
from multiprocessing import Pool
import numpy as np
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
OUT = Path(__file__).parent

def scan_region(f):
    import b31_io as io
    raw = Path(f).read_bytes(); rx, rz = [int(v) for v in Path(f).name.split('.')[1:3]]
    out = []
    for i in range(1024):
        p = io.payload(raw, i)
        if not p: continue
        name, root = io.parse(p)
        cz, cx = divmod(i, 32); X, Z = rx*512+cx*16, rz*512+cz*16
        hit = False
        for s in root['sections'][1][1]:
            if 'block_states' not in s: continue
            pal = s['block_states'][1]['palette'][1][1]
            if any(e['Name'][1] == 'minecraft:glowstone' for e in pal): hit = True; break
        if not hit: continue
        v = io.chunk_volume(root)
        names = np.array(io.REG.names)
        N = names[v]
        gy, gz, gx = np.nonzero(N == 'glowstone')
        for y, z, x in zip(gy, gz, gx):
            # 둘레 4칸(청크 안만 — 청크 경계 근처는 대략)
            sl = N[max(y-4, 0):y+5, max(z-4, 0):z+5, max(x-4, 0):x+5]
            c = collections.Counter()
            for n in np.unique(sl):
                if n.endswith('stained_glass') or n == 'glass' or n.endswith('_leaves') or n.endswith('_log') or n.endswith('_wood') or n in ('chain', 'iron_chain') or n.endswith('_fence'):
                    c[n] = int((sl == n).sum())
            out.append((int(X+x), int(y-64), int(Z+z), dict(c)))
    return out

if __name__ == '__main__':
    import b94_lib as L
    files = sorted(str(f) for f in L.AR.glob('r.*.mca'))
    t0 = time.time(); allg = []
    with Pool(10) as P:
        for k, r in enumerate(P.imap_unordered(scan_region, files)):
            allg += r
            if k % 20 == 0: print(k, len(files), len(allg), f'{time.time()-t0:.0f}s', flush=True)
    json.dump(allg, open(OUT/'a2_발광석.json', 'w', encoding='utf8'), ensure_ascii=False)
    # 나무에 달린 것: 둘레에 색유리 + (잎 또는 원목)
    tree = [g for g in allg if any(k.endswith('stained_glass') or k == 'glass' for k in g[3]) and any(k.endswith('_leaves') or k.endswith('_log') or k.endswith('_wood') for k in g[3])]
    other = [g for g in allg if g not in tree]
    print('발광석', len(allg), '나무 조명', len(tree), '그 밖', len(other), f'{time.time()-t0:.0f}s')
    json.dump(dict(나무조명=tree, 그밖=other), open(OUT/'a2_조명나무.json', 'w', encoding='utf8'), ensure_ascii=False)
