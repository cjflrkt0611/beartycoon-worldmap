import sys, os, gzip, io as _io, contextlib; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
with contextlib.redirect_stdout(_io.StringIO()):
    from misc import load
from common import *
b = load(NEW/'data/bt_place/command_storage.dat')
out = {}
def w(x, p):
    if isinstance(x, dict):
        for k, v in x.items(): w(v, p+'.'+k)
    elif isinstance(x, list):
        for v in x: w(v, p+'[]')
    else:
        k = p.split('.')[-1]
        if k in ('ym','command','src','usrc','cqsrc','dst','info','h','dep','gap','px','pz','mt','ov','k','k2','t','a','b','c','d','u','v'): out.setdefault(p, []).append(x)
for p, v in out.items(): print(p, len(v), repr(v[:4])[:300])
