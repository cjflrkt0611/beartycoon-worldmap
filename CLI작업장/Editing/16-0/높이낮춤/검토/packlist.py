import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from collections import Counter
for pk in sorted(p.name for p in (OLD/'datapacks').iterdir()):
    o = OLD/'datapacks'/pk; n = NEW/'datapacks'/pk
    of = {p.relative_to(o).as_posix() for p in o.rglob('*') if p.is_file()}
    nf = {p.relative_to(n).as_posix() for p in n.rglob('*') if p.is_file()}
    diff = sorted(f for f in of & nf if (o/f).read_bytes() != (n/f).read_bytes())
    print(pk, '옛', len(of), '새', len(nf), '옛에만', sorted(of-nf)[:5], '새에만', sorted(nf-of)[:5], '다름', len(diff), Counter(f.rsplit('.',1)[-1] for f in diff), [f for f in diff if not f.endswith('.mcfunction')][:10])
