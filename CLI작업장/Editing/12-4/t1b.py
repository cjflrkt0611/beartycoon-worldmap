"""1. 옛 판 3채 + 우물: 설치 도구가 쓰는 조각 놓기 명령(place template)을 같은 자리·방향으로 그대로 다시 실행(다른 칸만 바뀜). 기록은 그대로 둠."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib12 import *
log = json.load(open(E / '기록_전.json', encoding='utf8'))
for i in [int(a) for a in sys.argv[1:]]:
    e = log[i]; x, y, z = e['x'], e['y'], e['z']; ex = e['ex']; cm = place_cmds(e['n'], e['r'], e['gm'])
    L = ['forceload remove all', fl(x - 110, z - 110, x + 110, z + 110), '#wait 10', f'execute if loaded {x} {y} {z} run say LOADED_OK {i}',
         f'execute positioned {x} {y} {z} if entity @e[type=item,distance=..150] run say ITEMS_BEFORE {i}']
    L.append(f'execute positioned {x} {y} {z} as @e[type=item,distance=..150] run say ITEM_IS')
    L.append(f'execute positioned {x} {y} {z} run data get entity @e[type=item,distance=..150,limit=1,sort=nearest] Item.id')
    for t, dx, dy, dz, rn, mn, isg in cm:
        L.append(f'execute positioned {x} {y} {z} run place template bt_place:{t} ~{dx} ~{dy} ~{dz} {rn} {mn}')
    L += [f'execute positioned {x} {y} {z} store result score #it bt_pt run kill @e[type=item,distance=..150]', 'scoreboard players get #it bt_pt', '#wait 2',
          f'execute positioned {x} {y} {z} if entity @e[type=item,distance=..150] run say ITEMS_AFTER {i}', 'save-all flush', '#wait 5', f'say T1B_{i}_SAVED']
    out = do(L, f'T1B_{i}_SAVED', 120)
    for l in out:
        if 'ThreadedAnvil' in l or 'Saving' in l: continue
        print(l[:300])
