import sys, importlib.util, collections
import numpy as np
sp = importlib.util.spec_from_file_location('c121', r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source\12-1_공통.py'); C = importlib.util.module_from_spec(sp); sp.loader.exec_module(C)
X0, Z0, X1, Z1, Y0, Y1 = 1120, 1060, 1270, 1130, 180, 260
B = C.Box(X0, Z0, X1, Z1, Y0, Y1, src=True).analyze()
names, kind = C.tables(); keys = np.array(C.R.keys)
def ch(b):
    k = keys[b]
    if 'lava' in k: return k.split('level=')[1][0]
    n = names[b]
    return {'air': '.', 'stone': 'S', 'basalt': 'B', 'smooth_basalt': 'b', 'blackstone': 'K', 'magma_block': 'M'}.get(n, '?')
print('세로 단면 z=1095, x 1130..1250 (위→아래 y)')
for z in (1095, 1083):
    print('z', z)
    for y in range(250, 186, -1):
        print(y, ''.join(ch(B.V[y - Y0, z - Z0, x - X0]) for x in range(1130, 1250)))
print('가로 단면 x=1180, z 1070..1122')
for x in (1180, 1181, 1210):
    print('x', x)
    for y in range(236, 206, -1):
        print(y, ''.join(ch(B.V[y - Y0, z - Z0, x - X0]) for z in range(1070, 1123)))
# 수로 양쪽 둑 높이(지면) z=1081, 1110 과 용암면
lava = names[B.V] == 'lava'
ny = B.V.shape[0]
lt = ny - 1 - np.argmax(lava[::-1], axis=0); lt[~lava.any(0)] = -1
for x in range(1132, 1240, 6):
    print(x, '북둑 g(z1079..1081)', B.g[1079 - Z0:1082 - Z0, x - X0].tolist(), '용암 z1082..1084', (lt[1082 - Z0:1085 - Z0, x - X0] + Y0).tolist(), '남 용암 z1107..1109', (lt[1107 - Z0:1110 - Z0, x - X0] + Y0).tolist(), '남둑 z1110..1112', B.g[1110 - Z0:1113 - Z0, x - X0].tolist())
