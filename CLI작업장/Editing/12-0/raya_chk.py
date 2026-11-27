import os, sys, struct
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b31_io as io, inspect
W = os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_건축물확인용_통합32차\dimensions\minecraft\overworld\region')
raw = open(os.path.join(W, 'r.1.1.mca'), 'rb').read()
cx, cz = (669 >> 4) & 31, (916 >> 4) & 31
i = cx + cz * 32
pl = io.payload(raw, i)
print('청크 있음', pl is not None)
n, r = io.parse(pl)
print('DataVersion', struct.unpack('>i', r['DataVersion'][1])[0], 'Status', r.get('Status', (8, '?'))[1])
vol = io.chunk_volume(r)
import numpy as np
col = vol[:, 916 & 15, 669 & 15]
ys = np.nonzero(col != col[-1])[0]
print('맨 위 블록 Y', ys.max() - 64, io.REG.names[col[ys.max()]])
cnt = sum(1 for k in range(1024) if io.payload(raw, k) is not None)
print('r.1.1 청크 수', cnt)
