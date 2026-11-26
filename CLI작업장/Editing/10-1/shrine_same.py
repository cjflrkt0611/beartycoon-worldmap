r"""shrine_cmp.temple() 기본값이 지금 설계도와 같은지: python -I -X utf8 -B shrine_same.py"""
import os, sys
sys.argv = ['x']
WS = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\review\claude\07-1_경유구조물')
src = open(os.path.join(WS, 'Editing', '10-1', 'shrine_cmp.py'), encoding='utf-8').read()
g = {'__name__': 'x'}
exec(compile(src[:src.index('VARS = [')], 'sc', 'exec'), g)
from schemlib import read_schem, bare  # noqa: E402
FN0 = {d[0]: d for d in g['az'].DESIGNS}['az_twin_temple']
b, _ = g['az'].build('az_twin_temple', FN0[1], lambda: g['temple']())
cur = read_schem(os.path.join(WS, 'Editing', '10-1', 'schem', 'bt_az_twin_temple.schem'))
mine = {k: bare(v) for k, v in b.b.items()}
d = [k for k in set(cur) | set(mine) if cur.get(k) != mine.get(k)]
print('설계도', len(cur), '다시 만든 것', len(mine), '다른 칸', len(d), d[:5])
