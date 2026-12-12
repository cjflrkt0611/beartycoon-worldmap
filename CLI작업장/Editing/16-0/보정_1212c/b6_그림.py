import sys; from pathlib import Path
E0 = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(E0/'검토_1212'))
from draw import *
ims = []
for t, x, z, a, p in (('화산 서쪽 기둥 무리', 337, 1920, 126, 0), ('화산 서쪽 굳은 용암', 457, 1328, -48, 5), ('화산 동쪽 굳은 용암', 1621, 831, -60, 5), ('화산 동쪽 응회암 언덕', 1713, 968, 30, 0), ('화산 북쪽 기둥 무리', 1518, 237, 102, 0), ('가운데 서쪽 고사리 골', 1790, 2498, 150, 5), ('가운데 동쪽 화강암 표석', 3701, 2301, -132, 0), ('섬 있는 못', 1927, 2738, 54, 8), ('해바라기 들', 2617, 2595, 84, 5), ('석회 턱', 2813, 2355, -6, 5), ('찔레 둔덕', 2393, 2929, -18, 0), ('아칼라 벼랑 나무', 493, 4700, 33, 0)):
    V, o = box(L.AR, max(0, x-200), max(0, z-200), x+200, z+200); c = V[:, z-o[1], x-o[0]]; nm = [N[v] for v in c]
    h = max(i for i in range(384) if nm[i] not in ('air','cave_air') and nm[i] not in PLANT and not nm[i].endswith(('_leaves','_log','_wood')))-63
    print(t, x, h, z, nm[h+63], nm[h+64], nm[h+65]); ims.append(label(eye(V, o, (x+.5, h+1.62, z+.5), a, p, far=190), f'{t}  x{x} y{h} z{z}'))
grid(ims, 3).save(PRE/'쓴뒤1212c_여섯들.png')
