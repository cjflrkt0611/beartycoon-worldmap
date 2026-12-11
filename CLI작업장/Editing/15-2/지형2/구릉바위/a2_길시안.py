# 16-0 설계시안 가운데들 길(읽기만)이 새 구릉·새 바위 자리 가까이 지나는지 본다
import sys, json
from pathlib import Path
import numpy as np
P = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\설계시안')
for f in ('설계_가운데들길.npz', '설계_가운데들길_1판.npz'):
    d = np.load(P/f, allow_pickle=True)
    print(f, {k: (d[k].shape, str(d[k].dtype)) for k in d.files})
    for k in d.files:
        a = d[k]
        if a.ndim == 2 and a.dtype == bool or (a.ndim == 2 and a.size > 10000 and a.dtype.kind in 'iu' and a.max() <= 5):
            print(' ', k, int((a > 0).sum()))
    if 'origin' in d.files: print(' origin', d['origin'])
