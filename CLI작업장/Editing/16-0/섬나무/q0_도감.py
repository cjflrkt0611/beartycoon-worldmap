"""도감 나무 계열·크기·모양별 수와 높이·폭(읽기만)."""
import sys; sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\섬나무')
import n0, numpy as np, collections
s3 = n0.s3; io = n0.io
s3.load_lib(); N = io.REG.names
c = collections.defaultdict(list)
for t, d in s3.LIB.items():
    bl = sorted({N[int(i)] for i in np.unique(d['b'])})
    c[(d['fam'], d['cls'], d['shape'], d['special'])].append((t, d['h'], d['w']))
for k in sorted(c): print(k, len(c[k]), [(t, h, w) for t, h, w in c[k]][:12])
for t, d in s3.LIB.items():
    if d['fam'] in ('jungle', 'acacia') : print(t, d['cls'], d['shape'], d['h'], d['w'], sorted({N[int(i)] for i in np.unique(d['b'])}))
print(s3.CLS)
v = n0.load('아칼라')[0]; print('아칼라 비공기', int((v != io.AIR).sum()))
