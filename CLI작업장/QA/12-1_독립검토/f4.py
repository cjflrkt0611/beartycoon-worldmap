import sys, glob
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\QA\12-1_독립검토')
from rv import *
C = cells(); K = np.array(io.REG.keys)
mine = {(int(x), int(y), int(z)): (K[p], K[q]) for x, y, z, p, q in C}
tot = 0; bad = 0; miss = 0
for f in sorted((ROOT/'CLI작업장'/'Editing'/'12-1').glob('바뀐칸_r.*.npz')):
    d = np.load(f, allow_pickle=True)
    if tot == 0: print('키', d.files, {k: (d[k].shape, d[k].dtype) for k in d.files})
    ks = d.files
    x, y, z = d['x'], d['y'], d['z']; pre = d[[k for k in ks if k not in ('x', 'y', 'z')][0]]; post = d[[k for k in ks if k not in ('x', 'y', 'z')][1]]
    for i in range(len(x)):
        m = mine.get((int(x[i]), int(y[i]), int(z[i])))
        if m is None: miss += 1
        else:
            norm = lambda s: str(s) if str(s).startswith('minecraft:') else 'minecraft:'+str(s)
            if (norm(pre[i]), norm(post[i])) != m:
                bad += 1
                if bad <= 3: print('다름', x[i], y[i], z[i], pre[i], post[i], m)
    tot += len(x)
print('편집자 바뀐칸 목록 합', tot, '내 비교', len(mine), '내 목록에 없는 칸', miss, '전·후 블록 다른 칸', bad)
