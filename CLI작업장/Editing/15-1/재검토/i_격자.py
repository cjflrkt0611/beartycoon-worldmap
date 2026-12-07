"""고침 목록의 '후' 재질이 (x+z) 홀짝과 얼마나 맞물리는지(바둑판 무늬) 재기. python i_격자.py 항목"""
import sys, collections
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-1\재검토')
from rlib import *
it = sys.argv[1]; cs = cells_of(it)
c = collections.Counter(); xs = collections.defaultdict(list)
for e in cs:
    n = e['후'].split('[')[0].split(':')[-1]
    if n in ('sand', 'gravel'):
        c[(n, (e['x']+e['z']) % 2)] += 1; xs[n].append((e['x'], e['y'], e['z']))
print(it, dict(c))
for n, v in xs.items():
    a = np.array(v); print(n, len(v), 'x', a[:, 0].min(), a[:, 0].max(), 'y', a[:, 1].min(), a[:, 1].max(), 'z', a[:, 2].min(), a[:, 2].max())
# 바둑판 일치율
tot = sum(c.values()); m1 = c[('sand', 0)]+c[('gravel', 1)]; m2 = c[('sand', 1)]+c[('gravel', 0)]
print('바둑판 일치율', round(max(m1, m2)/max(tot, 1), 3), '칸', tot)
