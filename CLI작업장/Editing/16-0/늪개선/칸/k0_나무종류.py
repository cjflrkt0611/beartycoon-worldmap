"""늪 범위 안 지금 나무 블록 종류 세기(읽기만)"""
import sys, collections
import numpy as np
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b94_lib as L, b31_io as io
cnt = collections.Counter()
for z in range(3968, 5264, 256):
    for x in range(1088, 2480, 256):
        V, _ = L.read_box(x, z, x+255, z+255)
        sub = V[64+60:64+130]
        u, c = np.unique(sub, return_counts=True)
        for i, n in zip(u, c):
            nm = io.REG.names[int(i)]
            if nm.endswith(('_log', '_leaves', '_wood', 'roots', 'vine', 'propagule')) or 'mangrove' in nm: cnt[nm] += int(n)
print(cnt.most_common(30))
