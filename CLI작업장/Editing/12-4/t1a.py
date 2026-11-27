import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib12 import *
L = []
for k in (7, 16, 4, 19, 27):
    L += [f'scoreboard players set #k bt_pt {k}', f'say TRY_UNDO {k}', 'execute as @e[tag=tester,limit=1] at @s run function bt_place:undok', '#wait 2', f'data get storage bt_place:s ucur.label', 'data get storage bt_place:s ucur.v', 'data get storage bt_place:s ucur.slot',
          'execute if entity @e[type=minecraft:marker,tag=bt_undo] run say UNDO_MARKER_PRESENT', 'execute if data storage bt_place:s uwait run say UWAIT_PRESENT', 'execute store result score #c bt_pt run data get storage bt_place:s log', 'scoreboard players get #c bt_pt']
out = do(L + ['say T1A_DONE'], 'T1A_DONE', 60)
for l in out: print(l[:200])
