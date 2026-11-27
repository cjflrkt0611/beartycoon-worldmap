import sys, collections
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\QA\12-1_독립검토')
from rv import *
from scipy import ndimage as ndi
C = cells(); N = names(); it = item_of(C)
for k in ITEM:
    c = C[it == k]
    print('==', k, len(c), 'x', c[:, 0].min(), c[:, 0].max(), 'y', c[:, 1].min(), c[:, 1].max(), 'z', c[:, 2].min(), c[:, 2].max(), '열', len(set(zip(c[:, 0], c[:, 2]))))
    # xz 덩어리(24칸 간격으로 묶음)
    x0, z0 = c[:, 0].min(), c[:, 2].min(); m = np.zeros((c[:, 2].max()-z0+1, c[:, 0].max()-x0+1), bool); m[c[:, 2]-z0, c[:, 0]-x0] = 1
    lab, n = ndi.label(ndi.binary_dilation(m, iterations=12))
    if n <= 40:
        for i, sl in enumerate(ndi.find_objects(lab)):
            mm = m[sl] & (lab[sl] == i+1)
            zz, xx = np.nonzero(mm)
            print('   덩어리', i+1, 'x', xx.min()+sl[1].start+x0, xx.max()+sl[1].start+x0, 'z', zz.min()+sl[0].start+z0, zz.max()+sl[0].start+z0, '열', mm.sum())
    else: print('   덩어리', n)
    t = collections.Counter(zip(N[c[:, 3]], N[c[:, 4]]))
    for (a, b), v in t.most_common(60): print('   ', a, '→', b, v)
    if len(t) > 60: print('    ...', len(t)-60, '종 더', sum(v for _, v in t.most_common()[60:]))
