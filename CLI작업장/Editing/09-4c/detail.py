"""09-4c: 검사 상세 — 1배 설계도에도 같은 검사, 2배에서 걸린 칸의 이웃 블록.
실행: python -I -X utf8 detail.py"""
import sys, json
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.argv = [sys.argv[0], 'none']
import check_schem as C
out = {}
for stem in C.STEMS:
    _, O1, _ = C.loadp(C.BK/f'{stem}.schem'); _, O2, _ = C.loadp(C.SCH/f'{stem}.schem')
    r1, g1 = C.check(O1); r2, g2 = C.check(O2)
    H, Ln, W = O2.shape
    def at(x, y, z):
        if not (0 <= y < H and 0 <= z < Ln and 0 <= x < W): return '밖'
        return C.K2.short(O2[y, z, x])
    det = {}
    for kind in ('덩굴', '사다리', '이끼카펫'):
        rows = []
        for c in r2[kind][:6]:
            x, y, z = c[:3]
            rows.append(dict(칸=c, 자기=at(x, y, z), 북=at(x, y, z-1), 남=at(x, y, z+1), 서=at(x-1, y, z), 동=at(x+1, y, z), 위=at(x, y+1, z), 아래=at(x, y-1, z)))
        if rows: det[kind] = rows
    out[stem] = dict(일배수={k: len(v) for k, v in r1.items() if v}, 일배떨어진덩어리=[g['칸'] for g in g1], 이배떨어진덩어리=[(g['칸'], g['예'], at(*g['예'])) for g in g2], 상세=det)
    print(stem, '1배', out[stem]['일배수'], '1배덩어리', len(g1), '2배덩어리', [(g['칸'], at(*g['예'])) for g in g2][:8])
json.dump(out, open(C.QA/'설계도검사_상세.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
