"""낮출 때 버려지는 블록 엔티티(옛 y < -59+D)·개체(옛 y < -64+D)가 맵(0~6000) 안에 있는지 센다(읽기만).
python -I -X utf8 버린것.py <원본 overworld 폴더> <D>"""
import sys, json, struct
from pathlib import Path
from multiprocessing import Pool
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b31_io as io
SRC = Path(sys.argv[1]); D = int(sys.argv[2])
def gi(v):
    t, b = v
    if isinstance(b, int): return b
    return struct.unpack('>' + {1: 'b', 2: 'h', 3: 'i', 4: 'q'}[t], b)[0]
def one(f):
    out = []
    raw = f.read_bytes()
    if len(raw) < 8192: return out
    for i in range(1024):
        p = io.payload(raw, i)
        if not p: continue
        _, root = io.parse(p)
        if f.parent.name == 'region':
            for b in root.get('block_entities', (9, (10, [])))[1][1]:
                y = gi(b['y'])
                if y < -59 + D:
                    x, z = gi(b['x']), gi(b['z'])
                    out.append(('BE', b['id'][1] if isinstance(b['id'][1], str) else str(b['id'][1]), x, y, z, 0 <= x < 6000 and 0 <= z < 6000))
        else:
            for e in root.get('Entities', (9, (10, [])))[1][1]:
                pos = [v for v in e['Pos'][1][1]]
                x, y, z = [struct.unpack('>d', v)[0] if isinstance(v, bytes) else float(v) for v in pos]
                if -1000 < y < -64 + D:
                    out.append(('개체', str(e['id'][1]), int(x), int(y), int(z), 0 <= x < 6000 and 0 <= z < 6000))
    return out
if __name__ == '__main__':
    fs = sorted((SRC/'region').glob('*.mca')) + sorted((SRC/'entities').glob('*.mca'))
    allr = []
    with Pool(10) as pool:
        for r in pool.imap_unordered(one, fs): allr += r
    from collections import Counter
    print('합계', len(allr), '맵 안', sum(1 for r in allr if r[5]))
    print(Counter((r[0], r[1], r[5]) for r in allr).most_common(40))
    for r in [r for r in allr if r[5]][:50]: print(r)
