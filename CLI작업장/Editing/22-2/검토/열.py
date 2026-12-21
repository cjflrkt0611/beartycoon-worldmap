"""열 보기: x z y0 y1 [x z ...] → 그 칸들의 블록과 목록 전/후."""
import sys, json
from pathlib import Path
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b94_lib as L, b31_io as io
QA = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\QA\22-2')
lst = {(e['x'], e['y'], e['z']): e for e in json.load(open(QA/'소품전체.json', encoding='utf8'))}
a = list(map(int, sys.argv[1:]))
y0, y1 = a[-2], a[-1]; pts = list(zip(a[:-2:2], a[1:-2:2]))
xs = [p[0] for p in pts]; zs = [p[1] for p in pts]
V, (ox, oz) = L.read_box(min(xs), min(zs), max(xs), max(zs))
for x, z in pts:
    print(f'--- {x} {z}')
    for y in range(y1, y0 - 1, -1):
        s = io.REG.keys[V[y + 64, z - oz, x - ox]].replace('minecraft:', '')
        e = lst.get((x, y, z))
        print(f'{y:4} {s}' + (f'   <= 전 {e["전"].replace("minecraft:", "")}' if e else ''))
