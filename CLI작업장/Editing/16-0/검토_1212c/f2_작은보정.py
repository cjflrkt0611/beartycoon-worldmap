# 2칸 턱 4곳·기둥 사이 구멍 보정 제안(미적용). 올릴 열: (들, x, z, 새 땅 Y)
from fld import *
T = [('3', 864, 1812, 65, None), ('3', 864, 1816, 62, None), ('1', 2126, 3504, 72, None), ('2', 5171, 2492, 77, None), ('2', 5172, 2492, 78, None), ('3', 311, 1891, 85, 'minecraft:basalt[axis=y]')]
O = []
for k in '312':
    V, _, X0, Z0 = load(k, False); hb, hv, D, M = geo(k); h = hv.copy()
    for q, x, z, y, b in T:
        if q != k: continue
        i, j = z-Z0, x-X0; o = hv[i, j]+Y0; col = lambda yy: K[V[yy-Y0, i, j]]; print(k, (x, z), '땅', o, '→', y, '위', [col(o+d) for d in range(0, y-o+4)]); new = {}
        if b: new = {yy: b for yy in range(o+1, y+1)}
        else:
            new[o] = 'minecraft:dirt'; new.update({yy: 'minecraft:dirt' for yy in range(o+1, y)}); new[y] = 'minecraft:grass_block[snowy=false]'
        yy = y+1
        while N[V[yy-Y0, i, j]] in PLANT: new[yy] = 'minecraft:air'; yy += 1
        O += [dict(x=x, y=int(yy), z=z, 전=col(yy), 후=n) for yy, n in new.items() if col(yy) != n]; h[i, j] = y-Y0
    for q, x, z, y, b in T:
        if q == k: i, j = z-Z0, x-X0; print('   둘레 높이 차', [int(h[i+a, j+c]-h[i, j]) for a, c in ((-1,0),(1,0),(0,-1),(0,1))], '전', [int(hv[i+a, j+c]-hv[i, j]) for a, c in ((-1,0),(1,0),(0,-1),(0,1))])
json.dump(dict(설명='2칸 턱 4곳과 화산 서쪽 기둥 사이 구멍(제안, 미적용)', 칸=O), open(HERE/'보정제안_턱구멍_칸.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0); print(len(O), O)
