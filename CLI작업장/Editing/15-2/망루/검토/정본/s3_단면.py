"""정본에서 탑 안(1955–1969, 2165–2179) 층 높이 단면을 글자로 찍는다(계단 끝·층 바닥 이음 확인).
python -I -X utf8 s3_단면.py > s3_단면.txt"""
import sys
from pathlib import Path
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source')); sys.path.insert(0, str(WS/'Editing/15-2/검토2/5판'))
import h_read as H
X0, Z0, X1, Z1 = 1953, 2163, 1971, 2183
A = H.read_crop(X0, Z0, X1, Z1, 135, 176); K = H.keys()
def ch(s):
    n = s.split('[')[0].replace('minecraft:', '')
    if n.endswith('air'): return '.'
    if n.endswith('_stairs'):
        f = s.split('facing=')[1][0]; return {'n': '^', 's': 'v', 'e': '>', 'w': '<'}[f]
    if n.endswith('_slab'): return '_' if 'type=bottom' in s else '-'
    if n == 'ladder': return 'H'
    if n == 'lantern': return 'L'
    if 'planks' in n: return 'p'
    if n.endswith('_log'): return 'l'
    return '#'
for y in ([int(a) for a in sys.argv[1].split(",")] if len(sys.argv) > 1 else (136, 137, 138, 144, 145, 146, 147, 153, 154, 155, 156, 163, 164, 165)):
    print(f'--- Y{y}  (x {X0}→{X1} 오른쪽, z {Z0}→{Z1} 아래로)')
    for z in range(Z0, Z1+1):
        print(f'{z} ' + ''.join(ch(K[A[y-135, z-Z0, x-X0]]) for x in range(X0, X1+1)))
