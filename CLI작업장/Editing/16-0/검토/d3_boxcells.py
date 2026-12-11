"""설치 상자 안에서 바뀐 칸 자세히 + 태그별 전/후 블록 종류."""
import json, collections, sys
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\검토')
import numpy as np
from common import *
keys = json.load(open(HERE/'d1_keys.json', encoding='utf8'))
inst = json.load(open(WS/'Editing/15-2/나무2/설치상자_지금.json', encoding='utf8'))
r = json.load(open(HERE/'d2_대조.json', encoding='utf8'))
for t in TAGS:
    print('==', t, '전', r[t]['전블록'][:14]); print('   후', r[t]['후블록'][:14])
for t in ('16-0_길정리', '16-0_화산길'):
    p = np.load(HERE/f'd1_{t}.npz')
    for e in inst:
        a_, b_, c_, d_, y0, y1 = e['box']
        m = (p['x'] >= a_) & (p['x'] <= c_) & (p['z'] >= b_) & (p['z'] <= d_) & (p['y'] >= y0) & (p['y'] <= y1)
        if m.any():
            print(t, e['label'], e['box'], int(m.sum()))
            c = collections.Counter((keys[b].split('[')[0][10:], keys[a].split('[')[0][10:]) for b, a in zip(p['b'][m], p['a'][m]))
            print('    ', c.most_common(8))
            xs, ys, zs = p['x'][m], p['y'][m], p['z'][m]
            print('     x', xs.min(), xs.max(), 'y', ys.min(), ys.max(), 'z', zs.min(), zs.max())
