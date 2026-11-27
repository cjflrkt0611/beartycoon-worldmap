"""추가 검사: 12-1에서 얹은 지형 청크의 빛·높이 지도 상태 판독. light.py <bk|wd>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib12 import *
from collections import Counter
root = BK if sys.argv[1] == 'bk' else WD; out = {}
for nm_, (x, z) in (('r.0.1', (152, 1305)), ('r.7.0', (3740, 390)), ('r.7.5', (3700, 3059))):
    cx0, cz0 = x >> 4, z >> 4; raw = (root / RG / f'r.{cx0 >> 5}.{cz0 >> 5}.mca').read_bytes(); rows = []
    # 리전 전체에서 isLightOn=0 청크 수
    off = Counter(); 
    for i in range(1024):
        p = io.payload(raw, i)
        if p is None: continue
        _, r = io.parse(p); lo = io.gint(r, 'isLightOn') if 'isLightOn' in r else None; off[lo] += 1
    for cx in range(cx0 - 2, cx0 + 3):
        for cz in range(cz0 - 2, cz0 + 3):
            p = io.payload(raw, (cz & 31) * 32 + (cx & 31))
            if p is None: rows.append((cx, cz, None)); continue
            _, r = io.parse(p); hm = sorted(r['Heightmaps'][1].keys()) if 'Heightmaps' in r else []
            secs = r['sections'][1][1]; sl = sum('SkyLight' in s for s in secs); bl = sum('BlockLight' in s for s in secs)
            rows.append((cx, cz, io.gint(r, 'isLightOn') if 'isLightOn' in r else None, len(hm), sl, bl, r['Status'][1] if 'Status' in r else None))
    c = Counter((r[2], r[3] if len(r) > 3 else None) for r in rows)
    out[nm_] = dict(리전_isLightOn분포={str(k): v for k, v in off.items()}, 둘레25청크=rows)
    print(nm_, '리전 isLightOn 분포', dict(off), '| 둘레 25청크 (isLightOn, 높이지도 수) 분포', dict(c), '| 하늘빛 있는 섹션 합', sum(r[4] for r in rows if len(r) > 4), '상태', Counter(r[6] for r in rows if len(r) > 6))
json.dump(out, open(Q / f'빛_{sys.argv[1]}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0, default=str)
