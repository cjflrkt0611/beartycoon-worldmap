# 작은 상자 몇 곳을 읽어 블록 이름·속도·바이옴을 본다 (읽기만)
import sys, time, collections
import numpy as np
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b94_lib as L
import b31_io as io

def peek(x0, z0, x1, z1, tag):
    t = time.time()
    V, (X0, Z0) = L.read_box(x0, z0, x1, z1)
    dt = time.time() - t
    sub = V[:, z0 - Z0:z1 - Z0 + 1, x0 - X0:x1 - X0 + 1]
    c = collections.Counter()
    u, n = np.unique(sub, return_counts=True)
    for a, b in zip(u, n):
        c[io.REG.keys[a]] += int(b)
    print('==', tag, (x0, z0, x1, z1), f'{dt:.2f}s', V.shape)
    for k, v in c.most_common(45):
        if k != 'minecraft:air':
            print('  ', v, k)

peek(980, 690, 1000, 710, '온천1 tp')
peek(1180, 1245, 1200, 1265, '마을 터')
peek(1040, 1195, 1056, 1212, '정상')
print('속도 시험')
t = time.time(); V, o = L.read_box(1024, 1024, 1151, 1151); print('128 tile', time.time() - t)
