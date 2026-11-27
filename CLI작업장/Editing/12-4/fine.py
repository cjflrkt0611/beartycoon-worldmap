import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib12 import *
D = np.load(E / sys.argv[1]); h, wa, ar, tr = D['h'], D['water'], D['art'], D['tree']; X1, Z1 = int(D['x1']), int(D['z1'])
x1, z1, x2, z2 = map(int, sys.argv[2:6]); g = int(sys.argv[6]) if len(sys.argv) > 6 else 2
b0 = int(sys.argv[7]) if len(sys.argv) > 7 else 90
print('글자: ~물 #인공 T나무 / 0-9a-z = 높이-', b0)
print('      ' + ''.join(str((x1 + i * g) // 10 % 10) if (x1 + i * g) % 10 < g else ' ' for i in range((x2 - x1) // g + 1)))
C = '0123456789abcdefghijklmnopqrstuvwxyz'
for z in range(z1, z2 + 1, g):
    r = ''
    for x in range(x1, x2 + 1, g):
        s = (slice(z - Z1, z - Z1 + g), slice(x - X1, x - X1 + g))
        if wa[s].any(): r += '~'
        elif ar[s].mean() >= 0.5: r += '#'
        elif tr[s].any(): r += 'T'
        else:
            d = int(h[s].max()) - b0; r += C[d] if 0 <= d < 36 else ('+' if d > 0 else '-')
    print(f'{z:5d} {r}')
