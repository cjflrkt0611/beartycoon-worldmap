import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from 봇 import *
s = Srv()
try:
    s.ask('forceload add 2930 4388 2980 4432'); time.sleep(5)
    for i in range(3):
        print(s.ask('execute as @e[type=minecart] run data get entity @s Pos'), s.ask('execute as @e[type=minecart] run scoreboard players get @s bt_dg'), s.num('#d7_cart'), s.num('#d7_has'), s.num('#d7_fresh'), s.num('#d7_here'), s.num('#d7_count'))
        print(s.ask('execute as @e[type=minecart] run data get entity @s Tags')); s.ask('function bt_dungeon:now7'); time.sleep(.3)
    s.ask('execute as @e[type=minecart] run function bt_dungeon:d7/cart_old'); print(s.ask('function bt_dungeon:d7/cart_new')); print(s.ask('execute as @e[type=minecart] run data get entity @s'))
    time.sleep(2); print(s.ask('execute as @e[type=minecart] run data get entity @s'))
finally: s.stop()
