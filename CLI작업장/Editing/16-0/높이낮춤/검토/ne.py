import sys, os, hashlib; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
for d in ('the_nether', 'the_end'):
    po = OLD/'dimensions/minecraft'/d; pn = NEW/'dimensions/minecraft'/d
    fo = {p.relative_to(po).as_posix(): hashlib.md5(p.read_bytes()).hexdigest() for p in po.rglob('*') if p.is_file()}
    fn = {p.relative_to(pn).as_posix(): hashlib.md5(p.read_bytes()).hexdigest() for p in pn.rglob('*') if p.is_file()}
    print(d, '파일', len(fo), len(fn), '다름', [k for k in fo if fo[k] != fn.get(k)], '새에만', [k for k in fn if k not in fo])
