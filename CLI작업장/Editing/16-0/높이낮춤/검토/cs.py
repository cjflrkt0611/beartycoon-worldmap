import sys, os, gzip, re; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from misc import load
from collections import Counter
a = load(OLD/'data/bt_place/command_storage.dat'); b = load(NEW/'data/bt_place/command_storage.dat')
c = Counter(); bad = []; keep = Counter(); keepex = {}
def walk(x, y, p):
    if isinstance(x, dict):
        if set(x) != set(y): bad.append(('키다름', p)); 
        for k in x:
            if k in y: walk(x[k], y[k], p+'.'+k)
    elif isinstance(x, list):
        if len(x) != len(y): bad.append(('길이', p)); return
        for i, (u, v) in enumerate(zip(x, y)): walk(u, v, re.sub(r'\[\d+\]','[]',p)+'[]' if False else p+'[]')
    else:
        k = p.split('.')[-1]
        if x != y:
            c[(k, type(x).__name__, x - y if isinstance(x,(int,float)) and isinstance(y,(int,float)) else 'str')] += 1
            if isinstance(x, str): bad.append(('문자열바뀜', p, x[:200], y[:200]))
        else:
            keep[(p, type(x).__name__)] += 1; keepex.setdefault(p, x)
walk(a, b, '')
print('바뀐 값(키, 형, 옛-새)', c.most_common())
print('문제', bad[:20])
ys = {p: n for (p, t), n in keep.items() if re.search(r'\.(y|y1|y2|ay|Y|py|ty|by|yy|my)$', p)}
print('안 바뀐 y형 키', ys)
print('안 바뀐 키 종류', sorted({p.split('.')[-1] for (p,t) in keep})[:200])
print('예', {k: keepex[k] for k in list(keepex)[:0]})
# 문자열 속 숫자
strs = [(p, v) for p, v in keepex.items() if isinstance(v, str) and re.search(r'-?\d+ -?\d+ -?\d+', v)]
print('좌표 같은 문자열', strs[:20])
