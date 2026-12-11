# 섬을 서쪽 끝 xmin 에 붙일 때 깎을 땅 칸 수(멜레멜레·아칼라, 회전별 최소) — 경계를 얼마나 넓힐지 고르는 표(읽기만)
import sys, json
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
sys.argv = [sys.argv[0]]
import importlib.util
spec = importlib.util.spec_from_file_location('p1', HERE/'p1_서쪽배치계산.py')
src = (HERE/'p1_서쪽배치계산.py').read_text(encoding='utf8').split('out = dict(GAP=GAP')[0]
ns = {'__file__': str(HERE/'p1_서쪽배치계산.py'), '__name__': 'p1x'}
exec(compile(src, 'p1', 'exec'), ns)
best_inside = ns['best_inside']
res = {}
for xmin in (-288, -224, -160, -96, -32, 24):
    row = {}
    for name, zr in (('멜레멜레', range(2780, 2961, 30)), ('아칼라', range(3460, 3781, 40))):
        c = []
        for k in range(4):
            for cz2 in zr:
                r = best_inside(name, k, cz2, xmin); c.append(r)
        b = sorted(c, key=lambda r: (r['보호침범칸'], r['깎을땅칸']))[0]
        row[name] = dict(k=b['k'], cz=b['cz'], cx=b['cx'], x범위=b['x범위'], z범위=b['z범위'], 깎을땅칸=b['깎을땅칸'], 깎을받침칸=b['깎을받침칸'], 맵밖칸=b['맵밖칸'])
    res[xmin] = row
    print(xmin, json.dumps(row, ensure_ascii=False))
json.dump(res, open(HERE/'깎기곡선.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
