# D 상자 1칸 꺼진 열이 어디인지(읽기만)
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
k = np.load(Path(__file__).parent/'k4_설계.npz'); B, A = k['D_gB'].astype(int), k['D_gA'].astype(int); X0, Z0 = int(k['D_X0']), int(k['D_Z0'])
FP = np.array([[0, 1, 0], [1, 0, 1], [0, 1, 0]], bool); CH9 = nd.binary_dilation(A != B, np.ones((9, 9), bool))
for nm, H in (('전', B), ('후', A)):
    zz, xx = np.nonzero((H < nd.minimum_filter(H, footprint=FP)) & CH9)
    print(nm, [(int(x+X0), int(z+Z0), int(H[z, x]), '바뀜' if A[z, x] != B[z, x] else '그대로') for z, x in zip(zz, xx)])
