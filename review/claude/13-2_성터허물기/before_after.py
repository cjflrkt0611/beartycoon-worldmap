"""13-2 평야 성터 허물기 전/후 그림(같은 시점). python -I before_after.py"""
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '07-2_마을건축')); sys.path.insert(0, os.path.join(HERE, '..', '07-1_경유구조물'))
import ruins8, ruins10
from schemlib import render
t = time.time()
f9 = dict((k, f) for k, tt, f in ruins8.DESIGNS)['ruin5_hyrule']
b = f9(971); B0 = dict(b.b)
rm, rb = ruins10.raze(b)
print('걷은', rm, '잔해', rb, '블록', len(B0), '→', len(b.b), f'{time.time()-t:.0f}s')
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
render(B0, os.path.join(HERE, 'out', '성터_전.png'), '평야 성터 9차(지금)', a=2)
render(b.b, os.path.join(HERE, 'out', '성터_후.png'), '평야 성터 10차 시안(성벽·탑 허묾, 터·밑동만)', a=2)
print('ok', f'{time.time()-t:.0f}s')
