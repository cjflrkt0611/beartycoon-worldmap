"""뜬 덩어리 검출 자체 시험: 가운데들보정이 걷은 뜬 잎 자리(2506–2531, 1841–1855)를 전/후로 세기"""
import sys
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-1\재검토')
from rlib import *
from scipy import ndimage as ndi
import scan151 as S
for w in ('before', 'after'):
    V, (X0, Z0) = read_box(2480, 1815, 2560, 1880, w); T = S.tables()
    nonair = ~T['air'][V]; lab, n = ndi.label(nonair, np.ones((3, 3, 3), bool))
    ok = np.zeros(n+1, bool)
    for s in (lab[0], lab[:, 0], lab[:, -1], lab[:, :, 0], lab[:, :, -1]): ok[np.unique(s)] = True
    ok[0] = True; f = ~ok[lab]
    print(w, '뜬 칸', int(f.sum()), '무리', len(np.unique(lab[f])))
