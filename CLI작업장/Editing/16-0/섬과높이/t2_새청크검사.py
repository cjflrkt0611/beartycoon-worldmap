# 시험 사본의 새로 만든 청크 검사: 도착 둘레 박스 안 기둥마다 Y62 물·Y63 위 공기·바닥 높이·기반암, 그리고 청크 NBT 꼴(섹션 수·상태)
# 사용: python -I -X utf8 t2_새청크검사.py x0 z0 x1 z1
import sys, collections
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
ROOT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵'); sys.path.insert(0, str(ROOT/'CLI작업장'/'Source')); sys.path.insert(0, str(ROOT/'CLI작업장'/'Editing'/'12-2'))
import b94_lib as L, b31_io as io
from c12 import kind_of
x0, z0, x1, z1 = [int(v) for v in sys.argv[1:5]]
TESTR = HERE/'시험세계'/'overworld'/'region'
V, (ax, az) = L.read_box(x0, z0, x1, z1, base=TESTR)
names = io.REG.names; kd = np.array([kind_of(n) for n in names])
k = kd[V]; sol = k == 3
g = np.where(sol.any(0), 383-np.argmax(sol[::-1], 0), -1)-64
w62 = np.array([[names[V[62+64, z, x]] for x in range(V.shape[2])] for z in range(V.shape[1])])
print('박스', (x0, z0, x1, z1), '기둥', g.size)
print('지반 높이 분포', np.percentile(g, [0, 5, 50, 95, 100]).tolist())
print('Y62 블록', collections.Counter(w62.ravel().tolist()).most_common(6))
print('Y−64 블록', collections.Counter(names[v] for v in V[0].ravel().tolist()).most_common(3))
print('빈 기둥(전부 공기)', int((~(V != io.AIR).any(0)).sum()))
# 새 청크 NBT 꼴
cx, cz = (x0+x1)//2 >> 4, (z0+z1)//2 >> 4
raw = (TESTR/f'r.{cx >> 5}.{cz >> 5}.mca').read_bytes()
st = collections.Counter()
for i in range(1024):
    p = io.payload(raw, i)
    if p: st[io.parse(p)[1].get('Status', (8, '?'))[1]] += 1
print('이 리전 청크 Status', dict(st))
name, root = io.parse(io.payload(raw, (cz & 31)*32+(cx & 31)))
print('청크', cx, cz, '키', sorted(root.keys()))
print('섹션 Y', [int.from_bytes(s['Y'][1], 'big', signed=True) for s in root['sections'][1][1]])
print('Status', root.get('Status'), 'xPos', io.gint(root, 'xPos'), 'zPos', io.gint(root, 'zPos'))
