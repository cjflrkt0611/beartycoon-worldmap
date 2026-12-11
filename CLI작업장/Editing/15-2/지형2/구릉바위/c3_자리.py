# 확인 자리 발밑 높이·블록(설계 후, 읽기만)
from pathlib import Path
import numpy as np
k = np.load(Path(__file__).parent/'k4_설계.npz'); keys = k['keys']
for p, pts in (('C', [(2198, 2189), (2174, 2250), (2200, 2335), (2129, 2055), (2300, 2330)]), ('D', [(3290, 2300), (3425, 2306), (3335, 2308), (3372, 2299), (3352, 2290)])):
    X0, Z0 = int(k[p+'_X0']), int(k[p+'_Z0']); gA, gB, tA = k[p+'_gA'], k[p+'_gB'], k[p+'_topA']
    for x, z in pts:
        if 0 <= z-Z0 < gA.shape[0] and 0 <= x-X0 < gA.shape[1]: print(p, x, z, '전Y', int(gB[z-Z0, x-X0])+1, '후Y', int(gA[z-Z0, x-X0])+1, keys[tA[z-Z0, x-X0]])
        else: print(p, x, z, '상자 밖')
