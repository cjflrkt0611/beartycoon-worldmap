"""09-4c: 설계도 상자 보기. 실행: python -I -X utf8 peek.py <stem> <1|2> x0 x1 y0 y1 z0 z1  (빈칸 아닌 칸만)"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
a = sys.argv[1:]; sys.argv = [sys.argv[0], 'none']
import check_schem as C
stem, k = a[0], a[1]; x0, x1, y0, y1, z0, z1 = map(int, a[2:8])
_, O, s = C.loadp((C.BK if k == '1' else C.SCH)/f'{stem}.schem')
print(stem, k, s)
for y in range(y0, y1 + 1):
    for z in range(z0, z1 + 1):
        row = [C.K2.short(O[y, z, x]).split('[')[0] if 0 <= y < O.shape[0] and 0 <= z < O.shape[1] and 0 <= x < O.shape[2] else '밖' for x in range(x0, x1 + 1)]
        print(f'y{y} z{z}: ' + ' | '.join(r.replace('air', '.') for r in row))
