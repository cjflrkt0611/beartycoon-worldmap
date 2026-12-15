r"""층 지도(읽기만): python -I -X utf8 지도.py <N> <y> [x0 x1 z0 z1]  — y 층(발 높이) 칸을 글자로."""
import sys, json, numpy as np
from pathlib import Path
HERE = Path(__file__).resolve().parent.parent; n = sys.argv[1]; y = int(sys.argv[2])
d = np.load(HERE / n / '판독.npz'); V = d['V']; X0, Z0 = int(d['X0']), int(d['Z0'])
K = json.load(open(HERE / n / 'names.json', encoding='utf8')); B = [k.split('[')[0].replace('minecraft:', '') for k in K]
x0, x1, z0, z1 = (map(int, sys.argv[3:7]) if len(sys.argv) > 6 else (X0, X0 + V.shape[2] - 1, Z0, Z0 + V.shape[1] - 1))
AIR = {'air', 'cave_air'}
def ch(b, full):
    if b in AIR: return None
    if b == 'water': return '~'
    if 'ladder' in b: return 'H'
    if 'iron_door' in b: return 'D' if 'open=false' in full else 'd'
    if 'trapdoor' in b: return 'T' if 'open=false' in full else 't'
    if 'door' in b: return 'O'
    if 'chest' in b or 'barrel' in b: return 'C'
    if 'sign' in b: return 's'
    if 'powder_snow' in b: return 'P'
    if b == 'ice': return 'i'
    if 'blue_ice' in b: return 'b'
    if 'packed_ice' in b: return 'k'
    if 'snow' == b: return ','
    if 'lever' in b: return 'v'
    if 'button' in b: return 'u'
    if 'target' in b: return 'X'
    if 'dripleaf' in b: return 'f'
    if 'bubble' in b: return '^'
    if 'glass' in b: return 'g'
    if 'stairs' in b: return '/'
    if 'slab' in b: return '_'
    if 'lantern' in b or 'froglight' in b or 'torch' in b or 'campfire' in b: return '*'
    if 'fence' in b or 'wall' in b or 'bars' in b: return '+'
    if 'carpet' in b or 'snow' in b: return ','
    return None if False else '#'
print(f'Y{y}  x{x0}..{x1} (열 10칸마다 |)   . = 설 수 있는 빈칸, 빈칸 = 바닥 없는 공기')
print('      ' + ''.join(str((x // 10) % 10) if x % 10 == 0 else ' ' for x in range(x0, x1 + 1)))
for z in range(z0, z1 + 1):
    row = ''
    for x in range(x0, x1 + 1):
        i = V[y + 64, z - Z0, x - X0]; b = B[i]; c = ch(b, K[i])
        if c is None:
            bl = B[V[y + 63, z - Z0, x - X0]]; up = B[V[y + 65, z - Z0, x - X0]]
            c = '.' if (bl not in AIR and bl != 'water') else ' '
        row += c
    print(f'{z:5d} {row}')
