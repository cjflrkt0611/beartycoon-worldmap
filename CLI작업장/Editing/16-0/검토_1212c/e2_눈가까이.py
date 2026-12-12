from fld import *
import gc, draw
draw.PLANT = draw.PLANT+('bush',)
A = {'7': [('뿌리 끝 뜸', 3740, 2428, 3748, 2435, 75), ('뿌리 끝 뜸', 3629, 2440, 3636, 2434, 71)], '8': [('뿌리 끝 뜸', 1638, 2099, 1632, 2092, 104)], '3': [('띄운 원목', 370, 693, 363, 686, 70), ('구멍', 318, 1884, 310, 1891, 85)], '5': [('띄운 원목', 1760, 769, 1753, 763, 63), ('굳은 용암 안에서', 1640, 853, 1660, 853, 66), ('응회암 동쪽', 1725, 1005, 1690, 1005, 71)]}
L_ = []
for k in A:
    V, _, X0, Z0 = load(k, False); hb, hv, D, M = geo(k)
    for n, x, z, tx, tz, ty in A[k]:
        y = int(hv[z-Z0, x-X0])+Y0+1; yw = round(float(np.degrees(np.arctan2(-(tx-x), tz-z)))); p = round(float(np.degrees(np.arctan2(y+1.62-ty, np.hypot(tx-x, tz-z))))); s = slice(max(0,z-Z0-80), z-Z0+80), slice(max(0,x-X0-80), x-X0+80); L_.append(label(eye(V[(slice(None), *s)], (s[1].start+X0, s[0].start+Z0), (x+.5, y+1.62, z+.5), yw, p, W=600, Hh=400, ylo=Y0, far=75), f'{NAME[k]} {n} /tp @s {x} {y} {z} {yw} {p}'))
    del V; gc.collect()
grid(L_, 3).save(PRE/'검토1212c_가까이.png')
