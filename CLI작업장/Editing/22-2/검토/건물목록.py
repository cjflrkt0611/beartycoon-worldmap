"""x z r → 설치 기록 중 상자가 그 둘레 r 안에 걸치는 것."""
import sys
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source'); sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\22-0')
import 건물대조 as G
x, z, r = map(int, sys.argv[1:4])
for d in G.log_entries():
    b = d.get('box')
    if not b: continue
    a0, a1 = min(b['x1'], b['x2']), max(b['x1'], b['x2']); c0, c1 = min(b['z1'], b['z2']), max(b['z1'], b['z2'])
    dx = max(a0 - x, 0, x - a1); dz = max(c0 - z, 0, z - c1)
    if max(dx, dz) <= r: print(max(dx, dz), {k: v for k, v in d.items() if k != 'tiles'})
