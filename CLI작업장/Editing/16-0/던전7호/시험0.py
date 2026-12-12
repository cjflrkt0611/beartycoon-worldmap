import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from 봇 import *
s = Srv()
try:
    print([l for l in s.lines if re.search('ERROR|WARN|Failed', l)][:20])
    print(s.ask('setworldspawn 2954 64 4413'), s.ask('scoreboard players get #d7_new bt_dg'))
    b = Bot(); print('들어옴', b.pos, b.state)
    print(s.ask('tp Tester 2955.5 82 4412.5')); time.sleep(4); print(b.pos, b.err, s.ask('data get entity Tester Pos'), s.ask('data get entity Tester playerGameType'))
    print({k: s.num('#d7_' + k) for k in ('new', 'here', 'in', 'cart', 'count')}); print(s.ask('data get block 2958 43 4410'))
finally: s.stop()
