"""낮춘 차원과 원본 차원을 블록·바이옴·블록엔티티·개체 수로 대조한다(읽기만).
python -I -X utf8 대조.py <원본 차원> <낮춘 차원> [리전 이름 …] → 표준 출력 json 한 줄씩, 끝에 합계
블록: 새 Y(-59..271) = 원래 Y+48, 새 Y272..319 = 공기, 새 Y-64..-60 = 원래 Y-16..-12 이거나 기반암.
바이옴: 새 섹션 n = 원래 섹션 n+3 (n ≤ 16)."""
import sys, json, struct
from pathlib import Path
from multiprocessing import Pool
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import numpy as np, os
D = int(os.environ.get('BT_D', '48'))
import b31_io as io
AIR = io.REG.get('air'); CAIR = io.REG.get('cave_air'); VAIR = io.REG.get('void_air'); BED = io.REG.get('bedrock')

def be_count(root): return len(root['block_entities'][1][1])

def one(a):
    src, dst, fn = a
    r = {'리전': fn, '청크': 0, '없어진청크': 0, '블록다름': 0, '위공기아님': 0, '밑다름': 0, '바이옴다름': 0, 'BE원': 0, 'BE새': 0, '개체원': 0, '개체새': 0}
    A = (Path(src)/'region'/fn).read_bytes(); B = (Path(dst)/'region'/fn).read_bytes()
    for i in range(1024):
        p = io.payload(A, i)
        if not p: continue
        q = io.payload(B, i)
        if not q: r['없어진청크'] += 1; continue
        ra = io.parse(p)[1]; rb = io.parse(q)[1]; r['청크'] += 1
        va = io.chunk_volume(ra); vb = io.chunk_volume(rb)
        d = (vb[5:384-D] != va[5+D:384]).sum(); r['블록다름'] += int(d)
        top = vb[384-D:]; r['위공기아님'] += int(((top != AIR) & (top != CAIR) & (top != VAIR)).sum())
        bot = vb[:5]; ok = (bot == va[D:D+5]) | (bot == BED); r['밑다름'] += int((~ok).sum())
        ba = io.chunk_biomes(ra); bb = io.chunk_biomes(rb)
        r['바이옴다름'] += int((bb[0:20-D//16] != ba[D//16:20]).sum())
        r['BE원'] += sum(1 for b in ra['block_entities'][1][1] if io.gint(b, 'y') - D >= -59); r['BE새'] += be_count(rb)
    for sub in ('entities',):
        fa = Path(src)/sub/fn; fb = Path(dst)/sub/fn
        if fa.exists():
            A = fa.read_bytes(); B = fb.read_bytes() if fb.exists() else b''
            for i in range(1024):
                p = io.payload(A, i)
                if p: r['개체원'] += len(io.parse(p)[1].get('Entities', (9, (10, [])))[1][1])
                q = io.payload(B, i) if B else None
                if q: r['개체새'] += len(io.parse(q)[1].get('Entities', (9, (10, [])))[1][1])
    return r

if __name__ == '__main__':
    src, dst = sys.argv[1], sys.argv[2]
    fns = sys.argv[3:] or sorted(f.name for f in (Path(dst)/'region').glob('*.mca') if f.stat().st_size >= 8192)
    tot = {}
    with Pool(10) as pool:
        for r in pool.imap_unordered(one, [(src, dst, f) for f in fns]):
            bad = r['블록다름'] or r['위공기아님'] or r['밑다름'] or r['바이옴다름'] or r['BE원'] != r['BE새']
            if bad or len(fns) <= 5: print(json.dumps(r, ensure_ascii=False), flush=True)
            for k, v in r.items():
                if k != '리전': tot[k] = tot.get(k, 0) + v
    print('합계', json.dumps(tot, ensure_ascii=False))
