"""D1 머리 단면 글자 그림: python -I -X utf8 d1_peek.py x [y0 y1]
글자: #=설계 블록  S=받침 민돌(stone, 설계 밖)  B=받침 돌벽돌(설계 밖)  ~=물  .=공기  g=잔디 d=흙 s=모래 v=자갈 t=테라코타 o=기타"""
import sys, json
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b94_lib as L, b31_io as io
X = int(sys.argv[1]); y0 = int(sys.argv[2]) if len(sys.argv) > 2 else 58; y1 = int(sys.argv[3]) if len(sys.argv) > 3 else 82
D = json.load(open(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\QA\15-0\D1다리_설계.json', encoding='utf8'))['블록']
DC = {tuple(map(int, k.split(','))) for k in D}
V, (X0, Z0) = L.read_box(X, 2734, X, 2766)
N = io.REG.names
def ch(x, y, z):
    n = N[V[y+64, z-Z0, x-X0]]
    if (x, y, z) in DC: return '#'
    return {'stone': 'S', 'stone_bricks': 'B', 'water': '~', 'air': '.', 'grass_block': 'g', 'dirt': 'd', 'sand': 's', 'gravel': 'v', 'short_grass': ',', 'coarse_dirt': 'c',
            'cobblestone': 'C', 'mossy_cobblestone': 'M', 'dirt_path': 'p', 'sandstone': 'z'}.get(n, 't' if n.endswith('terracotta') else 'o')
print('x', X, 'z 2734..2766 →')
for y in range(y1, y0-1, -1): print(f'{y:3d}', ''.join(ch(X, y, z) for z in range(2734, 2767)))
