import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib12 import *
log = json.load(open(E / '기록_전.json', encoding='utf8')); e = log[27]; ex = e['ex']; bx = e['box']
x1, x2, z1, z2 = ex['x1'] - 20, ex['x2'] + 20, ex['z1'] - 20, ex['z2'] + 20
A = World(BK).box(x1, 60, z1, x2, 160, z2)
for nm_, p in (('작업장월드', WS / '월드/BearTycoon_W07_6000'), ('통합W07', Path(sys.argv[1]) if len(sys.argv) > 1 else None)):
    if p is None: continue
    w = World(p)
    if not (w.rd).exists(): w.rd = Path(p) / 'region'
    B = w.box(x1, 60, z1, x2, 160, z2)
    d = A != B
    xs = np.arange(x1, x2 + 1); zs = np.arange(z1, z2 + 1)
    inex = ((zs >= ex['z1']) & (zs <= ex['z2']))[:, None] & ((xs >= ex['x1']) & (xs <= ex['x2']))[None]
    inbx = ((zs >= bx['z1']) & (zs <= bx['z2']))[:, None] & ((xs >= bx['x1']) & (xs <= bx['x2']))[None]
    print(nm_, '없는 청크', int((B < 0).sum()), '전체 다른 칸', int(d.sum()), 'ex 밖', int(d[:, ~inex].sum()), 'ex 안·상자 밖', int(d[:, inex & ~inbx].sum()), '상자 안', int(d[:, inbx].sum()))
    if d[:, ~inex].sum():
        nm = names(); yy, zz, xx = np.nonzero(d & ~inex[None]); from collections import Counter
        print('  ex 밖 차이 예', Counter((nm[A[yy, zz, xx]] + '→' + nm[B[yy, zz, xx]]).tolist()).most_common(8))
