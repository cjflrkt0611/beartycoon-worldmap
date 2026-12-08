"""d3 에서 못 닿은 틈 바닥 칸: 둘레 높이와, 떨어져 내려오기(낙하 허용)로 나갈 수 있는지(갇힘 여부). 읽기만."""
import collections, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-2\검토2\5판')
from rc import *
import h_read as H
d3 = json.load(open(OUT/'d3_틈걷기.json', encoding='utf8'))
for r in d3:
    for (X, Y, Zs) in r['못닿는바닥예']:
        R = 4; A = H.read_crop(X-R, Zs-R, X+R, Zs+R, Y-16, Y+4).astype(np.int64); K = kinds()[A]
        PASS = (K == 0) | (K == 2); SOL = K >= 3; y0 = Y-16
        def walk(y, z, x): return 1 <= y < A.shape[0]-1 and 0 <= z < A.shape[1] and 0 <= x < A.shape[2] and PASS[y, z, x] and PASS[y+1, z, x] and SOL[y-1, z, x]
        # 둘레 4칸 발높이
        nb = []
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            f = None
            for yy in range(Y-y0+3, 0, -1):
                if walk(yy, R+dz, R+dx): f = yy+y0; break
            hd = all(PASS[Y-y0+k, R+dz, R+dx] for k in (0, 1))
            nb.append((dx, dz, f, '옆 비었음' if hd else '옆 막힘'))
        hc = 0
        while PASS[Y-y0+hc, R, R] and Y-y0+hc < A.shape[0]-1: hc += 1
        under = io.REG.names[A[Y-y0-1, R, R]]
        print(r['틈'], (X, Y, Zs), '머리공간', hc, '밑', under, '둘레', nb)
