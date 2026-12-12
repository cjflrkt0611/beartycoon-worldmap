import sys; from pathlib import Path
E0 = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(E0/'검토_1212'))
from draw import *
x0, z0, x1, z1 = 1655, 985, 1720, 1045; V, o = box(L.AR, x0, z0, x1, z1); V = V[:, z0-o[1]:z1-o[1], x0-o[0]:x1-o[0]]
s = lut(lambda n: n in ('air','cave_air') or n in PLANT or n.endswith(('_leaves','_log','_wood')))[V]; h = 383-np.argmax(~s[::-1], 0); zi, xi = np.indices(h.shape); t = np.array(N)[V[h, zi, xi]]; r = np.isin(t, ['tuff','andesite','stone','cobblestone','basalt','smooth_basalt','blackstone','gravel'])
for z in range(0, 60, 3): print(z0+z, ' '.join(f'{h[z,x]-64:3d}' if r[z, x] else '  .' for x in range(0, 65, 2)))
ims = []
for t_, x, y, z, a, p in (('응회암 언덕 북쪽에서', 1713, 68, 968, 30, 0), ('응회암 언덕 서쪽에서', 1640, 72, 1015, -90, 0), ('응회암 언덕 남쪽에서', 1690, 72, 1055, 180, 0), ('아칼라 317 4392', 327, 80, 4402, 135, 0), ('아칼라 487 4709', 499, 88, 4721, 135, 0), ('아칼라 160 4726', 172, 82, 4738, 135, 0)):
    V, o = box(L.AR, max(0, x-90), z-90, x+90, z+90); c = [N[v] for v in V[:, z-o[1], x-o[0]]]
    k = max(i for i in range(384) if c[i] not in ('air','cave_air','water') and c[i] not in PLANT and not c[i].endswith(('_leaves','_log','_wood')))-63; ims.append(label(eye(V, o, (x+.5, k+3.6, z+.5), a, p, far=85), f'{t_} y{k}'))
grid(ims, 3).save(PRE/'쓴뒤1212c_언덕아칼라.png')
