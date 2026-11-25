"""한 칸 기둥의 블록(전/후): colv.py <A> <B> x z y1 y2"""
import sys, os
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source\09-3c_시험'); import blk
Q = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\QA\09-3c'
A, B = sys.argv[1], sys.argv[2]; x, z, y1, y2 = map(int, sys.argv[3:7])
a = blk.box(os.path.join(Q, A, 'r.6.6.mca'), x, y1, z, x, y2, z); b = blk.box(os.path.join(Q, B, 'r.6.6.mca'), x, y1, z, x, y2, z)
for k in range(a.shape[0] - 1, -1, -1):
    na, nb = blk.name(a[k, 0, 0]).split('[')[0], blk.name(b[k, 0, 0]).split('[')[0]
    if na == 'air' and nb == 'air': continue
    print(y1 + k, na, '->' if na != nb else '  ', nb if na != nb else '')
