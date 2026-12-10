"""16-0 나무섬흙 1: 세계 전체에서 원목 칸이 많은 청크(큰 나무 후보)를 찾는다(읽기만).
python -I -X utf8 a4_큰나무찾기.py → a4_큰나무.json (청크마다 원목 칸 수·종류·최고 Y)"""
import sys, json, collections, time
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
        c = collections.Counter(); ymax = -999
        for s in root['sections'][1][1]:
            if 'block_states' not in s: continue
            pal = [e['Name'][1].split(':')[-1] for e in s['block_states'][1]['palette'][1][1]]
            w = [j for j, n in enumerate(pal) if n.endswith('_wood') or n.endswith('_log')]
            if not w: continue
            arr = io.unpack_states(s['block_states'][1])
            for j in w:
                k = int((arr == io.REG.get('minecraft:'+pal[j], **{kk: v[1] for kk, v in s['block_states'][1]['palette'][1][1][j].get('Properties', (10, {}))[1].items()})).sum())
                c[pal[j]] += k
        tot = sum(c.values())
        if tot >= 600: out.append((X, Z, tot, dict(c)))
    return out

if __name__ == '__main__':
    import b94_lib as L
    files = sorted(str(f) for f in L.AR.glob('r.*.mca'))
    t0 = time.time(); allc = []
    with Pool(10) as P:
        for k, r in enumerate(P.imap_unordered(scan_region, files)):
            allc += r
    json.dump(allc, open(OUT/'a4_큰나무.json', 'w', encoding='utf8'), ensure_ascii=False)
    print('원목 600칸↑ 청크', len(allc), f'{time.time()-t0:.0f}s')
