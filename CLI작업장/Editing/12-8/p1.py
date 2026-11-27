"""1. 회관·우물·발전소 3채: 설치 도구의 조각 놓기 명령을 같은 자리·방향으로 다시 실행(다른 칸만 바뀜). 기록은 그대로. 원래 있던 아이템은 표시해 두고 새로 생긴 것만 지움."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib12 import *
log = json.load(open(E / '기록_전.json', encoding='utf8'))
for i, gd in ((4, 0), (19, 1), (26, 0), (27, 0), (31, 0)):
    e = log[i]; x, y, z = e['x'], e['y'], e['z']; cm = [c for c in place_cmds(e['n'], e['r'], e['gm']) if gd or not c[6]]
    L = ['forceload remove all', fl(x - 110, z - 110, x + 110, z + 110), '#wait 10', f'execute if loaded {x} {y} {z} run say LOADED_OK {i}', 'tag @e[type=item] add pre12', 'execute store result score #it bt_pt if entity @e[type=item,tag=pre12]', 'scoreboard players get #it bt_pt']
    L += [f'execute positioned {x} {y} {z} run place template bt_place:{t} ~{dx} ~{dy} ~{dz} {rn} {mn}' for t, dx, dy, dz, rn, mn, isg in cm]
    L += ['#wait 3', 'execute store result score #it bt_pt run kill @e[type=item,tag=!pre12]', 'scoreboard players get #it bt_pt', 'tag @e[type=item] remove pre12', 'save-all flush', '#wait 5', f'say P1_{i}_SAVED']
    for l in do(L, f'P1_{i}_SAVED', 180):
        if not any(t in l for t in ('ThreadedAnvil', 'Saving', 'Saved the', 'Unmarked', 'tag from', 'Added tag', 'Removed tag')): print(l[33:200])
