import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from 봇 import *
import collections
CN=collections.Counter(); o=Bot.on
def on(s,n,r): CN[n]+=1; return o(s,n,r)
Bot.on=on
s = Srv()
try:
    s.ask('forceload remove all'); b = Bot(); s.ask('tp Tester 2955.5 82 4412.5'); t = time.time()
    while time.time() - t < 80:
        time.sleep(8); print(CN.get('level_chunk_with_light'),CN.get('forget_level_chunk'),CN.get('chunk_batch_finished'),CN.get('add_entity'),round(time.time() - t), s.ask('execute if loaded 2940 62 4400'), s.ask('data get entity Tester Pos')[-1][-40:], b.alive, b.err, len(b.ent), s.ask('execute as @e[type=minecart] run data get entity @s Pos'), s.num('#d7_in'))
finally: s.stop()
