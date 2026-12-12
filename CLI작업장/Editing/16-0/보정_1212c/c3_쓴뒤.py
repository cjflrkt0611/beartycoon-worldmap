import sys, json; from pathlib import Path
E0 = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(E0/'검토_1212'))
from draw import *
ims = []; PL = lambda n: n in PLANT or n.endswith(('_leaves','_log','_wood'))
for t, x, y, z, a, p in (('굳은 용암 남쪽에서', 1650, 96, 905, 180, 35), ('굳은 용암 서쪽에서', 1621, 0, 831, -60, 5), ('굳은 용암 동쪽에서', 1690, 0, 853, 90, 5), ('응회암 동쪽에서', 1725, 0, 1005, 90, -3), ('응회암 북쪽에서', 1713, 0, 968, 30, 0), ('응회암 북동에서', 1715, 0, 985, 50, -3)):
    V, o = box(L.AR, x-200, z-200, x+200, z+200); c = [N[v] for v in V[:, z-o[1], x-o[0]]]; k = max(i for i in range(384) if c[i] not in ('air','cave_air') and not PL(c[i]))-63; y = y or k; print(t, y); ims.append(label(eye(V, o, (x+.5, y+1.62, z+.5), a, p, far=150), f'{t} x{x} y{y} z{z}'))
grid(ims, 3).save(PRE/'쓴뒤1213_화산동쪽.png')
def soft(n): return n in ('air','cave_air','water') or PL(n)
for f in ('턱구멍','뿌리끝','뿌리끝앞들','용암고리','응회암언덕'):
    C = json.load(open(f'보정_{f}_칸.json', encoding='utf8'))['칸']; fl = air = 0
    D = {(q['x'], q['z']) for q in C}; G = {}
    for q in C: G.setdefault((q['x']//64, q['z']//64), []).append((q['x'], q['z']))
    for (a, b), cs in G.items():
        V, o = box(L.AR, a*64, b*64, a*64+63, b*64+63)
        for x, z in set(cs):
            c = [N[v] for v in V[:, z-o[1], x-o[0]]]; h = max(i for i in range(384) if not soft(c[i])); fl += c[h+1] in PLANT and c[h] not in ('grass_block','dirt','coarse_dirt','podzol','moss_block','rooted_dirt'); air += any(c[i] in ('air','cave_air') for i in range(h-4, h)) ; 
            fl += any(c[i] in PLANT and c[i-1] in ('air','cave_air') and c[i] not in ('vine','glow_lichen') for i in range(h+1, h+12))
    print(f, '열', len(D), '뜬/바위 위 풀', fl, '땅속 빈 칸', air)
