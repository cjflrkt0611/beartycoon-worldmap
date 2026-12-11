"""포니 심을 수 있는 땅이 적은 이유(조건별 탈락 칸). 읽기만."""
import sys; sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\섬나무')
import n0, numpy as np, collections
from scipy import ndimage as nd
NM = sys.argv[1]
V, X0, Z0, _, _ = n0.load(NM); io = n0.io; N = np.array(io.REG.names)
f = np.load(n0.HERE/f'숲_{NM}.npz'); G = f['G']; LAND = f['LAND']
gi = G-n0.C.YLO; TOP = N[np.take_along_axis(V, gi[None], 0)[0]]
nl = LAND & ~f['BLD'] & ~f['PATH']
print('윗면', collections.Counter(TOP[nl]).most_common(10))
print('협곡둘레', int((f['EXCL'] & nl).sum()), '협곡 밖 땅', int((~f['EXCL'] & nl).sum()))
o = nl & ~f['EXCL']
print('협곡 밖 윗면', collections.Counter(TOP[o]).most_common(8))
gz, gx = np.gradient(G.astype(float)); SL = np.hypot(gx, gz)
dA = nd.distance_transform_edt(~f['BLD']); dS = nd.distance_transform_edt(~(~LAND))
drop = G - nd.minimum_filter(np.where(LAND, G, 62), size=9)
for nm_, m in (('경사1.2↑', SL >= 1.2), ('낙차4↑', drop > 3), ('건물7칸', dA <= 7), ('설치상자6', nd.distance_transform_edt(~f['PBOX']) <= 6), ('물10칸', dS <= 10)):
    print(nm_, int((o & m).sum()))
