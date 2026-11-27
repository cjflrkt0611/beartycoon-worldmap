"""2-다. 새 자리 설치를 되돌리고(옛 기록 27이 남아 있어 그 상자가 둘레 정리에서 빠졌음) → 옛 기록 27 지움 → 다시 설치"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib12 import *
x, z = 3087, 5050
if sys.argv[1] == 'undo':
    L = ['kill @e[tag=tester]', fl(x - 100, z - 100, x + 100, z + 100), '#wait 4', f'summon minecraft:armor_stand {x}.5 150 {z}.5 {{Tags:["tester"],NoGravity:1b,Invulnerable:1b,Marker:1b}}', '#wait 1', 'data get storage bt_place:s log[-1].label', 'say UNDO_SENT',
         'execute as @e[tag=tester,limit=1] at @s run function bt_place:undo', '#wait 4', '#poll 160 UNDO_IDLE'] + after_lines(x, z, 'T2D_UNDO') + ['data get storage bt_place:s log[27].x', 'data get storage bt_place:s log[27].n', 'say T2D_U_DONE']
    out = do(L, 'T2D_U_DONE', 400); brief(out, ('UNDO', 'log', 'has the following contents: 3', 'contents: "', '#c has', 'ITEMS', 'DONE'))
if sys.argv[1] == 'rm':
    out = do(['data get storage bt_place:s log[27].x', 'data get storage bt_place:s log[27].z', 'data get storage bt_place:s log[27].n', 'say RMQ'], 'RMQ', 30)
    t = ' '.join(out); assert 'contents: 3093' in t and 'contents: 5035' in t and '"b110"' in t, t
    out = do(['data remove storage bt_place:s log[27]', 'execute store result score #c bt_pt run data get storage bt_place:s log', 'scoreboard players get #c bt_pt', 'data get storage bt_place:s log[27].x', 'data get storage bt_place:s log[-1].label', 'say RMD'], 'RMD', 30)
    for l in out:
        if 'blended' not in l: print(l[33:200])
if sys.argv[1] == 'inst':
    L = ['forceload remove all'] + inst_lines('b110', 1, x, None, z, None, 3, 'T2E') + after_lines(x, z, 'T2E')
    out = do(L, 'T2E_SAVED', 500); brief(out, ('SENT', 'SAVED', 'label', 'Marker has', '#c has', 'ITEMS', 'Gamerule'))
