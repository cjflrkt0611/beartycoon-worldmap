"""사본의 맨 위 땅 높이 지도(글자 표): area.py <사본> x1 z1 x2 z2 [간격]"""
import sys, os
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source\09-3c_시험'); import blk, numpy as np
Q = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\QA\09-3c'
S = sys.argv[1]; X1, Z1, X2, Z2 = map(int, sys.argv[2:6]); st = int(sys.argv[6]) if len(sys.argv) > 6 else 4
v = blk.box(os.path.join(Q, S, 'r.6.6.mca'), X1, 100, Z1, X2, 260, Z2)
ids = np.unique(v); nm = {int(i): blk.name(int(i)).split('[')[0] for i in ids}
ok = {i for i, n in nm.items() if n not in ('air', 'cave_air') and not n.endswith('leaves') and not n.endswith('_log') and n not in ('short_grass', 'tall_grass', 'bush', 'fern', 'snow')}
S_ = np.isin(v, list(ok)); H = 100 + v.shape[0] - 1 - np.argmax(S_[::-1], 0)
W = np.vectorize(lambda i: nm[int(i)] == 'water')(v[H - 100, np.arange(v.shape[1])[:, None], np.arange(v.shape[2])[None]])
print('     ' + ''.join(f'{x:>4d}'[-4:] for x in range(X1, X2 + 1, st)))
for z in range(0, v.shape[1], st):
    print(f'{z + Z1:5d}' + ''.join((f'{H[z, x]:4d}' if not W[z, x] else f'{H[z, x]:3d}~') for x in range(0, v.shape[2], st)))
